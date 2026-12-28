"""A short flagpole for rooms with a low ceiling, on a foot of two crossed beams. Run: pk.sh salko salko"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sisustus import *
def sisasalko():
    s = town('sisasalko'); b = MB(); [b.box((0, 0, .05), (.8, .12, .1), 'oldcut', (0, 0, r), ch=.015) for r in (45, -45)]; [b.box((math.cos(a) * .17, math.sin(a) * .17, .2), (.32, .045, .07), 'oldcut', (0, 48, math.degrees(a)), ch=.008) for a in (0, 1.5708, 3.1416, 4.7124)]
    b.tube([(0, 0, .06), (0, 0, 2.42)], [.034, .024], 'white', 10); b.sphere((0, 0, 2.46), .04, 'brass', 10, 7); s.put(b, 'a', 'fixed', 'wood', [box(0, 0, 1.2, .05, .05, 1.2)]); s.mark('flag', 0, 0, 2.4); return s
if __name__ == '__main__': main('salko', [sisasalko])
