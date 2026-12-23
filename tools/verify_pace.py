"""Shared PAL replay inputs and independent position oracle for CPU and Xemu."""


def trellis_keys(t, hold=True):
    """Walk past the first rat, pause, then climb to a rest or the balcony."""
    if t < 76:
        return 8 | (16 if t <= 80 and t % 10 < 3 else 0)
    return int(82 <= t < (114 if hold else 222))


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
    """Ride the first cradle and approach the sleeping dog from the right."""
    from verify_route import route_keys, LEFT, DOWN, PAW, RIGHT
    if t < 553:
        return route_keys(t)
    # Drop through the last awning beyond the dog's wake-up range.
    if t < 575:
        return DOWN | PAW*(558 <= t < 563)
    # Step towards the dog, pause until the dog turns, then
    # withdraw to the landing spot without waking it a second time.
    steps = 38 if quiet else 19
    if 580 <= t < 580+steps:
        return LEFT | DOWN*quiet
    if 643 <= t < 643+steps:
        return RIGHT | DOWN*quiet
    return 0


def ride_pose(clock, phase, garden=False):
    """Nearest garden sample, or the matching 50 Hz horizontal sample."""
    if garden:
        t = (clock-round(phase/5)) % 128
        return min(t,127-t)
    t = ((5*clock-phase+2)//4) % 160
    return min(t,159-t)


def ride_tile(bank, pose, slot):
    """Resolve a DMA tile source in the 80-entry carrier dictionary."""
    off = 128*pose + slot
    src = bank[off+20]+256*bank[off+40]
    assert 80*128 <= src < 0xc000 and not src%64
    return src


def cradle_pairs(bank, slot):
    """Each borrowed fish spans two possibly non-contiguous characters."""
    for pose in range(80):
        pair = [ride_tile(bank,pose,slot*2+i) for i in range(2)]
        yield b''.join(bank[j:j+64] for j in pair)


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
    travel = signed(word('worldX') - get('fromAmi'))
    assert not phase or abs(travel-step) <= 5, (step, travel)
    dx = round(-travel * phase / 5)
    assert x == word('viewX')
    assert y == word('viewY') and feet == word('viewFeet')
    assert dx == signed(get('viewDX'))
    return x, y, feet, dx
