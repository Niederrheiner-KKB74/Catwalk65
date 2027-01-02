"""Build the 1.1 RC1 player ZIP and check all files against the Stage 8h build."""
import argparse
from hashlib import sha256
from pathlib import Path
import zipfile

import d81

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'releases/stage8h'
TITLE = 'CATWALK65 1.1RC1'
DISK_ID = '8H'
SHORT = 'CW65-8H.D81'
DISK = 'CATWALK65.D81'
PROGRAM = 'CATWALK.PRG'
BOOK = 'Catwalk65-Spielanleitung.pdf'
QUICK = 'LIESMICH.TXT'
TOOL = 'PROFIL.PY'
ARCHIVE = 'CATWALK65-1.1-RC1.ZIP'
SUMS = 'SHA256SUMS'


def require(valid, message):
    if not valid:
        raise SystemExit(message)


def manifest(files):
    return ''.join(f'{sha256(data).hexdigest()}  {name}\n'
                   for name, data in files.items()).encode('ascii')


def transfer_script():
    # Keep the optional PC tool self-contained in the player ZIP. Both
    # helpers are plain Python with no external runtime dependencies.
    tools = ROOT / 'tools'
    body = (tools / 'transfer_profile.py').read_text(encoding='utf-8')
    helpers = (tools / 'd81.py').read_text(encoding='utf-8')
    imports = 'from d81 import PRG, SEQ, build_disk, read_file'
    require(body.count(imports) == 1, 'Check standalone profile helper imports')
    body = body.replace(imports, helpers.rstrip())
    body += f"\n\nif __name__ == '__main__':\n    main(Path(__file__).resolve().with_name('{SHORT}'))\n"
    compile(body, TOOL, 'exec')
    return body.encode('utf-8')


def contents():
    disk = (ROOT / 'build' / DISK).read_bytes()
    program = (ROOT / 'build' / PROGRAM).read_bytes()
    require(len(disk) == 819200 and b'CATWALK65 1.1 RC1 - ATTIC OK' in program,
            'Expected the release candidate for PAL')
    require('auditionKey' not in (ROOT / 'build/main.sym').read_text(), 'Audio test build')
    entries = [('CATWALK', program, d81.PRG)]
    entries.extend((name, d81.read_file(disk, name), d81.SEQ) for name in ('CORE', 'LEVEL1'))
    require(disk == d81.build_disk(entries, TITLE, DISK_ID),
            'Build a fresh RC disk before packaging. Never distribute a saved profile.')
    book = (OUT / BOOK).read_bytes()
    require(book.startswith(b'%PDF-') and book.rstrip().endswith(b'%%EOF'), 'Invalid manual')
    quick = (OUT / QUICK).read_bytes()
    require(all(key in quick.decode('utf-8') for key in
                (SHORT, 'LOAD "CATWALK",8', 'RUN', '1.1 RC1', TOOL, 'Entdeckungstour', 'Zeitrennen')),
            'Incomplete startup instructions')
    files = {SHORT: disk, BOOK: book, QUICK: quick, TOOL: transfer_script()}
    files[SUMS] = manifest(files)
    return {PROGRAM: program, DISK: disk, SHORT: disk, BOOK: book, QUICK: quick}, files


def package(standalone, files):
    for name in (PROGRAM, DISK, SHORT):
        (OUT / name).write_bytes(standalone[name])
    with zipfile.ZipFile(OUT / ARCHIVE, 'w') as bundle:
        for name, data in files.items():
            info = zipfile.ZipInfo(name, (2027, 1, 2, 12, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            bundle.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    (OUT / SUMS).write_bytes(manifest({**standalone, ARCHIVE: (OUT / ARCHIVE).read_bytes()}))


def verify(standalone, files):
    for name, data in standalone.items():
        require((OUT / name).read_bytes() == data, f'Unexpected standalone file {name}')
    archive = OUT / ARCHIVE
    expected = manifest({**standalone, ARCHIVE: archive.read_bytes()})
    require((OUT / SUMS).read_bytes() == expected, 'Distribution checksum mismatch')
    with zipfile.ZipFile(archive) as bundle:
        require(bundle.namelist() == list(files), 'Unexpected ZIP contents')
        require(bundle.testzip() is None, 'ZIP CRC mismatch')
        for name, data in files.items():
            require(bundle.read(name) == data, f'ZIP entry mismatch for {name}')
    print('Stage 8h player ZIP, PRG, both D81s, manual, profile helper and manifests OK')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pack', action='store_true', help='update the RC package before checking')
    args = parser.parse_args()
    standalone, files = contents()
    if args.pack:
        package(standalone, files)
    verify(standalone, files)
