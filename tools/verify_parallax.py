"""Check Stage 2i's assembled rear RRB span throughout the camera range.

Run from build/. Compare every stored vertical glyph pair to the raw
art and independently exercise all horizontal and vertical positions.
"""
from pathlib import Path
from struct import unpack_from
from py65.devices.mpu6502 import MPU
from verify_loader import assets, symbols


SCREEN, PAGE = 0x8500, 0x9f00


def verify():
    files, labels = assets(), symbols()
    data = files['L1BACK']
    sky = Path('gen/sky.bin').read_bytes()
    town = Path('gen/skyline.bin').read_bytes()
    assert len(sky) == 320*56 and len(town) == 512*232
    # The first seven playfield lines can be shared with the HUD.
    # A common colour covers the seven lines where the spans can meet.
    assert sky[8*320:16*320] == bytes([1])*(8*320)
    assert data[128:256] == bytes(128)
    assert len(set(sky[49*320:] + town[48*512:88*512])) == 1
    assert town[216*512:224*512] == town[224*512:]
    for row in range(2, 29):
        art, width = (sky, 320) if row < 7 else (town, 512)
        for col in range(41 if row < 7 else 104):
            word, = unpack_from('<H', data, (row-2)*256+2*col)
            addr = word*64-0x5a800
            assert 0x1b00+64 <= addr <= len(data)-64
            start = (row-1)*8*width + (col*8) % width
            strip = b''.join(art[start+i*width:start+i*width+8] for i in range(16))
            assert data[addr-64:addr+64] == strip, (row, col)
    print('Sky, skyline and all 2,493 wrapped column pairs match the raw planes')

    class Memory(bytearray):
        transfers = 0

        def __setitem__(self, a, value):
            super().__setitem__(a, value)
            if a != 0xd705:
                return
            j = 256*self[0xd701]+value
            assert j == labels['backJob'] and self[j:j+3] == bytes((10, 0, 0))
            size, src, bank, dst, target, modulo = unpack_from('<HHBHBH', self, j+3)
            assert (size, bank, target, modulo) == (82, 5, 0, 0)
            assert 0xa800 <= src <= 0xc300-size
            row, slot = divmod(dst-PAGE, 192)
            assert 2 <= row <= 25 and slot == 2
            offset = src-0xa800
            self[dst:dst+size] = data[offset:offset+size]
            self.transfers += 1

    ram = Memory(65536)
    cpu = MPU(memory=ram)
    program = files['CATWALK'][2:]
    ram[0x2001:0x2001+len(program)] = program

    def call(name):
        cpu.pc = labels[name]
        cpu.stPushWord(0xffe)
        for _ in range(3000):
            cpu.step()
            if cpu.pc == 0xfff:
                return
        raise AssertionError((name, hex(cpu.pc)))

    camera_max = 6144-320

    def sweep():
        for x in range(camera_max+1):
            yield x, 568
        for y in range(568, -1, -1):
            # Cross a 512-pixel skyline wrap in both directions.
            yield 1023 + (y % 2), y
        for x in range(camera_max, -1, -1):
            yield x, 0
        for y in range(569):
            yield camera_max, y

    call('initDepth')
    assert ram.transfers == 5
    last = None
    for x, y in sweep():
        ram[labels['viewX']:labels['viewX']+2] = x.to_bytes(2, 'little')
        ram[labels['viewY']:labels['viewY']+2] = y.to_bytes(2, 'little')
        ram[labels['fineY']] = y % 8
        before = ram.transfers
        call('depthPage')
        call('streetTokens')
        coarse = (x//16 % 64, (y//2-252-y%8+7)//8)
        assert ram.transfers-before == (0 if coarse == last else 19)
        last = coarse
        for row in range(1, 26):
            street, = unpack_from('<H', ram, SCREEN+row*192+88)
            assert street == 0x1000 + 7-x%8
            if row == 1:
                continue
            offset = PAGE+row*192
            token, = unpack_from('<H', ram, offset)
            hx, hy = (0, 0) if row < 7 else (x//2, y//2-252)
            line = 8*row-y%8+hy
            source = (line+7)//8
            if row >= 7:
                source = min(28, max(7, source))
            ref = (source-2)*256+2*(hx//8 % 64)
            assert token == (0x1000 | 7-hx%8 | (-line % 8) << 13)
            assert ram[offset+2:offset+84] == data[ref:ref+82], (x, y, row)
            # Independently compare every visible town scanline to the raw
            # plane during the descent, including row 25's partial glyphs.
            if x == camera_max and row >= 7:
                for dy in range(min(8, 200-8*row+y%8)):
                    screen = 8*row-y%8+dy
                    want = max(48, screen+y//2-252)
                    actual = 8*source-(token >> 13)+dy
                    assert town[actual*512:actual*512+512] == town[want*512:want*512+512]
    print(f'All {camera_max+1:,} X positions and all 569 Y positions in both directions OK')


if __name__ == '__main__':
    verify()
