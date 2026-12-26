# What a man would see from a spot in the rough model: ground, trees, houses, ship, sea and the painted sky.
import sys, pano
from art import *
pano.W,pano.H=3072,768; pano.o=np.frombuffer(open('d/sky_2.rgb','rb').read(),'u1').reshape(768,3072,3)/255.
_C,_L=ground(1.0); TEX,WET=water(_C,_L); TEX=np.clip(TEX,0,255)/255.; TOP=np.where(WET,WL,H)
def samp(A,x,z,o=1): return mc(A,[np.clip((z-Z0)/PX-.5,0,h-1),np.clip((x-X0)/PX-.5,0,w-1)],order=o)
SUNC,SKYC=np.array((1.0,.84,.62)),np.array((.42,.55,.72)); HAZE=np.array((.60,.70,.80))
def tree(kind,back,seed):
    r=random.Random(seed); S=420; hh,rad=KIND[kind]; palm=kind.startswith('coco'); W2=int(S*min(1.6,2.5*rad/hh)); W2=max(W2,120); m=Image.new('RGBA',(W2,S),(0,0,0,0)); d=ImageDraw.Draw(m); cx=W2/2; lit=1-.55*back; cl=lambda c,f:tuple(int(max(0,min(255,v*f))) for v in c)+(255,)
    if palm or kind in('areca','treefern','banana','pandanus'):
        bend=r.uniform(-.10,.10)*S if palm else 0; top=S*(1-.80) if palm else S*.42; wd=max(3,S*(.022 if palm else .012)); pts=[(cx+bend*(1-t)**2*0+bend*(t**1.6)-bend*.5,S-(S-top)*t) for t in np.linspace(0,1,14)]
        d.line(pts,fill=cl((128,112,88),lit*.8),width=int(wd)); d.line([(x+wd*.25,y) for x,y in pts],fill=cl((176,156,122),lit),width=max(1,int(wd*.35))); hx,hy=pts[-1]; col={'banana':(120,170,62),'treefern':(92,146,60),'areca':(104,156,66),'pandanus':(110,150,70)}.get(kind,(112,150,62)); q=S*rad/hh*.98
        for k in range(20 if palm else 13):
            a=r.uniform(-.55,3.69) if palm else r.uniform(0,3.14); q2=q*r.uniform(.78,1.0); f=lit*(.55+.5*max(0,math.sin(a))+r.uniform(-.08,.08)); px=None
            for t in np.linspace(.04,1,22):
                x=hx+math.cos(a)*q2*t; y=hy-math.sin(a)*q2*t*.75+(t**2.1)*q2*.62; 
                if px: 
                    d.line((px[0],px[1],x,y),fill=cl(col,f*.8),width=3)
                    ln=q2*.22*math.sin(min(1,t*1.1)*2.8)+2
                    if kind=='banana': d.ellipse((x-ln*.6,y-ln*.35,x+ln*.6,y+ln*.45),fill=cl(col,f))
                    else:
                        for sd in(-1,1): d.line((x,y,x+sd*ln*.42+math.cos(a)*ln*.5,y+ln*.85),fill=cl(col,f*(1.05 if sd>0 else .9)),width=2)
                px=(x,y)
        if palm:
            for k in range(6): x,y=hx+r.uniform(-9,9),hy+r.uniform(2,16); d.ellipse((x-6,y-6,x+6,y+6),fill=cl((120,110,48),lit))
        return m
    col={'giant':(66,112,48),'fig':(54,98,46),'canopyA':(82,130,52),'canopyB':(94,142,56),'canopyC':(74,122,56),'sapling':(104,152,60),'saplingB':(110,158,62),'bamboo':(132,160,66),'kunai':(176,168,84)}.get(kind,(96,144,58)); low=kind in('bushA','bushB','bushC','ginger','fernB','taro','fanpalm'); base=.98 if low or kind in('bamboo','kunai') else .62 if kind in('giant','canopyA') else .72; wd=S*.05 if kind=='giant' else S*.045 if kind=='fig' else S*.018
    if kind=='kunai':
        for k in range(130): x=cx+r.gauss(0,W2*.19); a=r.gauss(0,.35); l=S*r.uniform(.55,.98); d.line((x,S,x+math.sin(a)*l*.6,S-l),fill=cl(col,lit*r.uniform(.6,1.25)),width=3)
        return m
    if not low: d.polygon([(cx-wd,S),(cx+wd,S),(cx+wd*.6,S*.35),(cx-wd*.6,S*.35)],fill=cl((120,108,88),lit*.8)); d.polygon([(cx,S),(cx+wd,S),(cx+wd*.6,S*.35),(cx,S*.35)],fill=cl((160,146,118),lit*.9))
    if kind in('giant','fig'): d.polygon([(cx-wd*3.2,S),(cx+wd*3.2,S),(cx+wd*.8,S*.86),(cx-wd*.8,S*.86)],fill=cl((112,100,80),lit*.85))
    R1=min(W2*.40,S*rad/hh*.8); cy=S*(base-.0)/2+4; Ry=S*base/2-8; N=170
    for k in range(N):
        t=k/N; a=r.uniform(0,6.283); q=math.sqrt(r.random())*(1-.35*t); x,y=cx+math.cos(a)*R1*q,cy+Ry*.12*(1-t)-0+math.sin(a)*Ry*.82*q; b=R1*r.uniform(.13,.27)*(1-.35*t); up=.5-(y-cy)/(2*Ry); f=lit*(.38+.62*up+.30*t)+r.uniform(-.05,.05); d.ellipse((x-b,y-b*.72,x+b,y+b*.72),fill=cl(col,f))
    if back>.5:
        for k in range(40): a=r.uniform(.15,3.0); q=r.uniform(.6,.9); x,y=cx+math.cos(a)*R1*q,cy-math.sin(a)*Ry*.86*q; b=R1*r.uniform(.03,.07); d.ellipse((x-b,y-b*.6,x+b,y+b*.6),fill=cl((150,170,84),r.uniform(.6,.95)))
    return m
cache={}
def sprite(kind,back,v,px):
    k0=(kind,round(back*2)/2,v)
    if k0 not in cache: cache[k0]=tree(kind,k0[1],hash((kind,v))%9999 if 0 else (sum(map(ord,kind))*7+v))
    q=max(3,int(round(px/(1 if px<40 else 4 if px<200 else 16))*(1 if px<40 else 4 if px<200 else 16))); k=(k0,q)
    if k not in cache: a=cache[k0]; cache[k]=a.resize((max(1,round(a.width*q/a.height)),q),Image.LANCZOS if q<420 else Image.BICUBIC)
    return cache[k]
def view(x,z,dirc,fov=88,wpx=1500,hpx=820,up=1.66,tilt=4,eye=None,skip=1.2,name=None):
    f=wpx/2/math.tan(math.radians(fov/2)); D0=math.radians(dirc); ey=eye if eye is not None else float(max(samp(H,np.array([x]),np.array([z]))[0],0))+up; hor=hpx/2+math.tan(math.radians(tilt))*f
    img=pano.shade(*(lambda X,Y:(((np.arctan2(X,1)+D0)/(2*np.pi))%1,np.arctan2(Y,np.sqrt(1+X*X))))(*np.meshgrid((np.arange(wpx)+.5-wpx/2)/f,(hor-np.arange(hpx)-.5)/f))); 
    sx=(np.arange(wpx)+.5-wpx/2)/f; az=np.arctan(sx)+D0
    # islands on the horizon and mountains behind the jungle
    def far(a0,wd,top,col,seed,cone=False):
        e=(np.degrees(az)-a0+180)%360-180; n=nz((1,wpx+40),30,seed)[0,:wpx]*.5+nz((1,wpx+40),9,seed+1)[0,:wpx]*.16; s=(np.clip(1-np.abs(e)/wd,0,1)**(1.25 if cone else .55)); y=hor-np.tan(np.radians(top*s*(1+n*.5)))*f/np.cos(np.arctan(sx)); 
        for i in np.nonzero(s>0)[0]: a=int(max(0,y[i])); b=int(min(hpx,hor+2)); img[a:b,i]=col*(.82+.3*np.linspace(1,0,max(1,b-a))[:,None]**.5) if b>a else img[a:b,i]
    far(-33,13,3.6,np.array((.40,.51,.64)),5,True); far(-52,9,1.0,np.array((.46,.57,.69)),8); far(48,26,1.5,np.array((.47,.58,.70)),11); far(180,120,8.5,np.array((.37,.49,.60)),21); far(200,95,6.2,np.array((.27,.39,.46)),31); far(160,95,4.4,np.array((.18,.30,.32)),41)
    buf=(np.clip(img/(1+img*.22),0,1)); buf=buf.copy(); 
    # rings of ground from far to near, with everything that stands there
    E=[]; 
    for p in J['plants']:
        if p[0] not in KIND: continue
        dx,dz=p[1]-x,p[2]-z; dd=math.hypot(dx,dz)
        if dd<skip or dd>330: continue
        a=(math.atan2(dx,-dz)-D0+math.pi)%(2*math.pi)-math.pi
        if abs(a)<math.radians(fov/2+12): E.append((dd*math.cos(a),0,p,a))
    for b in J['boxes']:
        for part in faces(b):
            q=[(px-x,pz-z) for px,_,pz in part[0]]; dp=[qx*math.sin(D0)-qz*math.cos(D0) for qx,qz in q]
            if min(dp)<.4: continue
            E.append((sum(dp)/len(dp),1,part,0))
    E.sort(key=lambda e:-e[0]); dist=np.concatenate([np.arange(340,120,-2.),np.arange(120,40,-.8),np.arange(40,12,-.3),np.arange(12,.5,-.09)]); im=Image.fromarray((np.power(buf,1/2.2)*255).astype('u1')).convert('RGBA'); k=0; A=np.array(im); cosr=1/np.sqrt(1+sx*sx); prev=None; yy=np.arange(hpx)[:,None]
    fx,fz=math.sin(D0),-math.cos(D0); rx,rz=math.cos(D0),math.sin(D0)
    ys=[]; cols=[]
    # sea to the horizon first
    d2=np.where(yy>hor,ey*f/np.maximum(yy-hor,.3),0); wx=x+d2*(fx+sx*rx); wz=z+d2*(fz+sx*rz); sea=(yy>hor)&((wz<Z0+2)|(wx<X0+1)&(wz<0)|(wx>X0+w*PX-1)&(wz<-60)|(d2>340)&(wz<-30)); mu=np.abs(((az-SAZ+np.pi)%(2*np.pi))-np.pi); gl=np.exp(-(mu/.10)**2)*.9+np.exp(-(mu/.30)**2)*.25; sp=nz((hpx,wpx),2.2,77); base=np.array((.16,.42,.55))*(1-.35*np.exp(-d2/160))[...,None]+np.array((.22,.22,.20))*np.clip(1-300/np.maximum(d2,1),0,1)[...,None]; s=np.clip(base*(1+sp[...,None]*.22)+(gl*np.clip(.5+sp*3.2,0,3))[...,None]*np.array((1,.88,.66)),0,1); A[...,:3]=np.where(sea[...,None],s*255,A[...,:3]).astype('u1'); im=Image.fromarray(A)
    fogd=lambda q:1-math.exp(-q/620.)
    for n,q in enumerate(dist):
        while k<len(E) and E[k][0]>=q:
            e=E[k]; k+=1
            if e[1]==0:
                kn,px,pz,s=e[2]; c=(math.tan(e[3])*f+wpx/2); gy=max(float(samp(H,np.array([px]),np.array([pz]))[0]),-.4); hh=KIND[kn][0]*s; y1=hor-(gy-ey)/e[0]*f; tall=hh/e[0]*f
                if tall<3 or tall>2600: continue
                back=.5+.5*math.cos(math.atan2(px-x,-(pz-z))-SAZ); sp_=sprite(kn,back,int(px*7+pz*3)%5,tall); t=fogd(e[0]); 
                if t>.04: ha=Image.new('RGBA',sp_.size,(172,192,208,255)); ha.putalpha(sp_.getchannel('A')); sp_=Image.blend(sp_,ha,t)
                im.paste(sp_,(int(c-sp_.width/2),int(y1-sp_.height+tall*.02)),sp_)
            else:
                pts=[]
                for px,py,pz in e[2][0]: u=(px-x)*fx+(pz-z)*fz; v=(px-x)*rx+(pz-z)*rz; pts.append((wpx/2+v/u*f,hor-(py-ey)/u*f))
                t=fogd(e[0]); c=[int(v*(1-t)+m*t) for v,m in zip(e[2][1],(172,192,208))]; ImageDraw.Draw(im).polygon(pts,fill=tuple(c)+(255,))
        zf=q; px=x+zf*(fx+sx*rx); pz=z+zf*(fz+sx*rz); ok=(px>X0+.5)&(px<X0+w*PX-1)&(pz>Z0+1)&(pz<Z0+h*PX-1); y=hor-(samp(TOP,px,pz)-ey)/zf*f; q2=dist[n+1] if n+1<len(dist) else .4; ylow=hor+ (ey+7)/q2*f*0+ (hor*0) ; px2=x+q2*(fx+sx*rx); pz2=z+q2*(fz+sx*rz); y2=hor-(samp(TOP,px2,pz2)-ey)/q2*f
        a=np.minimum(y,y2)-1; b=np.maximum(y,y2)+1; vis=ok&(b>0)&(a<hpx)
        if not vis.any(): continue
        wet=samp(WET.astype('f4'),px,pz,0)>.5; c=np.stack([samp(TEX[...,i],px,pz) for i in range(3)],-1); 
        if q<60: c=c*(1+.22*(np.random.default_rng(n).random(wpx)-.5)*min(1,20/q))[:,None]
        re=np.clip(.10+.9*np.exp(-abs(ey)/max(q,1)*9),0,1)*.42; rn=np.random.default_rng(n+5).random(wpx); c=np.where(wet[:,None],c*(1-re)+np.array((.58,.70,.80))*re+(gl*np.clip(rn*3-1.5,0,1.5))[:,None]*np.array((1,.9,.68))*np.clip(q/40,0,1),c); t=fogd(q); c=np.clip(c*(1-t)+HAZE*1.12*t,0,1)*255
        mask=(yy>=a)&(yy<=b)&vis; A=np.array(im); A[...,:3]=np.where(mask[...,None],c[None],A[...,:3]).astype('u1'); im=Image.fromarray(A)
    # the light of the low sun in the air
    A=np.asarray(im.convert('RGB')).astype(float)/255; Y=(hor-yy)/f; el=np.arctan2(Y,np.sqrt(1+sx*sx)); cm=np.sin(el)*math.sin(SEL)+np.cos(el)*math.cos(SEL)*np.cos(az-SAZ); glow=np.clip(cm,0,1)**14*.26; A=1-(1-A)*(1-glow[...,None]*np.array((1,.84,.58))); A=np.clip((A-.5)*1.06+.5,0,1); out=Image.fromarray((A*255).astype('u1')); 
    if name: out.save(f'd/{name}.png')
    return out
COLR={'funnel':(96,72,62),'mast':(110,84,66),'boom':(110,84,66),'hull':(150,88,62),'deck':(120,78,58),'bridge_':(214,198,168),'bulkhead':(120,74,54),'cargo':(150,112,66),'hut':(166,130,82),'roof':(176,144,86),'bags':(206,188,138),'log':(120,92,64),'landing craft':(104,116,112),'plane':(120,130,124),'wing':(120,130,124),'pen':(200,180,128),'post':(120,96,66),'crate':(150,112,66),'roller':(150,118,58),'truck':(100,106,68),'bridge':(160,124,80)}
def faces(b):
    n=b['n']; up=b.get('up') or 0; ship=n in('hull','deck','bulkhead','funnel','mast','boom') or n=='bridge' and b['hy']>1; gy=float(samp(H,np.array([b['x']]),np.array([b['z']]))[0]); y=.92 if n=='bridge' and b['hy']<.2 else max(gy,-.6 if ship else -9)+up-(b['hy'] if up>2 else 0); y1=y+2*b['hy']; col=COLR['bridge_' if ship and n=='bridge' else n]; c=corners(b); out=[]
    def add(p,nm):
        l=max(0,nm[0]*sun[0]+nm[1]*sun[1]+nm[2]*sun[2]); k=.42+.24*max(nm[1],0)+.75*l; out.append((p,tuple(int(min(255,v*k)) for v in col)))
    if n=='roof' and b['hx']<5:
        s,cc=math.sin(b['yaw']),math.cos(b['yaw']); R=[(b['x']+u*b['hx']*cc,y+1.5,b['z']-u*b['hx']*s) for u in(-1,1)]
        add([(c[0][0],y-.3,c[0][1]),(c[1][0],y-.3,c[1][1]),R[1],R[0]],(-s*.5,.85,-cc*.5)); add([(c[3][0],y-.3,c[3][1]),(c[2][0],y-.3,c[2][1]),R[1],R[0]],(s*.5,.85,cc*.5)); return out
    for i in range(4): (ax,az),(bx,bz)=c[i],c[(i+1)%4]; l=math.hypot(bx-ax,bz-az) or 1; add([(ax,y,az),(bx,y,bz),(bx,y1,bz),(ax,y1,az)],((bz-az)/l,0,-(bx-ax)/l))
    add([(p[0],y1,p[1]) for p in c],(0,1,0)); return out
if __name__=='__main__':
    V={'ridge':dict(x=1,z=70,dirc=3,fov=80,tilt=1,up=2.4,wpx=1800,hpx=900),'beach':dict(x=58,z=-68,dirc=277,fov=76,tilt=8,wpx=1800,hpx=900),'south':dict(x=-6,z=26,dirc=176,fov=88,tilt=13,wpx=1800,hpx=900),'palms':dict(x=94,z=-16,dirc=296,fov=80,tilt=7)}
    n=sys.argv[1]; view(**V[n],name='v_'+n)
