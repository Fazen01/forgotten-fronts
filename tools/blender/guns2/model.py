"""Read the game's static GLB buffers in game axes. All workshop measurements in mm."""
import json, struct
from pathlib import Path
import numpy as np

OLD = Path(__file__).resolve().parents[3] / 'public/assets/guns'
OUT = OLD.with_name('guns2')
OUT.mkdir(exist_ok=True)

class Model:
    def __init__(self, name):
        self.data = bytearray((OLD / (name + '.glb')).read_bytes())
        length = struct.unpack_from('<I', self.data, 12)[0]
        self.doc = json.loads(self.data[20:20+length])
        self.start = 28 + length
        self.nodes = {o['name']:o for o in self.doc['nodes']}

    def attr(self, part, field):
        p = self.doc['meshes'][self.nodes[part]['mesh']]['primitives'][0]
        a = self.doc['accessors'][p['indices'] if field == 'faces' else p['attributes'][field]]
        v = self.doc['bufferViews'][a['bufferView']]
        n = {'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
        offset = self.start + v.get('byteOffset',0) + a.get('byteOffset',0)
        return np.frombuffer(self.data, {5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']], a['count']*n, offset).reshape(-1, n if field != 'faces' else 3)

    def points(self, part):
        return 1000*(self.attr(part,'POSITION')+np.array(self.nodes[part].get('translation',[0,0,0])))

    @property
    def rig(self):
        return json.loads(self.nodes['hand']['extras']['rig'])
