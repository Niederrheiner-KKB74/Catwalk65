"""Generate the Stage 2 street, rat poses and Ami's RRB strips."""
from pathlib import Path
import subprocess
import sys

base = Path(__file__).resolve().parents[1]
gen = base / 'build/gen'
gen.mkdir(parents=True, exist_ok=True)
for script in ['street2b.py', 'ami_rrb.py', 'foes.py']:
    subprocess.run([sys.executable, str(base / 'assets/source' / script), str(gen)], check=True)

# Share Ami's last stream. Her last column keeps its own transparent guard.
sys.path.insert(0, str(base / 'assets/source'))
import toffi
with (gen/'ami_sneak.bin').open('ab') as stream:
    stream.write(toffi.pack())
    stream.write(toffi.encounters())

import pack_audio
pack_audio.build(base / 'assets/audio', gen)

import journey
journey.build(gen)
