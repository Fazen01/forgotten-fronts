"""Heaps of rubble that lie there from the start: in ruins, under holes in a roof, outside a broken wall. (A plain rubble() stays hidden until what stands above it has come down.)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import box
class Always:
    """rubble(Always(s), ...): the same heap, but fixed, with a body of steps that one can climb over."""
    def __init__(o, s): o.s = s
    def put(o, b, id, kind, mat, boxes):
        c = boxes[0]; x, y, h = c[0], -c[2], c[4] / .28; z = c[1] - h * .2; w, d = c[3] / .42, c[5] / .42; T = ((.40, .30), (.29, .60), (.17, .86)) if h > .6 else ((.38, .32), (.22, .70)); o.s.put(b, id, 'fixed', 'stone', [box(x, y, z + h * t / 2, w * f, d * f, h * t / 2) for f, t in T])
