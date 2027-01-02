"""Übertrage dein lokales 8f-Profil auf eine neue Kopie von Stage 8g."""
from pathlib import Path
import transfer_profile

MASTER = Path(__file__).resolve().parents[1]/'releases/stage8g/CW65-8G.D81'


def transfer(source, output):
    return transfer_profile.transfer(source, output, MASTER)


if __name__ == '__main__':
    transfer_profile.main(MASTER, __doc__)
