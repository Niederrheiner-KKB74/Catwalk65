"""Stage 8g. Three 40 x 24 record pages sharing one FCM character set."""
import struct

from PIL import Image

import album
import portraits
import sign_type
import title
from facades import Painter


BASE = 0x1000
LETTERS = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ -:ÄÖÜ'
FIELDS = dict(NAME=(16, 7), POINTS=(24, 7), EDIT=(16, 18),
              TIME=(12, 7), BEST=(19, 7), PAWS=(28, 7), DEN=(33, 7),
              LEFT=(2, 15), RIGHT=(21, 15), PERCENT=(26, 3), STATUS=(10, 21),
              RACE=(22, 7))
STATUS_WIDTH = 20
STEP = 2*40
STATUS = (('NOCH KEINE DATEN', 8), ('GESPEICHERT', 8), ('NUR IM RAM', 6),
          ('NAME EINGEBEN', 45), ('SPEICHERE ...', 8))


def centered(d, x, y, string, colour, step=6):
    width = step*(len(string)-1)+5
    assert x-width//2 >= 0 and x-width//2+width <= 320
    album.text(d, x-width//2, y, string, colour, step)


def frame(d, x, y, width, height):
    for i, ink in enumerate((25, 8, 2)):
        d.box(x+i, y+i, width-2*i, height-2*i, ink)
    for u in (x, x+width-3):
        for v in (y, y+height-3):
            d.box(u, v, 3, 3, 1)


def sheet(page):
    image = Image.new('L', (320, 192), 1)
    d = Painter(image)
    for x, y, r in ((5, 6, 1), (55, 6, 1), (64, 15, 2), (77, 3, 0),
                    (85, 11, 1), (98, 5, 0), (111, 12, 2)):
        for u in (x, 319-x):
            title.star(d, u, y, r)
    portraits.stamp(d, 33, 2)
    portraits.stamp(d, 284, 1, True)

    # Extend the chapter capitals locally with a twelve-row K.
    k = (9, '183 186 18c 198 1b0 1e0 1e0 1b0 198 18c 186 183')
    points = []
    left = 0
    for char in 'REKORDE':
        width, rows = sign_type.CAPS.get(char, k)
        points.extend((left+x, 5+y) for x, y in sign_type.pixels(width, rows))
        left += width+2
    sign_type.emboss(d, [(161-left//2+x, y) for x, y in points], 5)

    d.box(71, 22, 178, 11, 2)
    if page == 1:
        centered(d, 160, 24, 'TOP 5  /  GANZER HEIMWEG', 47, 7)
    elif page == 2:
        album.text(d, 81, 24, 'GESAMTFORTSCHRITT', 47, 7)
        for j, bits in enumerate((25, 26, 2, 4, 8, 11, 19)):
            for i in range(5):
                if bits & 16 >> i:
                    d.point((233+i, 24+j), 8)

    else:
        centered(d, 160, 24, 'ZEITRENNEN', 47, 7)

    # All pages use exactly the same 20-character status slot.
    d.box(77, 167, 166, 10, 2)
    for x in (68, 251):
        title.star(d, x, 171, 1)
    album.text(d, 12, 182, '← → SEITE', 45, 7)
    centered(d, 160, 182, str(page)+' / 3', 10)
    album.text(d, 213, 182, 'FEUER 1 ZURÜCK', 47, 7)
    return image


def five_rows(page):
    image = sheet(page)
    d = Painter(image)
    frame(d, 59, 38, 202, 95)
    d.box(65, 52, 190, 1, 31)
    # Paw prints climb towards the cats at the head of the leaderboard.
    for i in range(3):
        for x in (16+i%2*13, 288-i%2*13):
            album.paw(d, x, 65+i*24, i == 0)
    return image


def ranking():
    image = five_rows(1)
    d = Painter(image)
    for x, heading in ((84, 'PLATZ'), (140, 'NAME'), (212, 'PUNKTE')):
        centered(d, x, 43, heading, 47)
    for i in range(5):
        y = 56+16*i
        color = (8, 41, 7, 10, 10)[i]
        centered(d, 84, y, str(i+1), color)
        if i == 0:
            for x in (72, 96):
                title.star(d, x, y+3, 2)
        for x in (109, 172):
            d.box(x, y, 1, 7, 31)
    d.box(59, 139, 202, 16, 2)
    album.text(d, 66, 144, 'DEIN NAME', 41)
    for x in (128, 136, 144):
        d.box(x, 152, 7, 1, 47)
    album.text(d, 177, 144, 'A-Z    0-9', 45, 7)
    centered(d, 160, 158, 'RETURN ÄNDERN / SPEICHERN  DEL LÖSCHT  ESC ABBRUCH', 10)
    return image


def medal(d, x, y, index=None):
    """Single-cell version of the album rosette, in the same ribbon colours."""
    if index is None:
        d.ellipse((x+1, y+1, x+6, y+6), outline=31)
        return
    ribbon = (6, 45, 19, 47, 37, 42)[index]
    for u in (x+1, x+4):
        d.box(u, y+4, 2, 4, ribbon)
    d.ellipse((x, y, x+6, y+6), 25)
    d.ellipse((x, y, x+6, y+5), 47)
    d.box(x+3, y, 1, 5, 9)
    d.box(x+1, y+2, 5, 1, 9)


def progress():
    image = sheet(2)
    d = Painter(image)
    frame(d, 6, 38, 308, 126)
    for x, heading in ((44, 'KAPITEL'), (116, 'BESTZEIT'), (172, 'PUNKTE'),
                       (228, 'PFOTEN'), (280, 'RAUM')):
        centered(d, x, 43, heading, 47)
    d.box(12, 52, 296, 1, 31)
    for i, name in enumerate(album.WORLDS):
        album.text(d, 16, 56+i*16, name, 41)
    d.box(12, 115, 296, 1, 31)
    for i, name in enumerate(album.AWARDS):
        x, y = 16+152*(i//3), 120+16*(i%3)
        medal(d, x, y)
        album.text(d, x+13, y, name, 41)
    return image


def race():
    image = five_rows(3)
    d = Painter(image)
    centered(d, 108, 43, 'STRECKE', 47)
    centered(d, 204, 43, 'BESTZEIT', 47)
    d.box(65, 115, 190, 1, 31)
    for i, name in enumerate((*album.WORLDS, 'GANZER HEIMWEG')):
        y = 56+16*i
        album.text(d, 72, y, name, 41 if i < 4 else 47)
        d.box(164, y, 1, 7, 31)
    for x in (48, 272):
        album.icon(d, x, 148, 6)
    centered(d, 160, 144, 'MINUTEN / SEKUNDEN / HUNDERTSTEL', 41)
    return image


def cells(image):
    return [image.crop((x, y, x+8, y+8)).tobytes() for y in range(0, image.height, 8)
            for x in range(0, image.width, 8)]


def build(gen):
    # All writable fields use an opaque dark-blue ground and one FCM
    # character per digit or letter. The accent dots stay inside each cell.
    # Append the decimal comma after the medals to preserve the 8f glyph IDs.
    comma = len(LETTERS)+6
    line = Image.new('L', (8*(comma+1), 8), 2)
    d = Painter(line)
    album.text(d, 1, 0, LETTERS, 8, 8)
    for i in range(6):
        medal(d, 8*(len(LETTERS)+i), 0, i)
    d.box(8*comma+3, 5, 2, 2, 8)
    d.point((8*comma+2, 7), 8)
    atlas = cells(line)
    ids = {tile: i for i, tile in enumerate(atlas)}
    assert len(ids) == len(atlas)

    def encode(image):
        output = bytearray()
        for tile in cells(image):
            if tile not in ids:
                ids[tile] = len(atlas)
                atlas.append(tile)
            output.extend(struct.pack('<H', BASE+ids[tile]))
        return output

    maps = encode(ranking()) + encode(progress())
    assert len(maps) == 2*1920
    status = bytearray()
    for string, colour in STATUS:
        line = Image.new('L', (8*STATUS_WIDTH, 8), 2)
        assert len(string) <= STATUS_WIDTH
        album.text(Painter(line), 1, 0, string.center(STATUS_WIDTH), colour, 8)
        status.extend(encode(line))
    assert len(status) == 5*STATUS_WIDTH*2
    # Empty times are part of the map. The game only has to draw real records.
    race_map = encode(race())
    empty = [LETTERS.index(c) if c != ',' else comma for c in '--:--,--']
    x, y = FIELDS['RACE']
    for row in range(5):
        struct.pack_into('<8H', race_map, 2*(40*y+x+row*STEP), *(BASE+i for i in empty))
    assert len(race_map) == 1920
    raw = b''.join(atlas)
    assert 0 < min(raw) <= max(raw) < 48
    data = maps+raw
    assert len(atlas) <= 656, len(atlas)
    # records.bin is the street compiler's existing CWLV source.
    (gen/'records8f.bin').write_bytes(data)
    (gen/'race_map.bin').write_bytes(race_map)
    (gen/'records-status.bin').write_bytes(status)
    table = dict(BASE=BASE, ATLAS=len(maps), ATLAS_BYTES=len(raw),
                 DIGIT=0, LETTER=LETTERS.index('A'), SPACE=LETTERS.index(' '),
                 DASH=LETTERS.index('-'), COLON=LETTERS.index(':'), MEDAL=len(LETTERS),
                 COMMA=comma,
                 STEP=STEP, STATUS_WIDTH=STATUS_WIDTH)
    table.update((name, y*40+x) for name, (x, y) in FIELDS.items())
    asm = ''.join(f'.label REC_{key} = {value}\n' for key, value in table.items())
    (gen/'records.inc').write_text(asm, encoding='ascii')
    print(f'Records: {len(atlas)} tiles, {len(data)} bytes')
