"""Shared PAL replay inputs and independent position oracle for CPU and Xemu."""


def trellis_keys(t, hold=True):
    """Walk past the first rat, pause, then climb to a rest or the balcony."""
    if t < 104:
        return 8 | (16 if t <= 80 and t % 10 < 3 else 0)
    return int(110 <= t < (142 if hold else 230))


def wall_keys(t, hold=1):
    """From the pavement to the bakery wall and its green canopy."""
    stick = 8 if t < 38 or 73 <= t < 95 else 4 if 52 <= t < 73 else 0
    return stick | int(any(0 <= t-start < hold for start in (22, 52, 69)))


def awning_keys(t, hold=1):
    """40 Hz route from the start to the high awnings in street 3."""
    # Take off eight pixels inside the ledge to tolerate keypad jitter.
    jumps = (148, 404, 536, 582, 604, 644, 668, 716, 764, 786, 834, 882)
    right = t < 601 or 664 <= t < 783
    swat = t < 512 and t % 8 < hold
    jump = any(0 <= t - start < hold for start in jumps)
    return (8 if right else 4) | (16 if swat else 0) | int(jump)


def dog_keys(t, quiet=True):
    """Jump the first puddle and pass the street 2 dog without swatting it."""
    if t < 266:
        return awning_keys(t, hold=4)
    # From x=532 to x=726 either sneak for 194 ticks or run for 97.
    if quiet:
        return 10 if t < 460 else 0
    return 8 if t < 363 else 0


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
    assert not phase or step in (-2, -1, 0, 1, 2)
    dx = round(-step * phase / 5)
    assert x == word('viewX')
    assert y == word('viewY') and feet == word('viewFeet')
    assert dx == signed(get('viewDX'))
    return x, y, feet, dx
