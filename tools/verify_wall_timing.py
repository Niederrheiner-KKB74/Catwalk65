"""Compare PAL movement with Stage 3a. Run in build/ with its build path."""
import argparse
import re
from pathlib import Path

from py65.devices.mpu6502 import MPU

from verify_loader import assets, expand_collision, install_level


UP, LEFT, RIGHT, SWAT, FIRE2 = 1, 4, 8, 16, 32
BYTES = """state room hp score hurt timer phase last keys edge face vy grounded jumping
           landing surface attack sound pan wallTime wallDir lastWall kickTicks viewDX""".split()
WORDS = 'worldX prevX feet camera cameraY viewX viewY viewFeet'.split()
# Stage 3d replaces six patrols. Keep every unchanged rat and all of
# Ami's state, including health, attack and sound, in the comparison.
RAT_SLOTS = tuple(i for i in range(16) if i not in (1, 2, 6, 9, 10, 14))


def load(directory):
    labels = {key: int(value, 16) for key, value in re.findall(
        r'\.label (\w+)=\$([a-f0-9]+)', (directory/'main.sym').read_text())}
    prg = (directory/'CATWALK.PRG').read_bytes()
    collision = (directory/'gen/collision.bin').read_bytes()
    assert prg[:2] == b'\x01\x20'
    return labels, prg, collision


def replay(build, x, inputs, files=None):
    s, prg, collision = build
    cpu = MPU()
    ram = cpu.memory
    ram[0x2001:0x2001+len(prg)-2] = prg[2:]
    if files is not None:
        install_level(ram, files, s)
    base = 0x8500 if files is None else 0x6a00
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
    # The current game starts at nine hearts. Compare damage taken on
    # every frame, independent of the starting energy in the reference.
    full = ram[s['hp']]
    assert full == (9 if 'timeLeft' in s else 3)
    ram[s['room']] = x//512
    for key, value in (('worldX', x), ('prevX', x), ('feet', 696), ('camera', max(0, x-132))):
        ram[s[key]:s[key]+2] = value.to_bytes(2, 'little')
    for keys in inputs:
        ram[s['keys']] = keys
        call('palFrame')
        call('projectFrame')
        state = {key: ram[s[key]] for key in BYTES}
        state['hp'] = full-state['hp']
        state.update((key, cpu.WordAt(s[key])) for key in WORDS)
        state['got'] = bytes(ram[s['got']:s['got']+8])
        for key in ('rats', 'ratHi', 'dir'):
            state[key] = bytes(ram[s[key]+i] for i in RAT_SLOTS)
        yield state


def check_map(previous, current):
    """The only change is the six open squares under the street 3 planter."""
    expected = bytearray(previous)
    for y in (728, 736):
        for x in (1472, 1480, 1488):
            index = y//16*256 + x//16
            shift = 4*((y//8) % 2) + 2*((x//8) % 2)
            assert (expected[index] >> shift) & 3 == 2
            expected[index] &= ~(3 << shift)
    assert expected == current, 'Unexpected collision map change'


def verify(reference):
    old, new = load(reference), load(Path.cwd())
    files = assets()
    assert new[1:] == (files['CATWALK'], files['L1COL'])
    release = Path(__file__).resolve().parents[1]/'releases/stage3a/CATWALK.PRG'
    assert old[1] == release.read_bytes(), 'Reference PRG must match Stage 3a'
    # Each engine reads the bytes in its own native layout. Only the
    # terrain comparison needs the 48 full rows used by the reference.
    assert len(old[2]) == 0x3000
    check_map(old[2], expand_collision(new[2]))
    total = 0
    for x, into, away in ((76, LEFT, RIGHT), (940, RIGHT, LEFT)):
        for jump in (UP, FIRE2):
            # Sweep one-frame taps across contact, slide and expiry. Every
            # fifth frame is display-only, so those taps must be latched.
            cases = [(f, f, 13 <= f <= 52) for f in range(12, 54)]
            # Leave contact on frame 20. Try the last grace tick and the
            # first late tap. Finally hold the original jump through landing.
            cases += [(24, 19, True), (25, 19, False), (0, 60, False)]
            for press, turn, expect in cases:
                inputs = []
                for f in range(1, 101):
                    keys = into if f <= turn else away if f <= turn+19 else 0
                    if f == 1 or f == press or not press:
                        keys |= jump
                    if f == 16 or (f == press and press % 2):
                        keys |= SWAT
                    inputs.append(keys)
                frames = zip(replay(old, x, inputs), replay(new, x, inputs, files), strict=True)
                kicked = False
                for f, (a, b) in enumerate(frames, 1):
                    if a != b:
                        diff = {k: (a[k], b[k]) for k in a if a[k] != b[k]}
                        raise AssertionError((x, jump, press, f, diff))
                    kicked |= bool(a['lastWall'])
                    total += 1
                assert kicked == expect and a['grounded'], (x, jump, press, kicked, a)
    print(f'{total:,} PAL frames match Stage 3a on both walls, including damage, steering and landing')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('reference', type=Path, help='build directory from commit 098d8d3')
    verify(parser.parse_args().reference)
