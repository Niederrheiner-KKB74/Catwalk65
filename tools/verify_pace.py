"""Independent PAL position oracle for CPU tests and Xemu memory dumps."""


def view(get, camera, displayed):
    def signed(n):
        return (n+128) % 256 - 128

    phase = get('phase')
    assert phase in range(5)

    def blended(start, end):
        # The low byte also suffices at camera page crossings.
        return end + round(signed(start-end) * phase / 5)

    x = blended(get('fromX'), camera)
    y = blended(get('fromY'), get('cameraY'))
    feet = blended(get('fromFeet'), get('feet'))
    step = (get('rx')-get('prevX')+80) % 160 - 80
    assert not phase or abs(step) <= 1
    dx = round(-2*step * phase / 5)
    assert x == displayed
    assert y == get('viewY') and feet == get('viewFeet')
    assert dx == signed(get('viewDX'))
    return x, y, feet, dx
