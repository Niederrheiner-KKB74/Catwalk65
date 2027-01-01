"""Übertrage dein lokales 8f-Profil auf eine neue Kopie von Stage 8g."""
import argparse
from binascii import crc_hqx
from hashlib import sha256
from pathlib import Path

import d81

MASTER = Path(__file__).resolve().parents[1]/'releases/stage8g/CW65-8G.D81'
SLOTS = ('CW65-A', 'CW65-B')
SIZE = 80*40*256


def profile_files(image):
    """Both record formats occupy a single sector. Never follow a bad chain."""
    if len(image) != SIZE:
        raise ValueError('Die Quelldiskette muss eine D81 mit 819200 Bytes sein.')
    found = {}
    sector, seen = 3, set()
    while True:
        if sector in seen or not 3 <= sector < 40:
            raise ValueError('Ungültiges D81-Verzeichnis.')
        seen.add(sector)
        p = (39*40+sector)*256
        for offset in range(p+2,p+256,32):
            entry = image[offset:offset+32]
            if not entry[0]:
                continue
            name = entry[3:19].rstrip(b'\xa0').decode('latin1')
            if name not in SLOTS:
                continue
            if name in found:
                raise ValueError(f'{name} ist doppelt vorhanden.')
            found[name] = None
            track, block = entry[1:3]
            if entry[0] & 0xbf != d81.SEQ or not 1 <= track <= 80 or block >= 40:
                continue
            first = ((track-1)*40+block)*256
            data = image[first:first+256]
            if data[0] or data[1] not in (65,73):
                continue
            record = data[2:1+data[1]]
            if record[:4] != (b'CW6\x01' if len(record)==64 else b'CW6\x02'):
                continue
            if crc_hqx(record[:6]+record[8:],0xffff) == int.from_bytes(record[6:8],'little'):
                found[name] = record
        track, sector = image[p:p+2]
        if not track:
            break
        if track != 40:
            raise ValueError('Ungültige Verzeichnisspur.')
    if not any(found.values()):
        raise ValueError('Kein gültiges Catwalk65-Profil gefunden.')
    return found


def transfer(source, output):
    slots = profile_files(source.read_bytes())
    original = MASTER.read_bytes()
    checksums = {name: digest for digest, name in (line.split() for line in
                 MASTER.with_name('SHA256SUMS').read_text(encoding='ascii').splitlines())}
    if sha256(original).hexdigest() != checksums[MASTER.name]:
        raise ValueError('Die 8g-Vorlage weicht vom Download ab. Bitte verwende das Original.')
    entries = [(name, d81.read_file(original, name), kind) for name,kind in
               [('CATWALK',d81.PRG), ('CORE',d81.SEQ), ('LEVEL1',d81.SEQ)]]
    entries.extend((name, data, d81.SEQ) for name,data in sorted(slots.items()) if data)
    result = d81.build_disk(entries, 'CATWALK65 8G', '8G')
    if any(d81.read_file(result, name) != data for name,data,_ in entries):
        raise ValueError('Fehler beim Prüfen der neuen Diskette.')
    with output.open('xb') as f:
        f.write(result)
    return slots


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('quelle', type=Path, help='Deine bespielte D81')
    parser.add_argument('ziel', type=Path, help='Neuer Dateiname für die 8g-Kopie')
    args = parser.parse_args()
    try:
        files = transfer(args.quelle, args.ziel)
    except FileExistsError:
        parser.error('Die Zieldatei existiert bereits. Bitte wähle einen neuen Namen.')
    except (OSError, ValueError, KeyError) as error:
        parser.error(str(error))
    for name, data in files.items():
        print(name, 'übernommen' if data else 'übersprungen, ungültige Datei')
    print(f'{args.ziel} ist bereit für Laufwerk 8.')
