"""Convert the measured tracks of Homeward to native PAL SID register rows.

The CSV holds fundamentals (Hz) and two transient strengths from the
instrumental source. A source row spans 1/4 second. No PCM music is used.
"""
import csv
from math import log2
from struct import pack

PCM_BYTES = 0x4000
SID_CLOCK = 985248
ROWS = 1200
ROW_BYTES = 40


def pitch(hz):
    # Quantize small frequency measurement errors to concert pitch.
    return round(12*log2(hz/440)) if hz else None


def sid(hz):
    return min(65535, round(hz * (1 << 24) / SID_CLOCK))


def voice(hz, width, sr, waveform, gate):
    # Attack/decay is fixed per instrument. Gate is always written last.
    return pack('<HBBB', sid(hz), width, sr, waveform | int(gate))


def registers(tracks):
    # 25 updates/sec, 100 updates per 16 eighth notes. Round absolute
    # times to avoid cumulative drift. Hold ties and reserve one gate-off
    # update before each new note, including the wrap back to row zero.
    last = [0.0]*4
    for i, row in enumerate(tracks):
        next_row = tracks[(i+1) % len(tracks)]
        start, stop = round(i*25/4), round((i+1)*25/4)
        for t in range(start, stop):
            age = t - start
            gates = []
            for part in range(4):
                key = pitch(row[part])
                if key is not None:
                    last[part] = 440 * 2**(key/12)
                tied = key == pitch(next_row[part])
                gates.append(key is not None and (t+1 < stop or tied))
            lead, bass, low, high = last
            # Opposing pulse widths widen the lead. Keep the bass centred.
            motion = abs(t % 20 - 10) // 3
            for sign, chord, gate in ((1, high, gates[3]), (-1, low, gates[2])):
                yield voice(lead*(1+sign*0.001), 7+motion*sign, 0x63, 0x40, gates[0])
                yield voice(bass, 0, 0xa4, 0x10, gates[1])
                yield voice(chord, 0, 0x44, 0x10, gate)
            # Restore the two recorded transient bands with the SID's
            # noise and triangle generators. Both sides share the accents.
            knock, tick = row[4:]
            yield voice(2900 if tick < 270 else 3500, 0, 0x01, 0x80,
                        age == 0 and tick >= 175)
            yield voice((233, 124, 75)[min(age, 2)], 0, 0x32, 0x10,
                        age < 2 and knock >= 160)


def build(source, gen):
    with (source/'homeward.csv').open(encoding='ascii', newline='') as f:
        reader = csv.reader(f)
        assert next(reader) == ['lead_hz','bass_hz','chord_lo_hz','chord_hi_hz','knock','tick']
        tracks = [tuple(map(int, row)) for row in reader]
    assert len(tracks) == 192 and all(len(r) == 6 and min(r) >= 0 for r in tracks)
    song = b''.join(registers(tracks))
    assert len(song) == ROW_BYTES*ROWS
    pcm = bytearray()
    constants = []
    for name, rate in [('meow', 9000), ('hiss', 8300)]:
        clip = (source/(name+'.s8')).read_bytes()
        if not clip or clip[0] or clip[-1] or not any(clip):
            raise ValueError(f'{name} must be signed 8-bit mono with zero endpoints')
        start = 0xc000 + len(pcm)
        pcm.extend(clip)
        pcm.extend(bytes(4))
        end = 0xc000 + len(pcm)
        step = round(rate * (1 << 24) / 40500000)
        for field, value in [('START',start), ('END',end), ('STEP',step)]:
            constants.append(f'.const {name.upper()}_{field} = {value}')
    if len(pcm) >= PCM_BYTES:
        raise ValueError('Sample end must fit a 16-bit DMA comparator')
    (gen/'audio.inc').write_text('\n'.join(constants)+'\n', encoding='ascii')
    (gen/'audio.bin').write_bytes(pcm.ljust(PCM_BYTES, b'\0') + song)
    print(f'Audio: {len(pcm)} bytes of cat calls, {ROWS} SID rows ({ROWS/25:g} s)')
