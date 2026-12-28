"""Which of the special ways of the railway depot do the bots use? python tools/map/ratapiha_ways.py battle1.json ...   Prints visits (one man, two seconds) and deaths for each."""
import sys, json, math
R = {'ash tunnel': lambda x, z, y, a, r: y < -1.4 and abs(z + 9) < 2.5, 'footbridge': lambda x, z, y, a, r: y > 2 and abs(x) < 24 and -56 < z < -42, 'in the train': lambda x, z, y, a, r: abs(x) < 1.5 and -47 < z < -17 and y > .9, 'flag gap': lambda x, z, y, a, r: abs(x) < 6 and abs(z + 32) < 5, 'head of the train': lambda x, z, y, a, r: abs(x) < 12 and 4 < z < 30, 'tail of the train': lambda x, z, y, a, r: abs(x) < 14 and -84 < z < -70, 'pit': lambda x, z, y, a, r: r < 11 and y < -.5, 'ring': lambda x, z, y, a, r: 11 < r < 28, 'shed': lambda x, z, y, a, r: a > 100 and 27 < r < 50, 'back alley': lambda x, z, y, a, r: a > 95 and 51 < r < 66, 'gardens': lambda x, z, y, a, r: z > 62 and abs(x) > 66, 'lanes near': lambda x, z, y, a, r: a < 95 and 28 < r < 60, 'lanes far': lambda x, z, y, a, r: a < 95 and 60 < r < 110, 'coal stage up': lambda x, z, y, a, r: abs(x + 94) < 11 and abs(z - 3) < 6 and y > 1.5, 'works inside': lambda x, z, y, a, r: abs((x - 98.9) * .883 - (z - 5.4) * .469) < 16.5 and abs((x - 98.9) * .469 + (z - 5.4) * .883) < 7, 'gallery': lambda x, z, y, a, r: 80 < x < 118 and abs(z - 5) < 22 and y > 2, 'station house': lambda x, z, y, a, r: abs(x + 84) < 12 and -99 < z < -89, 'platform': lambda x, z, y, a, r: -97 < x < -34 and -90 < z < -84.6, 'goods court': lambda x, z, y, a, r: 34 < x < 104 and -116 < z < -97, 'in the goods sheds': lambda x, z, y, a, r: y > .7 and 36 < x < 100 and -98 < z < -84, 'street': lambda x, z, y, a, r: z < -114}
T = {k: 0 for k in R}; D = dict(T); n = 0
for f in sys.argv[1:]:
    q = json.load(open(f)); n += len(q['track'])
    for L, Y, C in ((q['track'], q['yt'], T), (q['dead'], q['yd'], D)):
        for (x, z, _), y in zip(L, Y):
            a, r = abs(math.degrees(math.atan2(x, 58 - z))), math.hypot(x, z - 58)
            for k, g in R.items(): C[k] += g(x, z, y, a, r)
print(f'{n} visits in all'); print('; '.join(f'{k} {100 * T[k] / n:.1f} % ({D[k]} fell)' for k in R))
