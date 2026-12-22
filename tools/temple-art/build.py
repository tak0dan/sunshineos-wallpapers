import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import scenes, logo
os.makedirs("out/temple/collection",exist_ok=True)
for n,f in scenes.SCENES.items(): scenes.render(n,f)
VG=[v for k,v in scenes.VGA.items()]
def near(c): return min(VG,key=lambda v:sum((a-b)**2 for a,b in zip(v,c)))
def ascii_art(size):
    src=Image.open("out/_w5-1920.png").convert("RGB"); cols,rows=160,60
    small=src.resize((cols,rows),Image.LANCZOS); wpx,hpx=size; cw,ch=wpx/cols,hpx/rows
    img=Image.new("RGB",size,scenes.BASE); d=ImageDraw.Draw(img)
    font=ImageFont.truetype("/usr/share/fonts/TTF/JetBrainsMono-ExtraBold.ttf",int(ch*0.95)); ramp=" .,:;+*#"
    for y in range(rows):
        for x in range(cols):
            c=small.getpixel((x,y)); l=(0.2126*c[0]+0.7152*c[1]+0.0722*c[2])/255
            g=ramp[min(7,int(l**0.6*8))]
            if g!=" ": d.text((x*cw,y*ch),g,fill=near(tuple(min(255,int(v*1.15)+40) for v in c)),font=font)
    return img
def logo_minimal(size):
    W_,H_=size; base,acc=(0,0,32),(255,85,85)
    im=Image.new("RGB",size,base).convert("RGBA"); gl=Image.new("RGBA",size,(0,0,0,0)); r=int(W_*.20); cx,cy=int(W_*.77),int(H_*.66)
    ImageDraw.Draw(gl).ellipse((cx-r,cy-r,cx+r,cy+r),fill=(*acc,22)); im=Image.alpha_composite(im,gl.filter(ImageFilter.GaussianBlur(max(10,W_//70))))
    lg=Image.open("out/logo.png").convert("RGBA"); lg.thumbnail((int(W_*.33),int(H_*.36)),Image.LANCZOS)
    x=min(int(W_*.68),W_-lg.width-int(W_*.08)); y=min(int(H_*.52),H_-lg.height-int(H_*.08))
    g=Image.new("RGBA",lg.size,(*acc,0)); g.putalpha(lg.getchannel("A").filter(ImageFilter.GaussianBlur(max(10,W_//100))).point(lambda a:a//4))
    L=Image.new("RGBA",size,(0,0,0,0)); L.alpha_composite(g,(x,y)); im=Image.alpha_composite(im,L); im.alpha_composite(lg,(x,y)); return im.convert("RGB")
def save(im,path): im.convert("RGB").save(path,"JPEG",quality=94,optimize=True,progressive=True)
for px,name in ((1920,"1920x1080"),(3840,"3840x2160")):
    for i,n in enumerate(("w1","w2","w3","w4","w5"),1): save(Image.open(f"out/_{n}-{px}.png"),f"out/temple/wallpaper-{i}-{name}.jpg")
    for n in ("abstract","minimal","professional","unique"): save(Image.open(f"out/_{n}-{px}.png"),f"out/temple/collection/{n}-{name}.jpg")
    save(ascii_art((px,px*9//16)),f"out/temple/collection/ascii-{name}.jpg"); save(logo_minimal((px,px*9//16)),f"out/temple/collection/logo-minimal-{name}.jpg")
import shutil
for f in ("logo.png","logo-256.png","logo-mono.png"): shutil.copy(f"out/{f}",f"out/temple/{f}")
print("done")
