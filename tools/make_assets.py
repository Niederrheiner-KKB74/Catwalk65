"""Stage the frozen art inputs, then generate the street and jump poses."""
from pathlib import Path
from shutil import copyfile
import subprocess
import sys

base = Path(__file__).resolve().parents[1]
gen = base / 'build/gen'
gen.mkdir(parents=True, exist_ok=True)
for name in ['actors.bin', 'palette.bin']:
    copyfile(base / 'src/street' / name, gen / name)
for script in ['street2b.py', 'jump.py']:
    subprocess.run([sys.executable, str(base / 'assets/source' / script), str(gen)], check=True)
