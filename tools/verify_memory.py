"""Check current buffers and preserve the 4d9 to 4d10 archive comparison. Run in build/."""
from pathlib import Path
import struct

from py65.devices.mpu6502 import MPU
import d81
from lzpack import unpack
from verify_loader import BOOT, HEADER, OBJECTS, TERRAIN, assets, symbols
from verify_route import Street


def check_workspace():
    """Reclaim WZ history with arbitrary contents, as on a warm RUN."""
    game = Street(1, campaign=True)
    s, ram = game.s, game.ram
    fields = (('lootPhase', 46), ('escapeStep', 4), ('spent', 16), ('covered', 24),
              ('birdTime', 16), ('guideTime', 4), ('alleyTime', 4), ('cartonFrame', 4),
              ('cartonTime', 4), ('lidTicks', 8), ('lineWon', 4), ('goldTaken', 3))
    cursor = s['peakLines'] + 2
    for name, count in fields:
        assert s[name] == cursor, name
        cursor += count
    assert 0xb602 == s['lootPhase'] < cursor <= s['fruitWorkspace'] < 0xb700

    def dirty():
        ram[0xb600:cursor] = [0xa5]*(cursor-0xb600)

    def check(loot, retry=False):
        assert game.word('peakLines') == 0xa5a5
        for name, count in fields:
            value = loot if name == 'lootPhase' else int(name == 'covered')
            if retry and name in ('escapeStep', 'spent', 'covered', 'lineWon', 'goldTaken'):
                value = 0xa5
            assert ram[s[name]:s[name]+count] == [value]*count, name

    dirty()
    game.call('initLootFrames')
    game.call('beginRound')
    check(0)
    for world in (3, 1, 2, 4):
        dirty()
        game.set('selectWorld', world)
        game.call('homeTick')
        assert game.get('worldId') == world and not game.get('homeMode')
        check(0xff)
        dirty()
        game.call('spawn')
        check(0xa5, retry=True)
        game.call('returnTitle')
        assert game.get('homeMode') == 1
        check(0xa5)
    print('Reclaimed WZ page, title, direct starts and retry persistence OK')


def check_directory(files, labels):
    """Exercise carry on both sides of the directory page break."""
    cpu = MPU()
    ram = cpu.memory
    prg = files['CATWALK'][2:]
    ram[0x2001:0x2001+len(prg)] = prg
    ram[BOOT:labels['loaderEnd']] = prg[labels['loaderImage']-0x2001:]
    ram[TERRAIN] = files['L1COL']
    for i in (0, 255, 256, 383):
        pos = labels['collisionIndex']+i
        original = ram[pos]
        for tag in (43, 44, 255):
            ram[pos] = tag
            cpu.pc = labels['checkCollisionStrips']
            cpu.stPushWord(0xffe)
            for _ in range(5000):
                cpu.step()
                if cpu.pc == 0xfff:
                    break
            assert cpu.pc == 0xfff and bool(cpu.p & cpu.CARRY) == (tag >= 44), (i, tag)
        ram[pos] = original


def verify():
    ref = Path(__file__).resolve().parents[1]/'releases/stage4d9/CATWALK65.D81'
    old = ref.read_bytes()
    archived = (ref.parents[1]/'stage4d10/CATWALK65.D81').read_bytes()
    files, labels = assets(), symbols()
    assert d81.read_file(old, 'CORE') == d81.read_file(archived, 'CORE')
    a, b = [d81.read_file(disk, 'LEVEL1') for disk in (old, archived)]
    # Only the version, collision entry and header checksum changed in 4d10.
    assert (a[4], b[4]) == (3, 4)
    members = ('LOCAL', 'EAST', 'L1MAP', 'L1LOW', 'L1E', 'L1SE', 'L1COL', 'LOOT')
    old_header = 452
    slot = 16+7*members.index('L1COL')
    assert a[:4]+a[5:slot]+a[slot+7:old_header-2] == b[:4]+b[5:slot]+b[slot+7:old_header-2]
    packed = {}
    pos = old_header
    for i, name in enumerate(members):
        size, = struct.unpack_from('<H', b, 16+7*i+5)
        packed[name] = b[pos:pos+size]
        pos += size
    assert pos == len(b)
    pos = old_header
    for i, name in enumerate(members):
        size, = struct.unpack_from('<H', a, 16+7*i+5)
        stream = a[pos:pos+size]
        pos += size
        if name == 'L1COL':
            legacy = unpack(stream)
            assert len(legacy) == 5424
            rows = [(page-0x85)*256 for page in legacy[-48:]]
            compact = unpack(packed[name])
            assert len(compact) == 42*32+384
            assert b''.join(legacy[j:j+256] for j in rows) == b''.join(
                compact[32*i:32*i+32] for i in compact[-384:])
        else:
            assert stream == packed[name], name
    assert pos == len(a)
    print('Archived 4d10 art, gameplay records and terrain match 4d9')
    check_workspace()
    check_directory(files, labels)
    assert files['HEADER'][4] == 7 and HEADER == 431
    assert TERRAIN.start == 0x7300 and TERRAIN.stop == OBJECTS.start == 0x7700
    assert OBJECTS.stop == 0x7900 and labels['collisionIndex'] == TERRAIN.start+0x280
    assert TERRAIN.start+len(files['L1COL']) == TERRAIN.stop
    assert labels['levelHeader'] == 0x7715
    assert labels['levelRecords'] == 0x774c
    assert labels['levelHeader']+HEADER <= 0x7900
    assert labels['patrolData'] == 0x8500+29*192 == 0x9ac0
    assert labels['patrolData']+320 == 0x9c00
    assert labels['fruitX'] == labels['trailPalette']+36 == 0x9c24
    assert labels['fruitY'] == labels['fruitX']+9*13
    assert labels['fruitY']+8*13 == labels['lastFruit'] == labels['firstHazard']-1
    assert labels['firstHazard'] < 0x9c00+260 <= 0x9e00
    assert labels['fruitState'] == labels['fruitWorkspace']
    assert labels['fruitState']+13 == labels['fruitFrame'] == labels['fruitDanger']-13
    assert labels['fruitDanger']+13 <= 0xb700
    assert 0x40000+288*64 < 0x54800
    assert len(files['LOOT']) == 164*64 + 288*64 + 24*80 + 3*144*64 < 65536
    print('CWLV v7 directory bounds, header, patrols and cellar layout OK')
    assert labels['prgEnd'] == 0x2001 + len(files['CATWALK']) - 2
    length = labels['prgEnd'] - labels['loaderImage']
    assert 0 < length == labels['loaderEnd'] - BOOT <= 0xa00
    assert labels['prgEnd'] <= 0x7d00 and 0x8300800+length <= 0x8302000
    free = min(0x7300-labels['loaderImage'], 0x7d00-labels['prgEnd'])
    assert free >= 0
    print(f'Contiguous program space {free} bytes')


if __name__ == '__main__':
    verify()
