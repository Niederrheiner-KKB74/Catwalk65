"""Exercise all four mouse holes in the assembled street from build/."""
from verify_route import Street, PAW


def verify():
    game = Street(1)
    get, tick = game.get, game.tick

    def pos(slot):
        return get('rats', slot) + 256*get('ratHi', slot)

    for quarter in range(4):
        slot = 7+8*quarter
        x = 2048*quarter+1944
        game.reset()
        assert pos(slot) == x-32 and get('foeKind', slot) == 0
        tick(repeat=32)
        assert pos(slot) == x and get('dir', slot) == 255
        tick(repeat=2)
        assert get('ratHi', slot) == 0x80+24
        # A paw cannot clear a hidden rat. An occupied exit stays safe
        # even after the timer expires. The other three holes still open.
        game.place(x, 744)
        tick(PAW)
        tick(repeat=49)
        assert get('ratHi', slot) == 0x80 and get('hp') == 9
        for i in range(4):
            if i != quarter:
                assert pos(7+8*i) == 2048*i+1942
        for dx in (-40, 40):
            game.place(x+dx, 744)
            tick(repeat=2)
            assert get('ratHi', slot) == 0x80
        game.place(x-42, 744)
        tick(repeat=2)
        assert pos(slot) == x-2 and get('hp') == 9
        game.place(x-20, 744)
        tick(PAW)
        assert pos(slot) == 0xffff
        tick(repeat=180)
        assert pos(slot) == 0xffff and get('hp') == 9

        # A player on the bin lid leaves the pavement clear.
        game.reset()
        tick(repeat=34)
        game.place(x-16, 696)
        tick(repeat=50)
        assert pos(slot) == x-2 and get('hp') == 9
        game.place(x-2, 744)
        tick()
        assert get('hp') == 8
    print('Four mouse holes, independent hiding, safe exit, contact, swats and reset OK')


if __name__ == '__main__':
    verify()
