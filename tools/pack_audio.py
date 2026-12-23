"""Translate measured instrumental tracks to 25 Hz PAL SID register rows.

The CSV columns hold four fundamentals (Hz) and two transient strengths.
The SIDs generate all music. Only the short game cues use signed PCM.
"""
import csv
from math import log2
from struct import pack

SID_CLOCK = 985248
ROW_BYTES = 24
# filename, capture slices, register rows, SID lead waveform
SCORES = (('home', 256, 1000, 0x10), ('homeward', 192, 1200, 0x40),
          ('yard', 256, 1000, 0x40), ('street', 384, 1000, 0x20),
          ('garden', 384, 1200, 0x40))
# Channel order and cue numbers are shared with src/audio.asm.
# Each slot is reused only after stopping its own hardware channel.
CHANNELS = (
    (0xc000, 0xe600, [('meow', 9000, 156), ('hiss', 8300, 96)]),
    (0xe600, 0xf500, [('owl', 8000, 59), ('magpie', 8000, 132),
                      ('crow', 9000, 88), ('jay', 10000, 110), ('pigeon', 6200, 39)]),
    (0xf500, 0xffff, [('wood', 7600, 143), ('metal', 7200, 137),
                      ('wind', 5000, 38), ('clack', 9700, 72)]),
    (0x1400, 0x2000, [('dog', 7200, 92), ('fox', 8000, 99),
                      ('marten', 8100, 105), ('rat', 9200, 39),
                      ('hedgehog', 12800, 31)]),
)


def pitch(hz):
    return round(12*log2(hz/440)) if hz else None


def voice(hz, waveform, gate):
    f = min(65535, round(hz * (1 << 24) / SID_CLOCK))
    return pack('<HB', f, waveform | int(gate))


def registers(tracks, length, waveform):
    # Round absolute times. Keep ties and reserve one gate-off update
    # before each new note, including the wrap back to row zero.
    last = [0.0]*4
    for i, row in enumerate(tracks):
        next_row = tracks[(i+1) % len(tracks)]
        start, stop = round(i*length/len(tracks)), round((i+1)*length/len(tracks))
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
            for sign, chord, gate in ((1, high, gates[3]), (-1, low, gates[2])):
                yield voice(lead*(1+sign*0.001), waveform, gates[0])
                yield voice(bass, 0x10, gates[1])
                yield voice(chord, 0x10, gate)
            knock, tick = row[4:]
            yield voice(2900 if tick < 270 else 3500, 0x80, age == 0 and tick >= 175)
            yield voice((233, 124, 75)[min(age, 2)], 0x10, age < 2 and knock >= 160)


def score(source, name, count, rows, lead):
    with (source/(name+'.csv')).open(encoding='ascii', newline='') as f:
        reader = csv.reader(f)
        assert next(reader) == ['lead_hz','bass_hz','chord_lo_hz','chord_hi_hz','knock','tick']
        tracks = [tuple(map(int, row)) for row in reader]
    assert len(tracks) == count and all(len(r) == 6 and min(r) >= 0 for r in tracks)
    song = b''.join(registers(tracks, rows, lead))
    assert len(song) == ROW_BYTES*rows < 0x8000
    return song


def build(source, gen):
    songs = [score(source, *params) for params in SCORES]
    pcm = bytearray()
    cues = []
    # The first two scores use the lower part of MUSIC12. Place the new
    # animal samples after the second score, on a fresh page.
    music12 = bytearray(songs[1].ljust(0x7100, b'\0') + songs[2])
    assert len(music12) <= 0xcf00
    music12.extend(bytes(0xcf00-len(music12)))
    for channel_id, (address, limit, channel) in enumerate(CHANNELS):
        target = music12 if channel_id == 3 else pcm
        for name, rate, volume in channel:
            clip = (source/(name+'.s8')).read_bytes()
            if not clip or clip[0] or clip[-1] or not any(clip):
                raise ValueError(f'{name} must be signed 8-bit mono with zero endpoints')
            size = len(clip) + 4
            end = address + size
            pages = (size + 255) // 256
            if end > limit or address + pages*256 > ((limit+255) & ~255):
                raise ValueError(f'{name} exceeds the DMA buffer')
            step = round(rate * (1 << 24) / 40500000)
            cues.append((len(target)//256, pages, end & 255, end >> 8, step & 255, step >> 8, volume))
            target.extend(clip.ljust(pages*256, b'\0'))
    if len(pcm) > 0xa000:
        raise ValueError('Sample pool overlaps the title score')
    fields = ['clipPage','clipPages','endLo','endHi','rateLo','rateHi','callLevel']
    # saveStreet installs these columns once with the street tables.
    # Use the gap between the last pigeon and the seat trajectory.
    assert len(cues) == 16 and len(fields)*len(cues) == 0x70
    tables = [f'.label {field} = ${0x8410+i*len(cues):04x}' for i, field in enumerate(fields)]
    (gen/'cue_tables.bin').write_bytes(b''.join(map(bytes,zip(*cues))))
    (gen/'audio.inc').write_text('\n'.join(tables)+'\n', encoding='ascii')
    banks = {'audio': pcm.ljust(0xa000, b'\0') + songs[0],
             'music12': music12,
             'music34': songs[3].ljust(0x8000, b'\0') + songs[4]}
    for name, bank in banks.items():
        assert len(bank) < 65536
        (gen/(name+'.bin')).write_bytes(bank)
    print(f'Audio: {len(cues)} clips ({len(pcm)+len(music12)-0xcf00} bytes), '
          f'{len(songs)} SID scores ({sum(map(len,songs))//ROW_BYTES} rows)')
