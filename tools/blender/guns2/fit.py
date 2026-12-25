"""Fit the fingers to the M/28-30. Uses the same pose and skin weights as Arms.ts."""
from model import Model, OLD, OUT, np, json
from scipy.spatial.transform import Rotation
from scipy.optimize import least_squares
from scipy.ndimage import map_coordinates

def bones(rig, pose):
    at = np.array(rig['at'])*1000
    axes = np.array([[1.,0,0]]*12+[rig['thumbX']]*3)
    turns = Rotation.from_rotvec(-axes*np.array(pose).reshape(5,4)[:, :3].reshape(-1,1),degrees=True).as_matrix()
    spread = Rotation.from_rotvec(np.array([[0,1.,0]]*4+[rig['thumbZ']])*np.array(pose)[3::4,None],degrees=True).as_matrix()
    turns[::3]=spread@turns[::3]
    M = np.tile(np.eye(4),(18,1,1))
    M[1:16,:3,:3]=turns
    M[1:16,:3,3] = at[1:16] - np.einsum('ijk,ik->ij',turns,at[1:16])
    for n in (2,3): M[n:16:3]=M[n-1:15:3]@M[n:16:3]
    return M

def order(p):
    p = list(p)
    p[16:] = [p[16],p[18],p[19],p[17]]
    return p

class Skin:
    def __init__(self, model):
        self.rig=model.rig
        P=model.points('hand')
        _,i=np.unique(P.round(3),axis=0,return_index=True)
        self.P=P[i]
        self.j=model.attr('hand','_JI')[i].round().astype(int)
        self.w=model.attr('hand','_JW')[i]
        self.groups=self.j[:,0]
        self.pw=np.zeros((len(i),18,4))
        for t in range(4): self.pw[np.arange(len(i)),self.j[:,t]]+=np.column_stack((self.P,np.ones(len(i))))*self.w[:,t,None]
        self.pw=self.pw.reshape(len(i),-1)
    def move(self,g):
        m=bones(self.rig,order(g['pose']))
        R=Rotation.from_quat(g['q']).as_matrix()
        if g['side']=='L': R[:,0]*=-1
        return self.pw @ (R@m[:,:3]).transpose(0,2,1).reshape(-1,3)+np.array(g['p'])*1000

old=json.loads((OLD/'grips.json').read_text())['m2830']

# Sample the actual triangles, then interpolate surface distance in a small grid.
def field(parts,lo,hi):
    from scipy.ndimage import distance_transform_edt, binary_fill_holes
    gun=Model('m2830')
    shell=np.zeros(np.array(hi)-lo,bool)
    for part in parts:
        pos=gun.points(part)-lo
        for tri in pos[gun.attr(part,'faces')]:
            if (tri.max(0)<0).any() or (tri.min(0)>=shell.shape).any(): continue
            a,b,c=tri
            n=int(max(np.linalg.norm(b-a),np.linalg.norm(c-a))*2)+2
            i,j=np.tril_indices(n+1)
            q=np.rint(a+(b-a)*((i-j)/n)[:,None]+(c-a)*(j/n)[:,None]).astype(int)
            q=q[((q>=0)&(q<shell.shape)).all(1)]
            shell[tuple(q.T)]=1
    inside=np.stack([binary_fill_holes(f) for f in shell.transpose(2,0,1)],axis=2)
    d=distance_transform_edt(~inside)-distance_transform_edt(inside)
    d+=np.where(inside,.85,-.85)
    return lambda p:map_coordinates(d,(p-lo).T,order=1,mode='nearest')

def frame(F,N,C):
    y=F/np.linalg.norm(F); x=np.cross(y,N); x/=np.linalg.norm(x); up=np.cross(y,x)
    return Rotation.from_matrix(np.stack((-x,up,-y),axis=1)),C-55*y+16*up

def solve(s,tag,dist):
    g=old[tag].copy()
    left=tag=='fore'
    if left:
        R,P=frame([.81,-.32,-.54],[.46,.88,.03],[-10,-43,-261])
        seed=[33,54,28,2,53,60,28,1,59,57,25,-1,67,55,27,-3,1,4,10,5]
        # Centres of pads around the fore-end, from index to little finger, and thumb.
        targets=[[23,11,-338],[21,16,-311],[23,11,-288],[27,-5,-264],[-28,3,-341]]
    else:
        R,P=frame([-.10,-.58,-.8],[-.96,.22,-.02],[20,-46,76])
        seed=[3,51,58,-11,34,72,30,1,40,78,33,-1,52,68,31,-3,-4,9,0,3]
        targets=[[-5,-69,-10],[-23,-48,32],[-24,-52,59],[-21,-60,83],[25,-12,-6]]
    seed=np.r_[P,np.zeros(3),seed]
    scales=[7,7,7,9,9,9]+[16,18,14,4]*4+[16,18,15,12]
    low=np.r_[P-24,[-28]*3,[-10,1,2,-14]*4,[-15,-40,-10,-10]]
    high=np.r_[P+24,[28]*3,[87,104,75,14]*4,[52,45,58,65]]
    groups=s.groups
    joints=[np.where(groups==i)[0] for i in range(16)]
    def error(x,print_pose=False):
        g.update(p=(x[:3]/1000).tolist(),q=(Rotation.from_rotvec(x[3:6],degrees=True)*R).as_quat().tolist(),pose=x[6:].tolist())
        p=s.move(g)
        cent=np.stack([p[j].mean(0) for j in joints])
        d=dist(p)
        mins=np.array([d[j].min() for j in joints])
        if print_pose: print(tag, 'pad centres',cent[[3,6,9,12,15]].round(1),'\nseparation',mins.round(1), '\nangles',x[6:].round(1),flush=True)
        avoid=np.minimum(mins+.20,0)*4
        contact=mins[[0,3,6,9,12,15]]+[0,.1,.1,.1,.1,.1]
        aim=(cent[[3,6,9,12,15]]-targets)/[3.5,4,7]
        if left:
            aim[4]*=2.4
            aim=np.vstack([aim,(cent[13:15]-[[-32,-32,-289],[-31,-12,-317]])/[2,5,7], (cent[0]-[-12,-55,-268])/[2,4,9]])
        else: aim[0]*=2.8
        space=np.minimum(np.linalg.norm(cent[1:10]-cent[4:13],axis=1)-[20,19,17]*3,0)
        return np.r_[avoid,contact,aim.ravel(),space,(x-seed)/scales]
    sol=least_squares(error,seed,bounds=(low,high),max_nfev=85,ftol=1e-5)
    error(sol.x,True)
    return {k:[round(x,6) for x in v] if type(v)==list else v for k,v in g.items()}

def pinch(s,tag):
    g=old[tag].copy()
    bolt=tag=='bolt'
    P=np.array(g['p'])*1000
    R=Rotation.from_quat(g['q'])
    if bolt:
        targets=[[46,-6,-19],[49,6,16]]
        def dist(p): return np.linalg.norm(p-[50,-2.5,-1],axis=1)-9.6
    else:
        clip=tag=='clip'
        targets=[[-10,9,-14],[4,12,13]] if clip else [[-12,7,-24],[13,7,-14]]
        P+=([-6,33,5] if clip else [6,17,0])
        def dist(p):
            x,y,z=p.T
            d=np.hypot(np.hypot(x,y),z-np.clip(z,-68,-5))-6.5
            if clip:
                d=np.minimum(d,np.max(np.abs(p-[0,-24,0])-[6,33,4],axis=1))
                d=np.minimum(d,np.hypot(np.hypot(x,np.maximum(0,y+11)),z-np.clip(z,-68,-5))-6.5)
            return d
    seed=np.r_[P,np.zeros(3),g['pose'][:4],[42,67,30,1,55,80,43,-1,64,87,51,-3],g['pose'][16:]]
    scales=np.r_[[12,14,12,16,16,16],[14,14,16,5]*4,[14,15,12,13]]
    joints=[np.where(s.groups==i)[0] for i in [3,15,6,9,12]]
    def error(x):
        g.update(p=(x[:3]/1000).tolist(),q=(Rotation.from_rotvec(x[3:6],degrees=True)*R).as_quat().tolist(),pose=x[6:].tolist())
        p=s.move(g)
        cent=np.stack([p[j].mean(0) for j in joints])
        d=dist(p)
        contact=np.array([d[j].min() for j in joints[:2]])
        aim=(cent[:2]-targets)/3
        space=np.minimum(np.linalg.norm(cent[[0,2,3]]-cent[2:],axis=1)-19,0)
        clear=np.minimum(cent[2:,0]-([55,61,72] if bolt else [27,38,53]),0)/3
        return np.r_[min(0,d.min()+.2)*5,contact*2,aim.ravel(),space,clear,(x-seed)/scales]
    sol=least_squares(error,seed,max_nfev=46,ftol=1e-5)
    print(tag,'separation',error(sol.x)[:3].round(1),flush=True)
    return {k:[round(x,6) for x in v] if type(v)==list else v for k,v in g.items()}

if __name__=='__main__':
    fore=field(['stock','handguard','barrel','sights'],[-85,-95,-410],[85,65,-180])
    hold=field(['stock','guard','trigger','receiver','bolt'],[-85,-143,-90],[100,45,195])
    out={}
    for season in ('44',''):
        s=Skin(Model('arms_fi'+season))
        out['m2830'+('_44' if season else '')]=dict(old,fore=solve(s,'fore',fore),hold=solve(s,'hold',hold),**{t:pinch(s,t) for t in ('bolt','clip','round')})
    (OUT/'grips.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
