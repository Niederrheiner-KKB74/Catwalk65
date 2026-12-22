"""Render the introductory playfield from Stage 4e in build/.

Use the game's actual PAL timing and DMA copies for the FCM background.
Ami's uncompressed RRB poses are already checked by verify.py.
"""
from pathlib import Path
import struct
from PIL import Image
from verify_route import Street, PAW


def room(ram):
    frame = bytearray(320*192)
    for row in range(24):
        start = 0x9f00 + 192*(row+1) + 2*45
        for col, word in enumerate(struct.unpack('<40H', bytes(ram[start:start+80]))):
            assert 0x1000 <= word < 0x1000+715
            for line in range(8):
                src = word*64 + line*8
                dst = 320*(row*8+line) + col*8
                frame[dst:dst+8] = ram[src:src+8]
    return frame


def preview():
    game = Street(1, campaign=True)
    game.call('beginRound')
    poses = Path('gen/ami_frames.bin').read_bytes()
    pal = Path('gen/palette.bin').read_bytes()
    rgb = bytes((x%16)*16+x//16 for i in range(48) for x in pal[i::48])
    frames, backgrounds = [], {}
    for tick in range(320):
        game.set('keys', PAW if tick == 50 else 0)
        game.call('palFrame')
        if not game.get('homeMode'):
            break
        if tick % 2:
            continue
        phase = game.get('homeLight')
        if phase not in backgrounds:
            backgrounds[phase] = room(game.ram)
        screen = backgrounds[phase].copy()
        pose = game.get('homePose')
        if pose != 255:
            x, y = game.word('worldX')-4, game.word('feet')-576-24
            assert 0 <= x <= 288 and 0 <= y <= 168 and pose < 176
            for i, pixel in enumerate(poses[768*pose:768*(pose+1)]):
                if pixel:
                    screen[(y+i//32)*320+x+i%32] = pixel
        assert max(screen) < 48
        im = Image.frombytes('P', (320, 192), bytes(screen))
        im.putpalette(rgb)
        frames.append(im.resize((640, 384), Image.Resampling.NEAREST))
    assert game.get('worldId') == 1 and game.get('state') == 1
    assert len(frames) == 150 and len(backgrounds) == 5
    frames[0].save('stage4e-prologue.gif', save_all=True, append_images=frames[1:],
                   duration=40, loop=0)
    print('Rendered six seconds on the PAL clock, including one second at rest')


if __name__ == '__main__':
    preview()
