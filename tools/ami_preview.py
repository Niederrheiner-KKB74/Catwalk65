"""Readable, nearest-pixel views of the original disk art and the CPU test."""

from pathlib import Path

from PIL import Image

# Five rows of bit masks per glyph. M and N need room for their diagonals.
FONT = {
    ' ': '00000', '0': '75557', '1': '26227', '2': '71747', '8': '75757',
    '%': (25, 26, 4, 11, 19), 'A': '25755', 'D': '65556',
    'E': '74647', 'F': '74644', 'G': '34553', 'I': '72227', 'L': '44447',
    'M': (17, 27, 21, 17, 17), 'N': (17, 25, 21, 19, 17),
    'P': '65644', 'R': '65655', 'S': '34216',
    'T': '72222', 'U': '55557', 'V': '55552', 'X': '55255',
}


def label(canvas, centre, top, text, colour):
    widths = [5 if ch in 'MN%' else 3 for ch in text]
    x = centre - (sum(widths) + len(text))//2
    for ch, width in zip(text, widths):
        for dy, mask in enumerate(FONT[ch]):
            for dx in range(width):
                if int(mask) & (1 << (width-1-dx)):
                    canvas.putpixel((x+dx, top+dy), colour)
        x += width + 1


def comparison(original, current, rgb):
    # Stage 2f idle was pose 4, with sequential strip placement. The
    # Stage 2f1 caller supplies the idle as decoded from the RRB screen.
    sheet = Image.new('P', (82, 42), 0)
    sheet.putpalette(rgb)
    for i, caption in enumerate(('2F', '2F1')):
        x = i*41
        label(sheet, x+21, 3, caption, 9 if not i else 8)
        sheet.paste(17, (x+1, 11, x+41, 41))
    for col in range(4):
        offset = 4*1024+col*256+64
        art = Image.frombytes('L', (8, 24), original[offset:offset+192])
        sheet.paste(art, (5+col*8, 14), art.point(lambda c: 255 if c else 0))
    sheet.paste(current, (46, 14), current.point(lambda c: 255 if c else 0))
    sheet.resize((820, 420), Image.Resampling.NEAREST).save('ami-2f1.png')


def motion(scenes, rgb):
    """Four synchronised 32-tick clips at one quarter of PAL speed."""
    frames = []
    for t in range(32):
        frame = Image.new('P', (225, 123), 0)
        frame.putpalette(rgb)
        for i, (name, clip) in enumerate(scenes):
            x = 1+56*i
            label(frame, x+28, 3, name, 8)
            frame.paste(clip[t], (x, 11))
        frames.append(frame.resize((900, 492), Image.Resampling.NEAREST))
    frames[0].save('ami-motion-2f1.gif', save_all=True, append_images=frames[1:],
                   duration=80, loop=0, optimize=True)


def pace_comparison(original, paced, rgb):
    """Four seconds of the same route at 25 frames/s per side."""
    assert len(original) == len(paced) == 100
    banner = Image.new('P', (324, 13), 0)
    banner.putpalette(rgb)
    label(banner, 81, 4, '2F1  100%', 9)
    label(banner, 243, 4, '2F2  80%', 8)
    banner = banner.resize((648, 26), Image.Resampling.NEAREST)
    frames = []
    # Verify the unpaced side against the actual Stage 2f1 recording.
    with Image.open(Path(__file__).resolve().parents[1]/'docs/img/stage2f1.gif') as old:
        for i, (fast, slow) in enumerate(zip(original, paced)):
            old.seek(i)
            fast.putpalette(rgb)
            assert old.info['duration'] == 40 and old.convert('RGB').tobytes() == fast.convert('RGB').tobytes(), i
            image = Image.new('P', (648, 228), 0)
            image.putpalette(rgb)
            image.paste(banner)
            image.paste(fast, (2, 26))
            image.paste(slow, (326, 26))
            frames.append(image)
    frames[0].save('stage2f2.gif', save_all=True, append_images=frames[1:],
                   duration=40, loop=0, optimize=True)
    print('Stage 2f1 matches the recorded pixels. Wrote the four-second tempo comparison.')
