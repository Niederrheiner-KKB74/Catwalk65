#!/usr/bin/env python3
"""Generate all assets into build/gen/ by running the drawing scripts in assets/source/.

Called by tools/build.py. Every script takes the output directory as its only argument.
Stage 0: Ami's sprites (assets/source/ami.py) are generated and checked, not used yet.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GEN = ROOT / 'build/gen'
SCRIPTS = ['ami.py']


def main():
    GEN.mkdir(parents=True, exist_ok=True)
    for name in SCRIPTS:
        r = subprocess.run([sys.executable, str(ROOT / 'assets/source' / name), str(GEN)],
                           text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        print(r.stdout.strip())
        if r.returncode:
            sys.exit(f'{name} failed')


if __name__ == '__main__':
    main()
