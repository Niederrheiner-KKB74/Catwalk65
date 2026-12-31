"""Stage 8e. Exercise real PAL frames, award boundaries and display inserts.

Run in build/ after tools/build.py. The independent all-items route is in
verify_perfect.py. Here we also force rare inputs such as a late timeout.
"""
from itertools import product
from verify_cw6 import MPU
from verify_route import LEFT, RIGHT, JUMP, PAW, DOWN
from verify_wash import GROUND, game_with_graphics

TOTALS = ((16,7,2), (16,7,2), (10,8,5), (16,7,2))
PANEL = 0x8500+192+90


def verify():
    game = game_with_graphics()
    ram, s = game.ram, game.s
    cpu = game.cpu = MPU(memory=ram)
    get, word, call = game.get, game.word, game.call

    def sync():
        for _ in range(500000):
            cpu.step()
            if cpu.pc == s['loop']:
                return
        raise AssertionError(hex(cpu.pc))

    def frame(key=0, command=None):
        if command:
            list.__setitem__(ram, 0xd610, ord(command))
        ram[0xdc00] = 255-(key & 31)
        ram[0xd419] = 0 if key & JUMP else 255
        ram[0xd012] = 248
        cpu.pc = s['loop']
        cpu.step()
        ram[0xd012] = 249
        sync()

    def screen(row, col):
        return ram.word(PANEL+192*row+2*col)

    def digits(row, col, width):
        value = ''
        for x in range(col,col+width):
            n = screen(row,x)-0x1000
            if n in range(10):
                value += str(n)
            else:
                assert not value
        return value

    def start(world):
        frame(command='M')
        assert not any(get(k) for k in ('chapterFrames','runItems','chaptersDone',
                                        'runDens','runAwards','injuryCount','denFound'))
        frame(command=str(world))
        assert get('state') == 1 and get('worldId') == world

    def collect(fish, springs, treats, gold, den=True):
        for field,n in (('score',fish),('coils',springs),('treats',treats),('denFound',int(den))):
            game.set(field,n)
        for i in range(3):
            ram[s['goldTaken']+i] = int(i < gold)

    def finish():
        game.place(4046, GROUND)
        game.set('phase',0)
        frame(RIGHT | PAW)
        assert get('chapterFrames') == 255 and get('albumAge') == 1
        assert bytes(ram[0x40000:0x40000+len(atlas)]) == atlas
        assert not get('homeMode')

    cpu.pc = s['game_start']
    sync()
    frame()
    atlas = game.files['ALBUM'][0x2500:]
    assert 0 < min(atlas) <= max(atlas) < 48
    assert s['albumScore'] == 0xb700 and s['albumEnd'] <= s['got'] == 0xbe00

    for world,(f,c,b) in enumerate(TOTALS,1):
        start(world)
        collect(f,c,b,3)
        game.put('lifeClock',4499)
        game.put('timeLeft',(390,256,59,1)[world-1])
        game.set('subSecond',0)
        finish()
        assert word('lifeClock') == 4500 and get('chapterAwards') == 7
        assert get('pawCount') == 5 and get('runAwards') == 7
        assert get('chaptersDone') == 1 and get('runDens') == 1
        assert [digits(7+2*i,13,2) for i in range(4)] == list(map(str,(f,c,b,3)))
        assert [screen(15,i) for i in (16,17)] == [0x100b,0x100c]
        assert digits(13,29,3) == str(f+c+b+3)
        assert digits(17,16,2) == '0'
        minute,sec = divmod(word('timeLeft'),60)
        assert digits(19,14,1) == str(minute) and digits(19,16,2) == f'{sec:02}'
        for i in range(3):
            assert screen(6+2*i,21) == 0x1000+18+4*i
            assert screen(14+2*i,21) != 0x1000+18+4*(i+3)
        # One long press, then a different button, never closes the page.
        before = (word('points'),word('timeLeft'),word('lifeClock'),get('subSecond'),get('timer'))
        for step in range(1,63):
            frame(RIGHT | PAW)
            for i in range(5):
                assert (screen(21,2+3*i) == 0x102a) == (step >= 5+10*i)
        frame(JUMP)
        assert get('albumTips') == 0 and get('chapterFrames') == 255
        page = bytes(ram[0x8500:0x9ac0])
        frame(LEFT)
        assert get('albumTips') == 1 and page != bytes(ram[0x8500:0x9ac0])
        frame(LEFT)
        assert get('albumTips') == 1
        frame(RIGHT)
        assert get('albumTips') == 0 and page == bytes(ram[0x8500:0x9ac0])
        assert before == (word('points'),word('timeLeft'),word('lifeClock'),get('subSecond'),get('timer'))
        frame(PAW)
        assert not get('edge') and not get('attack')
        if world < 4:
            assert get('chapterFrames') == 100 and get('worldId') == world+1
            assert get('denFound') == get('injuryCount') == 0
            frame(PAW)
            assert get('chapterFrames') == 99
            frame()
            frame(PAW)
            frame(PAW)
            assert get('state') == 1 and not get('attack') and not get('chapterFrames')
        else:
            assert get('state') == 2 and get('homeMode') == 3
    print('Four result pages, direct starts, 90 s boundary, time digits, paw reveals, held input and M OK')

    # A hit followed by full healing is still a hit. Remaining time after a
    # retry can be 6:30 again, but elapsed play time is not reset.
    start(3)
    call('damage')
    assert get('injuryCount') == 1
    game.set('hp',9)
    game.put('timeLeft',1)
    game.put('lifeClock',19499)
    game.set('subSecond',39)
    frame()
    assert get('state') == 4 and get('lives') == 2 and get('injuryCount') == 1
    frame(PAW)
    frame()
    assert word('timeLeft') == 390 and get('injuryCount') == 1
    finish()
    assert get('chapterAwards') == 0 and get('pawCount') == 1 and get('hp') == 9
    assert digits(17,16,2) == '1'
    assert [screen(15,i) for i in range(14,18)] == list(range(0x100e,0x1012))

    # Visit a room twice without taking a single goldfish.
    start(3)
    for _ in range(2):
        game.place(1038,GROUND)
        frame(DOWN)
        assert get('denFound') and get('inCellar')
        frame()
        frame(DOWN)
        assert not get('inCellar') and get('denFound')
        frame()
    game.put('lifeClock',4500)
    finish()
    assert get('runDens') == 1 and not get('goldCount') and get('chapterAwards') == 1
    assert get('pawCount') == 3 and word('lifeClock') == 4501
    print('Healed damage, timeout, retry, repeated den entry without gold and 90 s + 1 frame OK')

    # Check every possible tally from empty to full, and distinguish the
    # three whole-run badges from the three local ones.
    count = 0
    for world,(f,c,b) in enumerate(TOTALS,1):
        start(world)
        call('openAlbum')
        for fish,coils,treats,gold in product(range(f+1),range(c+1),range(b+1),range(4)):
            total = fish+coils+treats+gold
            for hit in (0,1):
                den = gold != 0 or hit == 0
                collect(fish,coils,treats,gold,den)
                game.set('injuryCount',hit)
                game.put('lifeClock',4500+hit)
                for k in ('chaptersDone','runDens','runItems','runAwards'):
                    game.set(k,0)
                call('albumScore')
                full = f+c+b+3
                expected = 1+(2*total >= full)+(total == full)+den+(not hit)
                assert get('pawCount') == expected
                assert get('runItems') == total and get('runDens') == int(den)
                assert get('chapterAwards') == 5*(not hit)+2*(fish==f and gold==3)
                assert get('runAwards') == get('chapterAwards')
                count += 1
    for entered,all_items,lives in product((2,3),(False,True),(1,2,3)):
        collect(16,7,2,3)
        game.set('runItems',81+int(all_items))
        game.set('runDens',entered)
        game.set('lives',lives)
        game.set('chaptersDone',3)
        game.set('runAwards',7)
        call('albumScore')
        assert get('runAwards') == 7+8*(entered==3)+16*(lives==3)+32*all_items
    print(f'{count:,} chapter tallies and 12 whole-run award combinations OK')


if __name__ == '__main__':
    verify()
