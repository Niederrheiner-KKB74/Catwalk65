"""The same little portrait on both sides of the cat flap."""
import ami_rrb
import toffi


def portraits(d, x, y):
    """Keep the pair inside four by three FCM cells on the last room page."""
    # Reuse the actors' face pixels, with Ami just in front of Toffi's cheek.
    for face, ink, dx, dy in ((toffi.FACE, toffi.INK, 13, 1),
                              (ami_rrb.MASK, ami_rrb.INK, -1, 7)):
        for j, row in enumerate(face):
            for i, pixel in enumerate(row):
                if pixel != '.':
                    d.box(x+dx+i, y+dy+j, 1, 1, ink[pixel])

    for u, v in ((7, 3), (24, 20)):
        d.box(x+u-1, y+v, 3, 1, 7)
        d.box(x+u, y+v-1, 1, 3, 7)
        d.box(x+u, y+v, 1, 1, 9)
    for u, v in ((10, 1), (3, 4), (29, 18), (20, 21)):
        d.box(x+u, y+v, 1, 1, 17)
