"""Independent PAL position oracle for CPU tests and Xemu memory dumps."""


def view(get, word):
    def signed(n):
        return (n+128) % 256 - 128

    phase = get('phase')
    assert phase in range(5)

    def blended(start, end):
        # The low byte also suffices at camera page crossings.
        return end + round(signed(start-end) * phase / 5)

    x = blended(get('fromX'), word('camera'))
    y = blended(get('fromY'), word('cameraY'))
    feet = blended(get('fromFeet'), word('feet'))
    step = word('worldX') - word('prevX')
    assert not phase or step in (-2, 0, 2)
    dx = round(-step * phase / 5)
    assert x == word('viewX')
    assert y == word('viewY') and feet == word('viewFeet')
    assert dx == signed(get('viewDX'))
    return x, y, feet, dx
