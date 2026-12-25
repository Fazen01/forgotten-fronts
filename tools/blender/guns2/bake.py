"""Bake original procedural materials into the UVs of the game's first-person meshes.
Run with Python, NumPy, Pillow and SciPy. Only guns2 receives files.
"""
import sys
import numpy as np
from scipy.ndimage import map_coordinates, distance_transform_edt
from PIL import Image
from model import Model, OUT
pi = np.pi
sat=lambda x: np.clip(x,0,1)
bell=lambda x:np.exp(-x*x)
def mix(a,b,t):
    t=sat(t)[:,None]
    return np.asarray(a)*(1-t)+np.asarray(b)*t
rng=np.random.default_rng(2830)
table=rng.normal(size=(101,107,109)).astype('f')
def noise(x,y,z,scale):
    return map_coordinates(table,np.array((x,y,z))/scale,order=1,mode='grid-wrap')

def raster(model,side):
    # World position and facing at each texel, including both sides of UV seams.
    buf=np.zeros((side,side,6),'f')
    part=np.zeros((side,side),np.uint8)
    names=[k for k,o in model.nodes.items() if 'mesh' in o]
    for i,k in enumerate(names,1):
        uv=model.attr(k,'TEXCOORD_0')*side-.5
        data=np.column_stack((model.points(k),model.attr(k,'NORMAL'))).astype('f')
        for face in model.attr(k,'faces'):
            tri=uv[face]
            a,b,c=tri
            dx,dy=b-a;ex,ey=c-a
            det=dx*ey-dy*ex
            if abs(det)<.001: continue
            l,t=np.maximum(0,np.ceil(tri.min(0)).astype(int))
            r,bm=np.minimum(side-1,np.floor(tri.max(0)).astype(int))
            y,x=np.ogrid[t:bm+1,l:r+1]
            u=((x-a[0])*ey-(y-a[1])*ex)/det
            v=((y-a[1])*dx-(x-a[0])*dy)/det
            yy,xx=np.where((u>=-.00001)&(v>=-.00001)&(u+v<=1.00001))
            if not len(xx): continue
            f,g,h=data[face]
            buf[t+yy,l+xx]=f+(g-f)*u[yy,xx,None]+(h-f)*v[yy,xx,None]
            part[t+yy,l+xx]=i
    return names,part,buf

def skin(data,rig):
    x,h,z,nx,up,nz=data.T; y=-z
    P=data[:,:3]; N=data[:,3:]
    at=np.array(rig['at'])*1000
    mottle=noise(x,y,h,9); red=noise(x+11,y,h,4)
    freckle=noise(x,y,h,1.3); pore=noise(x,y,h,.44)
    dust=noise(x-31,y,h,3.8)*.55+mottle*.55+.33*freckle+.23*pore
    palmar=sat(-up*1.1)
    col=mix([181,132,100],[194,139,110],palmar)
    col+=mottle[:,None]*[7,4,2]+red[:,None]*[4,1,-1]+(2.6*freckle+2.6*pore)[:,None]
    rough=157+8*mottle+10*pore
    height=.055*pore+.036*freckle
    shadow=sat((16-y)/27)*.28
    # Subtle branching veins and tendon ridges. They fade at the wrist and knuckles.
    dorsal=sat((up-.25)*2)*sat((86-y)/18)*sat((y-1)/14)
    for k in range(4):
        path=at[1+3*k,0]*(.45+.006*y)
        u=x-path
        vein=bell((u-5-2*np.sin(.126*y+k)-.48*red)/1.45)*dorsal
        col=mix(col,[98,104,97],vein*(.27+.11*mottle))
        col+=((bell(u/3)*9-bell((u+4)/3)*6)*dorsal)[:,None]
        height+=dorsal*bell(u/3)*.29+vein*.12
    crease=np.zeros(len(y)); blush=crease.copy(); nail=crease.copy(); rim=crease.copy(); edge=crease.copy()
    for f in range(5):
        a,b,c=at[1+3*f:4+3*f]
        axis=(c-b)/np.linalg.norm(c-b)
        back=(.53*np.array(rig['thumbZ'])-.848*np.array(rig['thumbX'])) if f==4 else np.array([0,1.,0])
        across=np.cross(axis,back)
        radius=[10.4,10.8,10.2,9.1,12.6][f]
        along=(P-c)@axis; u=(P-c)@across
        facing=N@back
        for j,joint in enumerate((a,b,c)):
            off=P-joint; v=off@axis; t=off@across
            r=radius*(1.22 if j==0 else 1)
            mask=bell(np.linalg.norm(off,axis=1)/(r*1.39))
            blush+=mask*(.93 if j else .82)
            fold=sat((abs(facing)-.18)*1.8)*bell(t/(r*.93))*mask
            v=v+.023*t*t+.26*freckle
            fan=bell(v/.7)+.63*bell((v-2.8+.06*t)/.5)+.46*bell((v+2.5+.09*t)/.55)
            crease+=fan*fold*(.5 if j==0 else 1)
            height+=mask*sat(facing)*.4
        # A rounded nail bed, cuticle, dusty sides and a short pale free edge.
        v=along-[23,24,23,20,29][f]
        cover=sat((facing-.17)*3.2)*sat(((P-c)@back-1)/2)
        d=((abs(u)/(radius*.526))**3.2+(abs(v+1.9)/(radius*.614))**3.2)**(1/3.2)
        inside=sat((1.06-d)*6)*cover
        nail+=inside
        rim+=bell((d-1.10)/.116)*cover
        edge+=sat((v-radius*.17)*1.2)*inside
        blush+=bell((v+1)/(radius*1.22))*bell(u/radius)*.6
        shadow+=bell((v+2)/(radius*1.5))*sat((.25-facing)*2)*.08
    for a,b,c,mid,w in [(65,.22,.004,0,32),(49,-.28,.001,-4,30),(19,.01,.004,-3,26),(3,0,.001,0,23)]:
        line=y-a-b*x-c*x*x-.48*red
        crease+=.61*(bell(line/.68)+.42*bell((line+1.6)/.49))*bell((x-mid)/w)*palmar
    crease+=bell((x+15-.32*y+4*np.sin(y/11)+.34*red)/.84)*bell((y-38)/24)*palmar
    # Thumb flexion lines also wrap the exposed inner edge of the joint.
    for joint in at[14:16]:
        d=P-joint
        line=d@axis+.08*(d@across)+.32*freckle
        crease+=(.84*bell(line/.68)+.44*bell((line-2.2)/.54)+.33*bell((line+2.6)/.6))*bell(np.linalg.norm(d,axis=1)/16)
    col=mix(col,[175,84,66],blush*(.73+.14*red))
    col=mix(col,[106,53,36],crease*.71)
    col=mix(col,[211,149,130],nail)
    col=mix(col,[224,198,163],edge*.84)
    col=mix(col,[97,56,40],rim*.89)
    dirt=sat((dust+.37*blush+.25*crease-.41)*.54)
    col=mix(col,[77,60,44],dirt*(.64+.3*rim))
    col=mix(col,[88,55,43],sat((freckle-1.15)*1.3)*.38)
    col*=1-shadow[:,None]
    height=height-.189*crease-.14*rim+.19*nail+.041*dirt
    return col,rough-40*nail+16*dirt,0,height,1-shadow*.5

def cloth(data,fi):
    x,y,z,nx,ny,nz=data.T
    a=np.arctan2(y,x); u=a*39
    l=85 if fi else 54
    grain=noise(x,y,z,.72); shade=noise(x,y,z,14)
    fade=noise(x,y,z,4)
    # Twill, parallel rows of stitching, turned-back edge and sleeve seam.
    twill=np.sin(2.5*u+3.1*z)*np.sin(1.7*z)+.53*np.cos(3.6*z-u*2.7)
    cuff=sat((l-z)/1.3)
    seam=np.minimum(abs(z-11),abs(z-l+1))
    thread=bell((seam-2.8)/.76)*sat(np.sin(u*1.67+.1*grain)*2+.75)
    hem=bell(seam/1.35)
    fold=bell((z-l-9-3*np.sin(a*4))/5.8)+.53*bell((z-l-25-6*np.cos(a*4))/6)
    join=bell((u-48+3*np.cos(z/24))/2)
    wrinkle=np.sin(a*11+z*.13+np.sin(4*a))*sat((z-20)/120)
    value=8*grain+3.5*shade+2.9*fade+13*twill+9*wrinkle-34*hem-18*fold-6*cuff+32*thread-21*join
    value+=16*bell((seam-1.8)/1.35)-28*sat((10-z)/4)
    col=np.array([104,109,99] if fi else [125,111,76])+value[:,None]
    col=mix(col,[66,52,34],sat(fade*.46+shade*.36)*(.26+.39*cuff))
    height=.08*grain+.14*twill-.64*hem+.32*thread-.55*join-.57*fold+.39*wrinkle
    return col,233+5*fade,0,height,1-.21*hem-.12*fold

def rifle(part,data):
    x,y,z,nx,ny,nz=data.T
    grain=noise(x,y,z,.57); pit=noise(x,y,z,1.4)
    patch=noise(x,y,z,6.7); stain=noise(x,y,z,17)
    # Scratches have a direction and a finite length. Break up long straight lines.
    scratch=sat((noise(x*1.6+z*.57,y*2.7,z*.18,.95)+.21*pit-1.23)*1.8)
    hair=sat((noise(x*3.1,y*3.4+z*.22,z*.21,.92)-1.04)*1.7)
    if part in ('stock','handguard'):
        # Long fibres follow the barrel. Broad, irregular changes in the stain
        # show through the oil, with small light abrasions along the grain.
        upper=part=='handguard'
        drift=noise(x+14,y,z*.17,19)
        u=x+.012*z+.67*drift+(35 if upper else 0)
        v=y-.009*z+.48*drift+.09*noise(x,y,z*.28,4)
        fibre=noise(u,v,z*.042,.54)
        grainline=noise(u,v,z*.034,1.85)
        figure=noise(u,v,z*.18,9.5)
        pores=sat((-fibre-.76)*1.4)
        rubbed=sat(.38*figure+.28*stain+.09*patch+.20*ny-.21)
        scuff=sat((noise(u,v,z*.095,.47)+.25*pit-1.42)*1.6)
        value=5.1*grainline+4.7*fibre-6*pores+8*figure+3*patch+3*grain
        col=np.array([108,70,48] if upper else [98,62,43])+value[:,None]*[1,.84,.69]
        col=mix(col,[153,101,63],rubbed*.54)
        col=mix(col,[181,133,91],.48*scuff+.19*scratch)
        # Recess under the rear sight and the two bands.
        shade=bell((z+439)/8)+bell((z+720)/9)+bell((z+263)/5)
        if part=='stock': shade+=sat((y+13)/12)*sat((-z-120)/36)
        col*=1-.28*sat(shade[:,None])
        return col,152+7*patch-9*stain-12*rubbed+24*scuff,0,.018*fibre+.013*grain-.052*scuff-.021*pores,1-.34*sat(shade)
    if part=='sling':
        line=bell((abs(x)-12)/.5)
        col=mix([91,53,32],[174,124,77],line*.72)+ (grain*6+pit*5+patch*6)[:,None]
        return col,168+12*patch,0,grain*.07-line*.24,1
    if part in ('round','clip'):
        col=mix([168,119,63],[164,84,47],sat((-z-86)/2))
        col=mix(col,[109,107,99],sat((39+z)/2)) if part=='clip' else col
        return col+(grain*6+patch*7)[:,None],110+10*patch,211,grain*.024,1
    bright=part in ('bolt','trigger','buttplate')
    oil=sat(.52+.3*patch+.23*stain+.16*pit)
    # Machining marks, polished contact edges and old oxide.
    end=abs(nz)
    high=np.sqrt(np.maximum(0,1-np.maximum.reduce((nx*nx,ny*ny,nz*nz))))
    rub=high*.33
    if part=='bolt':
        r=np.hypot(x,y)
        rub+=.54*sat((r-10.4)/2.4)+.44*bell((x-47)/10)
        rub+=bell((z+52)/27)*.62
    elif part=='receiver':
        rub+=.56*bell((y-1.7)/1.1)+.46*bell((z+109)/1.4)+.83*bell((z+45)/1.65)+.39*end
    elif part in ('rear','sights','bands'):
        rub+=.42*high+.48*bell((y-33)/1.1)+.25*end
    wear=sat(rub*(.52+.13*pit+.14*grain+.13*patch)+.71*scratch+.38*hair)
    oxid=sat(.5*patch+.32*pit+.35*grain-.53)
    val=patch*6+grain*5+pit*4+stain*5-8*oil
    col=np.array([132,131,125] if bright else [70,73,76])+val[:,None]
    col=mix(col,[96,70,48],oxid*.38)
    col=mix(col,[187,180,158] if bright else [153,145,128],wear)
    rough=(133 if bright else 154)+9*grain+6*pit-31*oil-16*wear
    bump=.026*grain+.026*pit-.104*scratch-.054*hair
    if part=='bolt':
        # Keep the cocking piece quiet below the sights. A small slotted pin
        # sits in worn, matte steel. Only the outside edge is knurled.
        face=sat((z-53.3)*1.45)
        pin=sat((2.84-r)*2.5)
        slot=bell((x-.055*y)/.28)*pin
        seam=bell((r-2.85)/.21)*sat(.61+.23*pit-.07*x)
        oxide=bell(np.hypot(x+1.5,y-1.6)/5.6)*sat(.59+.39*patch+.26*pit)
        steel=np.array([128,127,124])+(6*patch+5*grain+6*pit+4*stain)[:,None]
        steel=mix(steel,[104,83,67],oxide*.48)
        steel+=(5*pin-14*seam-36*slot)[:,None]
        col=mix(col,steel,face)
        rough=rough*(1-face)+face*(174+7*patch+5*pit-5*pin)
        wear*=1-face
        lines=bell(np.sin(np.arctan2(y,x)*12)/.45)*sat((r-11.4)/.8)*bell((z-49)/4.7)
        col*=1-.22*lines[:,None]
        bump=bump*(1-.65*face)+face*(.035*pin-.025*seam-.085*slot)-.12*lines
    if part=='sights':
        col=mix(col,[197,184,147],((y>28.7)&(z<-221)&(z>-244)&(abs(x)<4.5))*sat(np.cos((z+222)*pi/2.75)*5-3.6))
    if part=='receiver':
        lip=bell((y-1.6)/.63)*sat((z+112)/4)*sat((-z-43)/4)
        wear=bell((z+118)/.42)+bell((z+120)/.48)+lip
        col=mix(col,[158,151,134],sat(wear)*.76)
        bump-=.18*wear
    return col,rough,211+32*sat(wear),bump,1-.13*oxid

def bake(name):
    model=Model(name)
    # Keep every joint, contact surface and attachment point.
    if 'sleeve' in model.nodes:
        from scipy.sparse import coo_matrix
        # Soften the faceting over the back of the hand, across UV seams.
        normal=model.attr('hand','NORMAL')
        _,j=np.unique(model.points('hand').round(3),axis=0,return_inverse=True)
        tri=j[model.attr('hand','faces')]
        neighbors=coo_matrix((np.ones(tri.size),(tri.ravel(),np.roll(tri,1,axis=1).ravel()))).tocsr()
        sums=np.zeros((j.max()+1,3))
        np.add.at(sums,j,normal)
        sums/=np.linalg.norm(sums,axis=1,keepdims=True).clip(1e-10)
        blend=neighbors@sums
        normal[:]=normal*.4+.6*(blend/np.linalg.norm(blend,axis=1,keepdims=True).clip(1e-10))[j]
        normal[:]/=np.linalg.norm(normal,axis=1,keepdims=True)
        pos=model.attr('sleeve','POSITION')
        x,y,z=(pos*1000).T
        a=np.arctan2(y,x)
        v=z-(85 if 'fi' in name else 54)
        gather=bell((v-27)/39)
        dr=gather*(2.45*np.cos(2.4*a+v*.19+np.sin(5*a))+1.24*np.sin(10*a+z*.095)+1.4)
        dr-=2.2*bell((v+3)/7)
        pos[:,:2]*=(1+dr/np.hypot(x,y).clip(1))[:,None]
        # Smooth shared seams in the distorted cloth, leaving cap normals alone.
        faces=model.attr('sleeve','faces')
        p,q,r=pos[faces].transpose(1,0,2)
        normal=model.attr('sleeve','NORMAL')
        _,j=np.unique(pos.round(6),axis=0,return_inverse=True)
        total=np.zeros((j.max()+1,3))
        for t in faces.T: np.add.at(total,j[t],np.cross(q-p,r-p))
        out=total[j]/np.linalg.norm(total[j],axis=1,keepdims=True).clip(1e-10)
        normal[:]=mix(normal,out,sat(gather*1.6))
    else:
        # Blend the lighting across the rear bevel, without changing its outline.
        normal=model.attr('bolt','NORMAL')
        x,y,z=model.points('bolt').T
        end=z>53.9
        slope=np.where(z[end]>56,.033,.066)
        ax,ay=x[end]*slope,y[end]*slope
        normal[end]=np.column_stack((ax,ay,np.sqrt(1-ax*ax-ay*ay)))
    side=1024 if name.startswith('arms') else 2048
    names,ids,buf=raster(model,side)
    rgb=np.zeros((side,side,3),np.uint8); orm=np.zeros_like(rgb)
    height=np.zeros((side,side),'f')
    for i,part in enumerate(names,1):
        mask=ids==i; data=buf[mask]
        if part=='hand': result=skin(data,model.rig)
        elif part=='sleeve': result=cloth(data,'fi' in name)
        else: result=rifle(part,data)
        colour,rough,metal,bump,ao=result
        rgb[mask]=np.clip(colour,0,255)
        orm[mask,0]=sat(ao)*255; orm[mask,1]=np.clip(rough,0,255); orm[mask,2]=np.clip(metal,0,255)
        height[mask]=bump
    normal=np.full_like(rgb,128); normal[:,:,2]=255
    for i,axis in enumerate((1,0)):
        for sign in (-1,1):
            delta=sign*(height-np.roll(height,sign,axis))
            gap=np.linalg.norm(buf[:,:,:3]-np.roll(buf[:,:,:3],sign,axis),axis=2)
            delta=np.where((gap<2.1)&(ids==np.roll(ids,sign,axis)),delta/np.maximum(gap,.41),0)
            normal[:,:,i]=np.clip(normal[:,:,i].astype('f')+delta*(-62 if i==0 else 62),59,197).round()
    # Pad the islands to keep the smaller mip levels clean.
    empty=ids==0
    D,index=distance_transform_edt(empty,return_indices=True)
    margin=empty&(D<7)
    for label,arr,quality in [('color',rgb,90 if side==1024 else 84),('normal',normal,79),('orm',orm,71)]:
        arr[margin]=arr[tuple(index[:,margin])]
        Image.fromarray(arr).save(OUT/(name+'_'+label+'.webp'),quality=quality,method=5)
    (OUT/(name+'.glb')).write_bytes(model.data)
    print('Baked',name,flush=True)

if __name__=='__main__':
    for name in sys.argv[1:] or ['arms_fi44','arms_su44','m2830']: bake(name)
