"""Windows Xemu Stage 2e smoke test. Run in build/ after tools/build.py.

Uses an isolated Xemu instance, a disposable SD image and unmodified D81.
The optional input passes send SDL keypad events only to that child window.
No monitor port, special test opcodes or changes to the game are required.
"""
import argparse
import ctypes
from ctypes import wintypes
import os
from pathlib import Path
import shutil
import subprocess
import struct
import tempfile
import time

from PIL import Image

from verify_loader import SLOTS, assets, symbols


def copy_sd(src, dst):
    # Skip empty chunks of a preconfigured Xemu card. Never mount the live one.
    import msvcrt
    with src.open('rb') as source, dst.open('xb') as copy:
        handle = ctypes.c_void_p(msvcrt.get_osfhandle(copy.fileno()))
        count = wintypes.DWORD()
        ctypes.windll.kernel32.DeviceIoControl(
            handle, 0x900c4, None, 0, None, 0, ctypes.byref(count), None)  # FSCTL_SET_SPARSE
        zero = bytes(1024 * 1024)
        while chunk := source.read(len(zero)):
            if chunk == zero:
                copy.seek(len(chunk), 1)
            else:
                copy.write(chunk)
        copy.truncate()


def game_window(proc):
    user = ctypes.windll.user32
    windows = []

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def collect(hwnd, _):
        pid = wintypes.DWORD()
        user.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        if pid.value == proc.pid:
            name = ctypes.create_unicode_buffer(256)
            user.GetClassNameW(hwnd, name, len(name))
            if name.value == 'SDL_app':
                windows.append(hwnd)
        return True

    user.EnumWindows(collect, 0)
    if len(windows) != 1 or proc.poll() is not None:
        raise RuntimeError('No unique Xemu SDL window, see xemu.log')
    return windows[0]


def play(hwnd, mode):
    def key(number, scan, up=False):
        msg = 0x101 if up else 0x100
        flags = 1 | (scan << 16) | (0xc0000000 if up else 0)
        if not ctypes.windll.user32.PostMessageW(hwnd, msg, 0x60 + number, flags):
            raise RuntimeError('Could not send keypad input to Xemu')

    key(5, 0x4c)
    time.sleep(.15)
    key(5, 0x4c, True)
    key(6, 0x4d)
    if mode in ('climb', 'summit', 'fall', 'vertical'):
        # Run along the awnings to the roof. Jump again to hit the top
        # limit, either straight up or while still walking right.
        start = time.monotonic()
        frames = {'climb': 117, 'summit': 135, 'fall': 152, 'vertical': 135}
        jumps = (16, 58, 98, 124)
        for t in range(frames[mode]+1):
            time.sleep(max(0, start + t/50 - time.monotonic()))
            if t == 116 and mode == 'vertical':
                key(6, 0x4d, True)
            if t in jumps:
                key(8, 0x48)
            elif t-5 in jumps:
                key(8, 0x48, True)
        return
    if mode in ('finish', 'restart'):
        # PAL route, one attack edge every eight frames. Stop pulsing fire
        # before the door so it cannot start a second game after victory.
        start = time.monotonic()
        jumps = [98, 222, 406, 554, 746, 866, 1046, 1198]
        for frame in range(1240):
            time.sleep(max(0, start + frame/50 - time.monotonic()))
            if frame % 4 == 0:
                key(5, 0x4c, bool(frame % 8))
            if frame in jumps:
                key(8, 0x48)
            elif frame-5 in jumps:
                key(8, 0x48, True)
        time.sleep(1.0)
        key(6, 0x4d, True)
        if mode == 'restart':
            key(5, 0x4c)
            time.sleep(.15)
            key(5, 0x4c, True)
            time.sleep(.5)
        return
    if mode in ('scroll', 'reverse', 'turn'):
        # Keep swatting while crossing right, then optionally come back.
        for _ in range(20):
            key(5, 0x4c)
            time.sleep(.10)
            key(5, 0x4c, True)
            time.sleep(.10)
        if mode == 'turn':
            # Repeatedly replace ring columns on the same stretch.
            for _ in range(4):
                key(6, 0x4d, True)
                key(4, 0x4b)
                time.sleep(.48)
                key(4, 0x4b, True)
                key(6, 0x4d)
                time.sleep(.48)
            key(6, 0x4d, True)
            time.sleep(.2)
        if mode == 'reverse':
            key(6, 0x4d, True)
            key(4, 0x4b)
            time.sleep(1.7)
        return
    time.sleep(.32)
    key(8, 0x48)
    time.sleep(.12)
    key(8, 0x48, True)
    key(6, 0x4d, True)
    time.sleep(.06)


def run(args, temp):
    exe = temp / 'xmega65.exe'
    shutil.copyfile(args.xemu, exe)
    shutil.copyfile(args.xemu.with_name('SDL2.dll'), temp / 'SDL2.dll')
    prefs = temp / 'mega65'
    prefs.mkdir()
    (prefs / 'prefdir-is-here.txt').touch()
    # Xemu displays a modal warning when the EEPROM file is missing.
    shutil.copyfile(args.sd.with_name('i2c.bin'), prefs / 'i2c.bin')
    copy_sd(args.sd, temp / 'card.img')
    shutil.copyfile('CATWALK65.D81', temp / 'play.d81')
    cmd = [str(exe), '-skipconfigfile', '-nosound', '-besure', '-fastboot',
           '-sdimg', str(temp / 'card.img'), '-rom', str(args.rom.resolve()), '-8', str(temp / 'play.d81'),
           '-autoload', '-joyport', '2', '-winpos', '12000,12000',
           '-screenshot', str(temp / 'shot.png'), '-dumpmem', str(temp / 'ram.bin')]
    info = subprocess.STARTUPINFO()
    info.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    info.wShowWindow = subprocess.SW_HIDE
    env = dict(os.environ, XEMU_PREF_DIR=str(prefs), SDL_AUDIODRIVER='dummy',
               SDL_RENDER_DRIVER='software')
    with open('xemu.log', 'wb') as log:
        proc = subprocess.Popen(cmd, cwd=temp, env=env, stdout=log, stderr=log,
                                startupinfo=info, creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            time.sleep(args.wait)
            hwnd = game_window(proc)
            if args.mode != 'title':
                play(hwnd, args.mode)
            ctypes.windll.user32.PostMessageW(hwnd, 0x10, 0, 0)  # WM_CLOSE, flush screenshot and RAM
            if proc.wait(timeout=10) != 0:
                raise RuntimeError('Xemu did not shut down cleanly')
        finally:
            if proc.poll() is None:
                proc.terminate()
                proc.wait()
    shutil.copyfile(temp / 'shot.png', f'xemu-{args.mode}.png')
    return (temp / 'ram.bin').read_bytes()


def check_picture(mode, ram, files, camera, top):
    # PAL screenshot has a doubled 320x200 field at (80,88). Sample the
    # first physical pixel in each pair. The VIC drops red bit zero here.
    image = Image.open(f'xemu-{mode}.png').convert('RGB')
    palette = Path('gen/palette.bin').read_bytes()
    colors = [tuple(v % 16*16 + v//16 for v in palette[i::32]) for i in range(32)]
    gfx = files['L1GFX']

    def matches(row, left, y0):
        for y in range(row*8, row*8+8):
            v = y + y0
            for x in range(320):
                if row and 120 <= x < 200 and mode in ('vertical', 'summit'):
                    continue
                u = x + left
                if row:
                    word = struct.unpack_from('<H', files['L1MAP'], v//8*640 + 2*(u//8))[0]
                else:
                    word = struct.unpack_from('<H', ram, 0x4008 + 2*(x//8))[0]
                offset = (word-(0x1000 if row else 0x1600))*64 + (v % 8)*8 + u % 8
                rgb = image.getpixel((80+2*x, 88+2*y))
                if any(abs(a-b) > 1 for a, b in zip(rgb, colors[gfx[offset]])):
                    return False
        return True

    assert matches(0, 0, 0), 'HUD shifted or corrupted'
    # The screenshot can precede the exit dump by one game tick. Exclude
    # the middle columns on a high jump, where Ami overlaps the skyline.
    for y0 in (top, *(top+d for n in range(1, 7) for d in (-n, n))):
        if not 0 <= y0 <= 64:
            continue
        for left in (camera, camera-2, camera+2, camera-1, camera+1):
            if 0 <= left <= 2240 and all(matches(row, left, y0) for row in range(1, 8)):
                print('Fixed HUD and skyline match at', left, y0)
                if (left, y0) == (camera, top):
                    # Also check every visible static pixel, including the
                    # bottom strip, against its actual FCM tile in chip RAM.
                    # Animated actor blocks can change before the exit dump.
                    for y in range(8, 200):
                        v = y + top % 8
                        for x in range(320):
                            u = x + camera % 8
                            cell = 0x4006 + 180*(v//8) + 2*(u//8)
                            glyph = struct.unpack_from('<H', ram, cell)[0]
                            if glyph < 0x1000:
                                continue
                            pixel = ram[64*glyph + 8*(v % 8) + u % 8]
                            rgb = image.getpixel((80+2*x, 88+2*y))
                            assert all(abs(a-b) <= 1 for a, b in zip(rgb, colors[pixel])), (x, y)
                    print('Full static playfield matches chip RAM')
                return
    raise AssertionError('Visible street does not match the map')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('xemu', 'rom', 'sd'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--wait', type=float, default=25, help='seconds for boot and disk load')
    modes = parser.add_mutually_exclusive_group()
    parser.set_defaults(mode='title')
    for mode in ('play', 'scroll', 'reverse', 'turn', 'climb', 'summit', 'vertical', 'fall', 'finish', 'restart'):
        modes.add_argument('--'+mode, dest='mode', action='store_const', const=mode)
    args = parser.parse_args()
    if os.name != 'nt' or not __debug__:
        parser.error('Run with Windows Python and enabled assertions')
    if args.rom.stat().st_size != 131072:
        parser.error('Expected a 128 KiB MEGA65 ROM')
    files = assets()
    labels = symbols()
    with tempfile.TemporaryDirectory(dir=Path.cwd()) as temp:
        ram = run(args, Path(temp))
    for name, (_, chip, _) in SLOTS.items():
        if chip is not None:
            assert ram[chip:chip+len(files[name])] == files[name], name + ' differs in Xemu RAM'
    get = lambda name: ram[labels[name]]
    camera = struct.unpack_from('<H', ram, labels['camera'])[0]
    top = get('cameraY')
    print(args.mode, 'camera', camera, top, 'feet', get('feet'), 'room', get('room'), 'x', get('rx'), 'hp', get('hp'))
    expected_state = {'title': 0, 'finish': 2}.get(args.mode, 1)
    assert get('state') == expected_state, f"Unexpected state {get('state')}"
    if args.mode == 'finish':
        assert get('room') == 7 and camera == 2240 and get('hp') > 0
    assert 0 <= camera <= 2240 and 0 <= top <= 64
    first = max(0, min(272, camera//8 - 3))
    loads = struct.unpack_from('<H', ram, labels['columnLoads'])[0]
    tiles = struct.unpack_from('<H', ram, labels['tileLoads'])[0]
    print('First column', first, 'column fills', loads, 'tile transfers', tiles)
    if args.mode in ('reverse', 'turn'):
        assert loads > 48+first, 'No refills on reversal'
    elif args.mode == 'restart':
        assert first == camera == get('rx') == get('room') == 0 and top == 64
        assert loads == 320+48 and get('hp') == 3 and get('score') == 0
    else:
        assert loads == 48+first
    assert 1536 <= tiles <= loads*32
    gfx = files['L1GFX']
    assert ram[0x58000:0x58800] == gfx[:2048]
    assert ram[0x58800:0x58a80] == gfx[-640:]
    for col in range(first, first+48):
        ring = col % 48
        assert struct.unpack_from('<H', ram, 0xa300+2*ring)[0] == col, ('owner', col)
        for y in range(32):
            idx = ring*32 + y
            logical = struct.unpack_from('<H', files['L1MAP'], (y+1)*640 + 2*col)[0]
            assert struct.unpack_from('<H', ram, 0x9700+2*idx)[0] == logical, ('tag', col, y)
            src = (logical-0x1000)*64
            dst = 0x40000 + idx*64
            assert ram[dst:dst+64] == gfx[src:src+64], ('pixels', col, y)
    count = 40 if camera == 2240 else 41
    static = range(0x1000, 0x162a)
    for addr in (0x4006, 0x4114):
        token = 0x1000 | ((top & 7) << 13) | (camera & 7)
        assert struct.unpack_from('<H', ram, addr)[0] == token, 'HUD fine offset'
    assert get('hudMask') == 0x98 and ram[labels['hudMask']+1] == (1 << (top & 7))-1
    assert all(ram[0x4116+i] == ram[0x4008+i]+1 for i in range(0, 80, 2))
    for row in range(1, 25 if top == 64 else 26):
        expected = b''.join(struct.pack('<H', 0x1000 + ((camera//8+x) % 48)*32 + row+top//8-1)
                            for x in range(count))
        page = 0x5506+row*180
        assert ram[page:page+2*count] == expected, f'Incorrect cached row {row}'
        screen = 0x4006+row*180
        words = struct.unpack_from('<41H', ram, screen)
        assert all(t in static or 0x1b0 <= t < 0x200 for t in words), f'Bad glyph in row {row}'
        if row < (2 if args.mode in ('vertical', 'summit') else 8):
            assert ram[screen:screen+2*count] == expected, 'Incorrect skyline'
    if args.mode == 'play':
        assert get('rx') > 0 and get('feet') < 240 and not get('grounded'), 'Jump not captured'
    if args.mode == 'scroll':
        assert get('room') >= 1 and camera > 160, 'No right crossing'
    if args.mode == 'reverse':
        assert get('room') == 0 and camera > 0 and get('face') == 5, 'No return crossing'
    if args.mode == 'climb':
        assert get('feet') == 112 and get('grounded') and 0 < top < 64 and top % 8
    if args.mode in ('vertical', 'summit'):
        assert top == 0 and get('feet') < 65 and not get('grounded')
        assert bool(get('keys') & 8) == (args.mode == 'summit')
    if args.mode == 'fall':
        assert 0 < top < 64 and get('vy') > 0 and get('keys') & 8
    check_picture(args.mode, ram, files, camera, top)
    print('Xemu OK: all cache slots, pinned glyphs, poses, screen, camera and input')


if __name__ == '__main__':
    main()
