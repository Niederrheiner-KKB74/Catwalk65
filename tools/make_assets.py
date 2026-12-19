"""Generate the Stage 2 street, rat poses and Ami's RRB strips."""
from pathlib import Path
import subprocess
import sys

base = Path(__file__).resolve().parents[1]
gen = base / 'build/gen'
gen.mkdir(parents=True, exist_ok=True)
for script in ['street2b.py', 'ami_rrb.py', 'foes.py', 'pickups.py']:
    subprocess.run([sys.executable, str(base / 'assets/source' / script), str(gen)], check=True)
