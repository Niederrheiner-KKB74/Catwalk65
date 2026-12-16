"""Windows Xemu Stage 2b smoke test. Run in build/ after tools/build.py.

Uses an isolated Xemu instance, a disposable SD image and unmodified D81.
The optional --play pass sends SDL keypad events only to that child window.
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


def play(hwnd):
    def key(number, scan, up=False):
        msg = 0x101 if up else 0x100
        flags = 1 | (scan << 16) | (0xc0000000 if up else 0)
        if not ctypes.windll.user32.PostMessageW(hwnd, msg, 0x60 + number, flags):
            raise RuntimeError('Could not send keypad input to Xemu')

    key(5, 0x4c)
    time.sleep(.15)
    key(5, 0x4c, True)
    key(6, 0x4d)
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
            if args.play:
                play(hwnd)
            ctypes.windll.user32.PostMessageW(hwnd, 0x10, 0, 0)  # WM_CLOSE, flush screenshot and RAM
            if proc.wait(timeout=10) != 0:
                raise RuntimeError('Xemu did not shut down cleanly')
        finally:
            if proc.poll() is None:
                proc.terminate()
                proc.wait()
    shutil.copyfile(temp / 'shot.png', 'xemu-play.png' if args.play else 'xemu-title.png')
    return (temp / 'ram.bin').read_bytes()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('xemu', 'rom', 'sd'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--wait', type=float, default=25, help='seconds for boot and disk load')
    parser.add_argument('--play', action='store_true', help='start, move right and jump')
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
        assert ram[chip:chip+len(files[name])] == files[name], name + ' differs in Xemu RAM'
    first = b''.join(files['L1MAP'][y*640:y*640+80] for y in range(25))
    assert ram[0x4000:0x47d0] == first, 'Incorrect street page'
    screen = struct.unpack_from('<1000H', ram, 0x3000)
    static = range(0x1000, 0x1000+len(files['L1GFX'])//64)
    assert all(t in static or 0x1d0 <= t < 0x200 for t in screen), 'Invalid FCM word'
    assert any(0x1f0 <= t < 0x200 for t in screen), 'Missing Ami'
    assert screen[40:320] == struct.unpack_from('<280H', first, 80), 'Incorrect skyline'
    assert ram[labels['state']] == int(args.play), 'Unexpected game state'
    if args.play:
        assert ram[labels['rx']] > 0, 'No movement'
        assert ram[labels['feet']] < 176 and not ram[labels['grounded']], 'Jump not captured'
    print('Xemu OK: all four chip copies match,', 'jump in progress' if args.play else 'title screen')


if __name__ == '__main__':
    main()
