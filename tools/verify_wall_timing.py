"""Compare PAL wall jumps in both alleys. Pass a Stage 4f, 8c or 8d build directory."""
import argparse
import re
from pathlib import Path

from py65.devices.mpu6502 import MPU

import d81
from verify_loader import assets, install_level


UP, LEFT, RIGHT, SWAT, FIRE2 = 1, 4, 8, 16, 32
BYTES = """state room hp score hurt timer phase last keys edge face vy grounded jumping
           landing surface attack sound pan wallTime wallDir lastWall kickTicks viewDX
           grip wallAge fromPose subSecond coils treats""".split()
WORDS = 'worldX prevX feet camera cameraY viewX viewY viewFeet points timeLeft'.split()


def load(directory):
    labels = {key: int(value, 16) for key, value in re.findall(
        r'\.label (\w+)=\$([a-f0-9]+)', (directory/'main.sym').read_text())}
    prg = (directory/'CATWALK.PRG').read_bytes()
    collision = (directory/'gen/collision.bin').read_bytes()
    assert prg[:2] == b'\x01\x20'
    return labels, prg, collision


def replay(build, x, inputs, files):
    s, prg, collision = build
    cpu = MPU()
    ram = cpu.memory
    ram[0x2001:0x2001+len(prg)-2] = prg[2:]
    install_level(ram, files, s)
    base = s['collisionIndex'] - 0x280
    ram[base:base+len(collision)] = collision

    def call(name):
        cpu.pc = s[name]
        cpu.stPushWord(0xffe)
        for _ in range(5000):
            cpu.step()
            if cpu.pc == 0xfff:
                return
        raise AssertionError(f'{name} did not return at ${cpu.pc:04x}')

    call('reset')
    # Stand on the 48-pixel deck, ten two-pixel steps from the wall.
    ram[s['room']] = x//512
    for key, value in (('worldX', x), ('prevX', x), ('feet', 640), ('camera', x-132)):
        ram[s[key]:s[key]+2] = value.to_bytes(2, 'little')
    for keys in inputs:
        ram[s['keys']] = keys
        call('palFrame')
        call('projectFrame')
        state = {key: ram[s[key]] for key in BYTES}
        state.update((key, cpu.WordAt(s[key])) for key in WORDS)
        state['got'] = bytes(ram[s['got']:s['got']+48])
        for key in ('rats', 'ratHi', 'ratY', 'ratYHi', 'dir', 'foePhase', 'foeFrame'):
            state[key] = bytes(ram[s[key]:s[key]+16])
        yield state
        if state['grounded']:
            return


def verify(reference):
    old, new = load(reference), load(Path.cwd())
    files = assets()
    assert new[1:] == (files['CATWALK'], files['L1COL'])
    releases = Path(__file__).resolve().parents[1]/'releases'
    disk = (reference/'CATWALK65.D81').read_bytes()
    stage = next((name for name in ('8d', '8c', '4f')
                  if disk == (releases/f'stage{name}/CATWALK65.D81').read_bytes()), None)
    assert stage, 'Expected Stage 4f, 8c or 8d D81'
    assert old[1] == d81.read_file(disk, 'CATWALK')
    # Both programs use CWLV v7. Check every shared input to install_level.
    assert old[2] == new[2] and len(old[2]) == 1024
    assert d81.read_file(disk, 'LEVEL1')[:431] == files['HEADER']
    assert (reference/'gen/street_records.bin').read_bytes()[342:] == files['PATROLS']
    # Give each program its own table addresses. The street records at
    # $8000 changed in Stage 8d, and Stage 4f predates the cue table.
    dens = (reference/'gen/dens.bin').read_bytes()
    earlier = dict(files, DENS=dens)
    assert dens[:0xf200] == files['DENS'][:0xf200]
    assert dens[0xf680:] == files['DENS'][0xf680:]
    assert dens[0xf610:0xf680] == (bytes(112) if stage == '4f' else files['DENS'][0xf610:0xf680])
    if stage == '8d':
        assert dens == files['DENS']
    else:
        assert dens[0xf53a:0xf604] == files['DENS'][0xf478:0xf542]
        assert dens[0xf44e:0xf466] == files['DENS'][0xf5ec:0xf604]
    total = 0
    # The left wall ends above the deck. On the right Ami can slide
    # until landing, so the last possible kick is on a different frame.
    for x, into, away, last in ((756, LEFT, RIGHT, 102), (2048+740, RIGHT, LEFT, 127)):
        for jump in (UP, FIRE2):
            # First contact at 13, grip through 44, then a slow slide.
            # Frame 15 and 45 taps land on the display-only PAL phase.
            presses = (*range(12, 17), *range(43, 48), last-2, last-1, last)
            cases = [(f, f, 0, f >= 13) for f in presses]
            if into == LEFT:
                cases.append((last+1, last+1, 0, False))
            # Release after the grip ends. Frame 50 buffers the same
            # jump as the last grace tick on 51. Frame 52 is too late.
            cases += [(f, 46, 10, f <= 51) for f in (50, 51, 52)]
            cases.append((0, 140, 0, False))  # Hold through landing.
            for press, turn, steer, expect in cases:
                inputs = []
                for f in range(1, 201):
                    keys = into if f <= turn else away if f <= turn+steer else 0
                    if f == 1 or f == press or not press:
                        keys |= jump
                    if f == 16 or (f == press and press % 2):
                        keys |= SWAT
                    inputs.append(keys)
                frames = zip(replay(old, x, inputs, earlier), replay(new, x, inputs, files), strict=True)
                kick = None
                for f, (a, b) in enumerate(frames, 1):
                    if a != b:
                        diff = {k: (a[k], b[k]) for k in a if a[k] != b[k]}
                        raise AssertionError((x, jump, press, f, diff))
                    if kick is None and a['lastWall']:
                        kick = (f, a['lastWall'])
                    total += 1
                expected = (press + int(press % 5 == 0), away) if expect else None
                assert kick == expected, (x, jump, press, kick, expected)
                assert f > press and a['grounded'] and a['feet'] == 640 and a['hp'] == 9
    print(f'{total:,} PAL frames match Stage {stage} in both alleys, including grip, grace, steering and landing')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('reference', type=Path, help='build directory for stage4f-stable, stage8c-stable or stage8d-stable')
    verify(parser.parse_args().reference)
