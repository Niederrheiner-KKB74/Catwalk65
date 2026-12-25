"""Translate the recorded performances to PAL SID register rows.

The CSVs hold frequency and transient measurements from the sketches.
The SIDs generate all music. Only the short game cues use signed PCM.
"""
import csv
from math import log2
from struct import pack

SID_CLOCK = 985248
ROW_BYTES = 24
HOME_FRAMES = 1000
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


def frequency(hz):
    return min(65535, round(hz * (1 << 24) / SID_CLOCK))


def voice(hz, waveform, gate):
    return pack('<HB', frequency(hz), waveform | int(gate))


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


FOREST_FRAMES = 36 * 50
FOREST_BYTES = 16
YARD_FRAMES = 28 * 50
YARD_BYTES = 17
STREET_FRAMES = 32 * 50
STREET_BYTES = 20
STREET_OUTRO_FILL = 1512  # Start frame of the optional last run in gruene_welle.csv
GARDEN_FRAMES = 36 * 50
GARDEN_BYTES = YARD_BYTES


def forest_pad(source):
    """Tie the sustained midrange peaks of the sketch across gaps and the loop."""
    with (source/'blattlicht_pad.csv').open(encoding='ascii', newline='') as f:
        rows = csv.DictReader(f)
        start = 0
        upper = lower = None
        for row in rows:
            frame = int(row['frame'])
            if not (start < frame < FOREST_FRAMES if upper else frame == 0):
                raise ValueError(f'Bad pad change at frame {frame}')
            for _ in range(start, frame):
                yield upper, lower
            start = frame
            for key in ('upper_hz', 'lower_hz'):
                if row[key]:
                    hz = float(row[key])
                    if not 130 <= hz < 340:
                        raise ValueError(f'Bad pad frequency at frame {frame}')
                    # The stereo sidebands of one sustained note can be
                    # several Hz apart. Tune their centre to the bass.
                    row[key] = 440 * 2**(pitch(hz)/12)
            upper = row['upper_hz'] or upper
            lower = row['lower_hz'] or lower
            if not upper or not lower:
                raise ValueError('Both forest pads must start at frame zero')
        for _ in range(start, FOREST_FRAMES):
            yield upper, lower


def measured_parts(source, name, frames, percussion=None):
    """Unpack measured pitches and reserve a gate-off frame between attacks."""
    parts = {k: [None]*frames for k in ('lead', 'bass', 'answer')}
    with (source/name).open(encoding='ascii', newline='') as f:
        last = -1
        for row in csv.DictReader(f):
            t = int(row['frame'])
            if not last < t < frames:
                raise ValueError(f'Unordered {name} event at frame {t}')
            last = t
            if percussion is not None:
                tick, knock = int(row['tick_peak']), int(row['knock_peak'])
                if not (0 <= tick < 100 and 0 <= knock < 100):
                    raise ValueError(f'Bad percussion level at frame {t}')
                percussion[t] = tick, knock
            for part, track in parts.items():
                length = int(row[part+'_frames'])
                hz = float(row[part+'_hz'])
                level = int(row[part+('_level' if part == 'answer' else '_peak')])
                drift = list(map(float, row['drift_hz'].split())) if part == 'lead' else []
                if not (length or hz or level or drift):
                    continue
                if (length < 1 or t+length >= frames or track[t-1]
                        or not 40 <= hz < 900 or not 0 < level < 200
                        or drift and (len(drift) != length or any(abs(v-hz) > 5 for v in drift))):
                    raise ValueError(f'Bad {name} {part} event at frame {t}')
                for age in range(length):
                    track[t+age] = (drift[age] if drift else hz, age, level)
    return parts


def forest(source):
    """Blattlicht. Five pairs of triangles, with the melody one octave down."""
    parts = measured_parts(source, 'blattlicht.csv', FOREST_FRAMES)

    data = bytearray()
    lead = bass = answer = 0
    cutoff = 12
    for t, (upper, lower) in enumerate(forest_pad(source)):
        top, bottom, echo = (parts[name][t] for name in ('lead','bass','answer'))
        if top:
            lead = top[0]/2
            target = 9 + top[2]//10
            if t % 4 == 0:
                cutoff += (target > cutoff) - (target < cutoff)
        if bottom:
            bass = bottom[0]
        if echo and not echo[1]:
            # Only the overlapping melody moves down. Keep the lower
            # broken chords at their original pitch.
            previous = parts['lead'][t-2] if t >= 2 else None
            repeats = previous and pitch(previous[0]) == pitch(echo[0])
            answer = echo[0]/2 if repeats else echo[0]
        # See forestOffset. The right SID raises byte 2 by two units.
        pad = frequency(upper) - 1
        assert pad & 255 <= 253
        data.extend(pack('<HHBB', frequency(lead), pad, 0x11, 0x10 | bool(top)))
        data.extend(voice(bass, 0x10, bool(bottom)))
        data.extend(voice(lower, 0x10, True))
        data.extend(voice(answer, 0x10, bool(echo)))
        data.append(cutoff)
    assert len(data) == FOREST_FRAMES*FOREST_BYTES <= 0x7100
    return bytes(data)


def mark_restarts(data, stride):
    """Mark two free frames per voice before an attack, including the wrap."""
    assert len(data) % stride == 0 and all(p <= 13 for p in data[2::stride])
    # Keep the original pulse width in bits 0..3. The player strips the
    # flags before writing PW HI to either SID.
    # Use three bits for two-frame envelope resets on detached attacks.
    # A one-frame rest is too short. Never cut into a sounding gate.
    for gate, flag in ((4, 0x10), (8, 0x20), (12, 0x40)):
        controls = data[gate::stride]
        for i, control in enumerate(controls):
            if control & 1 and ((controls[i-1] | controls[i-2]) & 1) == 0:
                for j in (i-2, i-1):
                    data[j*stride+2] |= flag


def courtyard(source):
    """Map the measured Auf Samtpfoten performance to the 50 Hz yard player.

    Entries are absolute PAL frames, not a resampled 25 Hz score. Hold each
    frequency through its release and leave a gate-off frame between attacks.
    The longer bends are measurements from the recording, one per PAL frame.
    """
    parts = {k: [None]*YARD_FRAMES for k in ('bass', 'lead')}
    clicks = [0]*YARD_FRAMES
    with (source/'samtpfoten.csv').open(encoding='ascii', newline='') as f:
        last = -1
        for row in csv.DictReader(f):
            t = int(row['frame'])
            if not last < t < YARD_FRAMES:
                raise ValueError(f'Unordered yard event at frame {t}')
            last = t
            clicks[t] = int(row['click_peak'])
            for part, track in parts.items():
                frames = int(row[part+'_frames'])
                pitch_hz = float(row[part+'_hz'])
                strength = int(row[part+'_peak'])
                bend = list(map(float, row['bend_hz'].split())) if part == 'lead' else []
                if not (frames or pitch_hz or strength or bend):
                    continue
                if (frames < 1 or t+frames >= YARD_FRAMES or track[t-1] is not None
                        or not 0 < strength < 300 or not 40 <= pitch_hz < 500
                        or (bend and len(bend) != frames)):
                    raise ValueError(f'Bad yard {part} event at frame {t}')
                for age in range(frames):
                    hz = bend[age] if bend else pitch_hz
                    if not .75*pitch_hz < hz < 1.25*pitch_hz:
                        raise ValueError(f'Bad bend at frame {t+age}')
                    track[t+age] = (hz, age, strength)

    data = bytearray()
    bass = lead = 0
    pulse, low_sr, top_sr, pluck_sr = 5, 2, 2, 1
    for bottom, top, click in zip(parts['bass'], parts['lead'], clicks):
        cutoff = 9
        if top:
            lead, lead_age, level = top
            top_sr = (min(10, 2+level//15) << 4) | 2
            cutoff = max(24, 42-3*lead_age)
            # Sweep towards a fuller pulse, then back on held bends.
            phase = lead_age % 24
            pulse = 4 + min(phase, 24-phase)//5
        pluck = False
        if bottom:
            bass, age, peak = bottom
            low_sr = (min(13, 3+peak//18) << 4) | 2
            pluck_sr = (min(6, 1+peak//36) << 4) | 1
            # Keep the triangle audible as the filtered saw attack decays.
            pluck = age < (3 if peak < 80 else 5)
            if pluck:
                cutoff = max(cutoff, (36, 27, 19, 13, 10)[age])
        # Byte order follows fullRateOffset. Write SR before opening a gate.
        data.extend(pack('<HBBB', frequency(lead), pulse, top_sr, 0x40 | bool(top)))
        data.extend(pack('<HBB', frequency(bass), pluck_sr, 0x20 | pluck))
        data.extend(pack('<HBB', frequency(bass), low_sr, 0x10 | bool(bottom)))
        data.extend(voice(1800+click*180, 0x80, bool(click)))
        data.append(cutoff)
    mark_restarts(data, YARD_BYTES)
    assert len(data) == YARD_FRAMES*YARD_BYTES
    return bytes(data)


def street(source):
    """Translate Gruene Welle to one register row per PAL frame.

    The fill column has two kinds of measurements. Cycle simultaneous
    chord peaks at 50 Hz. Spread the high runs across their measured span.
    Keep the gate open across pitch changes within either kind of fill.
    """
    parts = {k: [None]*STREET_FRAMES for k in ('bass', 'lead', 'fill')}
    kicks, snares = [0]*STREET_FRAMES, [0]*STREET_FRAMES
    with (source/'gruene_welle.csv').open(encoding='ascii', newline='') as f:
        last = -1
        for row in csv.DictReader(f):
            t = int(row['frame'])
            if not last < t < STREET_FRAMES:
                raise ValueError(f'Unordered street event at frame {t}')
            last = t
            kicks[t], snares[t] = int(row['kick_peak']), int(row['snare_peak'])
            for part, track in parts.items():
                length = int(row[part+'_frames'])
                level = int(row[part+'_peak'])
                pitches = list(map(float, row[part+'_hz'].split()))
                bend = list(map(float, row['bend_hz'].split())) if part == 'lead' else []
                if not length and not level and pitches == [0] and not bend:
                    continue
                if (not 1 <= len(pitches) <= length or t+length >= STREET_FRAMES
                        or track[t-1] or not 0 < level < 300
                        or not all(40 <= x < 3800 for x in pitches)
                        or (part != 'fill' and len(pitches) != 1)
                        or (bend and len(bend) != length)):
                    raise ValueError(f'Bad street {part} event at frame {t}')
                for age in range(length):
                    if bend:
                        hz = bend[age]
                        if not .65*pitches[0] < hz < 1.35*pitches[0]:
                            raise ValueError(f'Bad street bend at frame {t+age}')
                    elif pitches[0] >= 600:
                        hz = pitches[age*len(pitches)//length]
                    else:
                        hz = pitches[age % len(pitches)]
                    track[t+age] = (hz, age, level)

    data = bytearray()
    lead = bass = fill = 0
    pulse, top_sr, low_sr, fill_sr = 5, 2, 2, 1
    kick_age = snare_age = 8
    kick = snare = 0
    for t, (top, bottom, answer) in enumerate(zip(parts['lead'], parts['bass'], parts['fill'])):
        cutoff = 12
        if top:
            lead, age, level = top
            top_sr = (min(10, 4+level//9) << 4) | 2
            phase = age % 30
            pulse = 3 + min(phase, 30-phase)//4
            cutoff = max(31, 57-4*age)
        if bottom:
            bass, age, level = bottom
            low_sr = (min(15, 5+level//15) << 4) | 2
        lead_cutoff = cutoff
        if answer:
            fill, age, level = answer
            fill_sr = (min(6, 2+level//9) << 4) | 1
            # Open up for the high runs, close quickly on short stabs.
            cutoff = max(cutoff, 38+round(fill/35) if fill >= 600 else 48-5*age)
        if kicks[t]:
            kick_age, kick = 0, kicks[t]
        if snares[t]:
            snare_age, snare = 0, snares[t]
        # The first 17 bytes use the courtyard register map. The second
        # percussion voice carries a separate falling triangle kick.
        data.extend(pack('<HBBB', frequency(lead), pulse, top_sr, 0x40 | bool(top)))
        # Briefly sync the first returning stab to the dry bass after the bridge.
        sync = 2 if 1100 <= t < 1103 else 0
        control = 0x20 | sync | bool(answer)
        if answer and t - answer[1] == STREET_OUTRO_FILL:
            # B restores the original plain saw gate and shared filter.
            # Store the melody-only cutoff in its place for the default mix.
            # Leave bit 0 clear so mark_restarts sees a closed gate.
            assert control == 0x21 and lead_cutoff < 64
            control = 0x80 | (lead_cutoff << 1)
        data.extend(pack('<HBB', frequency(fill), fill_sr, control))
        data.extend(pack('<HBB', frequency(bass), low_sr, 0x10 | bool(bottom)))
        if snare_age in (1, 2):
            data.extend(voice(173 if snare_age == 1 else 140, 0x40, True))
        else:
            data.extend(voice(1850+snare*32 if not snare_age else 1750, 0x80, snare_age < 4))
        data.append(cutoff)
        sweep = (110+kick, 110, 75, 63, 56)
        data.extend(voice(sweep[min(kick_age, 4)], 0x10, kick_age < (4 if kick > 110 else 3)))
        kick_age += 1
        snare_age += 1
    # The optional fill never triggers a restart. Its original mix does
    # not use restart flags, and the default mix has no attack here.
    mark_restarts(data, STREET_BYTES)
    assert len(data) == STREET_FRAMES*STREET_BYTES <= 0x8000
    return bytes(data)


def garden(source):
    """Noch ein Zaun. Preserve the measured pauses, note tails and offbeats."""
    accents = [(0, 0)]*GARDEN_FRAMES
    parts = measured_parts(source, 'noch_ein_zaun.csv', GARDEN_FRAMES, accents)
    data = bytearray()
    lead = bass = reply = noise = 0
    pulse, wave, cutoff = 5, 0x40, 16
    top_sr, bass_sr, reply_sr = 5, 4, 5
    for t, (tick, knock) in enumerate(accents):
        top, bottom, answer = (parts[name][t] for name in ('lead', 'bass', 'answer'))
        if top:
            lead, age, level = top
            # The isolated, nearly sinusoidal notes in the second half
            # change timbre at the attack. Keep it through the release.
            if not age:
                wave = 0x10 if 1125 <= t < 1350 or t >= 1673 else 0x40
            soft = wave == 0x10
            phase = age % 68
            pulse = 5 + min(phase, 68-phase)//12
            # The original holds the initial level for about 200 ms
            # before dropping to half amplitude in the next 700 ms.
            strength = min(10, (level+7)//11 + 2*soft)
            sustain = max(1, round(strength*2**(-max(0,age-10)/35)))
            top_sr = (sustain << 4) | 5
            target = max(11, (22 if soft else 16) + level//24 - age//10)
            if not age:
                cutoff = 9
            cutoff += (target > cutoff) - (target < cutoff)
        if answer:
            reply, age, level = answer
            reply_sr = (max(1, min(7, 1+level//12)-age//16) << 4) | 4
        if bottom:
            bass, age, level = bottom
            # Fold the low transient into the bass. Leave space for the
            # swing and the jay, particularly during the long final decay.
            sustain = max(0, min(14, 2+level//10) - age//(6 if t >= 1730 else 13))
            bass_sr = (min(14, sustain+knock//35) << 4) | 4
        if tick >= 42:
            noise = 1800 + tick*20
        data.extend(pack('<HBBB', frequency(lead), pulse, top_sr, wave | bool(top)))
        data.extend(pack('<HBB', frequency(reply), reply_sr, 0x10 | bool(answer)))
        data.extend(pack('<HBB', frequency(bass), bass_sr, 0x10 | bool(bottom)))
        data.extend(voice(noise, 0x80, tick >= 42))
        data.append(cutoff)
    assert len(data) == GARDEN_FRAMES*GARDEN_BYTES < 0x8000
    return bytes(data)


def build(source, gen):
    home = score(source, 'home', 256, HOME_FRAMES, 0x10)
    songs = [home, forest(source), courtyard(source), street(source), garden(source)]
    pcm = bytearray()
    cues = []
    # The first two scores use the lower part of MUSIC12. Place the new
    # animal samples after the second score, on a fresh page.
    music12 = bytearray(songs[1].ljust(0x7100, b'\0') + songs[2])
    if len(music12) > 0xcf00:
        raise ValueError('Courtyard music overlaps land animal calls')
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
          f'{len(songs)} SID scores ({HOME_FRAMES} rows at 25 Hz, '
          f'{FOREST_FRAMES+YARD_FRAMES+STREET_FRAMES+GARDEN_FRAMES} at 50 Hz)')
