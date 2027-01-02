"""Windows Xemu Stage 8h smoke test. Run in build/ after tools/build.py.

--audio captures Xemu's stereo mix in xemu-<mode>.wav with any route.
--chapters selects the courtyards with two right presses on the title.
--help-page wraps left to the gardens and opens the controls with up.
--help-key opens the controls using H on the keyboard.
--tips opens the controls with up and turns to the tips with right.
--choose closes help with fire and starts the selected courtyards on a new press.
The calls, effects, animals, previous and original modes need --define AUDIO_TEST_KEYS.
--calls pauses the music at the title, plays the two samples and resumes.
--effects isolates all five bird cues and four scenery cues in order.
--animals isolates the dog, fox, marten, rat and hedgehog in order.
--forest-music records the forest theme from its first beat past the loop.
--yard-music records the courtyard theme from its first beat past the loop.
--yard-previous and --street-previous press B once to play the 6e tracks.
--yard-original and --street-original press B twice for the 6b1 and 6c mixes.
--street-music records the street theme from its first beat past the loop.
--garden-music records the garden theme from its first beat past the loop.
Use --audio alone for the title or --audio --exit-play to check muting.
--roof-dodge, --roof-safe and --scan exercise a long DOWN hold and release.
--intro catches the walk to the cat flap. --forest waits for the full sequence.
--forest-end and --yard-end capture the courtyard and street chapter cards.
--cradle rides the first street platform. --market stops by the clock.
--watch shows Toffi facing the flap just before the flash. --lily rides a pad.
--chestnut catches the canopy warning. --chestnut-hit waits for the impact.
--chestnut-ledge stands beneath a fixed chestnut until a drop would be over.
--yard-pot catches the first pot in the courtyard during its RRB warning.
--forest-web and --garden-cord stop just before the two paw strikes.
--garden-swing rides the seat. --garden-clear checks all three fish backgrounds.
--finish captures the garden chapter card after the street passage.
--score-finish waits for the garden card to expire before walking.
--chapter-skip walks into the gardens while holding the dismissing fire press.
--cellar enters the hidden room. --cellar-back collects all fish and returns.
--line climbs the drainpipe and stops on the laundry line.
--carton crushes the top box. --spring reaches the upper landing from a bin.
--van stops on the tea stall canopy (legacy switch). --mousehole checks a rat hiding under the arch.
--home completes the gardens. --restart returns from there to the title.
Allow --wait seconds for boot (44 in the PAL test runs).
Each run uses an isolated Xemu instance and a disposable SD image.
The optional input passes send keyboard events only to that child window.
No monitor port, special test opcodes or changes to the game are required.
"""
import argparse
from array import array
import math
import ctypes
from ctypes import wintypes
import os
from pathlib import Path
import re
import shutil
import subprocess
import struct
import tempfile
import time
import wave

from PIL import Image

import d81

from verify_loader import SLOTS, TERRAIN_BASE as COLLISION, assets, expand_collision, symbols
from verify_route import HALF, SECOND, BASKET_TICK, STREET_TICKS, route_keys
from verify_pace import awning_keys, dog_keys, trellis_keys, view

WIDTH, HEIGHT = 4096, 768
RIGHT, BOTTOM = WIDTH-320, HEIGHT-200
GROUND = HEIGHT-24
GOAL = WIDTH-48
SECTION = 512
CACHE_COLS = 41
PICKUP_WORDS = (0x1568, 0x1590, 0x15b8)  # First fish, biscuit and coils
PICKUP_BYTES = 152*64
STRIDE = 192
SCREEN = 0x8500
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
FIRST_WASH = FIRST_NAP + 8
POSES = FIRST_WASH + 13
LEFT_SLIDE = range(92, 97)
ACTOR_FIRST = 0x1640
WALL_BUFFER = 0x59c00
WALL_WORDS = (0x1671, 0x1675, 0x1679, 0x167d)
GUIDE_WORDS = (*range(0x1692, 0x16a0), *range(0x7d9, 0x7df))
# Route timings count game ticks. Boot, key holds outside play and BASIC
# still use wall-clock seconds independently of the gameplay rate.
GAME_HZ = 40
LEVEL_SECONDS = 390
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
MIDPOINT = WIDTH//2+12
TO_BASKET = BASKET_TICK
NAP_ROUTES = {'nap': TO_BASKET+70, 'exit-nap': TO_BASKET+70,
              'short-nap': TO_BASKET+50, 'wake': TO_BASKET+115}
RERUN = ('rerun',)
TITLES = ('title', 'loss-title', *RERUN)
FOE_ROUTES = {'stun-crow': 316, 'stun-dog': 373, 'return-crow': 438, 'return-dog': 495}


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


def crow_keys(t, hold):
    # Drop through the awning and the lower platform. A single drop
    # stops at y=640, above the bicycle-rack crow's trigger zone.
    if t < 163:
        return route_keys(t)
    if t < 187:
        return 8
    if t < 193:
        return 0
    return 2 | (16 if 195 <= t < 195+hold or 217 <= t < 217+hold else 0)


def collect_keys(t, hold, stop=156):
    # Reach the level top of the first pier.
    jump = any(0 <= t-start < hold for start in (22, 69, 106))
    return (8 if t < stop else 0) | int(jump)


def respawn_keys(t, hold):
    # Take the two low fish and the coils, then wait in the next puddle.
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
    if mode.endswith('crow'):
        if t < 217:
            return crow_keys(t,4)
        if t < 221 or 226 <= t < 230:
            return 16
        if 239 <= t < 299:
            return 8 | int(t < 243)
        return 0
    return awning_keys(t, hold=4) if t < 353 else 0


def nap_keys(t, mode):
    if t < TO_BASKET:
        return route_keys(t) if t < HALF+SECOND-66 else 8
    t -= TO_BASKET
    if t < 12:
        return 0
    if mode == 'short-nap':
        return 2 if t < 34 else 0
    if mode == 'wake' and t >= 60:
        return 4 if t < 84 else 0
    return 2


STREET_STOPS = {'roof-dodge': 505, 'roof-safe': 568, 'scan': 399, 'eis-return': 1104,
                'door': 711, 'works': 170, 'books': 270, 'pigeons': 219, 'flowers': 598, 'bakery': 70,
                'cellar': 632, 'cellar-back': 980, 'line': 932, 'eis': 1057,
                'carton': 388, 'spring': 626, 'van': 918, 'mousehole': 1122,
                'catch': 112, 'launch': 187, 'drop': 229, 'roof': 595, 'hatch': 514,
                'garden': 777, 'tower': HALF+500, 'shop': 106,
                'miss': 155, 'shake': 121, 'pot': 155, 'sill': 285, 'reward': 333, 'biscuit': 401, 'look': 480, 'kick': 667, 'alley': 644, 'grip': 620,
                'knot': 694, 'escape': 729}


def street_keys(t, mode):
    # Reach the first alley after the trolley. For the slide, jump
    # into the left wall and hold it past the grip interval.
    if mode in ('slide', 'grip'):
        if t < 584:
            return route_keys(t)
        if t < 595:
            return 0
        return 5 if t < 599 else 4
    if mode == 'wall':
        return route_keys(t) if t < 656 else 0
    if mode == 'carton':
        return route_keys(t) if t < 310 else int(310 <= t < 314)
    if mode == 'spring':
        if t < 553:
            return route_keys(t)
        return 5 if 574 <= t < 579 else 4 if 579 <= t < 599 else 0
    if mode == 'van':
        if t < 850:
            return route_keys(t)
        return 9 if t < 854 else 8 if t < 877 else 0
    if mode == 'mousehole':
        return route_keys(t) if t < 950 else 0
    if mode in ('roof-dodge', 'roof-safe'):
        if t < 466:
            return route_keys(t)
        if t < 482:
            return 8
        return 2 if t < 557 else 0
    if mode in ('eis', 'eis-return'):
        # Follow the laundry line, hop onto the high window, then
        # deliberately drop through to meet the bird on the lower sill.
        if t < 912:
            return street_keys(t, 'line')
        if t < 973:
            return 9 if 936 <= t < 940 else 8
        if 985 <= t <= 987:
            return 18
        return 2 if t >= 1040 else 0
    if mode == 'line':
        if t < 576:
            return route_keys(t)
        if t < 695:
            return 8 | (16 if t % 10 < 4 else 0)
        if 710 <= t < 857:
            return 1
        return 8 if 862 <= t < 912 else 0
    if mode in ('cellar', 'cellar-back'):
        # Walk off the first roof and settle at X=1046. Release right
        # and fire completely before tapping down in front of the hatch.
        if t < 578:
            return route_keys(t)
        if t < 613 or mode == 'cellar':
            return 2 if 596 <= t < 603 else 0
        t -= 613
        # Step down all three shelves and jump back to the high window.
        if t < 105:
            return 4
        if 115 <= t < 118:
            return 2  # A press on the floor cannot leave the room.
        if 123 <= t < 228:
            return 8 | int(any(start <= t < start+4 for start in (124,159,201)))
        return 2 if 280 <= t < 287 else 0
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
    if mode == 'scan':
        return 2 if t >= 340 else street_keys(t, 'look')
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
    # Hold still on the deck long enough to check Toffi's waiting pose.
    stops = dict(pot=114, alley=584, kick=656, knot=677, escape=701)
    if t >= stops[mode]:
        return 0
    if mode == 'pot' and t >= 100:
        return 8
    return route_keys(t) & (15 if mode == 'knot' and t >= 650 else 255)


DENS = {'forest-den': 1, 'yard-den': 2, 'garden-den': 4, 'garden-clear': 4}
TIES = {'forest-web': 1, 'garden-cord': 4}
CROSSINGS = {'chestnut':1, 'chestnut-hit':1, 'chestnut-ledge':1, 'yard-pot':2, 'yard-return':2, 'garden-rail':4}
# Loop ticks, Attic bank, start in bank and bytes per 50 Hz frame.
# Zero stride is a page-aligned CW6 song. The street loop lasts 76.8 s.
MUSIC_ROUTES = {'forest-music': (4800, 0x18, 0, 0), 'yard-music': (4800, 4, 0xb000, 0),
                'street-music': (3840, 4, 0xd100, 0), 'garden-music': (3840, 0x19, 0x8000, 0),
                'yard-previous': (1400, 8, 0x7100, 17), 'street-previous': (1600, 9, 0, 20)}
MUSIC_ROUTES['yard-original'] = MUSIC_ROUTES['yard-previous']
MUSIC_ROUTES['street-original'] = MUSIC_ROUTES['street-previous']
# Keypad joystick presses. No simulated top-row chapter shortcuts.
TITLE_KEYS = {'chapters': (6, 6), 'help-page': (4, 8), 'tips': (8, 6),
              'choose': (6, 6, 2, 5, 5)}
TITLE_PAGES = {'chapters': (2, 0), 'help-page': (4, 5), 'help-key': (0, 5), 'tips': (0, 6)}
ARRIVALS = ('forest-end', 'yard-end', 'finish')
CONTINUE = ('score-finish', 'chapter-skip')
STREET_END = ('finish', *CONTINUE)
CARDS = {'forest-end': 1, 'yard-end': 2, 'finish': 3, 'retry': 4,
         'nap-retry': 5, 'timeout': 6, 'loss': 8, 'home': 9}
STORY = {**DENS, **TIES, **CROSSINGS, **dict.fromkeys(TITLE_PAGES, 0), 'choose': 2,
         'watch': 0, 'lily': 1, 'yard-rail': 2, 'garden-swing': 4, 'garden-flap': 4, 'forest-deck': 1, 'intro': 0, 'forest': 1, 'woods': 1, 'courtyard': 2, 'street': 3,
         'gardens': 4, 'skip': 1, 'menu': 0, 'home': 4,
         'forest-music': 1, 'yard-music': 2, 'yard-original': 2, 'street-music': 3,
         'street-original': 3, 'garden-music': 4, 'yard-previous': 2, 'street-previous': 3,
         'forest-end': 2, 'yard-end': 3, 'forest-shaft': 1}


def select_leg(hwnd, n):
    send_key(hwnd, ord('0')+n, 1+n)
    time.sleep(.10)
    send_key(hwnd, ord('0')+n, 1+n, True)
    time.sleep(.30)


def story_play(hwnd, mode):
    def fire():
        send_key(hwnd, 0x65, 0x4c)
        time.sleep(.12)
        send_key(hwnd, 0x65, 0x4c, True)
    if mode == 'help-key':
        send_key(hwnd, ord('H'), 0x23)
        time.sleep(.12)
        send_key(hwnd, ord('H'), 0x23, True)
        time.sleep(.16)
        return
    if mode in TITLE_KEYS:
        scans = {2: 0x50, 4: 0x4b, 5: 0x4c, 6: 0x4d, 8: 0x48}
        for key in TITLE_KEYS[mode]:
            # Hold through multiple PAL frames, then sample neutral before
            # another press of the same direction or fire button.
            send_key(hwnd, 0x60 + key, scans[key])
            time.sleep(.12)
            send_key(hwnd, 0x60 + key, scans[key], True)
            time.sleep(.16)
        return
    if mode in MUSIC_ROUTES:
        # Separate the title from the first beat with silence. Changing
        # worlds while muted selects the new song but leaves it at row 0.
        for mute in (True, False):
            send_key(hwnd, ord('S'), 0x1f)
            time.sleep(.09)
            send_key(hwnd, ord('S'), 0x1f, True)
            if mute:
                time.sleep(.6)
                select_leg(hwnd, STORY[mode])
                presses = 2 if mode.endswith('-original') else int(mode.endswith('-previous'))
                for _ in range(presses):
                    time.sleep(.45)
                    send_key(hwnd, ord('B'), 0x30)
                    time.sleep(.09)
                    send_key(hwnd, ord('B'), 0x30, True)
        # Allow extra time for the return of the opening phrase and
        # for drift of the SDL disk clock relative to the PAL timer.
        time.sleep(MUSIC_ROUTES[mode][0]/50+8)
        return
    if mode in ('intro','watch','skip','forest'):
        fire()
        if mode == 'skip':
            time.sleep(.45)
            fire()
        time.sleep({'intro': 2.92, 'watch': 4.29, 'forest': 5.55, 'skip': .6}[mode])
        return
    if mode == 'menu':
        select_leg(hwnd, 4)
        send_key(hwnd, ord('M'), 0x32)
        time.sleep(.15)
        send_key(hwnd, ord('M'), 0x32, True)
        time.sleep(.35)
        return
    if mode in (*DENS,*TIES,*CROSSINGS,'lily','yard-rail','garden-swing','garden-flap','forest-deck','forest-end','yard-end','home','forest-shaft'):
        from verify_trails import trail_keys, FINISH
        level = {'forest-end':1, 'yard-end':2}.get(mode,STORY[mode])
        select_leg(hwnd, level)
        old = 0
        start = time.monotonic()
        ticks = {'chestnut':62, 'chestnut-hit':62, 'chestnut-ledge':90, 'yard-pot':348,
                 'yard-return':1565, 'garden-rail':1565, 'lily':158, 'yard-rail':276, 'forest-web':640, 'garden-cord':720, 'forest-shaft':410, 'garden-swing':520,'garden-flap':FINISH[4]-56, 'forest-deck':700,
                 'forest-den':585, 'yard-den':693, 'garden-den':663,'garden-clear':663}.get(mode,FINISH[level]+12)
        # Separate the two joystick axes at the first trellis. Xemu can
        # sample a diagonal when two key events share a single frame.
        # The swing also moves for 15 ticks during direct selection.
        # Reclaim both delays from the wait on the left bank.
        schedule = list(range(ticks+1))
        if level == 1:
            if ticks > 1121:
                schedule[1041:1121] = [None]*3 + [1041]*84 + [None]*3
            if ticks > 110:
                schedule[110:110] = [None]*113
            if mode in ('chestnut-hit', 'chestnut-ledge'):
                schedule.extend([None]*24)
        if level == 2:
            if ticks > 2022:
                schedule[1966:2022] = [None]*3 + [1966]*60 + [None]*3
            # Reclaim the extra 40 wall and ten vine ticks on the bank.
            schedule[1410:1460] = []
            if ticks > 807:
                schedule[751:807] = [None]*3 + [751]*60 + [None]*3
            if ticks > 535:
                # Run up to the wall first so the jump sequence starts
                # from rest even if a key arrived a frame early on the rail.
                schedule[447:535] = [446]*28 + [447+i%20 for i in range(100)]
            schedule[190:205] = []
        if level == 4:
            if ticks > 1714:
                schedule[1657:1714] = [None]*3 + [1657]*61 + [None]*3
            schedule[1400:1410] = []
            if ticks > 1219:
                schedule[1162:1219] = [None]*3 + [1162]*61 + [None]*3
            schedule[455:480] = []
            schedule[88:148] = [None]*3 + [88]*64 + [None]*3
        for elapsed,t in enumerate(schedule):
            time.sleep(max(0,start+elapsed/GAME_HZ-time.monotonic()))
            if t is None or t == ticks:
                new = 0
            else:
                new = trail_keys(level,t) if t < FINISH[level] else 8
            if mode in ('chestnut', 'chestnut-hit') and t is not None and 42 <= t < 46:
                # Jump onto the first branch beneath the canopy at x=128.
                new |= 1
            if level == 1 and t is not None and 367 <= t < 373:
                # The forest shaft accepts takeoff on ticks 367..371.
                # Centre the press so host scheduling can vary by two ticks.
                new = (new & ~1) | int(t >= 369)
            if t is not None and level == 2 and ticks > 535 and 447 <= t < 467:
                new = 8 | int(t < 451)
            if t is not None and level == 2 and 807 <= t < 841:
                # After the climb, hold the swat through the knot and
                # leave a wider landing margin on the deployed walkway.
                new = 8 | 16*(817 <= t < 825) | int(835 <= t < 839)
            if t is not None and mode in DENS and ticks-22 <= t < ticks:
                new = 8 | (new & 16)  # walk the last stretch at ground level
            for bit,num,scan in ((8,6,0x4d),(16,5,0x4c),(1,8,0x48),(2,2,0x50)):
                if (old ^ new) & bit:
                    send_key(hwnd,0x60+num,scan,not(new & bit))
            old = new
        if mode in ('forest-end','yard-end','home'):
            time.sleep(.15)
            fire()  # Dismiss the results before the chapter card or homecoming.
        if mode in DENS:
            time.sleep(.30)
            if mode == 'yard-den':
                # Drop through the low decking in front of the workshop.
                send_key(hwnd,0x62,0x50)
                fire()
                send_key(hwnd,0x62,0x50,True)
                time.sleep(.42)
            send_key(hwnd,0x62,0x50)
            time.sleep(.16)
            send_key(hwnd,0x62,0x50,True)
            if mode == 'garden-clear':
                time.sleep(.25)
                send_key(hwnd,0x64,0x4b)
                time.sleep(123/GAME_HZ)
                send_key(hwnd,0x64,0x4b,True)
        time.sleep(.12 if mode in ('chestnut', 'yard-pot') else .50)
        return
    select_leg(hwnd, STORY[mode])


def play(hwnd, mode):
    if mode in ('restart', 'exit-win'):
        story_play(hwnd, 'home')
        if mode == 'restart':
            send_key(hwnd, 0x65, 0x4c)
            time.sleep(.15)
            send_key(hwnd, 0x65, 0x4c, True)
            time.sleep(.4)
        return
    if mode in STORY:
        return story_play(hwnd, mode)
    select_leg(hwnd, 3)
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
        schedule = list(range(duration))
        if duration > 281:
            # Number key and initial paw press advanced the trolley.
            # Shorten the wait, retaining every movement and dismount.
            schedule[260:281] = []
        for elapsed,t in enumerate(schedule):
            time.sleep(max(0, start+elapsed/GAME_HZ-time.monotonic()))
            new = route_keys(t, level) if t <= HALF+SECOND-66 else 8
            for bit, number, scan in ((8, 6, 0x4d), (2, 2, 0x50), (16, 5, 0x4c), (1, 8, 0x48)):
                if (old ^ new) & bit:
                    key(number, scan, not (new & bit))
            old = new

    def lose_life():
        # Ticks 160..165 drop onto the puddle. Aim near its centre
        # and release the running swat before the down + fire press.
        key(6, 0x4d)
        run_street(163)
        key(6, 0x4d, True)
        key(5, 0x4c, True)
        key(2, 0x50)
        time.sleep(8/GAME_HZ)
        key(5, 0x4c)
        time.sleep(4/GAME_HZ)
        key(5, 0x4c, True)
        key(2, 0x50, True)
        time.sleep(780/GAME_HZ)

    if mode == 'start':
        return
    if mode == 'timeout':
        # Real PAL countdown at the safe starting position.
        time.sleep(LEVEL_SECONDS+2)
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
        'wall': (street_keys, 'wall', 680),
        'slide': (street_keys, 'slide', 656),
        'trellis': (trellis_keys, True, 165),
        'trellis-top': (trellis_keys, False, 245),
        'quiet': (dog_keys, True, 740),
        'alarm': (dog_keys, False, 740),
        'duck-crow': (crow_keys, 4, 326),
        'collect': (collect_keys, 5, 180),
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
        schedule = list(range(duration))
        if mode in ('cellar', 'cellar-back'):
            # Include the 201 trolley ticks on the approach. Keep the
            # room replay shared with verify.py and verify_hideouts.py.
            schedule.extend(range(duration, duration+201))
            def route(t, option):
                return route_keys(t) if t < 578+201 else street_keys(t-201, option)
        if mode in (*NAP_ROUTES, 'quiet', 'alarm', 'alley', 'slide', 'wall', 'grip', 'kick',
                    'cellar', 'cellar-back'):
            schedule[260:281] = []
        for elapsed,t in enumerate(schedule):
            time.sleep(max(0, start + elapsed/GAME_HZ - time.monotonic()))
            new = route(t, option)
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
    if mode in ('seam', *STREET_END, 'passage', 'cradle', 'market'):
        stop = {'passage': STREET_TICKS-48, 'market': HALF+1024,
                'cradle': 393, 'seam': HALF+22}
        run_street(stop.get(mode, STREET_TICKS+24))
        key(5, 0x4c, True)
        key(6, 0x4d, True)
        if mode in STREET_END:
            time.sleep(.15)
            key(5, 0x4c)
            time.sleep(.12)
            key(5, 0x4c, True)
            time.sleep(.12)
        if mode in CONTINUE:
            if mode == 'chapter-skip':
                time.sleep(.10)  # Let the release reach the PAL input scan.
                key(5, 0x4c)
            else:
                time.sleep(2.2)  # More than 100 PAL frames with neutral input.
            key(6, 0x4d)
            time.sleep(.16)  # Shorter than a paw strike, well inside the skip window.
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


def check_audio(raw, mode):
    # Xemu requests AUDIO_S16SYS stereo. The Windows host is little endian.
    # SDL holds the raw file exclusively until the child has shut down.
    log = Path('xemu.log').read_text(encoding='utf-8', errors='replace')
    fmt = re.search(r'AUDIO: initialized .*?, (\d+) Hz, 2 channels', log)
    assert fmt and raw.is_file(), 'No stereo capture from SDL disk driver, see xemu.log'
    rate = int(fmt[1])
    frames, remainder = divmod(raw.stat().st_size, 4)
    assert not remainder and frames >= rate, 'Incomplete stereo capture'
    dest = f'xemu-{mode}.wav'
    exiting = mode.startswith('exit-')
    with raw.open('rb') as src, wave.open(dest, 'wb') as out:
        out.setparams((2, 2, rate, frames, 'NONE', 'not compressed'))
        while chunk := src.read(65536):
            out.writeframesraw(chunk)
        # Ignore startup and disk activity. Exit routes include the time
        # spent typing PRINT 12345 after holding X for a quarter second.
        window = 6 if exiting or mode == 'calls' else 2
        window = {'effects': 8, 'animals': 5}.get(mode, window)
        if mode in MUSIC_ROUTES:
            window = math.ceil(MUSIC_ROUTES[mode][0]/50)+4
        src.seek(4*max(0, frames - window*rate))
        samples = array('h', src.read())

    def ac_rms(channel):
        mean = sum(channel) / len(channel)
        return math.sqrt(max(0, sum(x*x for x in channel) / len(channel) - mean*mean))

    left, right = samples[::2], samples[1::2]
    rms = ac_rms(left), ac_rms(right)
    clipped = sum(x in (-32768, 32767) for x in samples)
    print(f'{dest} {rate} Hz, {frames/rate:.2f} s, final window L/R RMS '
          f'{rms[0]:.1f}/{rms[1]:.1f}, peak {max(map(abs, samples))}, '
          f'{clipped} clipped samples, stereo difference {left != right}')
    assert min(rms) > 8, 'Missing game audio on one or both channels'
    assert clipped*1000 < len(samples), 'Excessive clipping in the game mix'
    if mode in MUSIC_ROUTES:
        assert len(left) == window*rate and not clipped and left != right
        for i in range(0, len(left), 2*rate):
            assert min(ac_rms(c[i:i+2*rate]) for c in (left, right)) > 8, ('Silent channel', mode, i/rate)
    if exiting:
        assert max(ac_rms(c[-rate//4:]) for c in (left, right)) < 8, 'Audio still playing after X'
    if mode == 'calls':
        # Inspect the separated calls with music muted. Use ranges to
        # tolerate host scheduling and the SDL disk driver's clock.
        def segment(begin, end):
            return max(ac_rms(c[-round(begin*rate):-round(end*rate)]) for c in (left, right))
        meow, hiss = segment(3.9,3.3), segment(2.45,1.9)
        floor = min(segment(t/10, t/10-.12) for t in (41,42,43,44))
        assert floor < 25 and min(meow, hiss, segment(.9,.2)) > 150, (floor, meow, hiss)
        print(f'Muted floor {floor:.1f}, meow {meow:.1f}, hiss {hiss:.1f}, score resumed')
    if mode in ('effects', 'animals'):
        # Find complete calls between silences, independently of host
        # scheduling. Exclude any title music before the first gap.
        n = rate//50
        quiet = 0
        bursts = []
        for i in range(0, len(left)-n, n):
            level = max(ac_rms(c[i:i+n]) for c in (left,right))
            if level < 50:
                quiet += 1
                continue
            if quiet >= 5:
                bursts.append(0)
            if bursts:
                bursts[-1] = max(bursts[-1], round(level))
            quiet = 0
        print(mode, 'peak 20 ms RMS:', bursts)
        if mode == 'effects':
            assert len(bursts) == 9 and min(bursts) > 80, bursts
        else:
            assert len(bursts) == 5 and min(bursts) > 60, bursts
            assert max(bursts[3:]) < min(bursts[:3]), bursts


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
    if args.audio:
        # Xemu skips both SID and DMA rendering with -nosound. Let SDL
        # pace its disk writer from the actual buffer size and sample rate.
        cmd.remove('-nosound')
        env.update(SDL_AUDIODRIVER='disk', SDL_DISKAUDIOFILE=str(temp / 'mix.raw'))
        env.pop('SDL_DISKAUDIODELAY', None)
    with open('xemu.log', 'wb') as log:
        proc = subprocess.Popen(cmd, cwd=temp, env=env, stdout=log, stderr=log,
                                startupinfo=info, creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            time.sleep(args.wait)
            hwnd = game_window(proc)
            if args.mode in ('effects','animals'):
                cues = [('T',0x14)]*5 if args.mode == 'animals' else [('V',0x2f)]*5 + [('G',0x22)]*4
                for letter, scan in [('S',0x1f)] + cues:
                    send_key(hwnd, ord(letter), scan)
                    time.sleep(.09)
                    send_key(hwnd, ord(letter), scan, True)
                    time.sleep(.68)
            elif args.mode == 'calls':
                for letter, scan, delay in [('S',0x1f,.65), ('A',0x1e,1.42),
                                             ('F',0x21,1.17), ('S',0x1f,1.30)]:
                    send_key(hwnd, ord(letter), scan)
                    time.sleep(.09)
                    send_key(hwnd, ord(letter), scan, True)
                    time.sleep(delay)
            elif args.mode not in ('title','exit-title'):
                play(hwnd, args.mode)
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
    if args.audio:
        check_audio(temp / 'mix.raw', args.mode)
    return (temp / 'ram.bin').read_bytes()


def check_basic(ram, labels, mode, screen, prg):
    # X restores the original PRG tail, including any bytes that doubled
    # as collision data while the game was running. RUN needs the full image.
    start, end = labels['loaderImage'], labels['prgEnd']
    load, = struct.unpack_from('<H', prg)
    assert end == load + len(prg)-2 and ram[start:end] == prg[2+start-load:], 'Loader not restored'
    state = {'exit-title': 0, 'exit-play': 1, 'exit-nap': 1, 'exit-win': 2,
             'exit-loss': 3, 'exit-retry': 4}[mode]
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
    # The complete street loads once before play.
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
    start = labels['ld_msg_ready']
    banner = b'CATWALK65 1.1 RC1'
    assert ram[start:start+len(banner)] == banner, 'Incorrect stage banner'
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


def card_pose(ram):
    """Resolve the four copied strips from the original 32 by 24 poses."""
    data = ram[WALL_BUFFER:WALL_BUFFER+1088]
    assert all(not any(data[i:i+64]) for i in range(0, 1088, 256)), 'Ami strip guards'
    pixels = b''.join(data[64+x*256+y*8:72+x*256+y*8] for y in range(24) for x in range(4))
    frames = Path('gen/ami_frames.bin').read_bytes()
    for pose in range(RESIDENT_POSES):
        if pixels == frames[pose*768:(pose+1)*768]:
            return pose
    raise AssertionError('No complete resident Ami pose in the card buffer')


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
            if get('cardShown'):
                assert first == WALL_WORDS, 'Ami still points to card artwork'
            if first == WALL_WORDS and not get('wallCache'):
                assert get('cardShown')
                pose = card_pose(ram)
            elif first == WALL_WORDS:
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


def check_ami_pixels(image, colors, frames, ami, blinking, files, card_y):
    # A screenshot can predate the final RAM dump. Match the silhouette
    # and every coloured pixel against a single complete pose, even in
    # motion. Find Ami by her unique colours, then check the shared
    # highlights as well. Xemu drops red bit zero.
    palette = [(r & 254, g, b) for r, g, b in colors]
    ink = {color: i for i, color in enumerate(palette) if i >= 32}
    assert len(ink) == 16 and set(ink).isdisjoint(palette[:32])
    # Only actual glyphs can share an ink. Counting scene commands
    # or cellar map words as pixels hid most of the fur palette once
    # the fish started using Ami's brilliant whites and blues.
    foes, loot = files['FOES'], files['LOOT']
    art = foes[:71*512] + foes[71*512+167*64:] + loot[:452*64] + loot[0x7880:]
    art += files['AMISNEAK'][44*1024+64:44*1024+64+21*34*26]
    art += files['AMIWALL'][61*1024+64:]
    shared = set(art) & set(ink.values())
    assert len(ink)-len(shared) >= 8
    pixels = [(x, y, ink[c]) for y in range(200) if y not in card_y for x in range(320)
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
        print('Crow back on the bicycle rack at phase', field('foePhase'))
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


def check_picture(mode, ram, files, labels, camera, top, feet, ami, blinking, frames, card_rows):
    # PAL screenshot has a doubled 320x200 field at (80,88). Sample the
    # first physical pixel in each pair. The VIC drops red bit zero here.
    image = Image.open(f'xemu-{mode}.png').convert('RGB')
    palette = Path('gen/palette.bin').read_bytes()
    colors = [tuple(v % 16*16 + v//16 for v in palette[i::48]) for i in range(48)]
    gfx = files['L1GFX']
    card_y = range(card_rows.start*8-top%8, card_rows.stop*8-top%8)
    shown = check_ami_pixels(image, colors, frames, ami, blinking, files, card_y)
    if mode in ('duck', 'sneak', 'duck-crow', 'eis', 'eis-return', 'roof-dodge', 'scan', 'empty-spot'):
        assert shown == ami[2] == FIRST_DUCK, ('Crouch pose', shown, ami[2])
    if mode == 'nap':
        assert FIRST_NAP <= shown < FIRST_WASH and FIRST_NAP <= ami[2] < FIRST_WASH, ('Nap poses', shown, ami[2])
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

    if mode in ('title', 'bakery', 'alley'):
        # The screen and the RAM dump can be a tail beat apart.
        # Require one whole pose, including eyes, paws and tail.
        guide = files['AMISNEAK'][44*1024+64:]
        if mode == 'alley':
            assert ram[labels['alleyTime']] == 44, ram[labels['alleyTime']]
            x, y, poses = 736, 560-26, (19, 20)
        else:
            x, y = (64, 670) if mode == 'title' else (120, 614)
            poses = range(5)
        assert ram[labels['guideShown']]
        for pose in poses:
            if all(matches(x-camera+i%34, y-top+i//34, ink)
                   for i, ink in enumerate(guide[884*pose:884*(pose+1)]) if ink):
                print('Complete Toffi pose', pose, 'at', x, y)
                break
        else:
            raise AssertionError('No complete pose for Toffi')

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

    if mode == 'cellar':
        # The room uses an opaque 40x24 screen. Compare every visible
        # background pixel except the 32x24 RRB pose checked above.
        for y in range(8, 200):
            for x in range(320):
                if ax <= x < ax+32 and ay <= y < ay+24:
                    continue
                word, = struct.unpack_from('<H', ram, STREET+(y//8)*STRIDE+2*(x//8))
                ink = ram[64*word+(y % 8)*8+x % 8]
                assert matches(x, y, ink), ('Cellar pixel', x, y, ink)
        print('Cellar pixels, Ami and HUD match')
        return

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
        for (u, v), pixels in scene_stamps(ram, labels, camera, top, files, delta):
            for j, ink in enumerate(pixels):
                if ink:
                    back = 0x40000+64*((u % CACHE_COLS)*32+v % 32)+j
                    moving.setdefault((u*8+j%8, v*8+j//8), {ram[back]}).add(ink)

    def sample(left, y0):
        sky_count = city_count = front_count = 0
        # A few representative rows first reject an adjacent wrong pose.
        probes = (48, 65, 92, 113, 127)
        for y in (*probes, *(j for j in range(8, 200) if j not in probes)):
            if y in card_y:
                continue  # check_card compares these pixels independently with the disk.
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
                if not overlay and glyph in GUIDE_WORDS:
                    continue  # Toffi is checked separately, including his moving tail.
                if not overlay and ACTOR_FIRST <= glyph < ACTOR_FIRST+48:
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
        assert sky_count + city_count + front_count > 320*(130-len(card_y))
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


def check_layers(ram, backdrop, camera, top, card_rows):
    # The assembly selects 41 contiguous FCM words from a 256-byte
    # row. Decode the X and Y displacement directly in screen pixels.
    for row in range(1, 26):
        addr = SCREEN + row*STRIDE
        front = struct.unpack_from('<H', ram, addr+44*2)[0]
        shift = 0 if row in card_rows else camera % 8
        assert front == 0x1000 + ORIGIN - shift, ('Street GOTOX', row, hex(front))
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


def scene_stamps(ram, labels, camera, top, files, delta=0):
    """Project the independent stamp lists from the disk against the viewport."""
    clock = (ram[labels['timer']]+delta) % 256
    life = labels['lifeClock']
    ticks = (ram[life]+256*ram[life+1]+delta) & 65535
    world = ram[labels['worldId']]
    start = 0 if world == 3 else 58
    for i in reversed(range(start, ram[labels['sceneLast']]+1)):
        def site(field):
            return ram[labels['scene'+field]+i]
        extra_y = 0
        data = files['FOES']
        if i >= 58:
            data = files[('MOTES','BREEZE','LIGHTS','POLLEN')[world-1]]
            delay = site('Delay')
            phase = (ticks >> site('Rate')) + (delay & 127)
            step = phase & site('Mask')
            group = (phase+128)//64
            rest = (group ^ site('X') ^ ram[labels['lifeSeed']]) & 15
            if delay >= 128 and group >= 4 and rest in (3, 5, 10, 15):
                step = site('Mask')
        elif site('Rate') == 128:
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
        elif site('Rate') == 129:
            step = ram[labels['cartonFrame']+site('Delay')]
            assert step < 4
        elif site('Rate') == 130:
            remaining = ram[labels['lidTicks']+site('Delay')]
            if not remaining:
                continue
            step = (0, 1, 1, 2, 2, 3, 3, 3, 3, 2, 1)[remaining]
        elif not site('Rate'):
            elapsed = ram[labels['birdTime']+site('Mask')]
            step = max(0, elapsed+(delta if elapsed else 0)-site('Delay'))//4
            if step >= 31:
                continue
            if not step and site('Mask')%4:
                step = 31
        else:
            step = ((clock >> site('Rate'))+site('Delay')) & site('Mask')
        k = 71*512+64*(site('First')+step)
        for pos in range(k+1, k+data[k], 4):
            dx, dy, start = struct.unpack_from('<BBH', data, pos)
            x, y = 256*site('High')+site('X')+dx, site('Y')+dy+extra_y
            if 0 <= x-camera//8 < 41 and 1 <= y-top//8 <= 25:
                yield (x, y), data[start:start+64]


def projected_objects(ram, labels, camera, top, files):
    cradle = files['CRADLE']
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
    for xy, pixels in scene_stamps(ram, labels, camera, top, files):
        x, y = xy
        bg = cells.get(xy, 0x1000+(x % CACHE_COLS)*32+y % 32)*64
        glyph = 0x1520+count
        expected = bytes(ink or under for ink, under in zip(pixels, ram[bg:bg+64]))
        assert bytes(ram[64*glyph:64*(glyph+1)]) == expected, ('Ambience pixels', xy, count)
        cells[xy] = glyph
        count += 1
    assert count <= 72 and count == ram[labels['sceneSlot']], ('Stamp count', count)
    # Each horizontal carrier has the same 80-frame palette and tile
    # dictionary, indexed by time but placed on its own building.
    from verify_pace import ride_pose, ride_tile
    ride = ram[labels['rideId']]
    if ride in (3,6):
        base = 488 + (2048 if ride == 6 else 0)
        f = ride_pose(ram[labels['swingClock']],ram[labels['phase']])
        for k in range(20):
            offset = 128*f+k
            v = cradle[offset+64]
            if v == 255:
                break
            u = base+(cradle[offset]-base)%256
            v = 504+(v-504)%256
            glyph = 0x157c+k
            if -24 <= u-(camera & ~7) < 328 and 0 <= v-(top & ~7) < 208:
                addr = ride_tile(cradle,f,k)
                assert bytes(ram[glyph*64:glyph*64+64]) == cradle[addr:addr+64]
                stamp(u,v,1,1,glyph)
    for half in range(WIDTH//2048):
        origin = 2048*half
        step = ram[labels['escapeStep']+half]
        x = origin+1280
        if not step:
            for i, n in enumerate((1, 2, 2, 2, 2, 3, 7)):
                stamp(x, 584+8*i, 1, 1, 0x15f8+n)
        angle = step*math.pi/20
        for i in range(10, 0, -1):
            u = max(1, round(i*math.sin(angle)))
            v = round(i*math.cos(angle))
            glyph = 4 if step < 3 else 6 if step < 8 else 0
            stamp(x+u*8, 584-v*8, 1, 1, 0x15f8+glyph)
        stamp(x+8, 584, 1, 1, 0x15fd)
    if ram[labels['guideShown']]:
        def guide_pos(name):
            p = labels[name]
            return ram[p]+256*ram[p+1]
        x, y = guide_pos('guideX'), guide_pos('guideFeet')-26
        for n, glyph in enumerate(GUIDE_WORDS):
            cells[x//8+n%5, y//8+n//5] = glyph
    for kind, (start, stop) in enumerate(((0, 20), (20, 30), (30, 46))):
        height = 2 if kind else 1
        for slot in range(start, stop):
            if 20 <= slot < 30:
                index = slot-20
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
            if x != 0xffff and y > (top & ~7)+8:
                # A partially hidden actor starts in the first field row.
                # The transparent top row consumes no FCM words.
                stamp(x, max(y-24, top & ~7), 4, 4, ACTOR_FIRST + 12*(i % 4), skip=1)
    return cells


def check_composites(ram, labels, files):
    """Compare finished VIC glyphs to the disk artwork after scratch reuse."""
    def get(label, i=0):
        return ram[labels[label]+i]

    def word(label):
        return struct.unpack_from('<H', ram, labels[label])[0]

    def painted(art, width, columns, x, y, glyphs, clipped=0):
        # Both painters quantise horizontal movement to two pixels.
        dx, dy = x & 6, -clipped if clipped else y & 7
        assert any(art)
        for i, ink in enumerate(art):
            if ink and i//width >= clipped:
                u, v = dx+i%width, dy+i//width
                glyph = glyphs[columns*(v//8)+u//8]
                assert ram[64*glyph+(v%8)*8+u%8] == ink, ('Composite pixel', hex(glyph), x, y, i)

    # Ami can hold one pose across many frames with different enemies.
    pose = get('wallCache')
    if pose:
        assert RESIDENT_POSES <= pose < POSES
        if pose >= FIRST_WASH:
            bank, slot = 'AMIWALL', 48+pose-FIRST_WASH
        elif pose >= FIRST_DUCK:
            bank, slot = 'AMISNEAK', pose-FIRST_DUCK
        else:
            bank, slot = 'AMIWALL', pose-RESIDENT_POSES
        offset = slot*1024
        assert ram[WALL_BUFFER:WALL_BUFFER+1088] == files[bank][offset:offset+1088], ('Ami buffer', pose)
    if get('homeMode') or get('inCellar'):
        return
    if get('guideShown'):
        pose = get('guidePose')
        assert pose < 24
        bank, offset = ('AMISNEAK', 44*1024+64+pose*884) if pose < 21 else (
            'AMIWALL', 61*1024+64+(pose-21)*884)
        painted(files[bank][offset:offset+884], 34, 5,
                word('guideX'), word('guideFeet')-26, GUIDE_WORDS)

    # The street pins one slot per patrol. Other worlds allocate in
    # drawing order, including a third (bird) patrol in each section.
    world = get('worldId')
    left, top = word('viewX') & ~7, word('viewY') & ~7
    drawn = 0
    for section in range(left//SECTION, min(left//SECTION+2, WIDTH//SECTION)):
        actors = [2*section+1, 2*section]
        if world != 3:
            actors.append(16+section)
        for i in actors:
            x = get('rats', i)+256*get('ratHi', i)
            y = get('ratY', i)+256*get('ratYHi', i)-24
            if not (-24 <= x-left < 328 and -16 < y-top < 208):
                continue
            slot = i%4 if world == 3 else drawn
            if slot >= 4:
                break
            pose = get('foeFrame', i)
            bank, frame = 'FOES', pose
            if world != 3 and get('foeKind', i) == 2:
                bird = (*range(16, 31), *range(39, 47)).index(pose)
                bank, frame = 'EXTRAS', 24*(1, 2, 4).index(world)+bird
            elif world in (1, 4):
                if get('foeKind', i) == 1:
                    hunter = (*range(16), *range(31, 39)).index(pose)
                    bank, frame = 'TRICKS', 24*(world == 4)+hunter
                else:
                    assert 50 <= pose < 66
                    bank, frame = 'HOME', pose-50
            first = ACTOR_FIRST+12*slot
            painted(files[bank][frame*512:frame*512+384], 24, 4, x, y, range(first, first+12),
                    clipped=max(0, top-y))
            drawn += 1
    if world != 3:
        assert drawn == get('drawnFoes')


def check_cellar(ram, files, phase, world=3, cleared=False):
    """Reconstruct the room on entry or after taking all three fish."""
    if world == 3:
        data = files['LOOT'][164*64:0x7880]
    else:
        offset = {1:0,2:0x5000,4:0xa000}[world]
        data = files['DENS'][offset:offset+20352]
    assert len(data) == 288*64+24*80
    assert ram[0x40000:0x40000+288*64] == data[:288*64], 'Cellar atlas differs from disk'
    rows = bytearray(data[288*64:])
    for row in range(1, 25):
        start = PAGE + 45*2 + row*STRIDE
        assert ram[start:start+80] == rows[(row-1)*80:row*80], ('Clean room row', row)
    for site, (col, row) in enumerate(((13, 15), (24, 9), (8, 21))):
        if cleared:
            continue
        offset = 80*(row-1)+2*col
        base = 0x1118 if world == 3 else 0x1108+8*site
        tile = base+2*phase
        struct.pack_into('<HH', rows, offset, tile, tile+1)
    for row in range(1, 25):
        start = STREET+row*STRIDE
        assert ram[start:start+80] == rows[(row-1)*80:row*80], ('Cellar row', row)
    print('Cellar atlas and all 960 cells match disk, fish collected' if cleared else
          'Cellar atlas, 960 cells and all three golden fish match disk')


def check_cache(ram, files, labels, camera, top, card_rows):
    # At the two final stops the spare column or row would be outside
    # the world. Else check all 41 x 25 cells, even the clipped edges.
    count = 40 if camera == RIGHT else 41
    banks = [files[name] for name in ('L1GFX', 'L1GFX2', 'L1GFX3', 'LOCAL')]
    maps = [files[name] for name in ('L1MAP', 'L1LOW')]
    overlays = projected_objects(ram, labels, camera, top, files)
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
            if row in card_rows and col < 40:
                continue  # Replaced only on SCREEN, never on PAGE or in the tile cache.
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
        cell = data[(v//16)*256 + (u%4096)//16]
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

    flags = ram[labels['got']:labels['got']+46]
    assert set(flags) <= {0, 1}, ('Invalid pickup flags', flags)
    counts = tuple(get(n) for n in ('score', 'treats', 'coils'))
    assert counts == (sum(flags[:20]), sum(flags[20:30]), sum(flags[30:])), (counts, flags)
    if mode in (*TITLES, 'restart', 'injured', 'timeout', 'start', 'stun-dog', 'return-dog'):
        assert counts == (0, 0, 0)
    if mode in ('duck-crow', 'stun-crow', 'return-crow'):
        assert counts == (2, 0, 0)
    if mode == 'respawn':
        assert counts == (2, 0, 1) and flags[0] and flags[8] and flags[30]
    if mode == 'heal':
        assert counts == (2, 1, 1) and flags[20]
    if mode in ('retry', 'loss', 'collect'):
        assert counts == (2, 0, 0) and flags[8] and flags[0]
    saved = mode in ('nap', 'wake', 'nap-retry', 'checkpoint', 'nap-collect')
    assert get('rested') == saved, ('Unexpected midpoint save', get('rested'))

    fish, treats, coils = counts
    points, = struct.unpack_from('<H', ram, labels['points'])
    pushed = sum(v == 2 for v in ram[labels['spent']:labels['spent']+16])
    pushed += ram[labels['covered']:labels['covered']+24].count(0)
    if get('rewardPhase') and ram[labels['covered']+get('rewardIndex')]:
        pushed += 1
    bonus = points - 10*pushed - (100*fish + 300*treats + 200*coils)
    assert 0 <= bonus <= 1600 and bonus % 50 == 0, (points, bonus)
    if mode in ('collect', 'respawn', 'heal', 'retry', 'loss', 'injured', *TITLES,
                'restart', 'timeout', 'play', 'start'):
        assert bonus == 0
    if mode in FOE_ROUTES:
        assert bonus == (50 if mode.endswith('crow') else 100), ('Stun score', bonus)
    if mode in ('nap', 'wake', 'short-nap'):
        assert fish == 5 and coils >= 1
    if mode in ('finish', 'score-finish'):
        assert fish >= 10 and coils >= 2
    remaining, = struct.unpack_from('<H', ram, labels['timeLeft'])
    assert 0 <= remaining <= LEVEL_SECONDS and 0 <= get('subSecond') < GAME_HZ
    if mode in TITLES:
        assert remaining == LEVEL_SECONDS and not get('subSecond')
    elif mode in ('play', 'restart', 'duck', 'start'):
        assert remaining == LEVEL_SECONDS
    elif mode == 'timeout':
        assert not remaining
    elif mode in ('checkpoint', 'nap-collect', 'nap-third', 'respawn'):
        assert LEVEL_SECONDS-60 <= remaining < LEVEL_SECONDS-20, 'Retry lost the elapsed time'
    elif mode in ('finish', 'score-finish'):
        assert LEVEL_SECONDS-67 <= remaining <= LEVEL_SECONDS-62, remaining
    elif mode == 'nap':
        assert LEVEL_SECONDS-36 <= remaining <= LEVEL_SECONDS-32, remaining
    elif mode == 'collect':
        assert remaining == LEVEL_SECONDS-4
    else:
        assert remaining > 0
    clock = f'{remaining//60}:{remaining%60:02}'
    # Derive the entire row from the pickup flags, lives, score and timer.
    # This checks all fixed words independently of the HUD templates.
    expected = [HUD_FONT[' ']]*40

    def put(col, text):
        expected[col:col+len(text)] = [HUD_FONT[c] for c in text]

    state = get('state')
    level = get('worldId')
    if state in (1, 4):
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
    elif state:
        assert state in (2, 3)
        put(1, 'ZU HAUSE!' if state == 2 else 'OH NEIN!')
        put(12, f'*{points:05d}')
        put(19, 'FEUER ZUM TITEL')
    words = struct.unpack_from('<40H', ram, SCREEN+2)
    assert words == tuple(expected), ('HUD and game state differ', words, expected)
    print('Fish, biscuits and coils', *counts, 'points', points, 'clock', clock)


def check_card(mode, ram, labels, files):
    """Read the actual disk map and check both VIC memory and the PAL image."""
    def get(label):
        return ram[labels[label]]

    card = CARDS.get(mode, 0)
    assert get('cardShown') == card, ('Unexpected card', mode, get('cardShown'))
    base = SLOTS['AMIRRB'][1]
    original = files['AMIRRB']
    if not card:
        assert ram[base:base+len(original)] == original, 'Ami strips not restored'
        return range(0)

    atlas = files['LOFT'][0x8400:] + files['ROSE'][0x8400:]
    reeds = files['REEDS']
    steps = [reeds[pos:pos+256] for pos in range(0xe000, 0xe500, 256)]
    step = get('cardStep')
    assert step < len(steps), ('Card animation step', step)
    expected = steps[step] + atlas[256:] + original[len(atlas):]
    assert ram[base:base+len(original)] == expected, 'Card atlas, animation or Ami tail'
    assert get('cardTop') in (2, 16)
    rows = range(get('cardTop'), get('cardTop')+8)
    start = 0xc000 + 640*(card-1)
    image = Image.open(f'xemu-{mode}.png').convert('RGB')
    palette = Path('gen/palette.bin').read_bytes()
    colors = [tuple(v % 16*16 + v//16 for v in palette[i::48]) for i in range(48)]
    # A screenshot can predate the final RAM dump. Match all four
    # animated glyphs to a single frame, never to a mix of frames.
    possible = set(range(len(steps)))
    for i, row in enumerate(rows):
        off = STREET + row*STRIDE
        assert struct.unpack_from('<H', ram, off-2)[0] == 0x1000 + ORIGIN
        wanted = reeds[start+i*80:start+(i+1)*80]
        assert ram[off:off+80] == wanted, ('Card row', card, row)
        assert struct.unpack_from('<H', ram, AMI+row*STRIDE)[0] == 0x113f, 'Card covers Ami'
        for col, word in enumerate(struct.unpack('<40H', wanted)):
            offset = 64*word-base
            assert 0 <= offset < len(atlas)
            for j in range(64):
                x, y = col*8+j%8, row*8+j//8-get('fineY')
                rgb = image.getpixel((80+2*x, 88+2*y))
                pos = offset+j
                if pos < 256:
                    possible = {k for k in possible if all(abs(a-b) <= 1
                                for a, b in zip(rgb, colors[steps[k][pos]]))}
                    assert possible, ('Torn card animation', card, x, y)
                else:
                    assert all(abs(a-b) <= 1 for a, b in zip(rgb, colors[atlas[pos]])), (
                        'Card pixel', card, x, y, rgb, colors[atlas[pos]])
    if mode in ARRIVALS:
        assert not get('wallCache') and card_pose(ram) == 0, 'Chapter arrival pose'
        assert step == (100-get('chapterFrames'))//14 % 5, 'Chapter animation out of sync'
    print('Card', card, 'all 320 cells and 20480 pixels match, step', step)
    return rows


def check_title_page(mode, ram, labels, files):
    """Compare the live 40 by 24 FCM screen with the selected disk page."""
    choice, help_page = TITLE_PAGES.get(mode, (0, 0))
    actual = ram[labels['titleChoice']], ram[labels['titleHelp']]
    assert actual == (choice, help_page), ('Chapter and help selection', mode, actual)
    assert ram[labels['homeLight']] == 0 and not ram[labels['subSecond']]
    assert struct.unpack_from('<H', ram, labels['timeLeft'])[0] == LEVEL_SECONDS
    assert ram[0x4dfc0:0x50000] == files['RAIL'][0xc000:0xe040]
    assert ram[0x50000:0x53c00] == files['FERRY'][0xc000:0xfc00]
    page = help_page or choice
    source = 0xc000 + page*1920
    for row in range(24):
        screen = STREET + (row+1)*STRIDE
        start = source + row*80
        assert ram[screen:screen+80] == files['CRADLE'][start:start+80], ('Title row', page, row)
    print('Title page', page, 'all 960 screen cells match CRADLE')


def scene_check(mode, ram, labels, files):
    def get(label):
        return ram[labels[label]]
    def word(label):
        return struct.unpack_from('<H', ram, labels[label])[0]
    print(mode, 'home', get('homeMode'), 'world', get('worldId'), 'state', get('state'),
          'position', word('worldX'), word('feet'), 'points', word('points'), 'HP', get('hp'))
    screen = check_loads(ram, labels, mode)
    if mode.startswith('exit-'):
        check_basic(ram, labels, mode, screen, files['CATWALK'])
        return
    leg = 3 if mode in ('passage','cradle','market') else 4 if mode in STREET_END else STORY.get(mode, 0)
    if mode == 'home' or not leg:
        assert get('homeMode') == (3 if mode=='home' else 2 if mode in ('intro','watch') else 1)
        assert get('state') == (2 if mode=='home' else 0)
        assert ram[0x40000:0x40000+895*64] == files['HOME'][8192:8192+895*64]
        if not get('state'):
            assert struct.unpack_from('<40H', ram, SCREEN+2) == (HUD_FONT[' '],)*40, 'Title or intro HUD'
        if get('homeMode') == 1:
            check_title_page(mode, ram, labels, files)
        if mode == 'watch':
            assert word('worldX') == 236 and get('homeLight') == 7 and get('homePose') != 255
        if mode == 'intro':
            assert 68 < word('worldX') <= 236 and get('homeLight') in (1, 2, 3)
        if mode == 'home':
            assert get('homeLight') == 5 and word('worldX') == 58 and word('points') > 0
        if mode in ('restart', 'loss-title', 'menu'):
            assert not word('points') and get('hp') == 9 and get('lives') == 3
    else:
        assert get('worldId') == leg and not get('homeMode') and get('state')==1
        assert get('hp') and get('lives')
        assert ram[0x8500+38+2] == ram[labels['msg4']+leg]
        if mode == 'choose':
            assert not get('titleHelp') and not get('inCellar')
            assert (word('worldX'), word('feet'), word('points')) == (0, GROUND, 0)
            assert (get('lives'), get('hp'), word('timeLeft')) == (3, 9, LEVEL_SECONDS)
        if leg==3:
            assert not get('district') and ram[COLLISION:COLLISION+0x400] == files['L1COL']
        else:
            data = files[{1:'WOOD',2:'COURT',4:'GROVE'}[leg]]
            assert ram[COLLISION:COLLISION+0x600] == data[0xc300:0xc900]
        if mode in DENS:
            cleared = mode == 'garden-clear'
            assert get('inCellar')
            assert ram[labels['goldTaken']:labels['goldTaken']+3] == bytes([int(cleared)]*3)
            if cleared:
                assert word('feet') == 744 and word('worldX') <= 48
            else:
                assert (word('worldX'),word('feet')) == (268,608)
            check_cellar(ram, files, get('timer')//8 % 4, leg, cleared)
        if mode == 'yard-pot':
            site = get('trailWarning')
            assert site == 3 and word('feet') == 696 and get('hp') == 9
            phase = ram[labels['fruitState']+site] - 226
            assert 0 <= phase < 30
            shift = (0,1,2,3,2,1,0,-1,-2,-3,-2,-1)[phase%12]
            start = 0xb000 + (1 if shift < 0 else 2 if shift else 0)*512
            assert ram[0x7900:0x7b00] == files['EXTRAS'][start:start+512]
            token = 0x1000 | (568-word('viewX')+ORIGIN+shift)
            row = (624-word('coarseY'))//8
            for j in range(3):
                offset = SCREEN+(row+j)*STRIDE+172
                assert struct.unpack_from('<3H', ram, offset) == (token,0x1e5+j,0x1e9+j)
            print('Courtyard pot: both guarded strips and three RRB rows OK, X offset', shift)
        if mode == 'chestnut-ledge':
            assert 172 <= word('worldX') <= 188 and word('feet') == 744
            assert get('hp') == 9 and not ram[labels['fruitState']+3]
        if mode in ('chestnut', 'chestnut-hit'):
            assert 116 <= word('worldX') <= 132 and word('feet') == 696
            assert not ram[labels['fruitState']+3]  # neighbouring ledge
            state = ram[labels['fruitState']+6]
            if mode == 'chestnut':
                assert state >= 226 and get('hp') == 9
            else:
                assert state == 9 and get('hp') == 8
        if mode in ('yard-return', 'garden-rail'):
            assert get('grounded') and get('rideId') == (5 if leg==2 else 7)
            assert word('feet') == 696
            assert abs(word('worldX')+12-2304-ram[labels['seatX']+get('swingFrame')]) <= 24
        if mode == 'market':
            assert 3500 < word('worldX') < 3700 and get('district') == 0
        if mode == 'cradle':
            assert get('grounded') and get('rideId') == 3 and word('feet') == 544
            cx = 512 + ram[labels['seatX']+get('swingFrame')]
            assert -24 <= word('worldX')+12-cx < 24
        if mode == 'passage':
            assert 3800 < word('worldX') < 4048
        if mode == 'lily':
            f = get('swingFrame')
            assert get('grounded') and get('rideId') == 0 and word('feet') == 736
            assert -24 <= word('worldX')+12-(256+ram[labels['seatX']+f]) < 24
        if mode in MUSIC_ROUTES:
            ticks, bank, start, stride = MUSIC_ROUTES[mode]
            assert get('songId') == leg and not get('musicOff')
            assert get('mixRows') == mode.endswith(('-previous', '-original'))
            assert get('mixOriginal') == mode.endswith('-original')
            assert (word('worldX'), word('feet'), get('hp')) == (0, GROUND, 9)
            elapsed = LEVEL_SECONDS - word('timeLeft')
            assert elapsed >= ticks/50+4, ('Capture too short', mode, elapsed)
            # The disk audio driver's clock can drift. Check the actual
            # sequencer position against the independently running level timer.
            assert ram[labels['musicJob']+7] == stride
            if stride:
                assert ram[labels['musicJob']+2] == 0x81 and ram[labels['songPos']+2] == bank
                frame, offset = divmod(word('songPos')-start, stride)
            else:
                assert ram[labels['cw6Bank']+leg] == bank and word('songPos') == start
                assert word('cw6Left') < ticks
                frame, offset = (-word('cw6Left')) % ticks, 0
            assert not offset and 0 <= frame < ticks
            assert abs(ticks + frame - elapsed*50) <= 75, (frame, elapsed)
            print(mode, 'seconds at the entrance:', elapsed, 'frame after wrap:', frame)
        if mode == 'yard-rail':
            f = get('swingFrame')
            assert get('grounded') and get('rideId') == 2 and word('feet') == 696
            assert -24 <= word('worldX')+12-(256+ram[labels['seatX']+f]) < 24
        if mode == 'garden-swing':
            f = get('swingFrame')
            assert get('grounded') and 730 <= word('worldX') <= 930
            assert word('feet') == 512+ram[labels['seatY']+f]
            assert -24 <= word('worldX')+12-(720+(ram[labels['seatX']+f]-720)%256) < 24
        if mode == 'garden-flap':
            assert 3850 <= word('worldX') <= 4048
        if mode in TIES:
            assert not get('escapeStep') and 1140 <= word('worldX') <= 1240
        if mode == 'forest-deck':
            assert get('escapeStep') == 10 and word('feet') == 584
        if mode in (*ARRIVALS, *CONTINUE):
            assert word('points') > 0
        if mode in ARRIVALS:
            assert 0 < get('chapterFrames') <= 100
            assert (word('worldX'), word('feet'), get('phase')) == (0, GROUND, 0)
            assert (word('timeLeft'), get('subSecond')) == (LEVEL_SECONDS, 0)
        if mode in CONTINUE:
            assert word('worldX') > 0 and not get('attack')
            assert get('keys') & 31 == (24 if mode == 'chapter-skip' else 8)
            assert word('timeLeft') < LEVEL_SECONDS or get('subSecond')
    print('Xemu OK: room, controls and chapter data')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('xemu', 'rom', 'sd'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--wait', type=float, default=65, help='seconds for boot and disk load')
    parser.add_argument('--audio', action='store_true', help='check and save stereo output from SDL')
    modes = parser.add_mutually_exclusive_group()
    parser.set_defaults(mode='title')
    for mode in (*STORY, *STREET_STOPS, 'calls', 'effects', 'animals', 'start', 'play', 'scroll', 'reverse', 'turn', 'settle', 'wall', 'slide',
                 'trellis', 'trellis-top', 'duck', 'sneak', 'quiet', 'alarm', 'duck-crow', 'collect', 'climb', 'summit',
                 'vertical', 'fall', 'awning', 'bin', 'bin-jump', 'seam', 'passage', 'cradle', 'market', *STREET_END, 'restart', 'loss',
                 'exit-title', 'exit-play', 'loss-title',
                 'injured', 'heal', 'retry', 'respawn', 'exit-retry', 'exit-win', 'exit-loss', 'rerun',
                 'timeout', *NAP_ROUTES, *FOE_ROUTES):
        modes.add_argument('--'+mode, dest='mode', action='store_const', const=mode)
    args = parser.parse_args()
    if args.mode in ('calls','effects','animals',*MUSIC_ROUTES):
        args.audio = True
    if os.name != 'nt' or not __debug__:
        parser.error('Run with Windows Python and enabled assertions')
    if args.rom.stat().st_size != 131072:
        parser.error('Expected a 128 KiB MEGA65 ROM')
    level = 1
    files = assets(level)
    labels = symbols()
    if (args.mode in ('calls', 'effects', 'animals') or args.mode.endswith(('-previous', '-original'))) and 'auditionKey' not in labels:
        parser.error('This mode requires a build with --define AUDIO_TEST_KEYS')
    with tempfile.TemporaryDirectory(dir=Path.cwd()) as temp:
        ram = run(args, Path(temp))
    card_rows = check_card(args.mode, ram, labels, files)
    if not args.mode.startswith('exit-'):
        assert bool(ram[labels['chapterFrames']]) == (args.mode in ARRIVALS), 'Unexpected chapter pause'
        check_composites(ram, labels, files)
    peak, = struct.unpack_from('<H', ram, labels['peakLines'])
    if args.mode in ('calls','effects','animals'):
        assert ram[labels['musicOff']] == (args.mode != 'calls')
        assert not any(ram[labels[q]] for q in ('sampleRequest','birdRequest','sceneRequest','animalRequest'))
        scene_check('title', ram, labels, files)
        return
    print('Peak PAL raster span (modulo one frame):', peak)
    assert 0 < peak < 312, peak
    if args.mode in (*STORY, *TITLES, 'passage', 'cradle', 'market', 'exit-title', 'exit-play', *STREET_END, 'restart', 'exit-win'):
        scene_check(args.mode, ram, labels, files)
        return
    for name, (_, chip, _) in SLOTS.items():
        if chip is not None:
            if name == 'AMIRRB':
                continue  # check_card validates this region including all unborrowed bytes.
            data = files[name]
            if name == 'ACTORS':
                # The two original rat poses now hold tables and the
                # active ride. Check their live sources as well as the HUD.
                data = data[:768] + files['DENS'][0xf200:0xf680]
                assert ram[0x8480:0x8500] == files['CRADLE'][0xfc00:0xfc80]
            # The restored prefix is checked against the PRG by check_basic.
            if name == 'L1COL' and args.mode.startswith('exit-'):
                overlap = max(0, labels['prgEnd']-chip)
                chip += overlap
                data = data[overlap:]
            assert ram[chip:chip+len(data)] == data, name + ' differs in Xemu RAM'
    assert ram[labels['currentLevel']] == level, 'Unexpected level'
    if args.mode in (*TITLES, 'start'):
        header = files['HEADER']
        offset = labels['levelHeader']
        assert ram[offset:offset+len(header)] == header, 'Stale level records'
    screen = check_loads(ram, labels, args.mode)
    if args.mode.startswith('exit-'):
        check_basic(ram, labels, args.mode, screen, files['CATWALK'])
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
    assert get('inCellar') == int(args.mode == 'cellar'), 'Unexpected room'
    if args.mode == 'cellar':
        assert (camera, top, world_x, word('feet')) == (0, BOTTOM, 268, 608)
        assert feet == 608 and get('grounded') and get('face') == 5
    else:
        district = files['L1COL']
        check_collision(expand_collision(district), world_x, word('feet'),
                        get('grounded'), get('ducked'), ram[labels['escapeStep']:labels['escapeStep']+4])
    assert get('pan') in (0, 1, 255)
    expected_state = {**dict.fromkeys(TITLES, 0), 'finish': 2, 'score-finish': 2, 'loss': 3,
                      'retry': 4, 'timeout': 4, 'nap-retry': 4}.get(args.mode, 1)
    assert get('state') == expected_state, f"Unexpected state {get('state')}"
    if args.mode == 'loss':
        assert get('lives') == 0
    else:
        retry = args.mode in ('retry', 'respawn', 'nap-retry', 'timeout')
        assert get('lives') == (2 if retry else 3)
    assert 0 < get('hp') <= 9 if expected_state not in (3, 4) else get('hp') == 0
    if args.mode == 'seam':
        assert abs(world_x-4096) <= 16 and camera < 4096 < camera+320
        assert LEVEL_SECONDS-57 <= word('timeLeft') <= LEVEL_SECONDS-53 and word('points') > 0
    if args.mode in ('finish', 'score-finish'):
        assert world_x == GOAL and get('room') == 11 and camera == RIGHT and get('hp') > 0
    if args.mode in (*TITLES, 'restart', 'start'):
        assert camera == get('room') == world_x == 0 and top == BOTTOM
        assert get('hp') == 9 and get('score') == 0 and word('feet') == GROUND
        assert 50 <= get('rats') <= 144 and get('ratHi') == 0
    assert 0 <= camera <= RIGHT and 0 <= top <= BOTTOM
    gfx = files['L1GFX']
    assert ram[0x58000:0x59000] == gfx[:64*64]
    phases = ram[labels['lootPhase']:labels['lootPhase']+46]
    starts = (0, 0x7880, 0x9c80, 0xc080)
    for slot, phase in enumerate(phases):
        pos = slot*128 if slot < 20 else (slot-10)*256
        length = 128 if slot < 20 else 256
        # Direct street starts have the cold artwork until first exposure.
        # An untouched slot is marked dirty on every world change.
        assert phase in (0, 1, 2, 3, 255), (slot, phase)
        src = starts[0 if phase == 255 else phase]+pos
        dest = 0x55a00+pos
        actual = ram[dest:dest+length]
        if 10 <= slot < 20 and actual != files['LOOT'][src:src+length]:
            from verify_pace import cradle_pairs
            assert actual in cradle_pairs(files['CRADLE'],slot-10), slot
        else:
            assert actual == files['LOOT'][src:src+length], (slot, phase)
    assert ram[0x57e00:0x58000] == files['LOOT'][144*64:PICKUP_BYTES]
    assert ram[0x5fd00:0x60000] == files['LOOT'][PICKUP_BYTES:164*64]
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
    if args.mode == 'cellar':
        check_cellar(ram, files, get('timer')//8 % 4)
    else:
        check_layers(ram, files['L1BACK'], camera, top, card_rows)
        check_cache(ram, files, labels, camera, top, card_rows)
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
        # The first crow survives. The two dog routes also collect loot
        # on the approach to the construction site and the far awning.
        crow = ram[labels['rats']+1] + 256*ram[labels['ratHi']+1]
        assert ram[labels['foeKind']+1] == 2 and crow != 0xffff
        assert word('points') == (100 if args.mode == 'reverse' else 310), 'Unexpected route score'
    # The keypad sends no POTX events. Either fixed input level must
    # read as released, including Xemu with sound disabled.
    assert not (get('keys') & 32), 'Idle fire 2 detected as pressed'
    digital = get('keys') & 31
    assert bool(get('ducked')) == (args.mode in ('duck', 'sneak', 'duck-crow', 'eis', 'eis-return', 'roof-dodge', 'scan', 'nap', 'empty-spot'))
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
    if args.mode == 'collect':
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
    if args.mode == 'respawn':
        target = 0
        assert world_x == word('prevX') == target and get('room') == target//SECTION
        assert camera == max(0, target-128) and top == BOTTOM and word('feet') == GROUND
        assert get('grounded') and get('hp') == 9
        assert 0 < get('hurt') < 64
        assert not digital and not any(get(k) for k in ('attack', 'pan', 'climbing', 'resumeDisplay'))
    if args.mode == 'duck-crow':
        assert digital == 2 and world_x == word('prevX') and abs(world_x-374) <= 6
        assert get('grounded') and get('hp') > 0 and word('feet') == GROUND
        assert not any(get(k) for k in ('hurt', 'attack', 'pan', 'climbing'))
    if args.mode in ('quiet', 'alarm'):
        # Both routes finish back at the landing spot next to the dog.
        assert abs(world_x-704) <= 8 and world_x == word('prevX') and get('room') == 1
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
        assert 784 <= world_x <= 826 and word('feet') == 472, 'Missed terrace'
        assert get('grounded') and get('hp') == 9 and get('score') == 3
        assert not any(get(k) for k in ('kickTicks', 'lastWall', 'wallTime'))
    if args.mode == 'slide':
        assert world_x == word('prevX') == 736 and digital == 4 and get('face') == 5
        assert get('wallTime') == 4 and get('wallDir') == 8 and not get('lastWall')
        assert not get('grounded') and get('hp') == 9 and not get('kickTicks')
        assert word('feet') == word('old')+1 and 574 < word('feet') < 616, 'Expected slow slide'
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
            assert feet == 496 and top == feet-116, 'Missed the suspended stage'
            assert get('grounded') and not get('climbing')
    if args.mode in STREET_STOPS:
        # The fifth PAL frame samples the physical stick but skips
        # the tick that would press Ami into the west face.
        assert bool(get('grounded')) == (args.mode not in ('grip', 'catch'))
        if args.mode in ('eis', 'eis-return', 'roof-dodge', 'scan'):
            assert digital == 2 and bool(get('looking')) == (args.mode == 'scan')
        elif args.mode == 'grip':
            assert digital == 4 and get('last') & 31 == 4
        else:
            assert not get('last') & 31 and not digital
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
        elif args.mode == 'scan':
            assert feet == 448 and feet-top == 64 and get('lookDelay') == 20
        elif args.mode in ('roof-dodge', 'roof-safe'):
            phase = ram[labels['foePhase']+3]
            assert 856 <= world_x <= 876 and feet == 472 and get('hp') == 9
            if args.mode == 'roof-dodge':
                assert 28 <= phase <= 41 and feet-top == 116
            else:
                assert 84 <= phase <= 106 and not get('looking') and 80 <= feet-top <= 116
            print('Roof crow phase', phase, 'paws', feet-top, 'ducked', get('ducked'))
        elif args.mode == 'roof':
            assert world_x == 1000 and feet == 472 and feet-top == 116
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
                assert not get('looking') and 56 <= feet-top <= 116
            assert not get('covered') and not get('rewardPhase')
            assert feet == (496 if args.mode == 'biscuit' else 448)
            assert ram[labels['got']+10] == int(args.mode == 'biscuit')
        elif args.mode == 'carton':
            assert get('cartonFrame') == 3 and feet == 696 and 604 <= world_x < 636
        elif args.mode == 'spring':
            assert feet == 584 and 900 <= world_x+12 < 976 and not get('lidTicks')
        elif args.mode == 'van':
            assert feet == 696 and 1600 <= world_x+12 < 1696
        elif args.mode == 'mousehole':
            assert 0x80 <= ram[labels['ratHi']+7] < 0xff and feet == GROUND
        elif args.mode == 'eis-return':
            phase = ram[labels['foePhase']+5]
            assert feet == 584 and top == 424 and get('hp') == 9
            assert 43 <= phase < 84, phase
            print('EIS return flight phase', phase)
        elif args.mode == 'eis':
            phase = ram[labels['foePhase']+5]
            assert 1416 <= world_x <= 1456 and feet == 584 and top == 424
            assert 21 <= phase <= 34 and get('hp') == 9, (phase, get('hp'))
            print('EIS window dive phase', phase, 'duck protected Ami')
        elif args.mode == 'line':
            assert 1320 <= world_x <= 1340 and feet == 464 and not get('climbing')
        elif args.mode == 'cellar-back':
            assert abs(world_x-1046) <= 8 and feet == GROUND
            assert ram[labels['goldTaken']:labels['goldTaken']+3] == bytes([1,1,1])
        elif args.mode == 'cellar':
            assert get('grounded') and not any(ram[labels['goldTaken']+i] for i in range(3))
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
    wall = files['AMIWALL'][:61*1024+64]
    assert len(wall) == (FIRST_DUCK-RESIDENT_POSES+13)*1024+64 and wall[-64:] == bytes(64)
    streamed = wall[:48*1024] + files['AMISNEAK'][:44*1024] + wall[48*1024:]
    poses = ami_lookup(files['AMIRRB'], streamed, frames)
    ami = check_rrb(ram, get, camera, top, feet, world_x, dx, poses, streamed)
    check_picture(args.mode, ram, files, labels, camera, top, feet, ami, get('hurt') > 0, frames, card_rows)
    if args.mode == 'cellar':
        print('Xemu OK: cellar entrance, room, fish, HUD, Ami, camera and input')
    else:
        print('Xemu OK: parallax, collision map, cache slots, pinned glyphs, poses, screen, camera and input')


if __name__ == '__main__':
    main()
