"""Exercise both mouse holes in the assembled street from build/."""
from verify_loader import assets
from verify_route import Street, PAW
from verify_storage import street_tiles


def check_plinths(tiles):
    def colour(x, y):
        return tiles[y//8*512+x//8][y%8*8+x%8]

    for quarter in range(2):
        x = 2048*quarter+1944
        # The opening must fit under the upright, use its paint and
        # meet the pavement directly beneath the hiding rat.
        face, edge = colour(x+8, 735), colour(x+8, 729)
        assert face != edge
        assert colour(x+6, 736) == edge and colour(x+12, 736) == face
        assert colour(x+6, 743) == face and colour(x+18, 743) == face
        assert all(colour(x+i, 743) == 1 for i in range(7, 16))
        assert colour(x+12, 744) == 9


def verify():
    game = Street(1, campaign=True)
    get, tick = game.get, game.tick
    files = assets()
    banks = [files[k] for k in ('L1GFX', 'L1GFX2', 'L1GFX3', 'LOCAL')]
    check_plinths(list(street_tiles(banks, files['L1MAP']+files['L1LOW'])))

    def pos(slot):
        return get('rats', slot) + 256*get('ratHi', slot)

    for quarter in range(2):
        slot = 7+8*quarter
        x = 2048*quarter+1944
        game.reset()
        assert pos(slot) == x-32 and get('foeKind', slot) == 0
        tick(repeat=32)
        assert pos(slot) == x and get('dir', slot) == 255
        tick(repeat=2)
        assert get('ratHi', slot) == 0x80+24
        # A paw cannot clear a hidden rat. An occupied exit stays safe
        # even after the timer expires. The other hole still opens.
        game.place(x, 744)
        game.set('animalRequest', 0)
        tick(PAW)
        tick(repeat=49)
        assert get('ratHi', slot) == 0x80 and get('hp') == 9
        assert not get('animalRequest')
        for i in range(2):
            if i != quarter:
                assert pos(7+8*i) == 2048*i+1942
        for dx in (-40, 40):
            game.place(x+dx, 744)
            tick(repeat=2)
            assert get('ratHi', slot) == 0x80
        game.place(x-42, 744)
        tick(repeat=2)
        assert pos(slot) == x-2 and get('hp') == 9
        assert get('animalRequest') == 15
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
    print('Two mouse holes, independent hiding, safe exit, contact, swats and reset OK')


if __name__ == '__main__':
    verify()
