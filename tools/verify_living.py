"""Run in build/. Check the Stage 8d site banks, clocks and compositing."""
from pathlib import Path
import struct
import sys

from PIL import Image, ImageDraw

from verify_wash import game_with_graphics
from xemu_smoke import scene_stamps

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'assets/source'))
import city8d
import nature8d


def unpack_pose(data, index):
    """Render the on-disk list back into a transparent picture."""
    pos = 0x8e00+64*index
    size = data[pos]
    assert 1 <= size <= 61 and size % 4 == 1
    assert not any(data[pos+size:pos+64])
    result = Image.new('L', (256, 320))
    for k in range(pos+1, pos+size, 4):
        x, y, tile = struct.unpack_from('<BBH', data, k)
        assert x < 32 and y < 40 and tile % 64 == 0
        assert 0x300 <= tile <= len(data)-64 and not 0x8e00 <= tile < 0xce00
        assert not result.crop((8*x,8*y,8*x+8,8*y+8)).getbbox()
        stamp = Image.frombytes('L', (8, 8), data[tile:tile+64])
        assert stamp.getbbox()
        result.paste(stamp, (8*x, 8*y))
    return result


def verify():
    game = game_with_graphics()
    ram, cpu, s = game.ram, game.cpu, game.s
    files, get = game.files, game.get
    checks = 0
    untouched = bytes(ram[0x8278:0x8410])
    # Deliberately non-uniform scenery, including transparent background.
    under = bytes(i % 29 for i in range(64))
    ram[0x40000:0x40040] = under
    screen = 0x8500
    end = screen+192*29
    original = bytes([0, 16])*(29*96)
    guard = bytes([0xa9])*(72*64)

    def view(left, top, ticks):
        nonlocal checks
        game.put('byteX', left*2)
        game.set('tileY', top)
        game.put('lifeClock', ticks)
        ram[screen:end] = original
        ram[0x54800:0x55a00] = guard
        expected = bytearray(original)
        painted = {}
        base = get('sceneBase')
        slot = base
        for xy, pixels in scene_stamps(ram, s, left*8, top*8, files):
            u, v = xy
            assert left <= u <= left+40 and top < v <= top+25
            dest = 192*(v-top)+90+2*(u-left)
            struct.pack_into('<H', expected, dest, 0x1520+slot)
            painted[xy] = bytes(a or b for a,b in zip(pixels, painted.get(xy, under)))
            slot += 1
        assert slot <= 72
        cpu.stPushWord(0xffe)
        cpu.pc = s['drawScene']
        for _ in range(100000):
            cpu.step()
            if cpu.pc == 0xfff:
                break
        assert cpu.pc == 0xfff and cpu.sp == 255
        assert get('sceneSlot') == slot and bytes(ram[screen:end]) == expected, (world, left, top, ticks)
        assert bytes(ram[0x54800:0x54800+64*base]) == guard[:64*base]
        assert bytes(ram[0x54800+64*slot:0x55a00]) == guard[64*slot:]
        for (u,v), pixels in painted.items():
            pos = screen+192*(v-top)+90+2*(u-left)
            origin = ram.word(pos)*64
            assert bytes(ram[origin:origin+64]) == pixels, (world, u,v,ticks)
        assert bytes(ram[0x40000:0x40040]) == under
        checks += 1

    # Interleave street and trail calls to expose stale banks and clock state.
    for world, bank, count, frames, base in ((3,'LIGHTS',18,240,0), (1,'MOTES',32,224,20),
                                             (4,'POLLEN',24,224,61), (2,'BREEZE',25,144,20)):
        game.reset()
        game.set('timer', 97)
        cpu.a = world
        game.call('startWorld')
        data = files[bank]
        assert get('lifeSeed') == 97 and game.word('lifeClock') == 0
        assert bytes(ram[0x8000:0x8278]) == data[:632]
        assert bytes(ram[0x8278:0x8410]) == untouched
        assert get('sceneLast') == 57+count and get('sceneBase') == base
        source = city8d if world in (2,3) else nature8d
        sites = list(source.sites(world))
        assert len(sites) == count
        starts, next_frame = {}, 0
        for i, (name, x, y, draw, length, rate, delay) in enumerate(sites, 58):
            if name not in starts:
                starts[name] = next_frame
                for t in range(length):
                    expected = Image.new('L', (256, 320))
                    draw(ImageDraw.Draw(expected), t)
                    pose = unpack_pose(data, next_frame)
                    assert pose.tobytes() == expected.tobytes(), (name,t)
                    next_frame += 1
            assert get('sceneX',i)+256*get('sceneHigh',i) == x//8
            assert get('sceneY',i) == y//8 and get('sceneFirst',i) == starts[name]
            assert get('sceneRate',i) == rate and get('sceneMask',i) == length-1
            assert get('sceneDelay',i) & 127 == delay
            left, top = min(472, max(0, x//8-18)), min(71, max(0, y//8-12))
            for ticks in (0, 255, 256, 514, 1293, 18421):
                view(left, top, ticks)
            # Clip both sides, including sites crossing the division at x=2048.
            view(max(0,x//8-40), top, 73)
            view(min(472,x//8+1), top, 173)
        assert next_frame == frames
        print(bank, count, 'positions,', frames, 'poses match the pixel sources', flush=True)
    print(checks, 'assembled views, clipping, priority, clocks, platform and cache guards OK')


if __name__ == '__main__':
    verify()
