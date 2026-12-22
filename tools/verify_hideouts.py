"""Run in build/. Exercise all three short-world hideouts on the assembled game."""
from pathlib import Path
import struct
import sys

from verify_route import Street, DOWN, RIGHT, PAW, JUMP
from xemu_smoke import street_keys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'assets/source'))
import cellar
import hideouts


ATLAS = 0x40000
PITCH = 192
PAGE = 0x9f00
SCREEN = 0x8500
ROW = PITCH + 45*2
AMI = 0x8500 + 89*2
GOLD = ((104, 112), (192, 64), (64, 160))


def check_pose(game):
    """Emit the resident walking/standing pose at its actual four screen rows."""
    game.call('preparePage')
    assert (game.word('viewX'), game.word('viewY')) == (0, 568)
    game.set('streetX', 7)  # VIC bias at fixed camera X=0, no backdrop DMA.
    pose = game.call('choosePose')
    assert pose < 84
    row, offset = divmod(game.word('feet')-568-24, 8)
    assert 1 <= row <= 22
    token = 0x1000 | (game.word('worldX')+3) | (offset << 13)
    game.call('drawAmi')
    for part in range(4):
        pos = AMI+(row+part)*PITCH
        words = struct.unpack('<5H', bytes(game.ram[pos:pos+10]))
        assert words[0] == token, (pose, part, words)
        for col in range(4):
            strip = game.files['ACTORS'][256+col*84+pose]
            assert words[col+1] == 0x12000//64 + 1 + 4*strip + part


def check_page(game, data):
    """Verify all 960 words on each page and the actual pixels at every fish."""
    assert bytes(game.ram[ATLAS:ATLAS+288*64]) == data[:288*64]
    # Simulate pageJob. The overlays must leave the clean room unchanged.
    game.ram[SCREEN:SCREEN+29*PITCH] = game.ram[PAGE:PAGE+29*PITCH]
    game.call('drawGold')
    expected = bytearray(data[288*64:])
    phase = game.get('timer')//8 % 4
    fish = cellar.fish(phase)
    room = hideouts.room(game.get('worldId'))
    for i, (x, y) in enumerate(GOLD):
        offset = y//8*80 + x//8*2
        collected = game.get('goldTaken', i)
        if not collected:
            tile = 0x1108 + 8*i + 2*phase
            struct.pack_into('<HH', expected, offset, tile, tile+1)
        source = room.crop((x,y,x+16,y+8))
        assert source.getextrema()[1] > 1, (i, 'blank box behind fish')
        addr = SCREEN + ROW + y//8*PITCH + x//8*2
        words = game.cpu.WordAt(addr), game.cpu.WordAt(addr+2)
        for u in range(16):
            for v in range(8):
                ink = fish.getpixel((u,v))
                eye = 12 <= u < 14 and 2 <= v < 4
                visible = not collected and (ink != 1 or eye)
                pen = ink if visible else source.getpixel((u,v))
                actual = game.ram[words[u//8]*64 + 8*v + u%8]
                assert actual == pen, (i, phase, collected, u, v, actual, pen)
    for y in range(24):
        pos = PAGE + ROW + y*PITCH
        assert bytes(game.ram[pos:pos+80]) == data[288*64+y*80:288*64+y*80+80], y
        pos = SCREEN + ROW + y*PITCH
        assert bytes(game.ram[pos:pos+80]) == expected[y*80:y*80+80], y


def start(game, world, centre, feet=744):
    game.reset()
    game.cpu.a = world
    game.call('startWorld')
    game.place(centre-12, feet)
    game.put('camera', centre-144)
    assert not any(game.get('goldTaken', i) for i in range(3))


def test_door(game, world):
    # The low shelf shares coordinates with the spring outside.
    start(game, world, 1104)
    game.tick(DOWN)
    assert game.get('inCellar')
    game.place(136,696)
    game.tick()
    assert game.get('grounded')
    game.tick(JUMP)
    assert game.word('feet') == 685 and not game.get('lidTicks')
    # Reject off-by-one positions, the nap spot, the street vent, page
    # aliases, the branch overhead, diagonal movement and drop-through.
    for centre in (1024, 1060, 1087, 1120, 1104-256, 1104+256):
        start(game, world, centre)
        game.tick(DOWN)
        assert not game.get('inCellar'), (world, centre)
    for feet, keys in ((696, DOWN), (744, DOWN | RIGHT), (744, DOWN | PAW)):
        start(game, world, 1104, feet)
        game.tick(keys)
        assert not game.get('inCellar'), (world, feet, keys)
    for centre in (1088, 1119):
        start(game, world, centre)
        game.tick(DOWN, 3)
        assert game.get('inCellar') and game.word('feet') == 608
        game.tick()
        game.tick(DOWN)
        assert not game.get('inCellar') and game.word('worldX') == centre-12


def visit(game, world, offset):
    get, word, tick = game.get, game.word, game.tick
    data = hideouts.pack(world)
    assert len(data) == 20352 and game.files['DENS'][offset:offset+20352] == data
    start(game, world, 1104)
    game.set('got', 1)
    game.set('rested', 1)
    game.set('hp', 7)
    game.put('points', 100)
    patrols = tuple(get('rats', i) for i in range(32))
    tick(DOWN)
    assert (word('outsideX'), word('outsideCamera')) == (1092, 960)
    assert get('inCellar') and (word('worldX'), word('feet')) == (268, 608)
    assert get('grounded') and not get('room') and not word('camera')
    check_page(game, data)
    check_pose(game)

    # Reuse the street's joystick replay. Walk down three shelves, try to
    # leave at floor height, then jump back to the upper-right opening.
    stops = {604: (608, 0), 653: (648, 1), 693: (696, 2), 730: (744, 3), 890: (608, 3)}
    phases = set()
    for t in range(597, 893):
        tick(street_keys(t, 'cellar-back'))
        assert get('inCellar') and get('worldId') == world, (world, t)
        phase = get('timer')//8 % 4
        if phase not in phases:
            check_page(game, data)
            phases.add(phase)
        if t in stops:
            height, count = stops[t]
            assert get('grounded') and word('feet') == height, (world, t, word('feet'))
            assert word('points') == 100+250*count
            assert sum(get('goldTaken', i) for i in range(3)) == count
            check_page(game, data)
            if not get('ducked'):
                check_pose(game)
    assert len(phases) == 4 and word('timeLeft') == 383
    assert tuple(get('rats', i) for i in range(32)) == patrols
    tick(DOWN)
    assert not get('inCellar') and get('room') == 2 and get('hurt')
    assert (word('worldX'), word('feet'), word('camera')) == (1092, 744, 960)
    assert get('grounded') and get('hp') == 7 and get('lives') == 3
    assert get('rested') and get('got') and word('points') == 850
    assert word('cached') == 0xffff and get('cachedY') == 255

    # A new visit and a timeout cannot duplicate an award. The next
    # world gets a fresh set of fish, even without starting a new game.
    tick()
    tick(DOWN)
    assert get('inCellar') and all(get('goldTaken', i) for i in range(3))
    check_page(game, data)
    game.put('timeLeft', 1)
    game.set('subSecond', 39)
    tick()
    assert get('state') == 4 and get('lives') == 2
    tick(PAW)
    assert not get('inCellar') and get('worldId') == world
    assert word('worldX') == 1012 and word('points') == 850
    assert all(get('goldTaken', i) for i in range(3))
    game.cpu.a = 2 if world == 1 else 1
    game.call('startWorld')
    assert not any(get('goldTaken', i) for i in range(3))
    print(f'World {world} hideout: door, atlas, Ami, all fish, return, retry and reset OK')


def verify():
    game = Street(1, campaign=True)
    # Street loads only physics metadata. Include the pose lookup from disk.
    game.ram[0x7e00:0x7e00+336] = game.files['ACTORS'][256:256+336]
    for world, offset in ((1, 0), (2, 0x5000), (4, 0xa000)):
        test_door(game, world)
        visit(game, world, offset)


if __name__ == '__main__':
    verify()
