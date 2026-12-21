"""Recessed brick arches by the recycling bins at the end of each quarter."""
from facades import Painter
from street_layout import GROUND, patrols


def draw_mouseholes(world, level):
    draw = Painter(world)
    for i, (_, _, end, floor, kind) in enumerate(patrols(level)):
        if i % 8 != 7:
            continue
        assert kind == 0 and end % 2048 == 1944 and floor == GROUND
        x, y = end, floor-24
        # A flush masonry patch keeps the footprint to nine shared cells.
        draw.box(x, y, 24, 24, 13)
        for row in range(4):
            draw.box(x, y+row*6, 24, 5, 24)
            draw.box(x, y+row*6, 24, 1, 25)
            draw.box(x+5+12*(row % 2), y+row*6, 1, 5, 13)
        for pad, color in ((1, 1), (2, 26), (3, 25), (5, 13), (6, 1)):
            draw.pieslice((x+pad, y+pad+2, x+23-pad, y+25-pad), 180, 360, color)
            draw.box(x+pad, y+14, 24-2*pad, 10, color)
        for pos in (x+1, x+19):
            draw.box(pos, y+18, 4, 1, 13)
        draw.box(x+10, y+2, 4, 5, 26)
        draw.box(x+10, y+2, 4, 1, 7)
        draw.box(x+7, y+23, 10, 1, 3)
