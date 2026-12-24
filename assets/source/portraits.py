"""Native homecoming portraits. Each row ends on the nose axis.

The iris and the little upward turn at each end of the muzzle are part
of the cel. Mirror them with the fur so the highlights face inward.
"""
INK = dict(k=46, d=32, b=33, m=34, t=35, s=38, c=39, e=40, w=41, l=42,
           v=25, p=36, r=37, h=28, P=5, u=43, a=44, i=45, g=18, j=19)


# Narrow white blaze, blue eyes, rose nose.
AMI = (
    '.....vvv..................',
    '....vsstvv................',
    '....vtbbbtvv..............',
    '...vvmhhhbttv.............',
    '...vbhPpphbbtv............',
    '...tbhPpppphmtv...........',
    '...tbPppprpphmtv..........',
    '...tbPpppecrphmtv.w..w....',
    '...tbPppppcecsbmtvecwwwwee',
    '...tbpeeeeeccebmtvcewwwwww',
    '...mbPppppeeeccmmtsewwwwww',
    '....bPpppppcewecstsewwwwwe',
    '....bhppppceewcecswwweeeew',
    '....bmhpcweeeeeeewwwweeeew',
    '....mbbcweccccewwweeecccew',
    '...stmbhcssscwewwwecccscew',
    '....bmmmtceeeeeeeccccsssew',
    '...tbmbmmceeeeeecctssscsww',
    '....bmmvceeeecccccsstsstww',
    '....tmvceeecsstttsssstttww',
    '....tsccccsttbbbbbtttttwww',
    '....ccccsstbdkkkkkdbmttwwe',
    '...wwwwcstbdkuukkllkdtswes',
    '..ewwwcstmbkuaukkllkdmswct',
    '.eweecctttbkaakkkkkkdmswtt',
    '.eceecsstttkiakkkkkkdmsstt',
    '..eweeccsttbiaaukkuubssstt',
    '.eweeecssttbiiaaaaaitssstt',
    '.ceccccssstttbiiiiibtwwttt',
    '.eecceessstssttttttcewwbPP',
    '.eweeeccssssssttttcwwwwbhh',
    '..eweccecssttttswwwewwwwwh',
    '..cecsccceeeesssswwwswwwwb',
    '..cc.ewecssttttswwwswwwwwb',
    '...steecccsssesteewwbwwwbb',
    '....eeccceweccsseeewwbbbww',
    '.....e.sceccccsssssscewwww',
    '......seececcccccccssccwww',
    '.....cewwweccceeccccsssccc',
    '....cewwwcceeeweeeccccssss',
    '....cwwcsswwewwwwcwweccccs',
    '.......scwwwwwwwwwwwwecccc',
    '......cscwwwwwcwwwwwweeeee',
    '......sccwwwescwwwwwwwwwwe',
    '......c.scwesccwwwcwwwwwwe',
    '........cccssccewecwwewwww',
    '.........sctsccseccewcwwww',
    '..........tssccsscccecewww',
    '.............tcscscsssceww',
    '.................ccsssccew',
    '...................scctcce',
)

# Wider seal mask, pale green irises and a dark nose.
TOFFI = (
    '......mttm..................',
    '......tbbmmt................',
    '......bbbddbmm..............',
    '.....mdhhhbddmm.............',
    '.....mbmPhhhbdbm............',
    '.....bbhhhhhhddbm..c.....ccc',
    '.....dbhhhhhhhbdbmcsc..ssccc',
    '.....dbhtsssbhbddbmcsccscccs',
    '.....dbhhhhtsstbdbbmssssssst',
    '.....dbhhhhhhttmbdbtssssssst',
    '.....ddmmsccsstmbtsssssssttt',
    '......dmhtsssssttssssttssttt',
    '....ttttsttmtssstsssstttttmt',
    '......ddmmmmhtssssssssttttmb',
    '....tmddbmssssssssstsstmmmmb',
    '....ddddmsssssssstmbmmmtmmtb',
    '....mmdddbcssssttttmmbbmmmbb',
    '....bbddbtssttmmtmmbmmmbbbbb',
    '...ttddbtttttmmbbmmmmmbbbbbb',
    '..tstmtttttmmbdkkkkkdbbbbbbb',
    '...tstttttmmbdkkkkkkkdbbbbbb',
    '..scsssstmmbdkggkkkllkdbbbbb',
    '.scsccsttmbbdkggkkkllkdbbbbb',
    '.stcssstmbbbdkjjkkkkkkkbbbbb',
    '.tcssstmmmmmbkjjgkkkkgdbbbbb',
    'tcccsttmmmmbbkwjjggggjdbbbbb',
    'cccsttttmmmbbbbkwwjjjkbbbmmm',
    'csssssstmmmbbbmmdddddmmbmmmm',
    'smsccsttmmmbbmbbbmmmmmbbmmtt',
    '.cecssttttmmmbmmbbbbbbbbbmtt',
    'eeeccscccssmbbbmbmmmmmmmdddk',
    'eeeccccsttmmbbmmmmmmttstmddk',
    'cccceecsstttccsmmmttttststdk',
    '.ccceeeewcttmmmmbmtssstssssk',
    'mtcewweccstttmtbmmtstmsssssk',
    '..ewwwewecsssctmmmbcssdsssdd',
    '.sweewwweeewsstmmmmccewdddew',
    '.weceweeewwecccsstttscwwwwww',
    'ecccccccwwweeeecccssssseewww',
    'csssssswwwwwwwcceecccsssscce',
    's..sccewwwwwwecewweccccsssss',
    '...sccwwwweccwwwwwwccccccsss',
    '..csccwewesswwwwwecscwcccccs',
    '..cssscecsscwwwecsscwwwececc',
    '..cststcssscwwecssccwwweewec',
    '...c..cssssceessscccewwwwwwc',
    '......csstssccsscccccwweewwe',
    '.......tsttsscssccccscwecwww',
    '........c..mtcssccccsseeccww',
    '.............tcttcccssscccew',
    '.................sccs.tssscw',
    '..................ccc...tssc',
    '..........................sc',
)


def stamp(d, x, y, darker=False):
    rows = TOFFI if darker else AMI
    half = len(rows[0])-1
    for v, line in enumerate(rows):
        assert len(line) == half+1, (v, line)
        for u, ink in enumerate(line):
            if ink != '.':
                d.point((x-half+u, y+v), INK[ink])
                d.point((x+half-u, y+v), INK[ink])
    for sign in (-1, 1):
        # Three hairlines from each cheek. Leave the smile unobstructed.
        top = y + (31 if darker else 30)
        for dy, end in ((0, -2), (2, 3), (3, 7)):
            d.line((x+sign*8, top+dy, x+sign*13, top+(dy+end)//2,
                    x+sign*(20 if darker else 18), top+end), INK['l'])
