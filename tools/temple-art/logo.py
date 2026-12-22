"""Temple logo: the Sunshine 'A' silhouette read from Sol's logo, recoloured with the TempleOS
16-colour reds; the arch holds a pixel-stepped temple under a rising sun (16-colour blocks)."""
import numpy as np, subprocess, io
from PIL import Image
import pathlib; W=str(pathlib.Path(__file__).resolve().parents[2])
RED=(0xAA,0,0); LTRED=(0xFF,0x55,0x55); WHITE=(255,255,255)
def A_mask():
    a=np.asarray(Image.open(f"{W}/sol/logo.png").convert("RGBA")).copy()
    al=a[...,3].astype(float)
    yy,xx=np.mgrid[0:512,0:512]
    # clear the arch interior (the sun motif of Sol); strokes at those rows lie outside x 196..322 / 160..360
    m=al>5; reach=np.zeros_like(m)
    for y,x in [(100,259),(450,40),(450,475)]:            # the flame strokes; everything else is Sol's sun motif
        reach[y,x-3:x+3]=m[y,x-3:x+3]
    for _ in range(900):                                  # geodesic dilation inside the mask
        g=reach.copy(); g[1:]|=reach[:-1]; g[:-1]|=reach[1:]; g[:,1:]|=reach[:,:-1]; g[:,:-1]|=reach[:,1:]; g&=m
        if (g==reach).all(): break
        reach=g
    al=np.where(reach,al,0)
    return al/255, a
def recolour():
    al,a=A_mask(); L=(0.2126*a[...,0]+0.7152*a[...,1]+0.0722*a[...,2])/255
    # lum ramp over the stroke: shadow RED -> LTRED -> highlight (LTRED lifted toward white by 35%)
    hi=tuple(int(c+(255-c)*0.35) for c in LTRED)
    t=np.clip((L-0.35)/0.6,0,1)[...,None]
    r=np.array(RED)*(1-np.minimum(t*2,1))+np.array(LTRED)*np.minimum(t*2,1)
    r=r*(1-np.clip(t*2-1,0,1))+np.array(hi)*np.clip(t*2-1,0,1)
    out=np.dstack([r,al*255]).astype(np.uint8); return Image.fromarray(out,"RGBA")
def motif():
    # pixel blocks, unit 8px; 16-colour VGA values only
    u=9; ox,oy=259-6*u, 402
    cells=[]
    def box(x,y,w,h,c): cells.append((x,y,w,h,c))
    box(0,0,12,1,(0xAA,0xAA,0xAA)); box(1,-1,10,1,(0xFF,0xFF,0xFF)); box(2,-2,8,1,(0xAA,0xAA,0xAA))   # three steps
    for i in range(4): box(2+i*2,-5,1,3,(0xFF,0xFF,0xFF))                                            # columns
    box(1,-6,10,1,(0x55,0x55,0x55)); box(3,-7,6,1,(0xAA,0xAA,0xAA)); box(5,-8,2,1,(0xFF,0xFF,0xFF))   # pediment
    # sun disc above (yellow ring, white core)
    for (x,y,c) in [(4,-11,"y"),(5,-11,"y"),(6,-11,"y"),(7,-11,"y"),(3,-10,"y"),(4,-10,"y"),(5,-10,"w"),(6,-10,"w"),(7,-10,"y"),(8,-10,"y"),(4,-9,"y"),(5,-9,"y"),(6,-9,"y"),(7,-9,"y")]:
        box(x,y,1,1,(0xFF,0xFF,0x55) if c=="y" else (0xFF,0xFF,0xFF))
    for x,y in [(5,-13),(6,-13)]: box(x,y,1,1,(0xFF,0xFF,0x55))
    for x,y in [(1,-11),(10,-11),(2,-13),(9,-13)]: box(x,y,1,1,(0xFF,0xFF,0x55))
    im=Image.new("RGBA",(512,512),(0,0,0,0)); px=im.load()
    for x,y,w,h,c in cells:
        for j in range(h*u):
            for i in range(w*u):
                X=ox+x*u+i; Y=oy+y*u+j
                if 0<=X<512 and 0<=Y<512: px[X,Y]=(*c,255)
    return im
def build():
    l=recolour(); l.alpha_composite(motif()); return l
if __name__=="__main__":
    l=build(); l.save("out/logo.png"); l.resize((256,256),Image.LANCZOS).save("out/logo-256.png")
    m=Image.new("RGBA",l.size,(255,255,255,0)); m.putalpha(l.getchannel("A")); m.save("out/logo-mono.png")
    bg=Image.new("RGBA",(1024,512),(34,34,34,255)); bg.alpha_composite(l,(0,0)); bg.alpha_composite(Image.open(f"{W}/sol/logo.png").convert("RGBA"),(512,0)); bg.save("out/logo-check.png")
