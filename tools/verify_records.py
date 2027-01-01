"""Exercise the actual title, scoring code, screen words and RAM-only mode."""
from pathlib import Path
import struct

from verify_cw6 import MPU
from verify_route import LEFT, RIGHT, PAW
from verify_wash import GROUND, game_with_graphics

GLYPHS = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ -:ÄÖÜ......,'
PANEL = 0x8500+192+90


def verify():
    game = game_with_graphics()
    ram, s = game.ram, game.s
    cpu = game.cpu = MPU(memory=ram)
    get, call = game.get, game.call

    def sync():
        for _ in range(500000):
            cpu.step()
            if cpu.pc == s['loop']:
                return
        raise AssertionError(hex(cpu.pc))

    def frame(key=0, char=''):
        if char:
            list.__setitem__(ram, 0xd610, ord(char))
        ram[0xdc00] = 255-key
        ram[0xd419] = 255
        ram[0xd012] = 248
        cpu.pc = s['loop']
        cpu.step()
        ram[0xd012] = 249
        sync()

    def type_keys(sequence):
        for char in sequence:
            frame(char=char)

    def at(row, col):
        return PANEL+row*192+col*2

    def field(row, col, n):
        return ''.join(GLYPHS[ram.word(at(row, col+i))-0x1000] for i in range(n))

    def status(number):
        address = at(21,10)
        data = Path('gen/records-status.bin').read_bytes()
        assert bytes(ram[address:address+40]) == data[number*40:number*40+40]

    def saved(label, length):
        start = s[label]
        return bytes(ram[start:start+length])

    cpu.pc = s['game_start']
    sync()
    frame()
    assert saved('playerProfile',64) == bytes(8)+bytes([10,22,18])+bytes(53)
    art = Path('gen/records8f.bin').read_bytes()
    type_keys('r')
    assert get('titleHelp') == 255 and not get('bookPage')
    assert bytes(ram[0x40000:0x40000+len(art)-3840]) == art[3840:]
    assert field(18,16,3) == 'AMI'
    status(0)
    frame(RIGHT)
    assert field(3,26,3) == '  0'
    frame(RIGHT)
    assert get('bookPage') == 1
    frame(LEFT)
    type_keys('\rxMs')
    assert field(18,16,3) == 'XMS' and not get('musicOff')
    status(3)
    type_keys('\x1b')
    assert field(18,16,3) == 'AMI'
    status(0)
    type_keys('\rka0\x14i9\r')
    assert field(18,16,3) == 'KAI' and not get('selectWorld')
    status(2)  # No KERNAL in this test, so changes must survive in RAM.
    type_keys('\r1\x14A2\r')
    assert field(18,16,3) == 'A2 '
    type_keys('\rKAI\r')
    frame(PAW)
    frame(PAW)
    assert get('homeMode') == 1 and not get('titleHelp')
    frame()
    type_keys('4')
    assert get('state') == 1 and get('worldId') == 4
    game.place(4046, GROUND)
    game.put('lifeClock', 4500)
    game.put('points', 3135)
    game.set('phase',0)
    frame(RIGHT)
    assert get('chapterFrames') == 255 and get('chaptersDone') == 1
    assert saved('ranking',25) == bytes(25)
    assert saved('bestScores',8) == struct.pack('<4H',0,0,0,3135)
    assert get('clearedWorlds') == 8 and get('knownAwards') == 1
    assert get('bestPaws',3) == 2 and get('saveStatus') == 2
    assert bytes(ram[at(0,13):at(0,27)]+ram[at(1,13):at(1,27)]) == saved('albumWarning',56)
    type_keys('Mr')
    assert field(18,16,3) == 'KAI'
    frame(LEFT)
    assert field(7,22,8) == field(15,22,8) == '--:--,--'
    frame()
    frame(LEFT)
    assert field(3,26,3) == ' 11'  # 1 chapter, 2 paws and 1 medal
    assert field(13,12,5) == '01:30' and field(13,19,5) == '03135'
    assert field(13,28,1) == '2' and field(13,33,4) == 'NEIN'
    status(2)
    type_keys('M4')
    assert not get('titleHelp') and game.word('priorPoints') == 0
    game.place(4046, GROUND)
    game.put('lifeClock', 3900)
    game.put('points', 700)
    game.set('phase', 0)
    game.set('denFound', 1)
    frame(RIGHT)
    assert saved('bestTicks',8) == struct.pack('<4H',0,0,0,3901)
    assert saved('bestScores',8) == struct.pack('<4H',0,0,0,3135)
    assert get('knownDens') == 8 and get('knownAwards') == 5

    # Exercise ties, saturation, low-byte borrow, repeat and displacement.
    game.set('chaptersDone',4)
    game.set('runAwards',63)
    game.set('clearedWorlds',15)
    game.set('knownDens',15)
    ram[s['bestPaws']:s['bestPaws']+4] = [5]*4
    expected = []
    for name,total in [('CAT',4000),('A01',7000),('A02',7000),('A02',7000),
                       ('AMI',4100),('Z99',300),('KAI',65535),('ZZZ',1),('M65',12000)]:
        raw = bytes(GLYPHS.index(c) for c in name)
        ram[s['playerName']:s['playerName']+3] = raw
        game.put('priorPoints', min(total,255))
        game.put('points', total)
        game.put('lifeClock', 58500)
        call('updateRecords')
        if (total,raw) not in expected:
            expected.append((total,raw))
            expected.sort(key=lambda pair: -pair[0])
            del expected[5:]
        assert saved('ranking',25) == b''.join(n+struct.pack('<H',v) for v,n in expected).ljust(25,b'\0')
    assert saved('bestScores',8) == struct.pack('<4H',0,0,0,65280)
    assert saved('bestTicks',8) == struct.pack('<4H',0,0,0,3901)
    type_keys('MR')
    for i,(score,name) in enumerate(expected):
        assert field(7+i*2,16,3) == ''.join(GLYPHS[k] for k in name)
        assert field(7+i*2,24,5) == f'{score:05}'
    frame(RIGHT)
    assert field(3,26,3) == '100'
    assert field(13,33,4) == ' JA ' and field(13,28,1) == '5'
    for i in range(6):
        assert ram.word(at(15+i%3*2,2+i//3*19)) == 0x102a+i
    frame()
    frame(PAW)
    frame()
    type_keys('3')
    assert get('worldId') == 3 and not get('homeMode')
    assert bytes(ram[0x7300:0x7700]) == game.files['L1COL']
    print('Records, name editing, top five, ties, RAM fallback, 0/11/100%, return to street OK')


if __name__ == '__main__':
    verify()
