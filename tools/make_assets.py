"""Stage the Street assets and add the jump poses. See docs/stage1a.md for regeneration."""
from pathlib import Path
from shutil import copyfile
base = Path(__file__).resolve().parents[1]
gen = base / 'build/gen'
gen.mkdir(parents=True,exist_ok=True)
for name in ['hud.asm','tiles.bin','actors.bin','palette.bin','maps.bin']:
    copyfile(base/'src/street'/name,gen/name)

import subprocess
import sys
subprocess.run([sys.executable, str(base/'assets/source/jump.py'), str(gen)], check=True)
