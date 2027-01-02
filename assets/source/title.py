"""Ami's title and pocket guide. All coordinates are native FCM pixels.

The sleeping room is the same map used by the first departure frame.
Keep both cats visible even with the controls or the tips open.
"""
import home
from facades import Painter


# Five ink columns, one-pixel bearings. The body of a letter sits on
# the same baseline with or without the two dots of an umlaut.
LETTERS = {
    'A':'0e11111f111111', 'B':'1e11111e11111e', 'C':'0f10101010100f',
    'D':'1e11111111111e', 'E':'1f10101e10101f', 'F':'1f10101e101010',
    'G':'0f10101711110e', 'H':'1111111f111111', 'I':'0e04040404040e',
    'J':'0702020212120c', 'K':'11121418141211', 'L':'1010101010101f',
    'M':'111b1515111111', 'N':'11191513111111', 'O':'0e11111111110e',
    'P':'1e11111e101010', 'Q':'0e11111115120d', 'R':'1e11111e141211',
    'S':'0f10100e01011e', 'T':'1f040404040404', 'U':'1111111111110e',
    'V':'111111110a0a04', 'W':'1111111515150a', 'X':'11110a040a1111',
    'Y':'11110a04040404', 'Z':'1f01020408101f',
    'Ä':'0a000e111f1111', 'Ö':'0a000e1111110e', 'Ü':'0a00111111110e',
    '0':'0e11131519110e', '1':'040c040404040e', '2':'0e11010204081f',
    '3':'1e01010601011e', '4':'02060a121f0202', '-':'0000000e000000',
    '/':'01010204081010', '+':'0004041f040400', '.':'00000000000c0c',
    ' ':'00000000000000', '↑':'040e1515040404', '↓':'04040415150e04',
    '←':'0008101f100800', '→':'0002011f010200',
}


def label(d, x, y, text, ink=9, step=8):
    for char in text:
        for j, bits in enumerate(bytes.fromhex(LETTERS[char])):
            for i in range(5):
                if bits & (16 >> i):
                    d.point((x+i, y+j), ink)
        x += step


def star(d, x, y, r):
    d.box(x-r, y, 2*r+1, 1, 47)
    d.box(x, y-r, 1, r*2+1, 8)
    d.point((x, y), 42)


def sign(d):
    # The night sky continues up into the dark HUD strip. A hanging
    # enamel sign with brass end caps sits just above Toffi's ears.
    b = d.box
    b(0, 0, 320, 8, 1)
    for mirror in (False, True):
        for x, y, r in ((9, 3, 0), (19, 7, 2), (36, 1, 1), (47, 10, 0)):
            if not mirror or y >= 8:
                star(d, 319-x if mirror else x, y, r)
    # Keep the version in the sky above the door on all seven pages.
    label(d, 275, 0, '1.1', 47, 6)
    label(d, 298, 0, 'RC1', 9, 6)
    for y, start in enumerate((47, 47, 48, 48, 49, 50, 51, 52, 53, 54, 54, 54,
                               54, 54, 54, 54, 54, 54, 54, 54, 54, 54, 54, 54,
                               55, 55, 56, 57, 59, 61, 64, 69)):
        b(start-2, y, 324-start*2, 1, 1)
        b(start, y, 320-start*2, 1, 25 if y > 26 else 47)
        b(start+1, y, 318-start*2, 1, 8 if y == 29 else 2 if y < 28 else 26)
        if y < 29:
            b(start+3, y, 314-start*2, 1, 30 if y < 26 else 3)
    for x, y, r in ((62, 16, 3), (68, 9, 1), (72, 21, 0),
                    (253, 14, 3), (247, 20, 1), (250, 7, 0)):
        star(d, x, y, r)

    # Custom logo. Cat ears at the top of the A, an amber paw separator
    # and a two-tone face with a dark one-pixel extrusion.
    display = {
        'A': (17, 27, 31, 31, 17, 17, 31, 31, 17, 17),
        'M': (17, 27, 31, 31, 21, 21, 17, 17, 17, 17),
        'I': (7, 7, 2, 2, 2, 2, 2, 2, 7, 7),
    }
    for shadow in (True, False):
        for x, char in zip((80, 98, 110), 'AMI'):
            for j, bits in enumerate(display[char]):
                for i in range(5):
                    if bits & (16 >> i):
                        if shadow:
                            b(x+i*3-1, 4+j*2, 5, 6, 1)
                            b(x+i*3+1, 7+j*2, 3, 2, 25)
                        else:
                            b(x+i*3, 5+j*2, 3, 2, (9, 8, 47, 23, 22)[j//2])
        for k, char in enumerate('HEIMWEG'):
            x = 151+k*13
            for j, bits in enumerate(bytes.fromhex(LETTERS[char])):
                for i in range(5):
                    if bits & (16 >> i):
                        if shadow:
                            b(x+i*2-1, 8+j*2, 5, 6, 1)
                        else:
                            b(x+i*2, 9+j*2, 3, 2, 41 if j < 5 else 37)
    for x, y in ((131, 12), (135, 9), (139, 9), (143, 12)):
        b(x, y, 3, 4, 6)
        b(x, y, 2, 3, 8)
    for y, w in enumerate((3, 5, 7, 9, 11, 11, 9)):
        b(138-w//2, 15+y, w, 1, 47 if y < 5 else 22)


def arrows(d, x, y, direction):
    for i in range(5):
        d.box(x+direction*i, y-i, 2, i*2+1, 47 if i < 4 else 26)


def controls(d, page):
    # The book leaves the chair, lamp and both cats uncovered.
    b = d.box
    b(112, 32, 200, 128, 1)
    b(114, 34, 196, 124, 26)
    b(115, 35, 194, 122, 2)
    b(116, 36, 192, 120, 1)
    b(120, 39, 184, 12, 30)
    b(120, 52, 184, 1, 25)
    title = 'STEUERUNG' if page == 5 else 'UNTERWEGS'
    label(d, 129, 41, title, 8)
    label(d, 273, 41, str(page-4)+'/2', 47)
    if page == 5:
        items = (
            ('←→', 'LAUFEN'), ('↑ / F2', 'SPRINGEN'), ('↑ HALTEN', 'KLETTERN'),
            ('F1', 'PFOTENHIEB'), ('↓', 'DUCKEN'), ('↓ + F1', 'FALLEN LASSEN'),
        )
    else:
        items = (
            ('WAND', 'NEU SPRINGEN'), ('KNOTEN', 'F1 FÜR BRÜCKE'),
            ('KORB', '↓ HALTEN'), ('BISKUIT', 'EIN HERZ'),
            ('FISCH', '100 PUNKTE'), ('SPIRALE', '200 PUNKTE'),
        )
    for n, (key, action) in enumerate(items):
        y = 57+n*12
        label(d, 121, y, key, 45)
        label(d, 193, y, action)
    b(120, 130, 184, 1, 3)
    if page == 5:
        label(d, 121, 135, 'F1 UND F2 SIND DIE', 10)
        label(d, 121, 145, 'BEIDEN FEUERKNÖPFE', 10)
    else:
        label(d, 121, 135, 'S MUSIK    X BASIC', 10)
        label(d, 121, 145, 'M ZUM TITEL', 10)


def mode_bar(d, mode):
    d.box(0, 160, 320, 8, 1)
    d.box(80, 160, 160, 8, 30)
    label(d, 9, 160, '↓/T', 47)
    label(d, 33, 160, 'MODUS', 9)
    name = ('KLASSIK', 'ENTDECKUNGSTOUR', 'ZEITRENNEN')[mode]
    label(d, 161-4*len(name), 160, name, 8)
    label(d, 249, 160, f'{mode+1} / 3', 45)


def footer(d, page):
    b = d.box
    b(0, 168, 320, 24, 1)
    b(0, 169, 320, 1, 25)
    b(0, 170, 320, 1, 3)
    # Contrasting button labels flank the selectable destination.
    label(d, 9, 178, 'FEUER', 47, 7)
    label(d, 50, 178, 'START' if page < 5 else 'ZURÜCK', 9, 7)
    b(98, 173, 124, 17, 3)
    b(100, 174, 120, 15, 2)
    arrows(d, 102, 181, 1)
    arrows(d, 216, 181, -1)
    names = ('GESCHICHTE', '1 WALD', '2 HINTERHÖFE', '3 STRASSE', '4 GÄRTEN',
             'BLÄTTERN', 'BLÄTTERN')
    name = names[page]
    label(d, 161-4*len(name), 178, name, 8)
    if page < 5:
        mode_bar(d, 0)
        label(d, 232, 173, '↑ H', 47, 7)
        label(d, 265, 173, 'HILFE', 9, 7)
        label(d, 232, 183, 'R', 47, 7)
        label(d, 265, 183, 'REKORDE', 9, 7)
    else:
        label(d, 231, 178, '1-4', 47, 7)
        label(d, 261, 178, 'KAPITEL', 9, 7)


def scene(page):
    if page not in range(7):
        raise ValueError(page)
    image = home.scene(0)
    d = Painter(image)
    sign(d)
    if page >= 5:
        controls(d, page)
    footer(d, page)
    return image
