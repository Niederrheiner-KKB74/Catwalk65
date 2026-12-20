"""Windows Xemu Stage 4d smoke test. Run in build/ after tools/build.py.

--loading2, --loading1 and --auto-loading stop while the disk is active.
--title2 selects the second level. --level2 starts it and presses 1 in play.
--level-back switches to 2 and back to 1. --collect2 plays three jumps in 2.
--stick-back repeats the round trip with the joystick. --menu2 presses M
after walking in Level 2. --loss-title returns to selection after three lives.
--reselect combines both returns with a 1, 2, 1, 2 sequence in one RUN.
--exit-level2 and --rerun-level2 exercise BASIC after starting level 2.
--score-finish checks the Level 1 sign. --advance walks into Level 2
with right held through loading. --campaign finishes both levels.
--carry loses a life and a heart before taking the automatic transition.
--restart enters Level 2 directly and tests the final return to title.
Allow --wait seconds per disk load.

--bad-library, --bad-patrol, --old-level, --short-level and --missing-level
alter only Xemu's temporary disk copy. All other tests use the exact D81.
Each run uses an isolated Xemu instance and a disposable SD image.
The optional input passes send keyboard events only to that child window.
No monitor port, special test opcodes or changes to the game are required.
"""
import argparse
import math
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

import d81

from verify_loader import SLOTS, assets, expand_collision, symbols
from verify_route import HALF, SECOND, route_keys
from verify_pace import awning_keys, dog_keys, trellis_keys, view, wall_keys

WIDTH, HEIGHT = 4096, 768
RIGHT, BOTTOM = WIDTH-320, HEIGHT-200
GROUND = HEIGHT-24
GOAL = WIDTH-48
SECTION = 512
CACHE_COLS = 43
PICKUP_WORDS = (0x15a0, 0x15b4, 0x15c8)  # First fish, biscuit and yarn
PICKUP_BYTES = 80*64
STRIDE = 192
SCREEN = 0x5a00
PAGE = 0x9f00
HUD_WRAP = SCREEN + STRIDE
STREET = SCREEN + 45*2
AMI = SCREEN + 89*2
ORIGIN = 7  # The VIC starts seven logical pixels before the left border.
BLANK = 0x16a3  # Unused 64-byte block in the backdrop directory.
RESIDENT_POSES = 84
FIRST_CLIMB = RESIDENT_POSES + 32
FIRST_DUCK = FIRST_CLIMB + 16
FIRST_NAP = FIRST_DUCK + 36
POSES = FIRST_NAP + 8
LEFT_SLIDE = range(92, 97)
WALL_BUFFER = 0xb700
WALL_WORDS = (0x2dd, 0x2e1, 0x2e5, 0x2e9)
# Route timings count game ticks. Boot, key holds outside play and BASIC
# still use wall-clock seconds independently of the gameplay rate.
GAME_HZ = 40
# A screenshot and the final RAM dump can be a frame apart. Ami moves
# two world pixels per tick and the camera can move four in the other direction.
MAX_PAN = 4
MAX_SHIFT = MAX_PAN + 2
EXTRA_HUD = (0x17f6, 0x17f8, 0x17fa)  # v, l, colon
LIVES_HUD = (0x17fc, 0x17fe)
HUD_ICONS = EXTRA_HUD + LIVES_HUD
# Independent FCM font order. The zero cell guards the space at $1601.
HUD_FONT = {c: 0x1600 + (2*i or 1) for i, c in enumerate(' AMIHEWGFURZST*.4!NOL012356789')}
HUD_FONT.update(zip('vl:', EXTRA_HUD))
MOON = 0x163e
MIDPOINT = WIDTH//2
NAP_STOPS = {'empty-spot': 384, 'nap-collect': 1024, 'nap-third': 640}
NAP_RESTARTS = {'checkpoint': MIDPOINT, 'nap-collect': MIDPOINT, 'nap-third': 0}
# Durations include the approach, stop, down hold, and optional restart.
NAP_ROUTES = {'nap': HALF+70, 'exit-nap': HALF+70, 'short-nap': HALF+50, 'wake': HALF+115,
              'nap-retry': 1996, 'checkpoint': 2096, 'nap-collect': 2016,
              'empty-spot': 448, 'nap-third': 1576}
LOADING = {'loading2': (2,), 'loading1': (2, 1)}
LOAD_ERRORS = {'bad-library': 'INVALID LEVEL', 'bad-patrol': 'INVALID LEVEL',
               'old-level': 'INVALID LEVEL', 'short-level': 'WRONG SIZE',
               'missing-level': 'DISK ERROR'}
LEVEL_ROUTES = {**dict.fromkeys(LOAD_ERRORS, (2,)), **LOADING, 'title2': (2,), 'level2': (2,), 'collect2': (2,), 'level-back': (2, 1),
                'stick-back': (2, 1), 'menu2': (2,), 'reselect': (2, 1, 2), 'restart': (2,),
                'exit-level2': (2,), 'rerun-level2': (2,)}
AUTO = ('advance', 'campaign', 'carry', 'auto-loading')
RERUN = ('rerun', 'rerun-level2')
TITLES = ('title', 'title2', 'level-back', 'stick-back', 'menu2', 'loss-title', 'reselect', *RERUN)
FOE_ROUTES = {'stun-crow': 266, 'stun-dog': 373, 'return-crow': 414, 'return-dog': 495}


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


def select_level(hwnd, number):
    # Number row above the letters. The keypad is joystick port 2.
    send_key(hwnd, ord(str(number)), number+1)
    time.sleep(.15)
    send_key(hwnd, ord(str(number)), number+1, True)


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


def crow_keys(t, hold):
    # Clear the rat and jump the puddle. Release fire before landing.
    if t < 152:
        return awning_keys(t, hold)
    if t < 184:
        return 8
    # Duck during the warning, sneak a few steps and wait for the return.
    return 10 if t < 198 else 2


def collect_keys(t, hold, stop=156):
    # Reach the level top of the first pier.
    jump = any(0 <= t-start < hold for start in (22, 69, 106))
    return (8 if t < stop else 0) | int(jump)


def respawn_keys(t, hold):
    # Take the two low fish and the yarn, then wait in the next puddle.
    if t < 156:
        return collect_keys(t, hold)
    if t < 416:
        return 8
    return 16 if 1160 <= t < 1166 else 0


def heal_keys(t, hold):
    # Take the first rat hit, jump to the fish, then zigzag up five
    # platforms. The high biscuit should refill the ninth heart.
    if t < 54:
        return 8
    if t < 86:
        return int(60 <= t < 60+hold)
    jump = any(0 <= t-start < hold for start in (102, 154, 200, 244))
    return (8 if t < 185 else 4 if t < 283 else 0) | int(jump)


def foe_keys(t, mode):
    # Stop clear of the dazed actor to inspect the whole halo. The
    # longer companion routes also wait for the return home.
    stop = 247 if mode.endswith('crow') else 353
    return awning_keys(t, hold=4) if t < stop else 0


def nap_keys(t, mode):
    # Jump the first four puddles and the raised flower stand. Three
    # routes collect on the first balcony before rejoining the pavement.
    if mode in ('nap', 'exit-nap', 'short-nap', 'wake'):
        if t < HALF:
            return route_keys(t)
        if t < HALF+12:
            return 0
        if mode == 'short-nap':
            return 2 if t < HALF+34 else 0
        if mode == 'wake' and t >= HALF+60:
            return 4 if t < HALF+84 else 0
        return 2
    if mode in NAP_STOPS and t < 156:
        return collect_keys(t, 5)
    elapsed = t - NAP_STOPS.get(mode, 1024)
    if elapsed < 0:
        swipe = elapsed < -12 and t % 8 < 4
        jump = any(0 <= t-start < 5 for start in (148, 404, 660, 718, 916))
        return 8 | (16 if swipe else 0) | int(jump)
    if elapsed < 8:
        return 0
    if mode == 'short-nap':
        return 2 if elapsed < 24 else 0
    if elapsed < 72:
        return 2
    if mode == 'wake':
        return 4 if elapsed < 96 else 0
    if mode == 'nap-collect':
        # Backtrack across the sector boundary after saving at the midpoint.
        return 4 if elapsed < 168 else 16 if 920 <= elapsed < 926 else 0
    if mode == 'nap-third':
        # Bare pavement at the former third basket. Retry from X=0.
        return 8 if elapsed < 104 else 16 if 848 <= elapsed < 854 else 0
    # Lose a life after the save, then retry from the midpoint.
    if elapsed < 232:
        return 8
    return 16 if mode == 'checkpoint' and 984 <= elapsed < 990 else 0


STREET_STOPS = {'door': 711, 'works': 170, 'books': 270, 'pigeons': 219, 'flowers': 598, 'bakery': 70,
                'catch': 112, 'launch': 187, 'drop': 229, 'roof': 595, 'hatch': 514,
                'garden': 777, 'tower': HALF+500, 'shop': 106,
                'miss': 155, 'shake': 121, 'pot': 155, 'sill': 285, 'reward': 333, 'biscuit': 401, 'look': 480, 'kick': 466, 'alley': 390, 'grip': 416,
                'knot': 694, 'escape': 729}


def street_keys(t, mode):
    if mode == 'pigeons':
        return route_keys(t) if t < 206 else 0
    if mode == 'miss':
        return street_keys(t, 'pot') if t < 96 else 0
    if mode == 'shake':
        mode = 'pot'
    if mode == 'door':
        # Backtrack to the previously flooded entrance after the low roof.
        if t < 576:
            return route_keys(t)
        return (4 | 16*(t % 10 < 4)) if t < 679 else 0
    if mode == 'works':
        return (8 | 16*(t % 10 < 4)) if t < 142 else 0
    if mode in ('books', 'flowers', 'bakery'):
        stop = {'books': 244, 'flowers': 576, 'bakery': 14}[mode]
        return route_keys(t) if t < stop else 0
    if mode in ('catch', 'launch', 'drop'):
        if t < 56:
            return route_keys(t)
        if t < 88:
            return 9  # hold the incoming jump diagonal to catch
        if mode == 'catch':
            return 0
        if t < 139:
            return 1
        if t < 143:
            return 0
        if t < 158:
            return 5 if t < 147 else 4
        if mode == 'drop' and 183 <= t < 198:
            return 2 | 16*(t >= 190)
        return 0
    if mode == 'roof':
        return route_keys(t) if t < 466 else 8 if t < 580 else 0
    if mode == 'hatch':
        return route_keys(t) if t < 470 else 0
    if mode == 'garden':
        if t < 654:
            return route_keys(t)
        if t < 676:
            return 5 if t < 658 else 4
        return int(686 <= t < 761)
    if mode == 'tower':
        return route_keys(t) if t < HALF+489 else 0
    if mode == 'shop':
        return route_keys(t) if t < 88 else 0
    if mode == 'look' and t >= 340:
        return 2 if t < 395 else 0
    if mode in ('sill', 'reward', 'biscuit', 'look'):
        if t < 235:
            return trellis_keys(t, False)
        if t >= 330 and mode == 'biscuit':
            return 4*int(332 <= t < 347) | 8*int(357 <= t < 376)
        left = 235 <= t < 253
        jump = 286 <= t < 291
        return 4*left | int(jump) | 8*(308 <= t < 312) | 16*(309 <= t < 315)
    stops = dict(pot=114, alley=383, grip=406, kick=455, knot=677, escape=701)
    if t >= stops[mode]:
        return 0
    if mode == 'pot' and t >= 100:
        return 8
    return route_keys(t) & (15 if mode == 'knot' and t >= 650 else 255)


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

    def run_street(duration, level=1):
        # The caller holds right. Release fire before touching the door.
        start = time.monotonic()
        old = 8
        for t in range(duration):
            time.sleep(max(0, start+t/GAME_HZ-time.monotonic()))
            new = route_keys(t, level) if t <= HALF+SECOND-66 else 8
            # Stop beneath the second warning after losing a life.
            if mode == 'carry' and t == 334:
                key(6, 0x4d, True)
                time.sleep(52/GAME_HZ)
                start += 52/GAME_HZ
                old &= ~8
            # On the first roof, hammering fire can hit either pot
            # depending on PAL input sampling. Target the middle pot
            # explicitly, or leave both alone for the no-biscuit runs.
            if level == 1 and 425 <= t < 470:
                new &= ~16
                if mode not in ('carry', 'campaign') and t >= 466:
                    new |= 16
            for bit, number, scan in ((8, 6, 0x4d), (2, 2, 0x50), (16, 5, 0x4c), (1, 8, 0x48)):
                if (old ^ new) & bit:
                    key(number, scan, not (new & bit))
            old = new

    def lose_life():
        # Reach the east side of the pier, then walk back into the water.
        key(6, 0x4d)
        run_street(248)
        key(6, 0x4d, True)
        key(4, 0x4b)
        time.sleep(120/GAME_HZ)
        key(4, 0x4b, True)
        time.sleep(780/GAME_HZ)

    if mode == 'carry':
        lose_life()
        swat(1)
        time.sleep(2)
    if mode == 'menu2':
        key(6, 0x4d)
        time.sleep(1)
        key(6, 0x4d, True)
        send_key(hwnd, ord('M'), 0x32)
        time.sleep(.15)
        send_key(hwnd, ord('M'), 0x32, True)
        time.sleep(.5)
        return
    if mode in ('start', 'level2', 'exit-level2', 'rerun-level2'):
        if mode == 'level2':
            select_level(hwnd, 1)  # Only the title and endings may switch.
        return
    if mode == 'timeout':
        # Real PAL countdown at the safe starting position.
        time.sleep(302)
        return
    if mode == 'duck':
        key(2, 0x50)
        time.sleep(20/GAME_HZ)
        return
    if mode in ('retry', 'exit-retry', 'exit-loss', 'loss', 'loss-title'):
        # Allow eight 90-tick hit timers even when the first rat misses.
        for life in range(3 if mode in ('exit-loss', 'loss', 'loss-title') else 1):
            if life:
                key(5, 0x4c)
                time.sleep(.15)
                key(5, 0x4c, True)
            lose_life()
        if mode == 'loss-title':
            swat(1)
        return
    key(6, 0x4d)
    routes = {
        **{name: (street_keys, name, ticks) for name, ticks in STREET_STOPS.items()},
        'awning': (awning_keys, 4, 828),
        'wall': (wall_keys, 4, 116),
        'slide': (wall_keys, 4, 75),
        'trellis': (trellis_keys, True, 165),
        'trellis-top': (trellis_keys, False, 245),
        'quiet': (dog_keys, True, 482),
        'alarm': (dog_keys, False, 425),
        'duck-crow': (crow_keys, 4, 275),
        'collect': (collect_keys, 5, 180),
        'collect2': (lambda t, hold: collect_keys(t, hold, stop=160), 5, 180),
        'injured': (lambda t, _: 8 if t < 96 else 0, None, 144),
        'heal': (heal_keys, 5, 295),
        'respawn': (respawn_keys, 5, 1195),
        **{name: (foe_keys, name, ticks) for name, ticks in FOE_ROUTES.items()},
        **{name: (nap_keys, name, ticks) for name, ticks in NAP_ROUTES.items()},
    }
    if mode in routes:
        route, option, duration = routes[mode]
        # Leave ample time for each key edge. The longer route ends
        # with the street 3 awning on screen at a nonzero fine Y.
        start = time.monotonic()
        old = 8
        for t in range(duration):
            time.sleep(max(0, start + t/GAME_HZ - time.monotonic()))
            # Keep pressing left instead of triggering the rebound at tick 69.
            new = 4 if mode == 'slide' and t >= 69 else route(t, option)
            for bit, number, scan in ((4, 4, 0x4b), (8, 6, 0x4d), (16, 5, 0x4c),
                                      (1, 8, 0x48), (2, 2, 0x50)):
                if (old ^ new) & bit:
                    key(number, scan, not (new & bit))
            old = new
        return
    if mode in ('climb', 'summit', 'fall', 'vertical'):
        # Follow the first facade's twelve ledges. At the left wall
        # wait a few ticks before changing direction, so a one-frame
        # difference on the previous turn cannot accumulate.
        start = time.monotonic()
        ticks = {'climb': 237, 'summit': 663, 'vertical': 663, 'fall': 519}
        jumps = (22, 70, 122, 168, 212, 260, 350, 398, 446)
        turns = {153: False, 320: True}
        if mode != 'fall':
            jumps += (494, 542, 590, 652)
            turns[478] = False
        for t in range(ticks[mode]+1):
            time.sleep(max(0, start + t/GAME_HZ - time.monotonic()))
            if t in turns:
                right = turns[t]
                key(4, 0x4b, right)
                key(6, 0x4d, not right)
            if t == 650:
                key(4, 0x4b, True)
                if mode == 'summit':
                    key(6, 0x4d)
            if t in jumps:
                key(8, 0x48)
            elif t-5 in jumps:
                key(8, 0x48, True)
        return
    if mode in (*AUTO, 'finish', 'finish2', 'score-finish', 'restart', 'exit-win'):
        run_street(HALF+SECOND+24, 2 if mode in ('finish2', 'restart') else 1)
        if mode not in AUTO:
            key(6, 0x4d, True)
        if mode == 'restart':
            swat(1)
            key(5, 0x4c)
            time.sleep(.15)
            key(5, 0x4c, True)
            time.sleep(.5)
        return
    if mode in ('bin', 'bin-jump', 'sneak'):
        # Walk off the descent and approach the stand from its east side.
        run_street(840)
        key(6, 0x4d, True)
        key(4, 0x4b)
        time.sleep(56/GAME_HZ)
        # Start flush with the stand. Keep the two legacy mode names.
        if mode == 'bin-jump':
            key(8, 0x48)
            time.sleep(5/GAME_HZ)
            key(8, 0x48, True)
            time.sleep(8/GAME_HZ)
        elif mode == 'sneak':
            key(2, 0x50)
            time.sleep(24/GAME_HZ)
        key(4, 0x4b, True)
        if mode == 'sneak':
            key(2, 0x50, True)  # Let go under the stand. Ami must stay low.
        time.sleep(30/GAME_HZ)
        return
    if mode == 'settle':
        # Reverse by about 20 pixels, inside the camera's quiet zone.
        # Release and wait long enough to expose any automatic recentering.
        swat(14)  # Stop before the first puddle.
        key(6, 0x4d, True)
        key(4, 0x4b)
        time.sleep(10/GAME_HZ)
        key(4, 0x4b, True)
        time.sleep(24/GAME_HZ)
        return
    if mode in ('scroll', 'reverse', 'turn'):
        # Keep swatting while crossing right, then optionally come back.
        swat(31)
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


def error_disk(mode):
    # Re-seal the header to exercise the library checks beyond the checksum.
    base = Path('CATWALK65.D81').read_bytes()
    entries = [(name, d81.read_file(base, name), d81.PRG if name == 'CATWALK' else d81.SEQ)
               for name in ('CATWALK', 'CORE', 'LEVEL1')]
    data = bytearray(d81.read_file(base, 'LEVEL2'))
    if mode == 'old-level':
        old = Path(__file__).resolve().parents[1]/'releases/stage4b1/CATWALK65.D81'
        data = d81.read_file(old.read_bytes(), 'LEVEL2')
    elif mode == 'short-level':
        data = data[:200]
    elif mode in ('bad-library', 'bad-patrol'):
        if mode == 'bad-library':
            data[51] ^= 1
        else:
            data[226] = 255
        struct.pack_into('<H', data, 242, sum(data[:242]) & 65535)
    if mode != 'missing-level':
        entries.append(('LEVEL2', bytes(data), d81.SEQ))
    return d81.build_disk(entries)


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
    shutil.copyfile(args.rom, temp / 'mega65.rom')
    if args.mode in LOAD_ERRORS:
        (temp / 'play.d81').write_bytes(error_disk(args.mode))
    else:
        shutil.copyfile('CATWALK65.D81', temp / 'play.d81')
    cmd = [str(exe), '-skipconfigfile', '-nosound', '-besure', '-fastboot',
           '-sdimg', str(temp / 'card.img'), '-rom', str(temp / 'mega65.rom'), '-8', str(temp / 'play.d81'),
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
            for index, number in enumerate(LEVEL_ROUTES.get(args.mode, ())):
                if args.mode == 'reselect' and index:
                    play(hwnd, 'menu2' if index == 1 else 'loss-title')
                if args.mode == 'stick-back':
                    vk, scan = (0x66, 0x4d) if number == 2 else (0x64, 0x4b)
                    send_key(hwnd, vk, scan)
                    time.sleep(.15)
                    send_key(hwnd, vk, scan, True)
                else:
                    select_level(hwnd, number)
                if args.mode in LOADING and number == LOADING[args.mode][-1]:
                    time.sleep(.35)  # 4c reads only the local graphics and level data.
                else:
                    time.sleep(args.wait)
            if args.mode not in (*LOAD_ERRORS, *LOADING, 'title', 'title2', 'level-back', 'stick-back', 'reselect', 'exit-title'):
                play(hwnd, 'advance' if args.mode == 'auto-loading' else args.mode)
            if args.mode == 'auto-loading':
                time.sleep(1.95)  # play() has already spent a second at the door.
            elif args.mode in AUTO:
                time.sleep(args.wait + 3)
                send_key(hwnd, 0x66, 0x4d, True)
                time.sleep(.25)
                if args.mode == 'campaign':
                    play(hwnd, 'finish2')
            if args.mode.startswith('exit-') or args.mode in RERUN:
                exit_game(hwnd, args.mode in RERUN)
                time.sleep(args.wait if args.mode in RERUN else .75)
            ctypes.windll.user32.PostMessageW(hwnd, 0x10, 0, 0)  # WM_CLOSE, flush screenshot and RAM
            if proc.wait(timeout=10) != 0:
                raise RuntimeError('Xemu did not shut down cleanly')
        finally:
            if proc.poll() is None:
                proc.terminate()
                proc.wait()
    shutil.copyfile(temp / 'shot.png', f'xemu-{args.mode}.png')
    return (temp / 'ram.bin').read_bytes()


def check_basic(ram, labels, mode, screen):
    state = {'exit-title': 0, 'exit-play': 1, 'exit-nap': 1, 'exit-win': 5,
             'exit-loss': 3, 'exit-retry': 4, 'exit-level2': 1}[mode]
    assert ram[labels['state']] == state, 'Unexpected game state before X'
    if mode == 'exit-nap':
        assert ram[labels['rested']] == 1 and ram[labels['napTicks']] >= 32
    if mode in ('exit-loss', 'exit-retry'):
        assert ram[labels['hp']] == 0
        assert ram[labels['lives']] == (0 if mode == 'exit-loss' else 2)
    if mode == 'exit-play':
        assert struct.unpack_from('<H', ram, labels['worldX'])[0] > 0, 'Joystick input did not start play'
    # Require the echo, a separate result and a fresh READY.
    command = bytes(ord(c) & 63 for c in 'PRINT 12345')
    ready = bytes(ord(c) & 63 for c in 'READY.')
    assert command in screen, 'BASIC command missing'
    result = screen.split(command, 1)[1]
    assert b'12345' in result and ready in result.split(b'12345', 1)[1], 'No BASIC answer'
    print('Xemu OK: X exited to BASIC, PRINT 12345 returned 12345 and READY.')


def check_loads(ram, labels, mode):
    # Only cold starts print to BASIC. The warm load checks below use
    # the active level, CWLV data and the dedicated loading page.
    def vic(reg):
        offset = ram.index(reg, labels['exitVicOffsets'], labels['system_save'])
        return ram[labels['savedVic'] + offset - labels['exitVicOffsets']]

    start = vic(0x60) | (vic(0x61) << 8) | (vic(0x62) << 16)
    step = 1 + (vic(0x54) & 1)
    screen = bytes(c & 127 for c in ram[start:start + 80*25*step:step])
    loads = []
    for name in ('CORE', 'LEVEL1', 'LEVEL2'):
        message = bytes(ord(c) & 63 for c in 'LOADING '+name)
        pos = screen.find(message)
        while pos != -1:
            loads.append((pos, name))
            pos = screen.find(message, pos+1)
    startup = ['CORE', 'LEVEL1']
    expected = list(startup)
    if mode in RERUN:
        expected += startup
    actual = [name for _, name in sorted(loads)]
    assert actual == expected, ('Unexpected disk loads', actual, expected)
    print('Cold loads', *actual)
    return screen


def ami_lookup(strips, streamed, frames):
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
    for i in range(RESIDENT_POSES):
        frame = frames[i*768:(i+1)*768]
        words = tuple(glyphs[b''.join(frame[j:j+8] for j in range(x, 768, 32))]
                      for x in range(0, 32, 8))
        assert words not in poses, ('Repeated Ami pose', i, poses.get(words))
        poses[words] = i
    # Each streamed pose has four whole strips. The following pose's
    # leading guard also protects the fourth column at a fine Y offset.
    assert len(streamed) == (POSES-RESIDENT_POSES)*1024+64 and streamed[-64:] == bytes(64)
    for i in range(RESIDENT_POSES, POSES):
        frame = frames[i*768:(i+1)*768]
        start = (i-RESIDENT_POSES)*1024
        for x in range(0, 32, 8):
            column = b''.join(frame[j:j+8] for j in range(x, 768, 32))
            assert streamed[start:start+256] == bytes(64)+column, ('Streamed strip', i, x)
            start += 256
    return poses


def check_rrb(ram, get, camera, top, feet, world_x, dx, poses, streamed):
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
            if first == WALL_WORDS:
                pose = get('wallCache')
                assert RESIDENT_POSES <= pose < POSES, ('Streamed pose', pose)
                start = (pose-RESIDENT_POSES)*1024
                assert ram[WALL_BUFFER:WALL_BUFFER+1088] == streamed[start:start+1088], (
                    'Stale streamed pose or guard', pose)
            else:
                assert first in poses, ('Unknown Ami strips', first)
                pose = poses[first]
        assert glyphs == [word + relative for word in first], row
    return x, y - top % 8, pose


def check_ami_pixels(image, colors, frames, ami, blinking, foes):
    # A screenshot can predate the final RAM dump. Match the silhouette
    # and every coloured pixel against a single complete pose, even in
    # motion. Find Ami by her unique colours, then check the shared
    # highlights as well. Xemu drops red bit zero.
    palette = [(r & 254, g, b) for r, g, b in colors]
    ink = {color: i for i, color in enumerate(palette) if i >= 32}
    assert len(ink) == 16 and set(ink).isdisjoint(palette[:32])
    shared = set(foes) & set(ink.values())
    pixels = [(x, y, ink[c]) for y in range(200) for x in range(320)
              if (c := image.getpixel((80+2*x, 88+2*y))) in ink and ink[c] not in shared]
    if blinking and not pixels:
        return
    assert pixels, 'No RRB pixels in screenshot'
    for i in range(POSES):
        frame = frames[i*768:(i+1)*768]
        wanted = [(j % 32, j // 32, c) for j, c in enumerate(frame) if c and c not in shared]
        dx, dy = pixels[0][0]-wanted[0][0], pixels[0][1]-wanted[0][1]
        if abs(dx-ami[0]) <= MAX_SHIFT and abs(dy-ami[1]) <= 32:
            if pixels != [(x+dx, y+dy, c) for x, y, c in wanted]:
                continue
            if all(image.getpixel((80+2*(dx+j%32), 88+2*(dy+j//32))) == palette[c]
                   for j, c in enumerate(frame) if c in shared):
                print('Complete RRB pose', i, 'at', dx, dy)
                return i
    raise AssertionError('Ami has missing, shifted or stale pixels')


def check_resting_foe(mode, ram, labels, frames, camera, top, matches):
    # These routes end with the camera still and no overlap with Ami.
    # In each case the actor is aligned to the foreground tile grid.
    if mode in ('settle', 'duck-crow'):
        slot, kind, x, feet, poses = 1, 2, 416, 696, (16, 22)
    else:
        slot, kind, x, feet, poses = 2, 1, 632, GROUND, (8, 9)

    def field(name):
        return ram[labels[name]+slot]

    assert field('foeKind') == kind
    if mode == 'duck-crow':
        # A nonzero cooldown proves the attack took place. It ends
        # facing right when Ami approaches from the left.
        assert 84 <= field('foePhase') <= 115, ('Missed the return', field('foePhase'))
        assert field('dir') == 1
        poses = (16,)
        print('Crow back on the balcony at phase', field('foePhase'))
    else:
        assert field('foePhase') == 0, 'Expected a resting enemy'
    assert field('rats') + 256*field('ratHi') == x and field('ratY') + 256*field('ratYHi') == feet
    pose = field('foeFrame')
    assert pose in poses, ('Unexpected enemy pose', slot, pose)
    left, y0 = x-camera, feet-16-top
    assert 0 <= left <= 296 and 8 <= y0 <= 184

    def pixels(base):
        # Decode the six tiles directly from each page of FCM words.
        start = base + 45*2 + (feet//8-2-top//8)*STRIDE + (x//8-camera//8)*2
        for row in range(16):
            words = struct.unpack_from('<3H', ram, start+row//8*STRIDE)
            for word in words:
                pos = word*64 + row%8*8
                yield from ram[pos:pos+8]

    background = bytes(pixels(PAGE))

    def composite(n):
        art = frames[n*512:n*512+384]
        assert len(art) == 384 and any(art)
        return bytes(a or b for a, b in zip(art, background))

    assert bytes(pixels(SCREEN)) == composite(pose), ('Wrong enemy pixels', slot, pose)
    # A blink or a moving Z can separate the screenshot from the dump.
    # Index zero exposes the parallax layer behind the facade.
    for shown in poses:
        if all(not c or matches(left+i%24, y0+i//24, c) for i, c in enumerate(composite(shown))):
            print('Complete FOES pose', shown, 'at', left, y0, 'RAM pose', pose)
            return
    raise AssertionError(('Enemy missing or torn in screenshot', slot))


def check_stun(mode, ram, labels, frames, camera, top, matches):
    # The route stops well past the actor. Check position, pose, orientation
    # and the full set of coloured pixels, including the moving stars.
    crow = mode.endswith('crow')
    slot, home_x, home_y = (1, 416, 696) if crow else (2, 632, GROUND)

    def field(name):
        return ram[labels[name]+slot]

    phase = field('foePhase')
    pose = field('foeFrame')
    x = field('rats') + 256*field('ratHi')
    feet = field('ratY') + 256*field('ratYHi')
    assert field('foeKind') == (2 if crow else 1)
    if mode.startswith('stun'):
        assert 120 <= phase < 240 and feet == GROUND, ('Expected stun', phase, x, feet)
        base = 31 + 8*crow + 4*(field('dir') == 255)
        poses = range(base, base+4)
        assert pose == base + ((phase >> 3) & 3)
    else:
        assert phase == 0 and (x, feet) == (home_x, home_y), ('Expected home', phase, x, feet)
        poses = (16, 22) if crow else (8, 9)
        assert pose in poses, ('Expected resting pose', pose)
    left, y0 = x-camera, feet-16-top
    assert 0 <= left <= 296 and 8 <= y0 <= 184
    for shown in poses:
        art = frames[shown*512:shown*512+384]
        assert len(art) == 384 and any(art)
        if all(not c or matches(left+i%24, y0+i//24, c) for i, c in enumerate(art)):
            print('Complete FOES pose', shown, 'at', left, y0, 'RAM phase', phase)
            return
    raise AssertionError(('Wrong enemy after paw strike', mode, pose))


def check_picture(mode, ram, files, labels, camera, top, feet, ami, blinking, frames):
    # PAL screenshot has a doubled 320x200 field at (80,88). Sample the
    # first physical pixel in each pair. The VIC drops red bit zero here.
    image = Image.open(f'xemu-{mode}.png').convert('RGB')
    palette = Path('gen/palette.bin').read_bytes()
    colors = [tuple(v % 16*16 + v//16 for v in palette[i::48]) for i in range(48)]
    gfx = files['L1GFX']
    shown = check_ami_pixels(image, colors, frames, ami, blinking, files['FOES'])
    if mode in ('duck', 'sneak', 'duck-crow', 'empty-spot'):
        assert shown == ami[2] == FIRST_DUCK, ('Crouch pose', shown, ami[2])
    if mode == 'nap':
        assert FIRST_NAP <= shown < POSES and FIRST_NAP <= ami[2] < POSES, ('Nap poses', shown, ami[2])
    if mode == 'slide':
        # A phase transition may separate the screenshot from the RAM dump.
        assert shown in LEFT_SLIDE and ami[2] in LEFT_SLIDE, ('Slide poses', shown, ami[2])
    if mode in ('trellis', 'trellis-top'):
        # Both routes leave ample time for the held pose or landing to settle.
        expected = FIRST_CLIMB + ((feet >> 2) & 7) if mode == 'trellis' else 0
        assert shown == ami[2] == expected, ('Trellis pose', shown, ami[2], expected)
    border = image.getpixel((0, 0))
    assert all(image.getpixel((719, y)) == border for y in range(88, 488)), 'Right border'
    ax, ay, pose = ami
    fixed = mode in (*TITLES, 'restart')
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

    if mode in ('settle', 'quiet', 'alarm', 'duck-crow'):
        check_resting_foe(mode, ram, labels, files['FOES'], camera, top, matches)

    if mode in FOE_ROUTES:
        check_stun(mode, ram, labels, files['FOES'], camera, top, matches)

    # Inspect both physical rasters of every HUD line. X=719 belongs
    # to the right border and was checked above.
    for y in range(8):
        for x in range(320):
            word = struct.unpack_from('<H', ram, SCREEN+2+2*(x//8))[0]
            if word in HUD_ICONS:
                data, pos = files['LOOT'], PICKUP_BYTES + 64*(word-0x17f4)
            else:
                assert word == 0x1601 or word in range(0x1602, MOON + 1, 2)
                data, pos = gfx, 64*(word-0x1600)
            assert matches(x, y, data[pos+y*8+x%8]), ('HUD shifted', x, y)
        line = 88+2*y
        assert image.crop((80, line, 719, line+1)).tobytes() == image.crop(
            (80, line+1, 719, line+2)).tobytes(), ('Single raster in HUD', y)

    # The screenshot and RAM read are asynchronous. Identify a whole
    # warning pose, allowing a different wobble step for the screenshot.
    pot_pixels = {}
    for row in range(1, 26):
        token, a, b = struct.unpack_from('<3H', ram, SCREEN+STRIDE*row+2*86)
        if token == 0x113f and a == b == 0x16a3:
            continue
        assert (0x271 <= a <= 0x273 and b == a+4) or (0x275 <= a <= 0x277 and b == 0x16a3)
        for col, word in enumerate((a, b)):
            addr = 64*word-8*(token >> 13)
            for i, ink in enumerate(ram[addr:addr+64]):
                if ink:
                    pot_pixels[(token & 1023)-7+col*8+i%8, row*8-top%8+i//8] = ink
    if mode == 'shake':
        for dx in range(-3, 4):
            pose = 67 if dx < 0 else 68 if dx else 66
            ref = files['FOES'][pose*512:(pose+1)*512]
            pixels = {(232+dx-camera+x, 568-top+y): ref[64+256*(x//8)+8*y+x%8]
                      for x in range(16) for y in range(16)}
            if all(matches(x, y, ink) for (x, y), ink in pixels.items() if ink):
                pot_pixels = pixels
                break
        else:
            raise AssertionError('No complete RRB warning pose')
    if mode == 'miss':
        assert pot_pixels and all(matches(x, y, ink) for (x, y), ink in pot_pixels.items())

    # A portrait or a wing may have changed between the RAM dump and
    # the screenshot. Allow only the actual inks of adjacent poses or
    # the underlying cache pixel at that coordinate.
    moving = {}
    for delta in (-2, -1, 0, 1, 2):
        for (u, v), pixels in scene_stamps(ram, labels, camera, top, files['FOES'], delta):
            for j, ink in enumerate(pixels):
                if ink:
                    back = 0x40000+64*((u % CACHE_COLS)*32+v % 32)+j
                    moving.setdefault((u*8+j%8, v*8+j//8), {ram[back]}).add(ink)

    def sample(left, y0):
        sky_count = city_count = front_count = 0
        # A few representative rows first reject an adjacent wrong pose.
        probes = (48, 65, 92, 113, 127)
        for y in (*probes, *(j for j in range(8, 200) if j not in probes)):
            v = y + y0 - (top & ~7)
            if v < 8 or v >= (200 if top == BOTTOM else 208):
                continue  # Exposed strip outside the RAM frame.
            for x in range(320):
                u = x + left - (camera & ~7)
                if u < 0 or u >= (320 if camera == RIGHT else 328):
                    continue
                if not fixed and ax-MAX_SHIFT <= x < ax+32+MAX_SHIFT and ay-32 <= y < ay+56:
                    continue  # Ami is independently checked above.
                overlay = pot_pixels.get((x+left-camera, y+y0-top), 0)
                if fixed and ax <= x < ax+32 and ay <= y < ay+24:
                    overlay = idle[(y-ay)*32+x-ax]
                cell = STREET + STRIDE*(v//8) + 2*(u//8)
                glyph = struct.unpack_from('<H', ram, cell)[0]
                if not overlay and 0x1c0 <= glyph < 0x1f0:
                    continue  # An enemy may have advanced since the screenshot.
                index = overlay or ram[64*glyph + 8*(v % 8) + u % 8]
                if index:
                    front_count += 1
                elif y < 56:
                    index = sky[y*320+x]
                    sky_count += 1
                else:
                    # A high camera sees only sunset above the distant town.
                    sy = max(48, y + y0//2 - 252)
                    index = skyline[sy*512 + (x+left//2) % 512]
                    city_count += 1
                if not matches(x, y, index):
                    if not overlay and any(matches(x, y, c) for c in moving.get((x+left, y+y0), ())):
                        continue
                    return x, y, colors[index], image.getpixel((80+2*x, 88+2*y))
        # Tall facades can cover either rear span completely.
        assert sky_count + city_count + front_count > 320*130
        print('Fixed sky, half-speed city and street verified at', left, y0,
              'pixels', sky_count, city_count, front_count)
        if fixed:
            print('RRB Ami matches native 32x24 idle artwork')

    # The RAM dump and screenshot can differ by one step. All unmasked
    # pixels must agree with the same view, including the fractional edges.
    for y0 in (top, *(top+d for n in range(1, 33) for d in (-n, n))):
        if not 0 <= y0 <= BOTTOM:
            continue
        for left in (camera, *(camera+d for n in range(1, MAX_PAN+1) for d in (-n, n))):
            if not 0 <= left <= RIGHT:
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
        sx, sy = (0, 0) if row < 7 else (camera//2, top//2-252)
        first_y = 8*row - top % 8 + sy
        tile_y, offset = divmod(first_y+7, 8)
        token = struct.unpack_from('<H', ram, addr)[0]
        want = 0x1000 | ((7-offset) << 13) | (ORIGIN - sx % 8)
        assert token == want, ('Backdrop GOTOX', row, hex(token), hex(want))
        if row >= 7:
            # Low source addresses repeat the flat sunset band. The
            # extra bottom row can repeat the final strip of the town.
            tile_y = min(28, max(7, tile_y))
        source = (tile_y-2)*256 + 2*((sx//8) % 64)
        assert 0 <= source and source+82 <= 0x1b00
        assert ram[addr+2:addr+84] == backdrop[source:source+82], ('Backdrop words', row)


def scene_stamps(ram, labels, camera, top, data, delta=0):
    """Project the independent stamp lists from the disk against the viewport."""
    clock = (ram[labels['timer']]+delta) % 256
    for i in reversed(range(labels['sceneHigh']-labels['sceneX'])):
        def site(field):
            return ram[labels['scene'+field]+i]
        if site('Level') not in (0, ram[labels['currentLevel']]):
            continue
        extra_y = 0
        if site('Rate') == 128:
            moving = i == ram[labels['rewardIndex']] and ram[labels['rewardPhase']]
            if not ram[labels['covered']+i]:
                extra_y = site('Delay')//2
                step = 1 if moving else 2
            elif moving:
                fall = (0,0,0,1,2,3,4,5,7,9,10,12,14,17,20,24,28,32,36,41,46,51,57,63)
                extra_y, fine = divmod(fall[moving], 2)
                step = 3+ram[labels['rewardDir']]+fine
            else:
                step = 0
        elif not site('Rate'):
            elapsed = ram[labels['birdTime']+site('High')]
            step = max(0, elapsed+(delta if elapsed else 0)-site('Delay'))//2
            if step >= 31:
                continue
        else:
            step = ((clock >> site('Rate'))+site('Delay')) & site('Mask')
        k = 71*512+64*(site('First')+step)
        for pos in range(k+1, k+data[k], 4):
            dx, dy, start = struct.unpack_from('<BBH', data, pos)
            x, y = 256*site('High')+site('X')+dx, site('Y')+dy+extra_y
            if 0 <= x-camera//8 < 41 and 1 <= y-top//8 <= 25:
                yield (x, y), data[start:start+64]


def projected_objects(ram, labels, camera, top, data):
    # Derive all permitted changes to the clean page from 16-bit object
    # positions. This catches stale pickup or enemy cells after a long fall.
    def coord(lo, hi, i):
        return ram[labels[lo]+i] + 256*ram[labels[hi]+i]

    def stamp(x, y, width, height, first, skip=0):
        if -24 <= x - (camera & ~7) < 328 and 0 <= y - (top & ~7) < 208:
            for j in range(skip, height):
                for i in range(width):
                    cells[x//8+i, y//8+j] = first + (j-skip)*width+i

    cells = {}
    count = 0
    for xy, pixels in scene_stamps(ram, labels, camera, top, data):
        x, y = xy
        bg = cells.get(xy, 0x1000+(x % CACHE_COLS)*32+y % 32)*64
        glyph = 0x1560+count
        expected = bytes(ink or under for ink, under in zip(pixels, ram[bg:bg+64]))
        assert bytes(ram[64*glyph:64*(glyph+1)]) == expected, ('Ambience pixels', xy, count)
        cells[xy] = glyph
        count += 1
    assert count <= 64 and count == ram[labels['sceneSlot']], ('Stamp count', count)
    for half in range(2):
        origin = 2048*half
        step = ram[labels['escapeStep']+half]
        x = origin+1280
        if not step:
            for i, n in enumerate((1, 2, 2, 2, 2, 3, 7)):
                stamp(x, 584+8*i, 1, 1, 0x15e8+n)
        angle = step*math.pi/20
        for i in range(10, 0, -1):
            u = max(1, round(i*math.sin(angle)))
            v = round(i*math.cos(angle))
            glyph = 4 if step < 3 else 6 if step < 8 else 0
            stamp(x+u*8, 584-v*8, 1, 1, 0x15e8+glyph)
        stamp(x+8, 584, 1, 1, 0x15ed)
    for kind, (start, stop) in enumerate(((0, 10), (10, 15), (15, 23))):
        height = 2 if kind else 1
        for slot in range(start, stop):
            if 10 <= slot < 15:
                index = 5*(ram[labels['currentLevel']]-1)+slot-10
                if ram[labels['covered']+ram[labels['biscuitPot']+index]]:
                    continue
            if ram[labels['got']+slot]:
                continue
            x = coord('fishX', 'fishXHi', slot)
            y = coord('fishY', 'fishYHi', slot)
            first = PICKUP_WORDS[kind] + (slot-start)*2*height
            stamp(x, y, 2, height, first)
    for section in range(WIDTH//SECTION):
        for i in (section*2+1, section*2):
            x = coord('rats', 'ratHi', i)
            y = coord('ratY', 'ratYHi', i)
            if x != 0xffff:
                # The transparent top row consumes no FCM words.
                stamp(x, y-24, 4, 4, 0x1c0 + 12*(i % 4), skip=1)
    return cells


def check_cache(ram, files, labels, camera, top):
    # At the two final stops the spare column or row would be outside
    # the world. Else check all 41 x 25 cells, even the clipped edges.
    count = 40 if camera == RIGHT else 41
    banks = [files[name] for name in ('L1GFX', 'L1GFX2', 'L1GFX3', 'LOCAL')]
    maps = [files[name] for name in ('L1MAP', 'L1LOW')]
    overlays = projected_objects(ram, labels, camera, top, files['FOES'])
    used = set()
    for row in range(1, 25 if top == BOTTOM else 26):
        y = top//8 + row
        page = PAGE+45*2 + row*STRIDE
        screen = STREET + row*STRIDE
        for col in range(count):
            x = camera//8 + col
            slot = (x % CACHE_COLS)*32 + y % 32
            assert slot not in used, ('Overlapping cache cells', x, y)
            used.add(slot)
            # Map data is split at row 48. A logical ID selects one
            # of the four tile banks and one 64-byte glyph within it.
            logical, = struct.unpack_from('<H', maps[y//48], (y % 48)*1024 + 2*x)
            bank, glyph = divmod(logical-0x1000, 1024)
            assert 0 <= bank < len(banks) and glyph*64 < len(banks[bank])
            start = 0x40000 + slot*64
            assert ram[start:start+64] == banks[bank][glyph*64:glyph*64+64], (
                'Wrong cached pixels', x, y, hex(logical), hex(start))
            expected = 0x1000 + slot
            actual, = struct.unpack_from('<H', ram, page+2*col)
            assert actual == expected, ('Wrong clean page cell', x, y, hex(actual), hex(expected))
            visible, = struct.unpack_from('<H', ram, screen+2*col)
            expected = overlays.get((x, y), expected)
            assert visible == expected, ('Wrong foreground cell', x, y, hex(visible), hex(expected))
    print('Checked', len(used), 'cache cells from world tile', camera//8, top//8+1)


def check_collision(data, x, feet, grounded, ducked, steps):
    # Test the simulation position, not the interpolated RRB position.
    # Each 16x16 byte contains four 8x8 quadrants, left to right then down.
    def surface(u, v):
        assert 0 <= u < WIDTH and 0 <= v < HEIGHT
        if 1288 <= u % 2048 < 1368 and 584 <= v < 592 and steps[u//2048] == 10:
            return 1
        cell = data[(v//16)*(WIDTH//16) + u//16]
        shift = 2*((u//8) % 2 + 2*((v//8) % 2))
        return (cell >> shift) & 3

    head = feet - (16 if ducked else 24)
    for row in range(head//8, (feet-1)//8+1):
        for col in range(x//8, (x+23)//8+1):
            assert surface(8*col, 8*row) != 2, ('Inside solid tile', col, row)
    if grounded:
        assert feet % 8 == 0
        assert (surface(x+12, feet) in (1, 2, 3) or surface(x, feet) == 2 or
                surface(x+23, feet) == 2), ('No supporting tile', x, feet)


def check_pickups(ram, labels, mode):
    def get(label):
        return ram[labels[label]]

    flags = ram[labels['got']:labels['got']+23]
    assert set(flags) <= {0, 1}, ('Invalid pickup flags', flags)
    counts = tuple(get(n) for n in ('score', 'treats', 'yarn'))
    assert counts == (sum(flags[:10]), sum(flags[10:15]), sum(flags[15:])), (counts, flags)
    if mode in ('advance', 'carry', *TITLES, 'level2', 'restart', 'injured', 'timeout', 'start', *FOE_ROUTES):
        assert counts == (0, 0, 0)
    if mode in ('respawn', *NAP_STOPS):
        assert counts == (2, 0, 1) and flags[0] and flags[8] and flags[15]
    if mode == 'collect2':
        assert counts == (1, 0, 0) and flags[0]
    if mode == 'heal':
        assert counts == (2, 1, 1) and flags[10]
    if mode in ('retry', 'loss', 'collect'):
        assert counts == (2, 0, 0) and flags[8] and flags[0]
    saved = mode in ('nap', 'wake', 'nap-retry', 'checkpoint', 'nap-collect')
    assert get('rested') == saved, ('Unexpected midpoint save', get('rested'))

    fish, treats, yarn = counts
    points, = struct.unpack_from('<H', ram, labels['points'])
    # Advance includes the 300-point biscuit. Carry and campaign skip it.
    carried = 1300 if mode in ('carry', 'campaign') else 1600 if mode in AUTO else 0
    if mode in AUTO:
        assert points == carried + (1400 if mode == 'campaign' else 0), points
    if mode == 'campaign':
        assert counts == (10, 0, 2)
    bonus = points - carried - (100*fish + 300*treats + 200*yarn)
    assert 0 <= bonus <= 300 and bonus % 50 == 0, (points, bonus)
    if mode in ('collect', 'collect2', 'respawn', 'heal', 'retry', 'loss', 'injured', *TITLES, 'level2',
                'restart', 'timeout', 'play', 'start'):
        assert bonus == 0
    if mode in FOE_ROUTES:
        assert bonus == (50 if mode.endswith('crow') else 100), ('Stun score', bonus)
    if mode in ('nap', 'wake', 'short-nap'):
        assert counts == (4, 0, 1) and bonus == 50
    if mode in ('checkpoint', 'nap-collect', 'nap-retry'):
        assert bonus == 150, 'Expected two dog stuns and one crow stun'
    if mode in ('finish', 'score-finish'):
        assert counts == (8, 1, 2) and bonus == 100
    remaining, = struct.unpack_from('<H', ram, labels['timeLeft'])
    assert 0 <= remaining <= 300 and 0 <= get('subSecond') < GAME_HZ
    if mode in TITLES:
        assert remaining == 300 and not get('subSecond')
    elif mode in ('play', 'restart', 'duck', 'start', 'level2'):
        assert remaining == 300
    elif mode == 'timeout':
        assert not remaining
    elif mode in ('checkpoint', 'nap-collect', 'nap-third', 'respawn'):
        assert 240 <= remaining < 280, 'Retry lost the elapsed time'
    elif mode in ('advance', 'carry'):
        assert 275 <= remaining <= 300
    elif mode == 'campaign':
        assert 220 <= remaining <= 250
    elif mode in ('finish', 'score-finish'):
        assert remaining == 246, ('Expected 54 whole seconds elapsed', remaining)
    elif mode == 'nap':
        assert remaining == 272, ('Expected 28 whole seconds elapsed', remaining)
    elif mode in ('collect', 'collect2'):
        assert remaining == 296
    else:
        assert remaining > 0
    clock = f'{remaining//60}:{remaining%60:02}'
    # Derive the entire row from the pickup flags, lives, score and timer.
    # This checks all fixed words independently of the HUD templates.
    expected = [HUD_FONT[' ']]*40

    def put(col, text):
        expected[col:col+len(text)] = [HUD_FONT[c] for c in text]

    state = get('state')
    level = get('currentLevel')
    if state == 0:
        put(1, 'AMI HEIMWEG  Lvl.  1   2  FEUER START')
        put(19 if level == 1 else 23, '*')
    elif state in (1, 4):
        expected[1:3] = LIVES_HUD
        put(3, str(get('lives')))
        if state == 1:
            for i in range(get('hp')):
                expected[5+i] = 0x1600+labels['HEART']
            put(15, f'Lvl.{level}')
            put(22, f'*{points:05d}')
        else:
            put(7, 'WEITER MIT FEUER')
            put(24, f'*{points:05d}')
        if saved:
            expected[31] = MOON
        put(33, clock)
    elif state == 5:
        put(1, f'Lvl.1 ZIEL *{points:05d}   WEITER ZU Lvl.2')
    else:
        assert state in (2, 3)
        put(1, 'ZU HAUSE!' if state == 2 else 'OH NEIN!')
        put(12, f'*{points:05d}')
        put(19, 'FEUER ZUM TITEL')
    words = struct.unpack_from('<40H', ram, SCREEN+2)
    assert words == tuple(expected), ('HUD and game state differ', words, expected)
    print('Fish, biscuits and yarn', *counts, 'points', points, 'clock', clock)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('xemu', 'rom', 'sd'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--wait', type=float, default=65, help='seconds for boot and disk load')
    modes = parser.add_mutually_exclusive_group()
    parser.set_defaults(mode='title')
    for mode in (*STREET_STOPS, 'start', 'play', 'scroll', 'reverse', 'turn', 'settle', 'wall', 'slide',
                 'trellis', 'trellis-top', 'duck', 'sneak', 'quiet', 'alarm', 'duck-crow', 'collect', 'climb', 'summit',
                 'vertical', 'fall', 'awning', 'bin', 'bin-jump', 'finish', 'score-finish', 'loss',
                 *AUTO, 'exit-title', 'exit-play', 'loss-title',
                 'injured', 'heal', 'retry', 'respawn', 'exit-retry', 'exit-win', 'exit-loss', 'rerun',
                 'timeout', *LEVEL_ROUTES, *NAP_ROUTES, *FOE_ROUTES):
        modes.add_argument('--'+mode, dest='mode', action='store_const', const=mode)
    args = parser.parse_args()
    if os.name != 'nt' or not __debug__:
        parser.error('Run with Windows Python and enabled assertions')
    if args.rom.stat().st_size != 131072:
        parser.error('Expected a 128 KiB MEGA65 ROM')
    level = 1 if args.mode in RERUN else LEVEL_ROUTES.get(args.mode, (1,))[-1]
    if args.mode in AUTO:
        level = 2
    files = assets(level)
    labels = symbols()
    with tempfile.TemporaryDirectory(dir=Path.cwd()) as temp:
        ram = run(args, Path(temp))
    if args.mode in LOAD_ERRORS:
        assert ram[labels['currentLevel']] == 1 and ram[labels['requestedLevel']] == 2
        screen = check_loads(ram, labels, args.mode)
        text = ''.join(chr(c+64 if c < 32 else c) for c in screen)
        message = LOAD_ERRORS[args.mode]+': LEVEL2'
        assert message in text and 'READY.' in text.split(message)[-1]
        print('Xemu OK:', message, 'and READY.')
        return
    if args.mode in LOADING or args.mode == 'auto-loading':
        if args.mode == 'auto-loading':
            assert ram[labels['state']] == 5
        assert ram[labels['requestedLevel']] == level
        assert ram[labels['currentLevel']] == 3-level
        check_loads(ram, labels, args.mode)
        page = bytearray(b'\x01\x16' * 1000)
        for row, name in [(9, 'loadTitle'), (12, 'loadDest'), (15, 'loadWait')]:
            addr = labels[name]
            expected = bytearray(ram[addr:addr+36])
            if row == 12:
                # The WZ history has already overwritten msg4 in ACTORS.
                # Use the pinned font indices for digits 1 and 2.
                expected[20] = 44 if level == 1 else 46
            start = 80*row+22
            page[start:start+36] = expected
        actual = ram[PAGE:PAGE+len(page)]
        assert actual == page, [(i, a, b) for i, (a, b) in enumerate(zip(actual, page)) if a != b][:10]
        print('Xemu OK: loading page for level', level)
        return
    peak, = struct.unpack_from('<H', ram, labels['peakLines'])
    print('Peak PAL raster span (modulo one frame):', peak)
    assert 0 < peak < 312, peak
    for name, (_, chip, _) in SLOTS.items():
        if chip is not None:
            assert ram[chip:chip+len(files[name])] == files[name], name + ' differs in Xemu RAM'
    assert ram[labels['currentLevel']] == level, 'Unexpected level'
    if args.mode in (*TITLES, 'start', 'level2', 'exit-level2'):
        header = files['HEADER']
        offset = labels['levelHeader']
        assert ram[offset:offset+len(header)] == header, 'Stale level records'
    screen = check_loads(ram, labels, args.mode)
    if args.mode.startswith('exit-'):
        check_basic(ram, labels, args.mode, screen)
        return
    get = lambda name: ram[labels[name]]
    word = lambda name: struct.unpack_from('<H', ram, labels[name])[0]
    camera, top, feet, dx = view(get, word)
    world_x = word('worldX')
    centre = world_x + dx + 12 - camera
    print(args.mode, 'camera', camera, top, 'world', world_x, word('feet'),
          'room', get('room'), 'centre', centre, 'pan', get('pan'), 'hp', get('hp'),
          'lives', get('lives'), 'face', get('face'), 'keys', get('keys'), 'grounded', get('grounded'))
    assert 0 <= world_x <= GOAL and get('room') == world_x//SECTION
    check_collision(expand_collision(files['L1COL']), world_x, word('feet'),
                    get('grounded'), get('ducked'), ram[labels['escapeStep']:labels['escapeStep']+2])
    assert get('pan') in (0, 1, 255)
    expected_state = {**dict.fromkeys(TITLES, 0), 'finish': 5, 'score-finish': 5, 'campaign': 2, 'loss': 3,
                      'retry': 4, 'timeout': 4, 'nap-retry': 4}.get(args.mode, 1)
    assert get('state') == expected_state, f"Unexpected state {get('state')}"
    if args.mode == 'loss':
        assert get('lives') == 0
    elif args.mode == 'carry':
        assert get('lives') == 2 and 0 < get('hp') <= 8
    else:
        retry = args.mode in ('retry', 'respawn', 'nap-retry', 'timeout', *NAP_RESTARTS)
        assert get('lives') == (2 if retry else 3)
    assert 0 < get('hp') <= 9 if expected_state not in (3, 4) else get('hp') == 0
    if args.mode in ('finish', 'score-finish', 'campaign'):
        assert world_x == GOAL and get('room') == 7 and camera == RIGHT and get('hp') > 0
    if args.mode in ('advance', 'carry'):
        assert not world_x and not camera and top == BOTTOM
        assert not get('blockedKeys') and not get('attack') and not get('jumping')
    if args.mode in (*TITLES, 'restart', 'start', 'level2'):
        assert camera == get('room') == world_x == 0 and top == BOTTOM
        assert get('hp') == 9 and get('score') == 0 and word('feet') == GROUND
        assert 50 <= get('rats') <= 144 and get('ratHi') == 0
    assert 0 <= camera <= RIGHT and 0 <= top <= BOTTOM
    gfx = files['L1GFX']
    assert ram[0x58000:0x59000] == gfx[:64*64]
    assert ram[0x56800:0x57c00] == files['LOOT'][:PICKUP_BYTES]
    assert ram[0x5fd00:0x60000] == files['LOOT'][PICKUP_BYTES:]
    check_pickups(ram, labels, args.mode)
    assert ram[64*BLANK:64*(BLANK+1)] == bytes(64)
    for addr in (SCREEN, HUD_WRAP):
        token = 0x1000 | ((top & 7) << 13) | ORIGIN
        assert struct.unpack_from('<H', ram, addr)[0] == token, 'HUD fine offset'
    # Each text glyph is followed by solid sky. After reading the tail
    # of the preceding glyph the VIC must paint over the entire old row.
    for col in range(40):
        text = struct.unpack_from('<H', ram, SCREEN+2+2*col)[0]
        tail = struct.unpack_from('<H', ram, HUD_WRAP+2+2*col)[0]
        assert text == 0x1601 or text in range(0x1602, MOON + 1, 2) or text in HUD_ICONS
        assert tail == (text | 1)
        assert ram[64*(text-1):64*text] == bytes([1])*64, 'Unsafe HUD predecessor'
        assert ram[64*tail:64*(tail+1)] == bytes([1])*64
    mask = (0xff << (top % 8)) & 0xff
    assert word('maskData') == (0x98 | mask << 8), 'Wrong HUD mask'
    check_layers(ram, files['L1BACK'], camera, top)
    check_cache(ram, files, labels, camera, top)
    if args.mode == 'play':
        assert world_x > 0 and word('feet') < GROUND and not get('grounded'), 'Jump not captured'
        assert camera == 0 and top == BOTTOM, 'Street jump moved the camera'
    if args.mode == 'scroll':
        assert get('room') == 1 and camera > 400, 'No right crossing'
        assert get('pan') == 1 and abs(centre-144) <= 2, 'Right look-ahead missing'
    if args.mode == 'reverse':
        assert get('room') == 0 and camera > 0 and get('face') == 5, 'No return crossing'
        assert get('pan') == 255 and abs(centre-176) <= 2, 'Left look-ahead missing'
    if args.mode in ('reverse', 'quiet', 'alarm'):
        # The first crow should still exist after the successful swat.
        crow = ram[labels['rats']+1] + 256*ram[labels['ratHi']+1]
        assert ram[labels['foeKind']+1] == 2 and crow != 0xffff
        assert word('points') == (100 if args.mode == 'reverse' else 50), 'Unexpected stun points'
    # The keypad sends no POTX events. Either fixed input level must
    # read as released, including Xemu with sound disabled.
    assert not (get('keys') & 32), 'Idle fire 2 detected as pressed'
    digital = get('keys') & 31
    assert bool(get('ducked')) == (args.mode in ('duck', 'sneak', 'duck-crow', 'nap', 'empty-spot'))
    if args.mode == 'nap':
        assert digital == 2 and get('napTicks') >= 32
    else:
        assert not get('napTicks')
    if args.mode in ('nap', 'short-nap', 'wake'):
        target = MIDPOINT-48 if args.mode == 'wake' else MIDPOINT
        assert abs(world_x-target) <= 6 and word('prevX') == world_x
        assert get('grounded') and get('hp') > 0 and word('feet') == GROUND
        assert not any(get(k) for k in ('hurt', 'attack', 'pan', 'climbing'))
        if args.mode != 'nap':
            assert not digital
    if args.mode == 'empty-spot':
        assert digital == 2 and abs(world_x-(SECTION+256)) <= 6 and word('prevX') == world_x
        assert get('room') == 1 and get('grounded') and word('feet') == GROUND
        assert not any(get(k) for k in ('hurt', 'attack', 'pan', 'climbing'))
    if args.mode == 'duck':
        assert digital == 2 and world_x == word('prevX') == camera == 0
        assert get('grounded') and get('hp') == 9 and word('feet') == GROUND
    if args.mode in ('collect', 'collect2'):
        target = 312 if level == 1 else 320
        assert abs(world_x-target) <= 6 and word('feet') == 584
        assert get('grounded') and get('hp') == 9 and not digital
        assert not any(get(k) for k in ('hurt', 'attack', 'pan', 'climbing'))
    if args.mode == 'injured':
        assert abs(world_x-192) <= 6 and get('hp') == 8 and not get('hurt')
    if args.mode == 'heal':
        assert abs(world_x-110) <= 6 and word('feet') == 472
        assert get('grounded') and not digital
        assert not get('hurt') and get('hp') == 9, 'Expected a healed rat hit'
    if args.mode in ('retry', 'nap-retry', 'loss'):
        assert 320 <= world_x%SECTION+12 < 344 and get('surface') == 3
        assert word('feet') == GROUND and get('grounded') and not digital
    if args.mode in ('respawn', *NAP_RESTARTS):
        target = NAP_RESTARTS.get(args.mode, 0)
        assert world_x == word('prevX') == target and get('room') == target//SECTION
        assert camera == max(0, target-128) and top == BOTTOM and word('feet') == GROUND
        assert get('grounded') and get('hp') == 9
        if args.mode in NAP_RESTARTS:
            assert not get('hurt')
        else:
            assert 0 < get('hurt') < 64
        assert not digital and not any(get(k) for k in ('attack', 'pan', 'climbing', 'resumeDisplay'))
    if args.mode == 'duck-crow':
        assert digital == 2 and world_x == word('prevX') and abs(world_x-382) <= 6
        assert get('grounded') and get('hp') > 0 and word('feet') == GROUND
        assert not any(get(k) for k in ('hurt', 'attack', 'pan', 'climbing'))
    if args.mode in ('quiet', 'alarm'):
        # Both routes stop beyond the same dog, well before the next
        # puddle. No attack, damage flash or held direction should remain.
        assert abs(world_x-726) <= 6 and world_x == word('prevX') and get('room') == 1
        assert not digital and get('grounded') and word('feet') == GROUND
        assert not any(get(k) for k in ('hurt', 'attack', 'pan', 'climbing'))
        assert get('hp') == (9 if args.mode == 'quiet' else 8), 'Unexpected dog damage'
    if args.mode in ('bin', 'bin-jump', 'sneak'):
        assert get('room') == 2 and get('grounded') and not digital
        assert get('hp') > 0 and not get('hurt')
        assert world_x == word('prevX') and get('pan') == 0
        if args.mode == 'bin':
            assert world_x == 1496 and word('feet') == GROUND, 'Stand did not stop Ami'
        elif args.mode == 'sneak':
            # Allow for keypad jitter around 24 one-pixel steps. Walking
            # at full speed or staying blocked would both miss this window.
            assert abs(world_x-1472) <= 4 and word('feet') == GROUND
            assert not get('climbing') and not get('vy') and not get('attack')
        else:
            assert 1472 <= world_x+12 < 1496 and word('feet') == 696, 'Missed stand'
    if args.mode == 'turn':
        assert get('face') == 0 and not digital and get('pan') == 0
        assert abs(centre-144) <= 2, 'Repeated turns lost the right look-ahead'
    if args.mode == 'settle':
        assert get('face') == 5 and not digital and get('grounded')
        assert get('pan') == 0 and 116 <= centre <= 132, 'Camera drifted after short turn'
        assert camera > 0 and top == BOTTOM and world_x == word('prevX')
    if args.mode == 'wall':
        assert 88 <= world_x+12 < 160 and word('feet') == 584, 'Missed wall jump'
        assert get('grounded') and get('hp') == 9 and not get('score')
        assert not any(get(k) for k in ('kickTicks', 'lastWall', 'wallTime'))
    if args.mode == 'slide':
        assert world_x == word('prevX') == 56 and digital == 4 and get('face') == 5
        assert get('wallTime') == 4 and get('wallDir') == 8 and not get('lastWall')
        assert not get('grounded') and get('hp') == 9 and not get('kickTicks')
        assert word('feet') == word('old')+1 and 630 < word('feet') <= 656, 'Expected slow slide'
    if args.mode in ('trellis', 'trellis-top'):
        assert world_x == word('prevX') == 152 and not digital and not get('pan')
        assert get('hp') == 9 and not get('vy') and feet == word('feet')
        assert not any(get(k) for k in ('kickTicks', 'lastWall', 'wallTime', 'landing'))
        if args.mode == 'trellis':
            # Keypad timing can shift the stop by a few ticks. It must stay
            # suspended with no input, clear of the pavement and the ledge.
            assert 672 <= feet <= 688 and top == BOTTOM, 'Lost grip on the trellis'
            assert get('climbing') == 1 and not get('grounded')
        else:
            assert feet == 496 and top == feet-80, 'Missed the suspended stage'
            assert get('grounded') and not get('climbing')
    if args.mode in STREET_STOPS:
        # The fifth PAL frame samples the physical stick but skips
        # the tick that would press Ami into the west face.
        assert bool(get('grounded')) == (args.mode not in ('grip', 'catch'))
        assert not get('last') & 31
        assert digital in ((0, 4) if args.mode == 'grip' else (0,))
        print('Street actions', get('potPhase'), get('covered'), get('escapeStep'))
        if args.mode == 'pigeons':
            assert 0 < get('birdTime') < 60 and get('hp') == 9
        elif args.mode == 'shake':
            assert 0 < get('potPhase') < 37 and get('hp') == 9
        elif args.mode == 'miss':
            assert get('potPhase') == 48 and not get('scatter') and get('hp') == 9
        elif args.mode == 'pot':
            assert get('potPhase') == 48 and get('hp') == 8 and feet == 640
        elif args.mode == 'door':
            assert feet == GROUND and 832 <= world_x+12 < 856
            assert get('surface') == 2 and get('hp') == 9
        elif args.mode in ('works', 'books', 'flowers', 'bakery'):
            stop = {'works': 264, 'books': 488, 'flowers': 1042, 'bakery': 28}[args.mode]
            assert feet == GROUND and abs(world_x-stop) <= 8 and get('hp') == 9
        elif args.mode == 'catch':
            assert get('climbing') and world_x == 152 and 586 <= feet <= 614
        elif args.mode in ('launch', 'drop'):
            assert 110 <= world_x <= 134 and not get('climbing') and not get('attack')
            assert feet == (448 if args.mode == 'launch' else 496)
        elif args.mode == 'roof':
            assert world_x == 1000 and feet == 472 and 584+8-top <= 200
        elif args.mode == 'hatch':
            assert 832 <= world_x <= 850 and feet == 472 and 584+8-top <= 200
        elif args.mode == 'garden':
            assert world_x == 1160 and feet == 448 and 584+8-top <= 200
        elif args.mode == 'tower':
            assert feet == 336 and 2832 <= world_x <= 2874 and 448+8-top <= 200
        elif args.mode == 'shop':
            assert feet == 640 and 164 <= world_x <= 188
        elif args.mode == 'alley':
            assert world_x == 760 and feet == 640
        elif args.mode == 'grip':
            assert world_x == 736 and get('grip') and get('wallDir') == 8
        elif args.mode == 'kick':
            assert feet == 472 and 784 <= world_x <= 826
        elif args.mode == 'sill':
            assert feet == 496 and get('covered')
        elif args.mode in ('reward', 'biscuit', 'look'):
            if args.mode == 'look':
                assert not get('looking') and 48 <= feet-top <= 108
            assert not get('covered') and not get('rewardPhase')
            assert feet == (496 if args.mode == 'biscuit' else 448)
            assert ram[labels['got']+10] == int(args.mode == 'biscuit')
        elif args.mode == 'knot':
            assert feet == 640 and not get('escapeStep')
        else:
            assert feet == 584 and get('escapeStep') == 10
    if args.mode == 'awning':
        assert get('room') == 2 and 0 < top < 248 and top % 8, 'Missed the upper climb'
        # The orange awning at (143, 31) now lies inside the narrower
        # cache. The HUD raster and predecessor tests above still apply.
        awning = 0x40000 + ((143 % CACHE_COLS)*32 + 31)*64
        assert ram[awning+56:awning+64] == bytes([24])*8, 'Awning missing in street 3'
    if args.mode == 'climb':
        assert word('feet') == 472 and get('grounded') and 0 < top < 384 and top % 8
        assert get('score') == 2, 'Missed a fish'
    if args.mode in ('vertical', 'summit'):
        assert top == 0 and word('feet') < 65 and not get('grounded')
        assert bool(get('keys') & 8) == (args.mode == 'summit')
    if args.mode == 'fall':
        assert 128 < top < 440 and 12 < get('vy') <= 32 and get('keys') & 8
        assert 256 < word('feet') < 584 and not get('grounded')
    frames = Path('gen/ami_frames.bin').read_bytes()
    # Each bank has an extra trailing guard. The next bank starts with
    # its own identical zero guard, so use one continuous pose index.
    wall = files['AMIWALL']
    assert len(wall) == (FIRST_DUCK-RESIDENT_POSES)*1024+64 and wall[-64:] == bytes(64)
    streamed = wall[:-64] + files['AMISNEAK']
    poses = ami_lookup(files['AMIRRB'], streamed, frames)
    ami = check_rrb(ram, get, camera, top, feet, world_x, dx, poses, streamed)
    check_picture(args.mode, ram, files, labels, camera, top, feet, ami, get('hurt') > 0, frames)
    print('Xemu OK: parallax, collision map, cache slots, pinned glyphs, poses, screen, camera and input')


if __name__ == '__main__':
    main()
