"""Verify the Stage 8g disk, modes, records and complete homecoming."""
import argparse
from hashlib import sha256
import os
from pathlib import Path
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory
from binascii import crc_hqx

import d81
from check_stage7 import run_tests
from check_stage8c import check_awards
from lzpack import unpack
from upgrade_stage8g import transfer
from verify_loader import CORE, disk_members, symbols

ROOT = Path(__file__).resolve().parents[1]
RELEASE = ROOT/'releases/stage8g'
DISK = 'CATWALK65.D81'


def check_upgrade():
    def profile(v):
        head = b'CW6'+bytes((v,v,0))
        body = bytes((10,22,18))+bytes(53 if v == 1 else 61)
        return head+struct.pack('<H',crc_hqx(head+body,0xffff))+body

    a, b = profile(1), profile(2)
    with TemporaryDirectory() as work:
        source, target = Path(work)/'old.d81', Path(work)/'new.d81'
        for first, second in [(a, b), (a, None), (b'bad', b), (a[:-1]+b'x', b)]:
            records = [('CW65-A', first, d81.SEQ)]
            if second:
                records.append(('CW65-B',second,d81.SEQ))
            saved = d81.build_disk(records)
            source.write_bytes(saved)
            results = transfer(source, target)
            assert results.get('CW65-A') == (a if first == a else None)
            assert results.get('CW65-B') == second
            new = target.read_bytes()
            for name, raw in results.items():
                if raw:
                    assert d81.read_file(new,name) == raw
            try:
                transfer(source, target)
                raise AssertionError('Replaced existing disk')
            except FileExistsError:
                pass
            assert source.read_bytes() == saved and target.read_bytes() == new
            target.unlink()
        for bad in (b'', bytes(819200), d81.build_disk([('CW65-B', b'bad', d81.SEQ)])):
            source.write_bytes(bad)
            try:
                transfer(source, target)
                raise AssertionError('Missing record accepted')
            except ValueError:
                assert not target.exists()
    print('Local D81 profile transfer, CRC, backup and overwrite protection OK', flush=True)


def check_package():
    image = Path(DISK).read_bytes()
    program = Path('CATWALK.PRG').read_bytes()
    files = [('CATWALK', program, d81.PRG)]
    files.extend((name, d81.read_file(image, name), d81.SEQ) for name in ('CORE', 'LEVEL1'))
    assert image == d81.build_disk(files, title='CATWALK65 8G', disk_id='8G')
    labels = symbols()
    assert 'auditionKey' not in labels
    manifest = []
    for name, data in (('CATWALK.PRG', program), (DISK, image), ('CW65-8G.D81', image)):
        assert data == (RELEASE/name).read_bytes(), name
        manifest.append(f'{sha256(data).hexdigest()}  {name}')
    assert (RELEASE/'SHA256SUMS').read_text(encoding='ascii').splitlines() == manifest

    # Read each build's own member directory. The clean D81 must not
    # include a test name or any user records.
    old = (ROOT/'releases/stage8f'/DISK).read_bytes()
    assert sha256(old).hexdigest() == '9968a01acb2c73ced17d15244ae6c05abfb32e8359771432b1e6f2151a3031d7'
    assert d81.read_file(old, 'LEVEL1') == files[-1][1]
    chunks = disk_members(image, labels)
    previous = disk_members(old, dict(loaderImage=0x72df, load_stage2=0x3000, ld_table=0x37bc))
    assert len(chunks) == 47 and len(CORE) == 42 and chunks.keys() == previous.keys()
    rides = {'RAIL','CRADLE','FERRY'}
    scenery = dict(MOTES=0xc600, BREEZE=0xb200, LIGHTS=0xca00, POLLEN=0xc600)
    assert {k for k in previous if previous[k] != chunks[k]} == rides | set(scenery) | {'ALBUM'}
    for k in rides:
        a, b = unpack(previous[k]), unpack(chunks[k])
        assert a[:0xc000] == b[:0xc000] and a[0xfc00:] == b[0xfc00:]
    tails = {}
    for k, offset in scenery.items():
        a, b = unpack(previous[k]), unpack(chunks[k])
        assert a[:offset] == b[:offset] and b == Path('gen',k.lower()+'.bin').read_bytes()
        tails[k] = b[offset:]
    book = tails['BREEZE']
    overlays = [('recordio',0,0x400), ('progress',0x500,0x800), ('book',0x800,0xf00),
                ('title',0x1e00,0x2100), ('times',0x2900,0x2d00)]
    for name,start,end in overlays:
        binary = Path(name+'.bin').read_bytes()
        assert 0 < len(binary) <= end-start and book[start:end] == binary.ljust(end-start,b'\0')
    assert book[0x400:0x500] == bytes(256)
    atlas = tails['MOTES']+tails['LIGHTS']+tails['POLLEN']
    assert len(atlas)%64 == 0 and 0 < min(atlas) <= max(atlas) < 48
    two = book[0xf00:0x1e00]
    race = book[0x2100:0x2880]
    assert len(book) == 0x2d00 and not any(book[0x2880:0x2900])
    assert race == Path('gen/race_map.bin').read_bytes()
    assert two+atlas == Path('gen/records8f.bin').read_bytes()
    words = struct.unpack('<2880H',two+race)
    status = Path('gen/records-status.bin').read_bytes()
    pos = 0x800+labels['statusWords']-0xb700
    assert len(status) == 200 and book[pos:pos+len(status)] == status
    assert set(words+struct.unpack('<100H',status)) | set(range(0x1000,0x1031)) == set(range(0x1000,0x1000+len(atlas)//64))
    assert labels['playerProfile'] == 0xb4c0 and labels['saveSlot'] == 0xb5d9
    assert labels['bookEnd'] <= labels['got'] and labels['diskRead'] == 0x7300
    assert labels['updateRecords'] == 0x7900
    assert labels['profileTail'] == 0xb5de and labels['raceFlags'] < labels['peakLines']
    assert labels['outgoing']+72 == labels['postLoadFree'] == 0xb700
    assert labels['titleEnd'] <= labels['diskMusic']
    assert labels['drawTimes'] == 0x7300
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
    labels_at = 0x2900+labels['timeLabels']-0x7300
    time_labels = Path('gen/time-labels.bin').read_bytes()
    assert book[labels_at:labels_at+140] == time_labels
    modes = struct.unpack('<70H',time_labels)
    assert set(maps) | set(words) | set(modes) | set(range(0x1000,0x1032)) == own
    print('Stage 8g clean disk, manifest, maps, six overlays and 47 streams OK', flush=True)


if __name__ == '__main__':
    if not __debug__:
        sys.exit('Run tests without -O')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--full', action='store_true', help='also run score, regression and loader tests')
    args = parser.parse_args()
    os.chdir(ROOT/'build')
    check_package()
    check_upgrade()
    for test in ('verify_record_io.py', 'verify_records.py', 'verify_modes.py', 'verify_results.py', 'verify_perfect.py',
                 'verify_living.py', 'verify_hello.py', 'verify_wash.py'):
        subprocess.run([sys.executable, str(ROOT/'tools'/test)], check=True)
    if args.full:
        check_awards()
        run_tests()
