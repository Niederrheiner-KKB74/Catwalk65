"""Verify the Stage 8f disk, chapter results and complete homecoming."""
import argparse
from hashlib import sha256
import os
from pathlib import Path
import struct
import subprocess
import sys

import d81
from check_stage7 import run_tests
from check_stage8c import check_awards
from lzpack import unpack
from verify_loader import CORE, disk_members, symbols

ROOT = Path(__file__).resolve().parents[1]
RELEASE = ROOT/'releases/stage8f'
DISK = 'CATWALK65.D81'


def check_package():
    image = Path(DISK).read_bytes()
    program = Path('CATWALK.PRG').read_bytes()
    files = [('CATWALK', program, d81.PRG)]
    files.extend((name, d81.read_file(image, name), d81.SEQ) for name in ('CORE', 'LEVEL1'))
    assert image == d81.build_disk(files, title='CATWALK65 8F', disk_id='8F')
    labels = symbols()
    assert 'auditionKey' not in labels
    manifest = []
    for name, data in (('CATWALK.PRG', program), (DISK, image), ('CW65-8F.D81', image)):
        assert data == (RELEASE/name).read_bytes(), name
        manifest.append(f'{sha256(data).hexdigest()}  {name}')
    assert (RELEASE/'SHA256SUMS').read_text(encoding='ascii').splitlines() == manifest

    # Read each build's own member directory. The clean D81 must not
    # include a test name or any user records.
    old = (ROOT/'releases/stage8e'/DISK).read_bytes()
    assert sha256(old).hexdigest() == '847e0a36e6373c4eaf6a3d0945e46ffcf0a0cbfc0635089f44c8c2179c5ac2ee'
    assert d81.read_file(old, 'LEVEL1') == files[-1][1]
    chunks = disk_members(image, labels)
    previous = disk_members(old, dict(loaderImage=0x7290, load_stage2=0x3000, ld_table=0x37bc))
    assert len(chunks) == 47 and len(CORE) == 42 and chunks.keys() == previous.keys()
    rides = {'RAIL','CRADLE','FERRY'}
    scenery = {'MOTES','BREEZE','LIGHTS','POLLEN'}
    assert {k for k in previous if previous[k] != chunks[k]} == rides | scenery | {'ALBUM'}
    for k in rides:
        a, b = unpack(previous[k]), unpack(chunks[k])
        assert a[:0xc000] == b[:0xc000] and a[0xfc00:] == b[0xfc00:]
    tails = {}
    for k in scenery:
        a, b = unpack(previous[k]), unpack(chunks[k])
        assert b.startswith(a) and b == Path('gen',k.lower()+'.bin').read_bytes()
        tails[k] = b[len(a):]
    book = tails['BREEZE']
    for name,start,end in (('recordio',0,0x400), ('progress',0x500,0x800), ('book',0x800,0xf00)):
        binary = Path(name+'.bin').read_bytes()
        assert 0 < len(binary) <= end-start and book[start:end] == binary.ljust(end-start,b'\0')
    assert book[0x400:0x500] == bytes(256)
    atlas = tails['MOTES']+tails['LIGHTS']+tails['POLLEN']
    assert len(atlas)%64 == 0 and 0 < min(atlas) <= max(atlas) < 48
    assert book[0xf00:]+atlas == Path('gen/records8f.bin').read_bytes()
    words = struct.unpack('<1920H',book[0xf00:])
    status = Path('gen/records-status.bin').read_bytes()
    pos = 0x800+labels['statusWords']-0xb700
    assert len(status) == 200 and book[pos:pos+len(status)] == status
    assert set(words+struct.unpack('<100H',status)) | set(range(0x1000,0x1030)) == set(range(0x1000,0x1000+len(atlas)//64))
    assert labels['playerProfile'] == 0xb4c0 and labels['saveSlot'] == 0xb5d9
    assert labels['bookEnd'] <= labels['got'] and labels['diskRead'] == 0x7300
    assert labels['updateRecords'] == 0x7900
    data = unpack(chunks['ALBUM'])
    code = Path('results.bin').read_bytes()
    assert labels['albumScore'] == 0xb700 and labels['albumEnd'] == 0xb700+len(code)
    assert 0 < len(code) <= 0x700 and data[:0x700] == code.ljust(0x700,b'\0')
    assert data == Path('gen/album.bin').read_bytes()
    tiles = data[0x2500:]
    assert len(tiles)%64 == 0 and 0 < min(tiles) <= max(tiles) < 48
    own = set(range(0x1000,0x1000+len(tiles)//64))
    maps = struct.unpack_from('<3840H', data, 0x700)
    words = struct.unpack_from('<364H', code, labels['albumText']-0xb700)
    assert set(maps) | set(words) | set(range(0x1000,0x1030)) == own
    print('Stage 8f clean disk, manifest, maps, four overlays and 47 streams OK', flush=True)


if __name__ == '__main__':
    if not __debug__:
        sys.exit('Run tests without -O')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--full', action='store_true', help='also run score, regression and loader tests')
    args = parser.parse_args()
    os.chdir(ROOT/'build')
    check_package()
    for test in ('verify_record_io.py', 'verify_records.py', 'verify_results.py', 'verify_perfect.py',
                 'verify_living.py', 'verify_hello.py', 'verify_wash.py'):
        subprocess.run([sys.executable, str(ROOT/'tools'/test)], check=True)
    if args.full:
        check_awards()
        run_tests()
