"""Verify the 1.1 release candidate, version artwork and profile migration."""
import argparse
from hashlib import sha256
import os
from pathlib import Path
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory
import zipfile

import d81
from check_stage7 import run_tests
from check_stage8c import check_awards
from check_stage8g import check_upgrade
from lzpack import unpack
import package_stage8h as package
from verify_loader import CORE, disk_members, symbols
from verify_record_io import record

ROOT = package.ROOT
BASE_SHA = '91f96f2067a4584f485ce10dbbb078a7c3c50459ef856db6824490267e2f6c90'


def title_pages(raw):
    """Expand actual 8x8 FCM cells, including the two extra mode strips."""
    atlas = (raw['HOME'][0x2000:] + raw['RAIL'][0xc000:0xc000+129*64]
             + raw['FERRY'][0xc000:0xfc00])
    assert len(atlas) == 1264*64

    def pixels(words):
        def row(index, y):
            p = (index-0x1000)*64+8*y
            assert 0 <= p <= len(atlas)-8
            return atlas[p:p+8]
        return b''.join(row(words[40*(y//8)+x], y%8) for y in range(192) for x in range(40))

    for page in range(8):
        yield pixels(struct.unpack_from('<960H',raw['POND'],0xc000+1920*page))
    maps = raw['CRADLE']
    for page in range(7):
        words = struct.unpack_from('<960H',maps,0xc000+1920*page)
        yield pixels(words)
        if page < 5:
            for mode in range(2):
                strip = struct.unpack_from('<40H',maps,0xf480+80*mode)
                yield pixels(words[:800]+strip+words[840:])


def check_disk():
    image = Path(package.DISK).read_bytes()
    prg = Path(package.PROGRAM).read_bytes()
    labels = symbols()
    assert 'auditionKey' not in labels
    assert b'CATWALK65 1.1 RC1 - ATTIC OK' in prg
    files = [('CATWALK', prg, d81.PRG)]
    files.extend((name, d81.read_file(image, name), d81.SEQ) for name in ('CORE','LEVEL1'))
    assert image == d81.build_disk(files, package.TITLE, package.DISK_ID)
    old = (ROOT/'releases/stage8g/CW65-8G.D81').read_bytes()
    assert sha256(old).hexdigest() == BASE_SHA
    assert d81.read_file(old, 'LEVEL1') == files[-1][1]
    prior = dict(loaderImage=0x71c0, load_stage2=0x3000, ld_table=0x37bc)
    a, b = disk_members(old, prior), disk_members(image, labels)
    assert a.keys() == b.keys() and len(a) == 47 and len(CORE) == 42
    changed = {'HOME', 'RAIL', 'CRADLE', 'FERRY', 'ALBUM', 'BREEZE'}
    assert {k for k in a if a[k] != b[k]} == changed
    layers = changed | {'POND'}
    before = {k:unpack(a[k]) for k in layers}
    after = {k:unpack(b[k]) for k in layers}
    for key in ('RAIL', 'CRADLE', 'FERRY'):
        assert before[key][:0xc000] == after[key][:0xc000]
        assert before[key][0xfc00:] == after[key][0xfc00:]
    assert before['HOME'][:0x2000] == after['HOME'][:0x2000]
    for index, (first, last) in enumerate(zip(title_pages(before), title_pages(after), strict=True)):
        if index < 8:
            assert first == last
        else:
            diff = [divmod(i,320) for i,(x,y) in enumerate(zip(first,last)) if x!=y]
            assert len(diff) == 80 and all(276 <= x <= 313 and y < 10 for y,x in diff)
            if index == 8:
                title_diff = diff
            assert diff == title_diff
    assert index == 24
    # Code addresses moved. All data outside the six overlays must match.
    for key, spans in {
        'ALBUM': [('results',0,0x700)],
        'BREEZE': [('recordio',0xb200,0x400), ('progress',0xb700,0x300),
                   ('book',0xba00,0x700), ('title',0xd000,0x300), ('times',0xdb00,0x400)]
    }.items():
        restored = bytearray(after[key])
        for name, start, size in spans:
            code = Path(name+'.bin').read_bytes()
            assert 0 < len(code) <= size
            assert restored[start:start+size] == code.ljust(size,b'\0')
            restored[start:start+size] = before[key][start:start+size]
        assert restored == before[key]
    print('47 streams, 6 overlays, 8 room scenes and all 17 title variants OK', flush=True)


def check_player_tool():
    """Run the exact script from the ZIP without the checkout on sys.path."""
    with TemporaryDirectory() as work:
        path = Path(work)
        with zipfile.ZipFile(package.OUT/package.ARCHIVE) as archive:
            for name in (package.TOOL, package.SHORT, package.SUMS):
                (path/name).write_bytes(archive.read(name))
        source = path/'MEINE8G.D81'
        target = path/'NEU.D81'
        master = (path/package.SHORT).read_bytes()

        def run(ok):
            args = [sys.executable,'-I',package.TOOL,source.name,target.name]
            result = subprocess.run(args,cwd=path,capture_output=True,timeout=10)
            assert result.returncode == (0 if ok else 2), result.stderr

        older = record(65535,version=1)
        newer = record(0,version=2,extra=bytes([3,59,2,0,0])+struct.pack('<4H',2696,3022,3212,3022))
        for slots in ((older,), (older,newer), (b'bad',newer)):
            entries = [('CW65-'+k,v,d81.SEQ) for k,v in zip('AB',slots)]
            original = d81.build_disk(entries)
            source.write_bytes(original)
            run(True)
            new = target.read_bytes()
            wanted = [(n,d81.read_file(master,n),kind) for n,kind in
                      [('CATWALK',d81.PRG),('CORE',d81.SEQ),('LEVEL1',d81.SEQ)]]
            wanted += [e for e in entries if e[1] != b'bad']
            assert new == d81.build_disk(wanted,package.TITLE,package.DISK_ID)
            run(False)
            assert source.read_bytes() == original and target.read_bytes() == new
            target.unlink()
        (path/package.SHORT).write_bytes(master[:-1]+bytes([master[-1]^1]))
        run(False)
        assert not target.exists()
    print('Isolated ZIP transfer, both save formats, damaged slot and overwrite protection OK')


if __name__ == '__main__':
    if not __debug__:
        sys.exit('Run tests without -O')
    parser = argparse.ArgumentParser(description=__doc__)
    extent = parser.add_mutually_exclusive_group()
    extent.add_argument('--full', action='store_true', help='include earlier gameplay and loader tests')
    extent.add_argument('--package-only', action='store_true', help='only inspect the RC and its profile tool')
    args = parser.parse_args()
    os.chdir(ROOT/'build')
    package.verify(*package.contents())
    check_disk()
    check_upgrade()
    check_player_tool()
    if not args.package_only:
        for test in ('record_io', 'records', 'modes', 'results', 'perfect', 'living', 'hello', 'wash'):
            subprocess.run([sys.executable,str(ROOT/'tools'/f'verify_{test}.py')], check=True)
    if args.full:
        check_awards()
        run_tests()
