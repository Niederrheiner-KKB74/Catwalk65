"""Pack or verify the hardware-approved Catwalk65 1.0 distribution."""
import argparse
import hashlib
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'releases/v1.0'
TESTED = ROOT / 'releases/stage7a/CW65-7A.D81'
DISK = 'CATWALK65.D81'
BOOK = 'Catwalk65-Spielanleitung.pdf'
QUICK = 'LIESMICH.TXT'
ARCHIVE = 'CATWALK65-1.0.ZIP'
SUMS = 'SHA256SUMS'
APPROVAL = '4b694686a7f4cb16c1d543db57a037b6840b96a4'
DIGEST = 'fbe4203918ef3753628dd1fa58a2167e97badeaf6006f45f199bedb143971a36'


def require(valid, message):
    if not valid:
        raise SystemExit(message)


def manifest(files):
    return ''.join(f'{hashlib.sha256(data).hexdigest()}  {name}\n'
                   for name, data in files.items()).encode('ascii')


def contents():
    marker = ROOT / '.github/stable/stage7a'
    require(marker.read_text(encoding='ascii').strip() == APPROVAL, 'Approval mismatch')
    disk = TESTED.read_bytes()
    require(len(disk) == 819200 and hashlib.sha256(disk).hexdigest() == DIGEST,
            'Stage 7a disk differs from the hardware-tested image')
    book = (OUT / BOOK).read_bytes()
    require(book.startswith(b'%PDF-') and book.rstrip().endswith(b'%%EOF'), 'Invalid manual')
    quick = (OUT / QUICK).read_bytes()
    text = quick.decode('utf-8')
    require(all(key in text for key in (DISK, 'LOAD "CATWALK",8', 'RUN', '1.0 RC2')),
            'Incomplete startup instructions')
    return {DISK: disk, BOOK: book, QUICK: quick}


def package(files):
    # No rebuild, in-place relabelling or rewriting of the tested disk.
    (OUT / DISK).write_bytes(files[DISK])
    with zipfile.ZipFile(OUT / ARCHIVE, 'w') as bundle:
        for name, data in {**files, SUMS: manifest(files)}.items():
            info = zipfile.ZipInfo(name, (2026, 12, 27, 12, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            bundle.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    (OUT / SUMS).write_bytes(manifest({**files, ARCHIVE: (OUT / ARCHIVE).read_bytes()}))


def verify(files):
    require((OUT / DISK).read_bytes() == files[DISK], 'Standalone disk mismatch')
    archive = OUT / ARCHIVE
    expected = manifest({**files, ARCHIVE: archive.read_bytes()})
    require((OUT / SUMS).read_bytes() == expected, 'Distribution checksum mismatch')
    with zipfile.ZipFile(archive) as bundle:
        require(bundle.namelist() == [*files, SUMS], 'Unexpected ZIP contents')
        require(bundle.testzip() is None, 'ZIP CRC mismatch')
        for name, data in files.items():
            require(bundle.read(name) == data, f'ZIP entry mismatch for {name}')
        require(bundle.read(SUMS) == manifest(files), 'ZIP checksum mismatch')
    print('Catwalk65 1.0 verified. Disk, ZIP and approved Stage 7a image match.')
    print(expected.decode('ascii'), end='')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pack', action='store_true', help='rebuild the distribution before verification')
    args = parser.parse_args()
    files = contents()
    if args.pack:
        package(files)
    verify(files)
