from art import *
Q=2; C,L=ground(.42); A,wet=water(C,L); R=6; # final pixels per metre
x0,x1,z0,z1=-200,200,-128,128; i0,i1=int((x0-X0)/PX),int((x1-X0)/PX); k0,k1=int((z0-Z0)/PX),int((z1-Z0)/PX)
im=Image.fromarray(A[k0:k1,i0:i1].clip(0,255).astype('u1')).resize(((x1-x0)*R,(z1-z0)*R),Image.LANCZOS).convert('RGBA'); T=lambda x,z:((x-x0)*R,(z-z0)*R); d=ImageDraw.Draw(im,'RGBA'); rnd=random.Random(3)
def crown(col,n,rough,seed,palm=False):
    r=random.Random(seed); s=120; m=Image.new('RGBA',(s,s),(0,0,0,0)); e=ImageDraw.Draw(m)
    if palm:
        for k in range(13):
            a=k/13*6.283+r.uniform(-.15,.15); q=r.uniform(.82,1)*56; up=.5-.5*math.sin(a); c=tuple(int(v*(.62+.62*up)) for v in col)
            for t in np.linspace(.08,1,26):
                x,y=60+math.cos(a)*q*t,60+math.sin(a)*q*t; l=11*math.sin(min(1,t*1.25)*2.6)*1.0+1.5
                for sd in (-1,1): e.line((x,y,x+math.cos(a+sd*1.05)*l,y+math.sin(a+sd*1.05)*l),fill=c+(255,),width=2)
        e.ellipse((55,55,65,65),fill=(96,84,44,255)); return m
    for k in range(n):
        a,q=r.uniform(0,6.283),56*(1-(k/n)**1.0)*.74*r.uniform(.55,1); x,y=60+math.cos(a)*q,60+math.sin(a)*q; b=rough*r.uniform(.7,1.2); up=(60-y)/56; f=.62+.30*up+.42*(k/n); c=tuple(int(min(255,v*f)) for v in col); e.ellipse((x-b,y-b*.95,x+b,y+b*.95),fill=c+(255,))
    return m
COL={'giant':(58,110,48),'fig':(48,96,44),'canopyA':(74,128,52),'canopyB':(86,140,56),'canopyC':(66,120,58),'sapling':(92,150,60),'treefern':(104,160,64),'banana':(134,184,72),'bamboo':(140,168,70),'other':(100,150,62)}
SP={k:[crown(c,90,15,i*7+j) for j in range(5)] for i,(k,c) in enumerate(COL.items())}; SP['palm']=[crown((120,164,62),0,0,90+j,True) for j in range(6)]
P=[p for p in J['plants'] if p[0] in KIND and p[0]!='kunai' and x0-4<p[1]<x1+4 and z0-4<p[2]<z1+4]; P.sort(key=lambda p:KIND[p[0]][0]*p[3]+(3 if p[0].startswith('coco') else 0))
for n,x,z,s in P:
    if KIND[n][0]>3.9: continue
    a,b=T(x,z); r=KIND[n][1]*s*R*.8; c=rnd.choice([(82,128,54),(98,146,60),(70,112,50),(112,156,66)]); d.ellipse((a-r,b-r+1.5,a+r,b+r+1.5),fill=(30,44,20,110)); d.ellipse((a-r,b-r,a+r,b+r),fill=c+(235,)); d.ellipse((a-r*.55,b-r*.8,a+r*.35,b+r*.05),fill=tuple(min(255,v+26) for v in c)+(200,))
# things made by people
def poly(b,fill,out=(40,28,20,255),wd=2): d.polygon([T(*p) for p in corners(b)],fill=fill,outline=out,width=wd)
def rot(cx,cz,u,v,yaw): s,c=math.sin(yaw),math.cos(yaw); return (cx+u*c+v*s,cz-u*s+v*c)
def shape(cx,cz,yaw,pts,fill,out=(44,30,22,255),wd=2): d.polygon([T(*rot(cx,cz,u,v,yaw)) for u,v in pts],fill=fill,outline=out,width=wd)
# airfield markings
for q in range(130,200,14): a,b=T(q,-36-(q-128)*.14),T(q+7,-36-(q+7-128)*.14); d.line((*a,*b),fill=(238,226,190,150),width=5)
for n,x,z,s in P:
    pass
for b in J['boxes']:
    n=b['n']; 
    if n=='bags': poly(b,(222,204,150,255),(120,100,60,255))
    elif n=='log': poly({**b,'hz':.5},(122,92,62,255))
    elif n in('crate','cargo'): poly(b,(150,112,66,255))
    elif n=='pen': poly(b,(206,186,132,255),(120,100,60,255))
    elif n=='landing craft': shape(b['x'],b['z'],b['yaw'],[(-1.8,-5.4),(1.8,-5.4),(1.9,3.6),(1.5,5.4),(-1.5,5.4),(-1.9,3.6)],(104,116,112,255)); shape(b['x'],b['z'],b['yaw'],[(-1.2,-1.5),(1.2,-1.5),(1.2,4.6),(-1.2,4.6)],(70,80,78,255),wd=1)
    elif n=='bridge': poly({**b,'hz':1.1},(168,132,88,255))
    elif n=='truck': poly(b,(92,98,62,255)); shape(b['x'],b['z'],b['yaw'],[(-1.1,-.6),(1.1,-.6),(1.1,2.6),(-1.1,2.6)],(120,122,82,255),wd=1)
    elif n=='roller': poly(b,(150,120,60,255))
    elif n=='plane': shape(b['x'],b['z'],b['yaw'],[(-.7,3.4),(.7,3.4),(.7,1.6),(5.6,1.2),(5.6,-.4),(.6,-.6),(.35,-3),(1.9,-3.3),(1.9,-4.1),(-1.9,-4.1),(-1.9,-3.3),(-.35,-3),(-.6,-.6),(-5.6,-.4),(-5.6,1.2),(-.7,1.6)],(112,124,118,255))
    elif n=='roof':
        hx,hz,x,z,y=b['hx'],b['hz'],b['x'],b['z'],b['yaw']; big=hx>5; c1,c2=((122,106,84),(150,134,108)) if big else ((158,124,72),(196,160,98)); shape(x,z,y,[(-hx,0),(hx,0),(hx,hz),(-hx,hz)],c1+(255,)); shape(x,z,y,[(-hx,-hz),(hx,-hz),(hx,0),(-hx,0)],c2+(255,)); 
        for t in np.linspace(-hx,hx,9): a,e=T(*rot(x,z,t,-hz,y)),T(*rot(x,z,t,hz,y)); d.line((*a,*e),fill=(90,64,36,110),width=1)
# the ship in two halves
Y=.16; sh=lambda pts,f,**k: shape(6,-78,Y,pts,f,**k); rust,rust2,dk=(134,80,56,255),(164,104,72,255),(52,38,34,255)
sh([(-6.2,-5.5),(-4.5,-6.5),(-2,-5.2),(1,-6.8),(3.5,-5.4),(6.2,-6.2),(6.4,-38),(4.6,-44),(0,-46),(-4.6,-44),(-6.4,-38)],rust); sh([(-4,-9),(4,-9),(4,-16),(-4,-16)],dk); sh([(-4,-19),(4,-19),(4,-26),(-4,-26)],dk); sh([(-4.8,-28.5),(4.8,-28.5),(4.8,-38),(-4.8,-38)],(206,190,160,255)); sh([(-4.8,-28.5),(4.8,-28.5),(4.8,-31),(-4.8,-31)],(168,150,122,255)); a=T(*rot(6,-78,0,-35,Y)); d.ellipse((a[0]-10,a[1]-10,a[0]+10,a[1]+10),fill=(60,46,42,255),outline=(30,20,18,255),width=3)
sh([(-6.2,5),(-4,6.4),(-1,5.2),(2,6.8),(4.4,5.3),(6.2,6.2),(6,14),(3.6,19.5),(0,22.5),(-3.6,19.5),(-6,14)],rust2); sh([(-3.4,8),(3.4,8),(3.4,13),(-3.4,13)],dk); a,b=T(*rot(6,-78,0,-6,Y)),T(*rot(6,-78,0,4,Y))
for k in range(26): u,v=rnd.uniform(-7,7),rnd.uniform(-5,5); p=T(*rot(6,-78,u,v,Y)); r=rnd.uniform(1.5,5); d.rectangle((p[0]-r,p[1]-r*.6,p[0]+r,p[1]+r*.6),fill=(110,64,46,255))
for n,x,z,s in P:
    if KIND[n][0]<=3.9: continue
    a,b=T(x,z); k='palm' if n.startswith('coco') or n in('areca','pandanus') else n if n in SP else 'sapling' if n=='saplingB' else 'other'; r=KIND[n][1]*s*R*(1.12 if k=='palm' else 1.0); m=rnd.choice(SP[k]).resize((max(3,int(2*r)),)*2,Image.LANCZOS); im.alpha_composite(m,(int(a-r)+0,int(b-r))) if 0<=a-r<im.width-2*r and 0<=b-r<im.height-2*r else None
for t in J['trenches']: d.line([T(*p) for p in t],fill=(70,52,34,255),width=11,joint='curve'); d.line([T(*p) for p in t],fill=(104,80,52,255),width=5,joint='curve')
im.convert('RGB').save('d/map_base.png'); print(im.size)
