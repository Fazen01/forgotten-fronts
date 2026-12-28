"""The bunker of the forest once more, as it stands on the bare headland of Lofoten: closed on all sides, the stair leads out behind and back onto the roof. Same name as the other, no map has both. Run: pk.sh nobunkkeri nobunkkeri"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from eifel2 import feste
from eifel import main
def bunker(): return feste('regelbau', False, True)
if __name__ == '__main__': main('nobunkkeri', [bunker])
