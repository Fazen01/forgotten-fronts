from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math, json
F=lambda n,s: ImageFont.truetype('C:/Windows/Fonts/'+n,s); J=json.load(open('d/plan.json')); R=6; T=lambda x,z:((x+200)*R,(z+128)*R)
base=Image.open('d/map_base.png').convert('RGBA'); W,H=base.size; im=Image.new('RGBA',(W,H+300),(28,34,30,255)); im.paste(base,(0,0)); d=ImageDraw.Draw(im,'RGBA')
JP,US,NO=(206,44,40),(36,92,196),(250,250,245)
def halo(xy,t,f,fill=(255,255,255),anchor='mm',w=5,dark=(18,26,20)): d.text(xy,t,font=f,fill=fill,anchor=anchor,stroke_width=w,stroke_fill=dark)
# edge of the battlefield
e=J['edge']; a,b=T(e[0],e[1]),T(e[2],e[3])
def dash(p,q,c,w=4,l=22):
    n=int(math.dist(p,q)/l)
    for k in range(0,n,2): d.line((p[0]+(q[0]-p[0])*k/n,p[1]+(q[1]-p[1])*k/n,p[0]+(q[0]-p[0])*(k+1)/n,p[1]+(q[1]-p[1])*(k+1)/n),fill=c,width=w)
for p,q in (((a[0],a[1]),(b[0],a[1])),((b[0],a[1]),b),(b,(a[0],b[1])),((a[0],b[1]),(a[0],a[1]))): dash(p,q,(255,255,255,150))
# ways to the middle, with running times
def way(pts,c,sec,at,dx=0,dy=0):
    P=[T(*p) for p in pts]; o=[]
    for i in range(len(P)-1):
        p0,p1,p2,p3=P[max(0,i-1)],P[i],P[i+1],P[min(len(P)-1,i+2)]
        for t in [k/14 for k in range(14)]: o.append(tuple(.5*(2*p1[k]+(p2[k]-p0[k])*t+(2*p0[k]-5*p1[k]+4*p2[k]-p3[k])*t*t+(3*p1[k]-p0[k]-3*p2[k]+p3[k])*t**3) for k in(0,1)))
    o.append(P[-1]); L=[0]
    for i in range(1,len(o)): L.append(L[-1]+math.dist(o[i-1],o[i]))
    def pos(s):
        for i in range(1,len(L)):
            if L[i]>=s: t=(s-L[i-1])/max(1e-6,L[i]-L[i-1]); return tuple(o[i-1][k]+(o[i][k]-o[i-1][k])*t for k in(0,1))
        return o[-1]
    s=70
    while s<L[-1]-34: d.line((*pos(s),*pos(s+26)),fill=(255,255,255,235),width=13); d.line((*pos(s),*pos(s+26)),fill=c+(255,),width=7); s+=44
    p,q=pos(L[-1]-30),pos(L[-1]); an=math.atan2(q[1]-p[1],q[0]-p[0]); tri=lambda r:[(q[0]+math.cos(an+k)*r,q[1]+math.sin(an+k)*r) for k in(0,2.5,-2.5)]; d.polygon(tri(31),fill=(255,255,255,240)); d.polygon(tri(22),fill=c+(255,))
    m=pos(L[-1]*at); m=(m[0]+dx,m[1]+dy); d.rounded_rectangle((m[0]-44,m[1]-23,m[0]+44,m[1]+23),14,fill=c+(255,),outline=(255,255,255,255),width=3); d.text(m,sec,font=F('bahnschrift.ttf',30),fill='white',anchor='mm')
way([(-172,26),(-160,2),(-140,-20),(-112,-34),(-84,-46),(-52,-64),(-20,-74)],JP,'43 s',.62); way([(-172,26),(-146,20),(-108,2),(-78,6),(-50,2),(-24,8)],JP,'37 s',.50); way([(-172,26),(-140,34),(-106,50),(-72,58),(-44,78),(-18,90)],JP,'41 s',.55)
way([(172,26),(152,-4),(128,-26),(94,-36),(64,-52),(27,-74)],US,'42 s',.55); way([(172,26),(140,16),(104,4),(66,6),(36,8)],US,'37 s',.52); way([(172,26),(140,38),(104,50),(70,56),(44,76),(18,90)],US,'41 s',.55)
# flags
def star(x,y,r,c): d.polygon([(x+math.sin(k*math.pi/5)*(r if k%2==0 else r*.4),y-math.cos(k*math.pi/5)*(r if k%2==0 else r*.4)) for k in range(10)],fill=c)
def flag(x,z,n,name,c,ly=0,lx=0):
    p=T(x,z); r=15*R; 
    for k in range(48):
        if k%2==0: d.arc((p[0]-r,p[1]-r,p[0]+r,p[1]+r),k*7.5,k*7.5+7.5,fill=(255,255,255,230),width=6)
    q=(p[0]+lx,p[1]+ly); d.ellipse((q[0]-34,q[1]-34,q[0]+34,q[1]+34),fill=c+(255,),outline=(255,255,255) if c!=NO else (40,40,40),width=5); d.text(q,n,font=F('bahnschrift.ttf',44),fill='white' if c!=NO else (30,30,30),anchor='mm'); halo((q[0],q[1]+62),name,F('georgiab.ttf',44))
flag(-112,-20,'1','The Jungle Camp',JP,-30); flag(5,-76,'2','The Broken Ship',NO,20); flag(1,8,'3','The River Village',NO,0); flag(0,92,'4','The Grass Ridge',NO,0); flag(112,-14,'5','The Airfield',US,-20)
for x,c,n in ((-172,JP,'Japan starts here'),(172,US,'USA starts here')):
    p=T(x,26); d.ellipse((p[0]-46,p[1]-46,p[0]+46,p[1]+46),fill=(255,255,255,255),outline=c+(255,),width=8); (d.ellipse((p[0]-21,p[1]-21,p[0]+21,p[1]+21),fill=c+(255,)) if x<0 else star(p[0],p[1]+2,32,c+(255,))); halo((p[0]+(6 if x<0 else -6),p[1]+76),n,F('georgiab.ttf',34),anchor='mm')
# small notes
def note(x,z,t,tx,tz,al='mm'):
    p,q=T(x,z),T(tx,tz); d.line((*p,*q),fill=(255,255,255,220),width=3); d.ellipse((p[0]-7,p[1]-7,p[0]+7,p[1]+7),fill=(255,214,90),outline=(30,30,30),width=2); f=F('segoeuib.ttf',27); b=d.multiline_textbbox(q,t,font=f,anchor=al,align='center'); d.rounded_rectangle((b[0]-12,b[1]-8,b[2]+12,b[3]+10),10,fill=(20,28,24,215)); d.multiline_text(q,t,font=f,fill=(255,250,235),anchor=al,align='center')
note(-52,-34,'Lookout platform\nin a giant tree',-84,-88); note(-25,14,'Fallen tree\nas a bridge',-64,36); note(28,4,'Footbridge',52,-6); note(56,96,'Sunken gully:\nhidden way to the ridge',88,96); note(-52,96,'River bend',-88,98); note(80,-42,'Coconut plantation',92,-54); note(24,-46,'Low bank:\nwade across',-16,-40); note(111,-14,'Lookout hut\non a rise',140,-28); note(165,-42,'Runway',165,-52); note(3,118,'Second hill',32,121)
# sun
sx,sy=T(44,-108); dx,dy=-math.sin(math.radians(14)),math.cos(math.radians(14))
for k in range(16): a=k*math.pi/8; d.line((sx+math.cos(a)*50,sy+math.sin(a)*50,sx+math.cos(a)*72,sy+math.sin(a)*72),fill=(255,222,120),width=7)
d.ellipse((sx-40,sy-40,sx+40,sy+40),fill=(255,226,120),outline=(255,250,220),width=5); halo((sx+92,sy-16),'Morning sun over the sea',F('georgiab.ttf',38),(255,240,190),'lm'); halo((sx+92,sy+26),'from the side for both armies',F('georgia.ttf',30),(255,240,190),'lm',4)
q=(sx+dx*150,sy+dy*150)
# scale and compass
p=T(-186,116); L=50*R; d.line((p[0],p[1],p[0]+L,p[1]),fill='white',width=8); d.line((p[0],p[1]-12,p[0],p[1]+12),fill='white',width=6); d.line((p[0]+L,p[1]-12,p[0]+L,p[1]+12),fill='white',width=6); halo((p[0]+L/2,p[1]-28),'50 metres',F('bahnschrift.ttf',30))
# strip below
y=H; d.rectangle((0,y,W,y+300),fill=(24,32,28,255)); d.line((0,y,W,y),fill=(206,178,110),width=6); d.text((60,y+62),'Guadalcanal',font=F('georgiab.ttf',78),fill=(250,240,214),anchor='lm'); d.text((62,y+124),'August 1942, early morning  ·  Japan against the USA  ·  18 against 18  ·  no tanks',font=F('georgia.ttf',36),fill=(222,210,180),anchor='lm'); d.text((62,y+206),'Plan, drawn from a rough model. Nothing of this is in the game yet.',font=F('georgiai.ttf',32),fill=(176,170,146),anchor='lm')
x=1440; f=F('segoeui.ttf',32)
for k,(c,t) in enumerate(((JP,'Japan: running time from the start'),(US,'USA: running time from the start'),(NO,'Free at the start: both sides race for 2, 3 and 4'))):
    yy=y+66+k*62; (d.rounded_rectangle((x,yy-17,x+62,yy+17),12,fill=c+(255,),outline='white',width=2) if k<2 else d.ellipse((x+14,yy-18,x+50,yy+18),fill=c+(255,),outline=(90,90,90),width=3)); d.text((x+84,yy-2),t,font=f,fill=(236,230,210),anchor='lm')
d.line((x,y+252,x+62,y+252),fill=(255,255,255,200),width=4); d.text((x+84,y+250),'Edge of the battlefield (380 x 250 m)',font=f,fill=(236,230,210),anchor='lm')
im.convert('RGB').save('d/map.png'); im.convert('RGB').resize((1200,918),Image.LANCZOS).save('d/map_s.png')
