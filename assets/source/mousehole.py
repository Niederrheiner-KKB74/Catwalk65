"""Small openings in the existing shop plinths beside the paired bins."""
from street_layout import GROUND, patrols


# The timber foot is only one tile high. Keep the centre under the
# rat's belly at the turn. Dots leave the original shop paint intact.
OPENING = (
    '.ssffffffffff.',
    '.ffrrrrrrrrff.',
    'ffrrddddddrrff',
    'ffrddddddddrrf',
    'ffdddddddddrrf',
    'ffdddddddddrrf',
    'sfdddddddddrrf',
    'ffdddddddddrrf',
)


def draw_mouseholes(world, level):
    for i, (_, _, end, floor, kind) in enumerate(patrols(level)):
        if i % 8 != 7:
            continue
        assert kind == 0 and end % 2048 == 1944 and floor == GROUND
        x, y = end+5, floor-8
        # Sample the upright's face and edge above its base. The last
        # house uses teal paint while the stationer's timber is purple.
        ink = {'d': 1, 'r': 2, 'f': world.getpixel((x+3, y-1)),
               's': world.getpixel((x+3, y-7))}
        for dy, row in enumerate(OPENING):
            for dx, mark in enumerate(row):
                if mark != '.':
                    world.putpixel((x+dx, y+dy), ink[mark])
