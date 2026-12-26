import numpy as np, sys
from PIL import Image
W,H=3072,768
o=np.frombuffer(open('d/sky_2.rgb','rb').read(),'u1').reshape(H,W,3)/255.
def look(dirc,up,wide,w,h,sun=(1.0,.88,.70),sky=(.42,.55,.78),top=(.030,.17,.50),hor=(.60,.70,.80),saz=14,sel=21):
    f=(w/2)/np.tan(np.radians(wide)); X,Y=np.meshgrid((np.arange(w)+.5-w/2)/f,(h/2-np.arange(h)-.5)/f); Z=np.ones_like(X); l=np.sqrt(X*X+Y*Y+1); X/=l;Y/=l;Z=Z/l; U=np.radians(up)
    y=Y*np.cos(U)+Z*np.sin(U); z=Z*np.cos(U)-Y*np.sin(U); e=np.arcsin(y); a=((np.arctan2(X,z)+np.radians(dirc))/(2*np.pi))%1
    return shade(a,e,sun,sky,top,hor,saz,sel)
def shade(a,e,sun=(1.0,.88,.70),sky=(.42,.55,.78),top=(.030,.17,.50),hor=(.60,.70,.80),saz=14,sel=21):
    q=np.clip(e,0,None)/(np.pi/2); v=(-.3+np.sqrt(.09+2.8*q))/1.4; from scipy.ndimage import map_coordinates as mc
    c=np.stack([mc(np.concatenate([o[...,k],o[:,:4,k]],1),[np.clip(v*H-.5,0,H-1),(a*W-.5)%W],order=1) for k in range(3)],-1)
    S=(c[...,0:1])**2*3; G=c[...,1:2]; op=c[...,2:3]; y=np.sin(np.clip(e,0,None))[...,None]; m=1-np.exp(-y*3.2); far=np.exp(-y*13)*.8; sun,sky,top,hor=map(np.array,(sun,sky,top,hor))
    A=a*2*np.pi; mu=np.sin(e)*np.sin(np.radians(sel))+np.cos(e)*np.cos(np.radians(sel))*np.cos(A-np.radians(saz)); mu=mu[...,None]
    base=hor*(1-m)+top*m+np.array((1.0,.78,.48))*(.55*np.exp(-(1-mu)*9)+.9*np.exp(-(1-mu)*90)); base+=np.array((1,.93,.8))*np.clip((mu-.99965)/.0001,0,1)*8+np.array((1,.9,.7))*np.exp(-(1-mu)*900)*2.2
    cl=S*sun*1.0+G*sky*.66; r=base*(1-op)+cl*(op*(1-far))+hor*op*far; return r
def tone(r): return (np.clip(r/(1+r*.22),0,1)**(1/2.2)*255).astype('u1')
if __name__=='__main__':
    im=Image.new('RGB',(1600,1000)); 
    for i,d in enumerate((14,100,190,280)): im.paste(Image.fromarray(tone(look(d,18,40,798,498))),((i%2)*802,(i//2)*502))
    im.save('d/sky4.png')
