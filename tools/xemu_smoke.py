"""Windows Xemu Stage 2h1 smoke test. Run in build/ after tools/build.py.

Uses an isolated Xemu instance, a disposable SD image and unmodified D81.
The optional input passes send keyboard events only to that child window.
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
from verify_pace import view

STRIDE = 192
SCREEN = 0x4000
PAGE = 0x5600
HUD_WRAP = SCREEN + STRIDE
STREET = SCREEN + 45*2
AMI = SCREEN + 89*2
ORIGIN = 7  # The VIC starts seven logical pixels before the left border.
BLANK = 0x16a3  # Unused 64-byte block in the backdrop directory.
POSES = 84
# Route timings count game ticks. Boot, key holds outside play and BASIC
# still use wall-clock seconds independently of the gameplay rate.
GAME_HZ = 40
# A screenshot and the final RAM dump can be a frame apart. Ami moves
# two world pixels per tick and the camera can move four in the other direction.
MAX_PAN = 4
MAX_SHIFT = MAX_PAN + 2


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


def send_key(hwnd, vk, scan, up=False):
    msg = 0x101 if up else 0x100
    flags = 1 | (scan << 16) | (0xc0000000 if up else 0)
    if not ctypes.windll.user32.PostMessageW(hwnd, msg, vk, flags):
        raise RuntimeError('Could not send keyboard input to Xemu')


def exit_game(hwnd, rerun):
    # Hold X across several frames. An X leaking into the command line
    # would cause a BASIC syntax error instead of PRINT or RUN.
    send_key(hwnd, ord('X'), 0x2d)
    time.sleep(.25)
    send_key(hwnd, ord('X'), 0x2d, True)
    time.sleep(.75)
    scans = {'P': 0x19, 'R': 0x13, 'I': 0x17, 'N': 0x31, 'T': 0x14,
             'U': 0x16, ' ': 0x39, '\r': 0x1c, **{str(i): i+1 for i in range(1, 6)}}
    for ch in ('RUN\r' if rerun else 'PRINT 12345\r'):
        send_key(hwnd, ord(ch), scans[ch])
        time.sleep(.09)
        send_key(hwnd, ord(ch), scans[ch], True)
        time.sleep(.07)


def play(hwnd, mode):
    def key(number, scan, up=False):
        send_key(hwnd, 0x60 + number, scan, up)

    def swat(cycles):
        for _ in range(cycles):
            key(5, 0x4c)
            time.sleep(5/GAME_HZ)
            key(5, 0x4c, True)
            time.sleep(5/GAME_HZ)

    key(5, 0x4c)
    time.sleep(.15)
    key(5, 0x4c, True)
    key(6, 0x4d)
    if mode in ('climb', 'summit', 'fall', 'vertical'):
        # Run along the awnings to the roof. Jump again to hit the top
        # limit, either straight up or while still walking right.
        start = time.monotonic()
        ticks = {'climb': 117, 'summit': 135, 'fall': 152, 'vertical': 135}
        jumps = (16, 58, 98, 124)
        for t in range(ticks[mode]+1):
            time.sleep(max(0, start + t/GAME_HZ - time.monotonic()))
            if t == 116 and mode == 'vertical':
                key(6, 0x4d, True)
            if t in jumps:
                key(8, 0x48)
            elif t-5 in jumps:
                key(8, 0x48, True)
        return
    if mode == 'exit-loss':
        # Keep walking into hazards without jumping or attacking.
        time.sleep(700/GAME_HZ)
        key(6, 0x4d, True)
        return
    if mode in ('finish', 'restart', 'exit-win', 'bin', 'bin-jump'):
        # PAL route, one attack edge every eight ticks. Stop pulsing fire
        # before the door so it cannot start a second game after victory.
        start = time.monotonic()
        stop_at_bin = mode in ('bin', 'bin-jump')
        # Walk through the third puddle in both bin tests. Jumping there
        # can put Ami on the awning and let her drop onto the bin from it.
        jumps = (98, 222) if stop_at_bin else (98, 222, 406, 443, 554, 746, 866, 923, 1046, 1198)
        for t in range(480 if stop_at_bin else 1240):
            time.sleep(max(0, start + t/GAME_HZ - time.monotonic()))
            if t % 4 == 0:
                key(5, 0x4c, bool(t % 8))
            if t in jumps:
                key(8, 0x48)
            elif t-5 in jumps:
                key(8, 0x48, True)
        if stop_at_bin:
            # Push into the solid side first, then jump from rest and
            # release right above the lid. Let the paw animation settle.
            if mode == 'bin-jump':
                key(8, 0x48)
                time.sleep(5/GAME_HZ)
                key(8, 0x48, True)
                time.sleep(8/GAME_HZ)
            key(6, 0x4d, True)
            time.sleep(30/GAME_HZ)
            return
        time.sleep(50/GAME_HZ)
        key(6, 0x4d, True)
        if mode == 'restart':
            key(5, 0x4c)
            time.sleep(.15)
            key(5, 0x4c, True)
            time.sleep(.5)
        return
    if mode == 'settle':
        # Reverse by about 20 pixels, inside the camera's quiet zone.
        # Release and wait long enough to expose any automatic recentering.
        swat(16)
        key(6, 0x4d, True)
        key(4, 0x4b)
        time.sleep(10/GAME_HZ)
        key(4, 0x4b, True)
        time.sleep(24/GAME_HZ)
        return
    if mode in ('scroll', 'reverse', 'turn'):
        # Keep swatting while crossing right, then optionally come back.
        swat(20)
        if mode == 'turn':
            # Cross both thresholds on each pass through the same dry
            # stretch. Keep swatting to avoid the second street's patrol.
            for _ in range(4):
                key(6, 0x4d, True)
                key(4, 0x4b)
                swat(6)
                key(4, 0x4b, True)
                key(6, 0x4d)
                swat(6)
            key(6, 0x4d, True)
            time.sleep(10/GAME_HZ)
        if mode == 'reverse':
            key(6, 0x4d, True)
            key(4, 0x4b)
            time.sleep(85/GAME_HZ)
        return
    time.sleep(16/GAME_HZ)
    key(8, 0x48)
    time.sleep(6/GAME_HZ)
    key(8, 0x48, True)
    key(6, 0x4d, True)
    time.sleep(3/GAME_HZ)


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
            if args.mode not in ('title', 'exit-title'):
                play(hwnd, args.mode)
            if args.mode.startswith('exit-') or args.mode == 'rerun':
                exit_game(hwnd, args.mode == 'rerun')
                time.sleep(args.wait if args.mode == 'rerun' else .75)
            ctypes.windll.user32.PostMessageW(hwnd, 0x10, 0, 0)  # WM_CLOSE, flush screenshot and RAM
            if proc.wait(timeout=10) != 0:
                raise RuntimeError('Xemu did not shut down cleanly')
        finally:
            if proc.poll() is None:
                proc.terminate()
                proc.wait()
    shutil.copyfile(temp / 'shot.png', f'xemu-{args.mode}.png')
    return (temp / 'ram.bin').read_bytes()


def check_basic(ram, labels, mode):
    state = {'exit-title': 0, 'exit-play': 1, 'exit-win': 2, 'exit-loss': 3}[mode]
    assert ram[labels['state']] == state, 'Unexpected game state before X'
    if mode == 'exit-play':
        assert struct.unpack_from('<H', ram, labels['worldX'])[0] > 0, 'Joystick input did not start play'
    # Derive the original BASIC screen address and format from the saved
    # VIC-IV state. Require the echo, a separate result and a fresh READY.
    def vic(reg):
        offset = ram.index(reg, labels['exitVicOffsets'], labels['system_save'])
        return ram[labels['savedVic'] + offset - labels['exitVicOffsets']]

    start = vic(0x60) | (vic(0x61) << 8) | (vic(0x62) << 16)
    step = 1 + (vic(0x54) & 1)
    screen = bytes(c & 127 for c in ram[start:start + 80*25*step:step])
    command = bytes(ord(c) & 63 for c in 'PRINT 12345')
    ready = bytes(ord(c) & 63 for c in 'READY.')
    assert command in screen, f'BASIC command missing at ${start:x}'
    result = screen.split(command, 1)[1]
    assert b'12345' in result and ready in result.split(b'12345', 1)[1], 'No BASIC answer'
    print('Xemu OK: X exited to BASIC, PRINT 12345 returned 12345 and READY.')


def ami_lookup(strips, frames):
    # Derive the glyphs for each pose independently of the assembled
    # lookup tables. A shared column has one guard and three FCM glyphs.
    assert len(frames) == POSES*768
    assert len(strips) % 256 == 64 and strips[-64:] == bytes(64)
    glyphs = {}
    for offset in range(0, len(strips)-64, 256):
        assert strips[offset:offset+64] == bytes(64), ('Ami guard', offset)
        column = strips[offset+64:offset+256]
        assert column not in glyphs, ('Repeated Ami strip', offset)
        glyphs[column] = 0x481 + offset//64
    poses = {}
    for i in range(POSES):
        frame = frames[i*768:(i+1)*768]
        words = tuple(glyphs[b''.join(frame[j:j+8] for j in range(x, 768, 32))]
                      for x in range(0, 32, 8))
        assert words not in poses, ('Repeated Ami pose', i, poses.get(words))
        poses[words] = i
    return poses


def check_rrb(ram, get, camera, top, feet, world_x, dx, poses):
    # The street and Ami use the same fine X. The sky has its own token.
    x = max(0, world_x + dx - 4 - (camera & ~7)) - camera % 8
    y = feet - 24 - (top & ~7)
    assert 0 <= x < 320 and 8 <= y < 184, ('Ami outside the playfield', x, y)
    token = 0x1000 | ((y & 7) << 13) | (x + ORIGIN)
    pose = None
    for row in range(1, 26):
        goto, *glyphs = struct.unpack_from('<5H', ram, AMI+row*STRIDE)
        relative = row - y//8
        assert struct.unpack_from('<2H', ram, AMI+row*STRIDE+10) == (0x113f, BLANK)
        if get('hurt') & 4 or not 0 <= relative < 4:
            assert goto == 0x113f and glyphs == [BLANK]*4, ('stale Ami row', row, hex(goto))
            continue
        assert goto == token, ('Ami GOTOX', row, hex(goto), hex(token))
        if relative == 0:
            first = tuple(glyphs)
            assert first in poses, ('Unknown Ami strips', first)
            pose = poses[first]
        assert glyphs == [word + relative for word in first], row
    return x, y - top % 8, pose


def check_ami_pixels(image, colors, frames, ami, blinking):
    # A screenshot can predate the final RAM dump. Match the silhouette
    # and every coloured pixel against a single complete pose, even in
    # motion. Ami has a dedicated palette. Xemu drops red bit zero.
    palette = [(r & 254, g, b) for r, g, b in colors]
    ink = {color: i for i, color in enumerate(palette) if i >= 32}
    assert len(ink) == 16 and set(ink).isdisjoint(palette[:32])
    pixels = [(x, y, ink[c]) for y in range(200) for x in range(320)
              if (c := image.getpixel((80+2*x, 88+2*y))) in ink]
    if blinking and not pixels:
        return
    assert pixels, 'No RRB pixels in screenshot'
    for i in range(POSES):
        frame = frames[i*768:(i+1)*768]
        wanted = [(j % 32, j // 32, c) for j, c in enumerate(frame) if c]
        dx, dy = pixels[0][0]-wanted[0][0], pixels[0][1]-wanted[0][1]
        if abs(dx-ami[0]) <= MAX_SHIFT and abs(dy-ami[1]) <= 21:
            if pixels == [(x+dx, y+dy, c) for x, y, c in wanted]:
                print('Complete RRB pose', i, 'at', dx, dy)
                return
    raise AssertionError('Ami has missing, shifted or stale pixels')


def check_picture(mode, ram, files, camera, top, ami, blinking, frames):
    # PAL screenshot has a doubled 320x200 field at (80,88). Sample the
    # first physical pixel in each pair. The VIC drops red bit zero here.
    image = Image.open(f'xemu-{mode}.png').convert('RGB')
    palette = Path('gen/palette.bin').read_bytes()
    colors = [tuple(v % 16*16 + v//16 for v in palette[i::48]) for i in range(48)]
    gfx = files['L1GFX']
    check_ami_pixels(image, colors, frames, ami, blinking)
    border = image.getpixel((0, 0))
    assert all(image.getpixel((719, y)) == border for y in range(88, 488)), 'Right border'
    ax, ay, pose = ami
    fixed = mode in ('title', 'rerun', 'restart')
    if fixed:
        assert pose == 0, ('Expected the idle pose', pose)
        idle = frames[pose*768:(pose+1)*768]
        assert len(idle) == 768 and any(idle)

    # Resolve the original sky and skyline pixels independently of the
    # packed backdrop data. The fixed sky and the first city rows share
    # a flat colour band, so the reference has a fixed seam at y = 56.
    sky = Path('gen/sky.bin').read_bytes()
    skyline = Path('gen/skyline.bin').read_bytes()
    assert len(sky) == 320*56 and len(skyline) == 512*232

    def matches(x, y, index):
        rgb = image.getpixel((80+2*x, 88+2*y))
        return all(abs(a-b) <= 1 for a, b in zip(rgb, colors[index]))

    for y in range(8):
        for x in range(320):
            word = struct.unpack_from('<H', ram, SCREEN+2+2*(x//8))[0]
            assert word in range(0x1600, 0x163e, 2)
            assert matches(x, y, gfx[(word-0x1600)*64+y*8+x%8]), ('HUD shifted', x, y)

    def sample(left, y0):
        sky_count = city_count = front_count = 0
        # A few representative rows first reject an adjacent wrong pose.
        probes = (48, 65, 92, 113, 127)
        for y in (*probes, *(j for j in range(8, 200) if j not in probes)):
            v = y + y0 - (top & ~7)
            if v < 8 or v >= (200 if top == 64 else 208):
                continue  # Exposed strip outside the RAM frame.
            for x in range(320):
                u = x + left - (camera & ~7)
                if u < 0 or u >= (320 if camera == 2240 else 328):
                    continue
                if not fixed and ax-MAX_SHIFT <= x < ax+32+MAX_SHIFT and ay-21 <= y < ay+45:
                    continue  # Ami is independently checked above.
                overlay = 0
                if fixed and ax <= x < ax+32 and ay <= y < ay+24:
                    overlay = idle[(y-ay)*32+x-ax]
                cell = STREET + STRIDE*(v//8) + 2*(u//8)
                glyph = struct.unpack_from('<H', ram, cell)[0]
                if not overlay and glyph < 0x1000:
                    continue  # A moving rat may have advanced since the screenshot.
                index = overlay or ram[64*glyph + 8*(v % 8) + u % 8]
                if index:
                    front_count += 1
                elif y < 56:
                    index = sky[y*320+x]
                    sky_count += 1
                else:
                    index = skyline[(y+y0//2)*512 + (x+left//2) % 512]
                    city_count += 1
                if not matches(x, y, index):
                    return x, y, colors[index], image.getpixel((80+2*x, 88+2*y))
        assert min(sky_count, city_count, front_count) > 0
        print('Fixed sky, half-speed city and street verified at', left, y0,
              'pixels', sky_count, city_count, front_count)
        if fixed:
            print('RRB Ami matches native 32x24 idle artwork')

    # The RAM dump and screenshot can differ by one step. All unmasked
    # pixels must agree with the same view, including the fractional edges.
    for y0 in (top, *(top+d for n in range(1, 11) for d in (-n, n))):
        if not 0 <= y0 <= 64:
            continue
        for left in (camera, *(camera+d for n in range(1, MAX_PAN+1) for d in (-n, n))):
            if not 0 <= left <= 2240:
                continue
            mismatch = sample(left, y0)
            if mismatch is None:
                return
            if (left, y0) == (camera, top):
                first = mismatch
            if fixed:
                raise AssertionError(('Wrong static pixel', mismatch))
    raise AssertionError(('No matching parallax view, first mismatch at RAM view', first))


def check_layers(ram, backdrop, camera, top):
    # The assembly selects 41 contiguous FCM words from a 256-byte
    # row. Decode the X and Y displacement directly in screen pixels.
    for row in range(1, 26):
        addr = SCREEN + row*STRIDE
        front = struct.unpack_from('<H', ram, addr+44*2)[0]
        assert front == 0x1000 + ORIGIN - camera % 8, ('Street GOTOX', row, hex(front))
        if row == 1:
            continue  # The first row contains the wrapped HUD.
        sx, sy = (0, 0) if row < 7 else (camera//2, top//2)
        first_y = 8*row - top % 8 + sy
        tile_y, offset = divmod(first_y+7, 8)
        token = struct.unpack_from('<H', ram, addr)[0]
        want = 0x1000 | ((7-offset) << 13) | (ORIGIN - sx % 8)
        assert token == want, ('Backdrop GOTOX', row, hex(token), hex(want))
        if row == 25:
            # Last row is obscured by the pavement or the lower border.
            assert ram[addr+2:addr+84] == struct.pack('<41H', *([BLANK]*41))
            continue
        source = (tile_y-2)*256 + 2*((sx//8) % 64)
        assert 0 <= source and source+82 <= 0x1b00
        assert ram[addr+2:addr+84] == backdrop[source:source+82], ('Backdrop words', row)


def check_collision(data, x, feet, grounded):
    # Test the simulation position, not the interpolated RRB position.
    # Each 16x16 byte contains four 8x8 quadrants, left to right then down.
    def surface(u, v):
        assert 0 <= u < 2560 and 0 <= v < 264
        cell = data[(v//16)*160 + u//16]
        shift = 2*((u//8) % 2 + 2*((v//8) % 2))
        return (cell >> shift) & 3

    for row in range((feet-24)//8, (feet-1)//8+1):
        for col in range(x//8, (x+23)//8+1):
            assert surface(8*col, 8*row) != 2, ('Inside solid tile', col, row)
    if grounded:
        assert feet % 8 == 0
        assert (surface(x+12, feet) in (1, 2, 3) or surface(x, feet) == 2 or
                surface(x+23, feet) == 2), ('No supporting tile', x, feet)


def check_balcony(ram, labels):
    # In the first street, the second rat patrols the awning 32 pixels
    # above ground. Check its actual screen location and buffer selection.
    x = ram[labels['rats']+1] + 256*ram[labels['ratHi']+1]
    assert 248 <= x <= 272
    start = STREET + (208-24-64)//8*STRIDE + 2*(x//8)
    for row in range(4):
        actual = struct.unpack_from('<4H', ram, start+row*STRIDE)
        first = 0x1c0+4*row
        assert actual == tuple(range(first, first+4)), ('Balcony rat', x, row, actual)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('xemu', 'rom', 'sd'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--wait', type=float, default=32, help='seconds for boot and disk load')
    modes = parser.add_mutually_exclusive_group()
    parser.set_defaults(mode='title')
    for mode in ('play', 'scroll', 'reverse', 'turn', 'settle', 'climb', 'summit', 'vertical', 'fall',
                 'bin', 'bin-jump', 'finish', 'restart', 'exit-title', 'exit-play',
                 'exit-win', 'exit-loss', 'rerun'):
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
    if args.mode.startswith('exit-'):
        check_basic(ram, labels, args.mode)
        return
    get = lambda name: ram[labels[name]]
    word = lambda name: struct.unpack_from('<H', ram, labels[name])[0]
    camera, top, feet, dx = view(get, word)
    world_x = word('worldX')
    centre = world_x + dx + 12 - camera
    print(args.mode, 'camera', camera, top, 'world', world_x, word('feet'),
          'room', get('room'), 'centre', centre, 'pan', get('pan'), 'hp', get('hp'),
          'face', get('face'), 'keys', get('keys'), 'grounded', get('grounded'))
    assert 0 <= world_x <= 2512 and world_x % 2 == 0 and get('room') == world_x//320
    check_collision(files['L1COL'], world_x, word('feet'), get('grounded'))
    assert get('pan') in (0, 1, 255)
    expected_state = {'title': 0, 'rerun': 0, 'finish': 2}.get(args.mode, 1)
    assert get('state') == expected_state, f"Unexpected state {get('state')}"
    if args.mode == 'finish':
        assert world_x == 2512 and get('room') == 7 and camera == 2240 and get('hp') > 0
    if args.mode in ('title', 'rerun'):
        assert camera == get('room') == world_x == 0 and top == 64
        assert get('hp') == 3 and get('score') == 0 and word('feet') == 240
        check_balcony(ram, labels)
    assert 0 <= camera <= 2240 and 0 <= top <= 64
    first = max(0, min(272, camera//8 - 3))
    loads = struct.unpack_from('<H', ram, labels['columnLoads'])[0]
    tiles = struct.unpack_from('<H', ram, labels['tileLoads'])[0]
    print('First column', first, 'column fills', loads, 'tile transfers', tiles)
    if args.mode in ('reverse', 'turn'):
        assert loads > 48+first, 'No refills on reversal'
    elif args.mode == 'restart':
        assert first == camera == world_x == get('room') == 0 and top == 64
        assert loads == 320+48 and get('hp') == 3 and get('score') == 0
    else:
        assert loads == 48+first
    assert 1536 <= tiles <= loads*32
    gfx = files['L1GFX']
    assert ram[0x58000:0x58f80] == gfx[:62*64]
    assert ram[0x58f80:0x59000] == gfx[-128:]
    assert ram[64*BLANK:64*(BLANK+1)] == bytes(64)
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
    for addr in (SCREEN, HUD_WRAP):
        token = 0x1000 | ((top & 7) << 13) | ORIGIN
        assert struct.unpack_from('<H', ram, addr)[0] == token, 'HUD fine offset'
    # Each text glyph is followed by solid sky. After reading the tail
    # of the preceding glyph the VIC must paint over the entire old row.
    for col in range(40):
        text = struct.unpack_from('<H', ram, SCREEN+2+2*col)[0]
        tail = struct.unpack_from('<H', ram, HUD_WRAP+2+2*col)[0]
        assert text in range(0x1600, 0x163e, 2) and tail == text+1
        assert ram[64*tail:64*(tail+1)] == bytes([1])*64
    check_layers(ram, files['L1BACK'], camera, top)
    for row in range(1, 25 if top == 64 else 26):
        expected = b''.join(struct.pack('<H', 0x1000 + ((camera//8+x) % 48)*32 + row+top//8-1)
                            for x in range(count))
        page = PAGE+45*2+row*STRIDE
        assert ram[page:page+2*count] == expected, f'Incorrect cached row {row}'
        screen = STREET+row*STRIDE
        words = struct.unpack_from(f'<{count}H', ram, screen)
        for col, glyph in enumerate(words):
            if row >= 8 and (0x1b0 <= glyph < 0x1f0 or glyph in (0x163e, 0x163f)):
                continue  # Overlay slots occur only in the lower rows.
            assert glyph == struct.unpack_from('<H', expected, col*2)[0], ('Street tile', col, row)
    if args.mode == 'play':
        assert world_x > 0 and word('feet') < 240 and not get('grounded'), 'Jump not captured'
        assert camera == 0 and top == 64, 'Street jump moved the camera'
    if args.mode == 'scroll':
        assert get('room') >= 1 and camera > 160, 'No right crossing'
        assert get('pan') == 1 and abs(centre-144) <= 2, 'Right look-ahead missing'
    if args.mode == 'reverse':
        assert get('room') == 0 and camera > 0 and get('face') == 5, 'No return crossing'
        assert get('pan') == 255 and abs(centre-176) <= 2, 'Left look-ahead missing'
    # Only the five digital port bits come from our keypad script.
    # Xemu with sound disabled can hold the POTX (fire 2) bit high.
    digital = get('keys') & 31
    if args.mode in ('bin', 'bin-jump'):
        assert get('room') == 2 and get('grounded') and not digital
        assert get('hp') == 2 and not get('hurt'), 'Expected one puddle hit and recovery'
        assert world_x == word('prevX') and get('pan') == 0
        if args.mode == 'bin':
            assert world_x == 896 and word('feet') == 240, 'Bin side did not stop Ami'
        else:
            assert 920 <= world_x+12 < 944 and word('feet') == 216, 'Missed bin lid'
    if args.mode == 'turn':
        assert get('face') == 0 and not digital and get('pan') == 0
        assert abs(centre-144) <= 2, 'Repeated turns lost the right look-ahead'
    if args.mode == 'settle':
        assert get('face') == 5 and not digital and get('grounded')
        assert get('pan') == 0 and 116 <= centre <= 132, 'Camera drifted after short turn'
        assert camera > 0 and top == 64 and world_x == word('prevX')
    if args.mode == 'climb':
        assert word('feet') == 112 and get('grounded') and 0 < top < 64 and top % 8
    if args.mode in ('vertical', 'summit'):
        assert top == 0 and word('feet') < 65 and not get('grounded')
        assert bool(get('keys') & 8) == (args.mode == 'summit')
    if args.mode == 'fall':
        assert 0 < top < 64 and get('vy') > 0 and get('keys') & 8
    frames = Path('gen/ami_frames.bin').read_bytes()
    poses = ami_lookup(files['AMIRRB'], frames)
    ami = check_rrb(ram, get, camera, top, feet, world_x, dx, poses)
    check_picture(args.mode, ram, files, camera, top, ami, get('hurt') > 0, frames)
    print('Xemu OK: parallax, collision map, cache slots, pinned glyphs, poses, screen, camera and input')


if __name__ == '__main__':
    main()
