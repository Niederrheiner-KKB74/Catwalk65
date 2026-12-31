"""Run from build/ with python ../tools/verify_4f.py REFERENCE/build.

Build stage4e6-stable or stage4f-stable separately with its own tools/build.py.
Each D81 is read by its matching loader and symbols. Use the same joystick
inputs in both runs. Compare decoded scenery and projected player positions
independently of executable addresses, tile indices and disk packing.
"""
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys


REFERENCES = {
    '7dd3e91d2b8897c9aed5b6c2053cd4e2237c850ea4585ad9acdb9d33054fae69': '4e6',
    'd9ddd874d438ba5444dd3a3f9a380c27c8e783bfdf71e8c14cc17294438fb429': '4f',
}
WORLDS = ('forest', 'courtyards', 'street', 'gardens')
TICKS = (2157, 2418, 2570, 2418)
SCORES = (2620, 5680, 7470, 10760)


def scenery(files):
    """Expand all 512 x 96 playable cells in each world, including the sky."""
    atlas = {}
    banks = ('L1GFX', 'L1GFX2', 'L1GFX3', 'LOCAL', 'EAST',
             'FORESTA', 'FORESTB', 'YARDA', 'YARDB', 'GARDENA', 'GARDENB')
    for bank, name in enumerate(banks):
        data = files.get(name, b'')
        assert len(data) % 64 == 0
        for offset in range(0, len(data), 64):
            atlas[0x1000 + bank*1024 + offset//64] = data[offset:offset+64]

    street = files['L1MAP'] + files['L1LOW']
    if 'L1E' in files:
        # The original 4e6 maps store 512 extra columns after every row.
        full = street + files['L1E'] + files['L1SE']
        street = b''.join(full[p:p+1024] for p in range(0, len(full), 2048))
    maps = {'street': street}
    for world, top, bottom in (('forest','TREE','WOOD'), ('courtyards','LOFT','COURT'),
                               ('gardens','ROSE','GROVE')):
        maps[world] = files[top][:1024]*32 + files[top][:0x4000] + files[bottom][:0xc000]
    for world, data in maps.items():
        assert len(data) == 96*1024
        pixels = hashlib.sha256()
        for cell, in struct.iter_unpack('<H', data):
            pixels.update(atlas[cell])
        yield world + ' map', pixels.hexdigest()


def terrain(files):
    """Expand every strip, comparing decoded materials independently of the packer."""
    legacy = 'L1E' in files
    size = 0x700 if legacy else 0x400
    for world, bank in zip(WORLDS, ('WOOD', 'COURT', None, 'GROVE')):
        data = files[bank][0xc700-size:0xc700] if bank else files['L1COL']
        assert len(data) == size
        result = bytearray()
        for strip in data[-384:]:
            assert strip < 44
            if legacy:
                result.extend(data[strip*32:strip*32+32])
            else:
                start = 256+8*strip
                for pos in data[start:start+8]:
                    assert not pos & 3
                    result.extend(data[pos:pos+4])
        assert len(result) == 48*256
        yield world + ' terrain', hashlib.sha256(result).hexdigest()


def replay():
    # The reference subprocess must import its own loader and CPU harness.
    sys.path.insert(0, str(Path.cwd().parent / 'tools'))
    from verify_route import Street, PAW, route_keys
    from verify_trails import trail_keys
    from verify_chapters import wait_chapter

    a = Street(1, campaign=True)
    get, word = a.get, a.word
    result = dict(scenery(a.files))
    result.update(terrain(a.files))
    a.call('beginRound')
    intro = hashlib.sha256()
    for f in range(300):
        a.set('keys', PAW if f == 2 else 0)
        a.call('palFrame')
        intro.update(struct.pack('<HHBBB', word('worldX'), word('feet'),
                                 get('homeMode'), get('homeLight'), get('homePose')))
        if not get('homeMode'):
            break
    result['intro'] = intro.hexdigest()

    names = ('phase', 'viewDX', 'room', 'grounded', 'vy', 'face', 'ducked', 'climbing',
             'attack', 'hurt', 'score', 'coils', 'treats', 'subSecond', 'timer',
             'swingClock', 'swingFrame', 'rideId')
    # Relative py65 cost of the same simulation and projection calls.
    # This excludes pixel rendering and real DMA or PAL bus timing.
    cycles = {}
    exit_keys = 0
    for n, world in enumerate(WORLDS, 1):
        # Stage 6b adds a pause between worlds. Check every frame of the
        # pause separately, then compare the original gameplay windows.
        if 'albumScore' in a.s:
            # Release the extra results press and replay the old held
            # direction/buttons throughout the entire 100-frame card.
            wait_chapter(a, n, held=exit_keys)
        elif 'chapterFrames' in a.s:
            wait_chapter(a, n)
        start_cycles = a.cpu.processorCycles
        assert (get('worldId'), get('state'), word('timeLeft')) == (n, 1, 390)
        ticks = TICKS[n-1]
        frames = ticks + (ticks-1)//4
        t = 0
        for f in range(frames):
            if f % 250 == 0:
                state = hashlib.sha256()
            key = route_keys(t) if n == 3 else trail_keys(n, t)
            a.set('keys', key)
            a.call('palFrame')
            assert (get('hp'), get('lives')) == (9, 3), (world, f)
            if f == frames-1:
                if 'albumScore' in a.s:
                    exit_keys = key
                    a.read_results()
                assert t + 1 == ticks and word('points') == SCORES[n-1], (world, t)
                state.update(struct.pack('<4BH', key, get('state'), get('worldId'),
                                         get('homeMode'), word('points')))
            else:
                assert (get('worldId'), get('state'), get('homeMode')) == (n, 1, 0), (world, f)
                a.call('projectFrame')
                pose = get('fromPose') if get('phase') >= 3 else a.call('choosePose')
                state.update(struct.pack('<7HBB', word('worldX'), word('feet'), word('viewX'),
                                         word('viewY'), word('viewFeet'), word('points'),
                                         word('timeLeft'), key, pose))
                state.update(bytes(get(k) for k in names))
                state.update(bytes((get('escapeStep'), get('escapeStep', 1))))
                for k in ('rats', 'ratHi', 'ratY', 'ratYHi', 'dir', 'foePhase', 'foeFrame'):
                    start = a.s[k]
                    state.update(bytes(a.ram[start:start+16]))
                t += bool(get('phase'))
            if (f+1) % 250 == 0 or f == frames-1:
                result[f'{world} PAL frames {f-f%250+1}-{f+1}'] = state.hexdigest()
        cycles[world] = a.cpu.processorCycles - start_cycles
    result['cycles'] = cycles
    assert (get('state'), get('homeMode')) == (2, 3)
    a.set('keys', 0)
    a.call('palFrame')
    assert (get('homeLight'), word('worldX')) == (5, 58)
    a.set('keys', PAW)
    a.call('palFrame')
    assert (get('state'), get('homeMode'), word('points')) == (0, 1, 0)
    return result


def compare(reference):
    stage = REFERENCES[hashlib.sha256((reference/'CATWALK65.D81').read_bytes()).hexdigest()]
    # Run both versions together and compare five-second windows of gameplay.
    command = [sys.executable, '-B', str(Path(__file__).resolve()), '--trace']
    with subprocess.Popen(command, cwd=reference, stdout=subprocess.PIPE) as baseline:
        actual = replay()
        raw, _ = baseline.communicate()
        if baseline.returncode:
            raise SystemExit(f'{stage} reference run failed')
        expected = json.loads(raw)
    old, new = expected.pop('cycles'), actual.pop('cycles')
    # Stage 5g changes the distant canopy as well as the seven chestnut
    # branches. Pin both complete forest maps, including every background.
    assert expected.pop('forest map') == '1448b4db9398ba9e2a8ea9d8f772d6d56d2c862d65e87db8237313708f7b2408'
    assert actual.pop('forest map') == '20b1a4a57b392de22b40c52d901a5374c067a0d13d6f49cd9b25addbce1b501a'
    for world in WORLDS:
        print(f'{world}: {old[world]} -> {new[world]} py65 cycles '
              f'({(new[world]/old[world]-1)*100:+.2f}%)')
    assert actual.keys() == expected.keys()
    for key, digest in actual.items():
        assert digest == expected[key], f'Difference from {stage} in {key}'
    frames = sum(t+(t-1)//4 for t in TICKS)
    print(f'{stage} match: 147,456 unchanged map cells, 49,152 forest cells checked separately, '
          f'all collision squares, {frames} PAL frames including four transitions, '
          'intro, homecoming and fresh title OK')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Usage from build/: python ../tools/verify_4f.py REFERENCE/build')
    if sys.argv[1] == '--trace':
        print(json.dumps(replay()))
    else:
        compare(Path(sys.argv[1]).resolve())
