import numpy as np, json, math, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.ndimage import gaussian_filter as blur, zoom, map_coordinates as mc
J=json.load(open('d/plan.json')); J['plants']=[p for p in J['plants'] if not(abs(p[1]-142)<9.5 and abs(p[2]+3)<9)]; w,h=J['w'],J['h']; g=lambda n: np.fromfile(f'd/{n}.bin','<f4').reshape(h,w)
H,WL,F,K,S=(g(n) for n in 'HWFKS'); PX=(J['x1']-J['x0'])/w; X0,Z0=J['x0'],J['z0']; SAZ,SEL=math.radians(14),math.radians(21)
sun=np.array((math.sin(SAZ)*math.cos(SEL),math.sin(SEL),-math.cos(SAZ)*math.cos(SEL)))
KIND={'giant':(32,5.2),'fig':(21,6),'canopyA':(18,3.4),'canopyB':(14,3.4),'canopyC':(12,2.7),'cocoA':(14.5,3.2),'cocoB':(18,3.2),'cocoC':(5.2,2.6),'cocoD':(11,3),'sapling':(5.8,1.1),'saplingB':(4.2,1),'treefern':(4.3,1.9),'banana':(4.2,1.6),'bamboo':(11,2.2),'pandanus':(4.6,1.5),'areca':(4.4,1.6),'fanpalm':(1.7,1),'bushA':(1.6,1.1),'bushB':(1.4,1),'bushC':(2,1.2),'ginger':(2,.9),'kunai':(1.85,.8),'fernB':(1.25,.8),'taro':(1.6,.8)}
rng=np.random.default_rng(4)
def nz(shape,s,seed): r=np.random.default_rng(seed); a=r.random((int(shape[0]/s)+3,int(shape[1]/s)+3)); return zoom(a,s,order=3)[:shape[0],:shape[1]]-.5
def ground(shadow=1.0,scale=1):
    "Colour of the ground seen from above, with the light of the morning on it"
    n1,n2,n3=nz((h,w),40,1),nz((h,w),11,2),nz((h,w),4,3); C=np.zeros((h,w,3)); C[:]=(104,128,58)
    C+=np.stack([n1*34+n2*18,n1*22+n2*14,n1*14],-1); C[S==9]=(236,218,172); C[S==9]+=np.stack([n2*14]*3,-1)[S==9]; C[S==20]=(204,184,140); C[S==20]+=np.stack([n2*26]*3,-1)[S==20]; C[S==6]=(168,130,86); C[S==6]+=np.stack([n2*22]*3,-1)[S==6]
    fl=np.array((74,66,40))+np.stack([n2*22,n2*22,n2*10],-1); f=np.clip(F*1.6,0,1)[...,None]; C=C*(1-f)+fl*f; k=blur(np.clip(K,0,1),2)[...,None]; C=C*(1-k)+(np.array((190,176,84))+np.stack([n2*40+n3*20,n2*34+n3*18,n2*16],-1))*k
    C=np.stack([blur(C[...,i],.8) for i in range(3)],-1); C*= (1+n3*.10)[...,None]
    gz,gx=np.gradient(blur(H,1.2),PX); N=np.stack([-gx,np.ones_like(H),-gz],-1); N/=np.linalg.norm(N,axis=-1,keepdims=True); li=np.clip(N@sun,0,1)/math.sin(SEL)
    if shadow:
        im=Image.new('L',(w,h),0); d=ImageDraw.Draw(im); dx,dz=-math.sin(SAZ),math.cos(SAZ)
        for kn,x,z,s in J['plants']:
            if kn not in KIND or KIND[kn][0]<2.5: continue
            hh,r=KIND[kn]; hh*=s; r*=s*.8; L=hh*.8*shadow/math.tan(SEL); q=((x-X0)/PX,(z-Z0)/PX); e=((x+dx*L-X0)/PX,(z+dz*L-Z0)/PX); d.line((*q,*e),fill=130,width=1); rr=r/PX; d.ellipse((e[0]-rr,e[1]-rr*1.5,e[0]+rr,e[1]+rr*1.5),fill=170)
        for b in J['boxes']:
            if b['n'] in('post','bags','crate','cargo','bridge'): continue
            L=(b['hy']*2+(b.get('up') or 0))*shadow/math.tan(SEL); p=corners(b); p=p+[(x+dx*L,z+dz*L) for x,z in p]; d.polygon([((x-X0)/PX,(z-Z0)/PX) for x,z in hull(p)],fill=175)
        sh=np.asarray(im.filter(ImageFilter.GaussianBlur(1.4))).astype(float)/255
    else: sh=np.zeros((h,w))
    li=np.minimum(li,1+(li-1)*.45); li=np.clip(li,.0,1.5)*(1-sh*.85); L=np.array((.40,.47,.60))+li[...,None]*np.array((.66,.60,.48)); return C,L
def corners(b):
    s,c=math.sin(b['yaw']),math.cos(b['yaw']); return [(b['x']+u*b['hx']*c+v*b['hz']*s,b['z']-u*b['hx']*s+v*b['hz']*c) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
def hull(p):
    p=sorted(set(p)); 
    def half(p):
        o=[]
        for q in p:
            while len(o)>1 and (o[-1][0]-o[-2][0])*(q[1]-o[-2][1])-(o[-1][1]-o[-2][1])*(q[0]-o[-2][0])<=0: o.pop()
            o.append(q)
        return o
    a,b=half(p),half(p[::-1]); return a[:-1]+b[:-1]
def water(C,L,see=True):
    D=WL-H; wet=(WL>-900)&(D>0); t=np.clip(D/3.4,0,1)[...,None]**.6; deep=np.array((14,96,140)); sh=np.array((104,214,204)); col=sh*(1-t)+deep*t; zz=np.arange(h)[:,None]*PX+Z0; xx=np.abs(np.arange(w)*PX+X0); river=np.clip((zz+76)/16,0,1)*(np.clip((np.where(zz<-20,58,150)-xx)/14,0,1)); rc=np.array((86,168,148))*(1-t)+np.array((30,104,104))*t; col=col*(1-river[...,None])+rc*river[...,None]; under=C*L*np.array((.75,.95,.95)); a=np.clip(D/.9,0,1)[...,None]*.88; out=np.where(wet[...,None],under*(1-a)+col*a,C*L)
    fo=np.exp(-((D-.12)/.10)**2)*wet*(1-river)*(.5+nz((h,w),9,8)); fo+=np.exp(-((D-.62)/.09)**2)*wet*(1-river)*np.clip(nz((h,w),16,9)*3,0,1)*.8; return out*(1-np.clip(fo,0,1)[...,None])+255*np.clip(fo,0,1)[...,None],wet
