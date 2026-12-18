"""Native FCM artwork and strip packing for the two far planes of Stage 2h1."""
from collections import Counter
import struct
from PIL import Image, ImageDraw


BASE = 0x5a800
PAGES = 27  # 5 sky rows, then 18 skyline rows with 4 extra for vertical travel
HORIZON = 6


def evening():
    # The first eight lines below the HUD match its sky guards. The horizon
    # crosses the sky/city row boundary at any of the eight fine offsets.
    sky = Image.new('L', (320, 56))
    pen = ImageDraw.Draw(sky)
    for y, shade in [(8, 1), (20, 2), (25, 30), (30, 3), (35, 31),
                     (39, 4), (44, 5), (48, HORIZON)]:
        pen.rectangle((0, y, 319, 55), shade)
    # A bright four-point star and the setting sun provide fixed landmarks
    # through the opening between the first two houses.
    for x, y in [(13, 19), (37, 24), (74, 19), (99, 28), (132, 20),
                 (165, 18), (183, 26), (220, 22), (262, 25), (291, 19), (310, 29)]:
        pen.point((x, y), 10)
    for x, y in [(26, 30), (88, 23), (141, 26), (239, 19), (278, 30)]:
        pen.line((x-1, y, x+1, y), 8)
        pen.line((x, y-2, x, y+2), 8)
        pen.point((x, y), 9)
    pen.ellipse((151, 28, 170, 47), 8)
    pen.ellipse((153, 30, 168, 45), 9)
    pen.line((152, 42, 169, 42), 8)
    for x, y in [(45, 37), (112, 45), (193, 34), (268, 43)]:
        pen.line((x, y, x+35, y), 5)
        pen.rectangle((x+7, y-1, x+28, y), 5)
        pen.line((x+14, y-2, x+22, y-2), 5)
        pen.line((x+4, y+1, x+29, y+1), 6)
    return sky


def town():
    """A repeating strip of tiled roofs, chimneys and the old town."""
    city = Image.new('L', (512, 232), HORIZON)
    pen = ImageDraw.Draw(city)
    for i, height in enumerate((5, 3, 5, 4, 6, 3, 4, 6, 5, 4, 3, 5, 6, 4, 5, 3,
                                4, 5, 6, 4, 3, 4, 5, 3, 4, 6, 3, 5, 4, 5, 3, 4)):
        x, y = 16*i, 160-8*height
        pen.rectangle((x, y, x+15, 231), 4)
        pen.rectangle((x+3, y-4, x+6, y-1), 4)
        pen.line((x, y, x+15, y), 28)
        for v in range(y+4, 160, 8):
            pen.rectangle((x+3, v, x+5, v+2), 7)
            pen.rectangle((x+10, v, x+12, v+2), 5)
    # Spires and stepped gables. Keep distant shapes lower in contrast
    # than the playable ledges and leave a warm band below the sun.
    for x in (136, 344):
        for dx, y in [(0, 112), (32, 104)]:
            u = x+dx
            pen.rectangle((u, y, u+15, 159), 3)
            pen.polygon([(u, y), (u+7, y-16), (u+8, y-16), (u+15, y)], 3)
            for w in (3, 10):
                pen.rectangle((u+w, y+4, u+w+2, y+10), 7)
                pen.rectangle((u+w, y+18, u+w+2, y+21), 5)
        pen.rectangle((x+16, 125, x+31, 159), 3)
        pen.polygon([(x+16, 125), (x+24, 116), (x+31, 125)], 3)
    for x in (40, 240, 448):
        pen.rectangle((x, 112, x+23, 159), 3)
        for j in range(3):
            pen.rectangle((x+4*j, 108-4*j, x+23-4*j, 112-4*j), 3)
        for v in (109, 119, 129):
            for u in (4, 11, 18):
                pen.rectangle((x+u, v, x+u+1, v+3), 5)
    for x in range(0, 512, 32):
        pen.rectangle((x, 144, x+31, 231), 30)
        pen.polygon([(x, 144), (x+8, 136), (x+23, 136), (x+31, 144)], 30)
        pen.rectangle((x+18, 132, x+20, 139), 30)
        for u in range(x+4, x+32, 8):
            pen.rectangle((u, 148, u+2, 151), 5)
    return city


def pack(out):
    sky, city = evening(), town()
    # Raw references for the emulator and CPU pixel tests. Only the
    # packed directory and FCM data are loaded by the game.
    (out/'sky.bin').write_bytes(sky.tobytes())
    (out/'skyline.bin').write_bytes(city.tobytes())
    rows = bytearray(PAGES*256)
    pairs = {}
    glyphs = []
    first = (BASE+len(rows))//64

    # Collect vertical pairs first. A GOTOX offset reads 0..7 lines
    # backwards from the second glyph into the previous one.
    for image, start, end in ((sky, 2, 7), (city, 7, 29)):
        width = image.width//8
        for row in range(start, end):
            for col in range(width):
                x, y = col*8, row*8
                strip = image.crop((x, y-8, x+8, y+8)).tobytes()
                slots = pairs.setdefault((strip[:64], strip[64:]), [])
                offset = (row-2)*256+2*col
                slots.append(offset)
                if col < (1 if image is sky else 40):
                    slots.append(offset+2*width)

    # Chain A/B and B/C as A/B/C. Start with glyphs that occur more
    # often as heads than tails. Dict order breaks ties reproducibly.
    while pairs:
        balance = Counter(a for a, _ in pairs)
        balance.subtract(b for _, b in pairs)
        a = max(balance, key=balance.get)
        glyphs.append(a)
        while True:
            b = next((v for u, v in pairs if u == a), None)
            if b is None:
                break
            for offset in pairs.pop((a, b)):
                struct.pack_into('<H', rows, offset, first+len(glyphs))
            glyphs.append(b)
            a = b
    assert not any(rows[128:256])  # paired transparent glyphs for BLANK
    data = bytes(rows) + b''.join(glyphs)
    print(f'Backdrop: {len(glyphs)} FCM glyphs, {len(data)} bytes')
    if BASE+len(data) > 0x60000:
        raise ValueError('Backdrop exceeds chip RAM')
    (out/'backdrop.bin').write_bytes(data)
