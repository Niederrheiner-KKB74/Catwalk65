"""Stage 8g, exercise real PAL input, both timers, goals and record separation.

Run in build/ after tools/build.py. The independent drive test covers the
on-disk transaction. This model leaves the disk unavailable intentionally.
"""
import struct
from pathlib import Path
from verify_cw6 import MPU
from verify_records import GLYPHS, PANEL
from verify_route import DOWN, LEFT, RIGHT, PAW
from verify_wash import GROUND, game_with_graphics

HUD = 0x9f02


def verify():
    game = game_with_graphics()
    ram, s = game.ram, game.s
    cpu = game.cpu = MPU(memory=ram)
    get, word, put, set_byte = game.get, game.word, game.put, game.set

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

    def read(label, n):
        return bytes(ram[s[label]:s[label]+n])

    def set_total(m, sec, f):
        ram[s['raceElapsed']:s['raceElapsed']+3] = [m, sec, f]

    def finish():
        game.place(4046, GROUND)
        set_byte('phase', 0)
        frame(RIGHT)
        assert get('chapterFrames') == 255 and get('albumAge') == 1

    def field(row, x, n):
        p = PANEL+192*row+2*x
        return ''.join(GLYPHS[ram.word(p+2*i)-0x1000] for i in range(n))

    def album_time(row, x):
        p = PANEL+192*row+2*x
        glyphs = dict(enumerate('0123456789'))
        glyphs.update({48: ':', 49: ','})
        return ''.join(glyphs[ram.word(p+2*i)-0x1000] for i in range(8))

    # From a cold start, hold DOWN across several frames. T on a chapter
    # or a results page cannot change which set of records receives a run.
    cpu.pc = s['game_start']
    sync()
    frame()
    assert get('gameMode') == 0 and not any(read('profileTail', 8))
    for _ in range(3):
        frame(DOWN)
        assert get('gameMode') == 1
    frame()
    frame(char='4')
    put('timeLeft', 1)
    put('lifeClock', 65535)
    set_byte('subSecond', 39)
    frame(char='T')
    assert get('gameMode') == 1 and word('lifeClock') == 0
    assert get('lives') == 3 and word('timeLeft') == 1 and get('subSecond') == 39
    assert ram[HUD+66:HUD+74:2] == [16,20,10,6]  # FREI
    put('points', 65000)
    set_byte('denFound', 1)
    finish()
    assert get('knownAwards') == 1 and get('knownDens') == get('clearedWorlds') == 8
    assert get('bestPaws', 3) == 3 and not any(read('ranking', 41))
    p = PANEL+192*19+8
    assert bytes(ram[p:p+28]) == Path('gen/time-labels.bin').read_bytes()[:28]
    frame(char='M')
    frame(char='R')
    frame(RIGHT)
    assert field(13,12,5) == '--:--' and field(13,19,5) == '-----'
    assert field(13,28,1) == '3'
    frame(PAW)
    frame()
    assert get('gameMode') == 1
    frame(char='t')
    assert get('gameMode') == 2
    classic = read('playerName', 51)
    frame(char='4')
    # Timeout exactly as the PAL tick rolls over. Retry is outside both
    # clocks. The new attempt must retain every already spent frame.
    put('timeLeft', 1)
    set_byte('subSecond', 39)
    put('lifeClock', 19499)
    set_total(6,29,49)
    set_byte('phase', 0)
    frame()
    assert get('state') == 4 and get('lives') == 2
    frame()
    frame(PAW)
    assert read('raceElapsed', 3) == bytes([6,30,0]) and word('lifeClock') == 19500
    frame()
    assert word('timeLeft') == 390
    assert ram[HUD+42:HUD+52:2] == [22,10,6,26,1]  # ZEIT
    assert ram[HUD+52:HUD+62:2] == [get('msg4'),get('msg4',6),250,get('msg4',3),get('msg4')]
    assert ram[HUD+57] == ram[HUD+69] == 0x17
    finish()
    assert get('raceFlags') == 1 and read('profileTail',8) == struct.pack('<4H',0,0,0,19502)
    assert album_time(19,10) == '06:30,04' and not any(read('raceBest', 3))
    frame(char='T')
    assert read('raceElapsed',3) == bytes([6,30,2]) and get('gameMode') == 2
    assert read('playerName', 51) == classic
    frame(char='M')
    assert not any(read('raceElapsed',3))
    frame(char='R')
    frame(LEFT)
    assert field(13,22,8) == '06:30,04' and field(15,22,8) == '--:--,--'
    frame(PAW)
    frame()
    frame(char='1')
    # A complete run with forced times, jumping to the next chapter
    # through the usual result, postcard and fire-button paths.
    for i, t in enumerate((2999,3000,58500,3212),1):
        assert get('worldId') == i and get('chaptersDone') == i-1
        put('lifeClock', t-1)
        if i == 4:
            set_total(22,59,49)
        finish()
        assert word('lifeClock') == t and get('raceFlags') == (3 if i==4 else 1)
        assert album_time(19,10) == ('00:59,98','01:00,00','19:30,00','01:04,24')[i-1]
        if i != 4:
            frame()
            snapshot = read('raceElapsed', 3)
            frame(PAW)
            frame()
            frame(PAW)
            assert read('raceElapsed', 3) == snapshot and word('lifeClock') == 0
            frame()
    assert read('playerName', 51) == classic
    assert read('raceBest', 3) == bytes([23,0,0])
    # RAM failure warning normally has priority over the header.
    assert get('saveStatus') == 2
    game.call('drawTimes')
    assert album_time(1,16) == '23:00,00'
    # Equal, slower, and independently improved whole-trip/chapter times.
    for ticks, total, expected in ((3212,(23,0,0),0), (3213,(23,0,1),0),
                                   (3213,(22,59,49),2), (3211,(23,0,0),1)):
        put('lifeClock', ticks)
        set_total(*total)
        game.call('updateRecords')
        assert get('raceFlags') == expected
    frame(char='M')
    frame(char='R')
    frame(LEFT)
    assert [field(7+2*i,22,8) for i in range(5)] == [
        '00:59,98','01:00,00','19:30,00','01:04,22','22:59,98']
    frame(RIGHT)
    assert get('bookPage') == 0
    frame(PAW)
    frame()
    frame(char='T')
    assert get('gameMode') == 0
    frame(char='4')
    put('points', 35)
    put('lifeClock', 3200)
    finish()
    assert word('lifeClock') == 3201 and get('bestPaws', 3) == 3
    assert read('bestTicks', 8) == struct.pack('<4H',0,0,0,3201)
    assert read('bestScores', 8) == struct.pack('<4H',0,0,0,35)
    assert read('profileTail', 8) == struct.pack('<4H',2999,3000,58500,3211)
    print('Tour, clock wrap, HUD, timeout, retries, four goals, best times, ties and mode separation OK')


if __name__ == '__main__':
    verify()
