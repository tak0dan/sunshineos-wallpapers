"""Temple logo: Sol's mark (the flame "A" and its sunburst) in the TempleOS 16-colour reds, without the
little half sun, and with a column standing in the middle from the feet of the "A" up to the arch."""
import numpy as np, subprocess, io
from PIL import Image, ImageDraw
import pathlib; W=str(pathlib.Path(__file__).resolve().parents[2])
RED=(0xAA,0,0); LTRED=(0xFF,0x55,0x55); WHITE=(255,255,255)
def mask():
    a=np.asarray(Image.open(f"{W}/sol/logo.png").convert("RGBA")).astype(float)
    al=a[...,3].copy(); yy,xx=np.mgrid[0:512,0:512]
    # the half sun: inside its circle and above the line of the horizon
    al[((xx-260)**2+(yy-396)**2<41**2)&(yy<381+4*((xx-260)/37.5)**2)]=0
    return al/255, a
def column(al):
    # base, shaft and capital, drawn 4x and scaled down for clean edges; from the feet of the "A" to its arch
    feet=int(np.nonzero((al>0.5).any(axis=1))[0].max())
    apex=next(y for y in range(230,100,-1) if al[y,260]>0.5)
    im=Image.new("L",(2048,2048),0); d=ImageDraw.Draw(im)
    def box(x0,y0,x1,y1): d.rectangle((x0*4,y0*4,x1*4-1,y1*4-1),fill=255)
    box(251,apex-4,269,feet-12)                  # shaft, running into the arch
    box(244,feet-12,276,feet-6); box(237,feet-6,283,feet+1)   # base
    return np.asarray(im.resize((512,512),Image.LANCZOS))/255
def recolour():
    al,a=mask(); L=(0.2126*a[...,0]+0.7152*a[...,1]+0.0722*a[...,2])/255
    bar=column(al)
    shade=0.82-0.3*np.mgrid[0:512,0:512][0]/512                     # the column is lit from above
    L=np.where(bar>0.02,shade,L); al=np.maximum(al,bar)
    # lum ramp over the stroke: shadow RED -> LTRED -> highlight (LTRED lifted toward white by 35%)
    hi=tuple(int(c+(255-c)*0.35) for c in LTRED)
    t=np.clip((L-0.35)/0.6,0,1)[...,None]
    r=np.array(RED)*(1-np.minimum(t*2,1))+np.array(LTRED)*np.minimum(t*2,1)
    r=r*(1-np.clip(t*2-1,0,1))+np.array(hi)*np.clip(t*2-1,0,1)
    out=np.dstack([r,al*255]).astype(np.uint8); return Image.fromarray(out,"RGBA")
def build():
    return recolour()
if __name__=="__main__":
    l=build(); l.save("out/logo.png"); l.resize((256,256),Image.LANCZOS).save("out/logo-256.png")
    m=Image.new("RGBA",l.size,(255,255,255,0)); m.putalpha(l.getchannel("A")); m.save("out/logo-mono.png")
    bg=Image.new("RGBA",(1024,512),(34,34,34,255)); bg.alpha_composite(l,(0,0)); bg.alpha_composite(Image.open(f"{W}/sol/logo.png").convert("RGBA"),(512,0)); bg.save("out/logo-check.png")
