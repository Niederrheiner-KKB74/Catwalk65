"""Generate the Stage 2 street, rat poses and Ami's RRB strips."""
from pathlib import Path
import subprocess
import sys

base = Path(__file__).resolve().parents[1]
gen = base / 'build/gen'
gen.mkdir(parents=True, exist_ok=True)
for script in ['street2b.py', 'ami_rrb.py', 'foes.py']:
    subprocess.run([sys.executable, str(base / 'assets/source' / script), str(gen)], check=True)

second = gen/'level2'
second.mkdir(exist_ok=True)
subprocess.run([sys.executable, str(base/'assets/source/street2b.py'), str(second), '2'], check=True)
for name in ('hud.asm', 'hud.bin'):
    if (gen/name).read_bytes() != (second/name).read_bytes():
        raise ValueError(f'Incompatible level layout: {name}')
