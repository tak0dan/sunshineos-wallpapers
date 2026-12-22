"""Temple wallpapers and collection: vector scenes (SVG, rendered natively at 1920 and 3840) in the
TempleOS 16-colour palette on a blue base. Same roles as the other suns' sets."""
import random, math, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
VGA=dict(blue=(0,0,170),green=(0,170,0),cyan=(0,170,170),red=(170,0,0),purple=(170,0,170),brown=(170,85,0),lgray=(170,170,170),dgray=(85,85,85),
 lblue=(85,85,255),lgreen=(85,255,85),lcyan=(85,255,255),lred=(255,85,85),lpurple=(255,85,255),yellow=(255,255,85),white=(255,255,255),black=(0,0,0))
h=lambda c:"#%02x%02x%02x"%c
BASE=(0,0,34); DEEP=(0,0,68); MID=(0,0,110)   # VGA blue scaled to 20%, 40%, 65%
Y=h(VGA["yellow"]); R=h(VGA["lred"]); RD=h(VGA["red"]); WH="#ffffff"; LG=h(VGA["lgray"]); DG=h(VGA["dgray"])
W,H=1920,1080
def svg(body,defs=""):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><defs>{defs}'\
    f'<radialGradient id="orb"><stop offset="0" stop-color="#fff"/><stop offset=".35" stop-color="{Y}"/><stop offset=".7" stop-color="{Y}" stop-opacity=".25"/><stop offset="1" stop-color="{Y}" stop-opacity="0"/></radialGradient>'\
    f'<radialGradient id="halo"><stop offset="0" stop-color="{Y}" stop-opacity=".55"/><stop offset="1" stop-color="{Y}" stop-opacity="0"/></radialGradient>'\
    f'<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{h(BASE)}"/><stop offset="1" stop-color="{h(MID)}"/></linearGradient>'\
    f'<linearGradient id="red" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{R}"/><stop offset="1" stop-color="{RD}"/></linearGradient>'\
    f'<filter id="b8"><feGaussianBlur stdDeviation="8"/></filter><filter id="b30"><feGaussianBlur stdDeviation="30"/></filter></defs>'\
    f'<rect width="{W}" height="{H}" fill="url(#sky)"/>{body}</svg>'
def stars(n,seed,ymax=H,cols=(WH,Y,h(VGA["lcyan"]))):
    r=random.Random(seed); o=""
    for _ in range(n):
        x,y=r.uniform(0,W),r.uniform(0,ymax); s=r.choice((2,2,3,4)); o+=f'<rect x="{x:.0f}" y="{y:.0f}" width="{s}" height="{s}" fill="{r.choice(cols)}" opacity="{r.uniform(.4,1):.2f}"/>'
    return o
def rays(cx,cy,n,r0,r1,w,col,op):
    o=""
    for i in range(n):
        a=2*math.pi*i/n; o+=f'<path d="M{cx+r0*math.cos(a-w):.1f} {cy+r0*math.sin(a-w):.1f} L{cx+r1*math.cos(a):.1f} {cy+r1*math.sin(a):.1f} L{cx+r0*math.cos(a+w):.1f} {cy+r0*math.sin(a+w):.1f}Z" fill="{col}" opacity="{op}"/>'
    return o
def sun(cx,cy,r,rayn=16):
    return f'<circle cx="{cx}" cy="{cy}" r="{r*3.2}" fill="url(#halo)"/>'+rays(cx,cy,rayn,r*1.1,r*2.6,.06,Y,.35)+f'<circle cx="{cx}" cy="{cy}" r="{r*1.6}" fill="url(#orb)"/><circle cx="{cx}" cy="{cy}" r="{r}" fill="{Y}"/><circle cx="{cx}" cy="{cy}" r="{r*.55}" fill="#fff"/>'
def column(x,y0,y1,w,light=WH,shade=LG):
    return f'<rect x="{x}" y="{y0}" width="{w}" height="{y1-y0}" fill="{shade}"/><rect x="{x}" y="{y0}" width="{w*.62:.0f}" height="{y1-y0}" fill="{light}"/><rect x="{x-w*.18:.0f}" y="{y0}" width="{w*1.36:.0f}" height="{w*.28:.0f}" fill="{DG}"/><rect x="{x-w*.18:.0f}" y="{y1-w*.28:.0f}" width="{w*1.36:.0f}" height="{w*.28:.0f}" fill="{DG}"/>'
def reflect(body,y):  # mirror of the scene above y, faded, as the plaza reflection
    return f'<g transform="translate(0 {2*y}) scale(1 -1)" opacity=".35" filter="url(#b8)">{body}</g>'
def w1():
    cols="".join(column(x,180,820,70) for x in (150,330,1500,1680))
    floor=f'<polygon points="0,820 {W},820 {W},{H} 0,{H}" fill="{h(DEEP)}"/>'+"".join(f'<line x1="{W/2}" y1="820" x2="{x}" y2="{H}" stroke="{h(MID)}" stroke-width="3"/>' for x in range(-1200,3200,260))
    fig=(f'<path d="M905 640 C900 760 880 830 860 905 L1060 905 C1040 830 1025 760 1018 640 Z" fill="#00001a"/>'
         f'<circle cx="962" cy="590" r="40" fill="#00001a"/><path d="M918 585 A44 44 0 0 1 1006 585" fill="none" stroke="{R}" stroke-width="9"/>'
         f'<rect x="908" y="580" width="16" height="34" rx="6" fill="{R}"/><rect x="1000" y="580" width="16" height="34" rx="6" fill="{R}"/>'
         f'<path d="M1010 660 C1060 640 1090 600 1105 520" fill="none" stroke="#00001a" stroke-width="34" stroke-linecap="round"/>'
         f'<path d="M1008 640 C1056 622 1086 585 1100 515" fill="none" stroke="{R}" stroke-width="4" opacity=".8"/>')
    body=stars(120,1,500)+f'<circle cx="960" cy="380" r="500" fill="url(#halo)" opacity=".5"/>'+cols+floor+sun(1118,470,40)+fig+reflect(sun(1118,470,40),820)
    return svg(body)
def w2():
    def horn(sx):
        X=lambda d:960+sx*d
        p=f'M{X(660)} 770 C{X(560)} 520 {X(260)} 320 {X(40)} 150 C{X(120)} 380 {X(300)} 560 {X(400)} 770 Z'
        return f'<path d="{p}" fill="url(#red)"/><path d="M{X(630)} 760 C{X(540)} 530 {X(270)} 340 {X(60)} 175" fill="none" stroke="#fff" stroke-width="4" opacity=".55"/>'
    top=stars(100,2,500)+rays(960,520,36,60,1500,.015,Y,.18)+horn(-1)+horn(1)+sun(960,470,46)
    plaza=f'<rect y="760" width="{W}" height="{H-760}" fill="{h(DEEP)}"/>'
    rings="".join(f'<ellipse cx="960" cy="900" rx="{r}" ry="{r*.16:.0f}" fill="none" stroke="{Y}" stroke-width="2" opacity=".55"/>' for r in (240,420,640,900))
    return svg(top+plaza+reflect(horn(-1)+horn(1)+sun(960,470,46),760)+rings)
def w3():
    o=stars(160,3)
    for i,(rx,ry) in enumerate([(300,150),(470,235),(650,325),(840,420)]):
        o+=f'<ellipse cx="960" cy="540" rx="{rx}" ry="{ry}" fill="none" stroke="{h(VGA["lblue"])}" stroke-width="{3 if i else 5}" opacity="{.85-i*.12:.2f}"/>'
    for (x,y,c) in [(960+300,540,WH),(960-470,540,Y),(960,540-325,R),(960+840*math.cos(.9),540+420*math.sin(.9),h(VGA["lcyan"]))]:
        o+=f'<circle cx="{x:.0f}" cy="{y:.0f}" r="14" fill="{c}"/>'
    o+=sun(740,540,52,12)+sun(1180,540,52,12).replace(Y,R).replace("url(#orb)","url(#orb)")
    o+=f'<line x1="960" y1="80" x2="960" y2="1000" stroke="{h(MID)}" stroke-width="2"/><line x1="120" y1="540" x2="1800" y2="540" stroke="{h(MID)}" stroke-width="2"/>'
    return svg(o)
def star(cx,cy,n,r0,r1,fill,rot=0):
    pts=[]
    for i in range(2*n):
        a=rot+math.pi*i/n; r=r1 if i%2==0 else r0; pts.append(f"{cx+r*math.cos(a):.1f},{cy+r*math.sin(a):.1f}")
    return f'<polygon points="{" ".join(pts)}" fill="{fill}"/>'
def w4():
    cx,cy=960,520; o=stars(140,4)+f'<circle cx="{cx}" cy="{cy}" r="460" fill="url(#halo)" opacity=".6"/>'
    o+=star(cx,cy,32,370,430,RD,-math.pi/2)+star(cx,cy,32,330,395,R,-math.pi/2+.05)
    o+=f'<circle cx="{cx}" cy="{cy}" r="250" fill="{h(BASE)}" stroke="{Y}" stroke-width="8"/><circle cx="{cx}" cy="{cy}" r="225" fill="none" stroke="{WH}" stroke-width="2"/>'
    o+=sun(cx,cy-30,70,16)+f'<rect x="{cx-120}" y="{cy+90}" width="240" height="18" fill="{LG}"/><rect x="{cx-96}" y="{cy+72}" width="192" height="18" fill="{WH}"/><rect x="{cx-72}" y="{cy+54}" width="144" height="18" fill="{LG}"/>'
    o+=f'<path d="M{cx-560} {cy+330} L{cx-500} {cy+372} L{cx-560} {cy+414} L{cx-300} {cy+414} Q{cx} {cy+360} {cx+300} {cy+414} L{cx+560} {cy+414} L{cx+500} {cy+372} L{cx+560} {cy+330} L{cx+300} {cy+330} Q{cx} {cy+276} {cx-300} {cy+330}Z" fill="{RD}" stroke="{R}" stroke-width="4"/><text x="{cx}" y="{cy+390}" text-anchor="middle" font-family="DejaVu Sans Mono,monospace" font-size="30" fill="{WH}">TEMPLE</text>'
    for (x,y) in [(260,200),(1660,200),(260,860),(1660,860)]: o+=star(x,y,4,10,46,WH)
    return svg(o)
def w5():
    o="";bands=12
    cols=[(0,0,34),(0,0,60),(0,0,90),(0,0,128),(40,0,140),(90,0,120),(140,20,90),(190,40,60),(230,70,50),(255,110,60),(255,170,70),(255,230,100)]
    for i,c in enumerate(cols): o+=f'<rect y="{i*63}" width="{W}" height="{63+1}" fill="{h(c)}"/>'
    o+=stars(70,5,300)+sun(860,720,70)
    r=random.Random(7)
    def ridge(y,amp,col,seed):
        r=random.Random(seed); pts=[(0,H)];x=0;yy=y
        while x<=W+40: yy=min(max(yy+r.uniform(-amp,amp),y-amp*3),y+amp*3); pts.append((x,yy)); x+=r.choice((40,60,80))
        pts.append((W,H)); return f'<polygon points="{" ".join(f"{a},{b:.0f}" for a,b in pts)}" fill="{col}"/>'
    o+=ridge(760,26,h((60,0,100)),11)+ridge(840,22,h((24,0,80)),12)
    # stepped temple on the right hill, silhouette with lit windows
    tx,ty=1340,840; u=24; sil="#00001a"
    o+=ridge(900,14,sil,13)
    o+=f'<rect x="{tx-8*u}" y="{ty-1*u}" width="{16*u}" height="{u}" fill="{sil}"/><rect x="{tx-7*u}" y="{ty-2*u}" width="{14*u}" height="{u}" fill="{sil}"/><rect x="{tx-6*u}" y="{ty-3*u}" width="{12*u}" height="{u}" fill="{sil}"/>'
    for i in range(6): o+=f'<rect x="{tx-5*u+i*2*u}" y="{ty-7*u}" width="{u*.9:.0f}" height="{4*u}" fill="{sil}"/>'
    o+=f'<rect x="{tx-6*u}" y="{ty-8*u}" width="{12*u}" height="{u}" fill="{sil}"/><polygon points="{tx-4*u},{ty-8*u} {tx},{ty-11*u} {tx+4*u},{ty-8*u}" fill="{sil}"/><rect x="{tx-2*u}" y="{ty-6*u}" width="{u*.6:.0f}" height="{2*u}" fill="{Y}"/>'
    o+=f'<path d="M{tx-6*u} {ty} L{tx-12*u} {H} L{tx+12*u} {H} L{tx+6*u} {ty}Z" fill="{sil}"/>'
    return svg(o).replace(f'<rect width="{W}" height="{H}" fill="url(#sky)"/>',"")
def abstract():
    o=stars(60,8)
    for i in range(9):
        y=250+i*60; c=[RD,R,h(VGA["lblue"]),h(VGA["blue"])][i%4]
        o+=f'<path d="M-50 {y} C400 {y-260+i*20} 800 {y+300-i*25} 1300 {y-80} S1800 {y+120} 2000 {y-140}" fill="none" stroke="{c}" stroke-width="{10+i*3}" opacity="{.8-i*.05:.2f}"/>'
    o+=f'<circle cx="1480" cy="300" r="90" fill="{Y}" opacity=".9" filter="url(#b8)"/>'
    return svg(o)
def minimal():
    o=f'<ellipse cx="1480" cy="760" rx="200" ry="26" fill="#000012" opacity=".8" filter="url(#b8)"/><circle cx="1480" cy="640" r="120" fill="url(#halo)"/><circle cx="1480" cy="660" r="96" fill="{Y}"/><circle cx="1448" cy="628" r="34" fill="#fff" opacity=".85" filter="url(#b8)"/>'
    return svg(o)
def professional():
    o=f'<rect y="760" width="{W}" height="320" fill="{h(DEEP)}"/>'
    for i in range(10):
        x=1750-i*i*18-i*60; w=max(18,120-i*10); o+=f'<rect x="{x}" y="{120+i*18}" width="{w}" height="{640-i*30}" fill="{h((20,40,120+i*8))}" opacity=".9"/><rect x="{x}" y="{120+i*18}" width="{w*.18:.0f}" height="{640-i*30}" fill="{h(VGA["lblue"])}" opacity=".5"/>'
    o+=f'<polygon points="0,0 500,0 1100,1080 0,1080" fill="{Y}" opacity=".05"/>'
    return svg(o)
def unique():
    wx,wy=480,150; sc=1.6
    win=(f'<g transform="translate({wx} {wy}) scale({sc})"><rect width="640" height="480" fill="{h(VGA["blue"])}"/><rect width="640" height="16" fill="{Y}"/>'
     f'<text x="8" y="13" font-family="DejaVu Sans Mono,monospace" font-size="13" fill="#000">Temple</text>'
     f'<text x="16" y="60" font-family="DejaVu Sans Mono,monospace" font-size="16" fill="{WH}">Print("Sunshine\\n");</text>'
     f'<text x="16" y="84" font-family="DejaVu Sans Mono,monospace" font-size="16" fill="{Y}">Sunshine</text>'
     f'<text x="16" y="108" font-family="DejaVu Sans Mono,monospace" font-size="16" fill="{h(VGA["lgreen"])}">A temple is a place where the sun is welcome.</text>'
     f'<rect x="288" y="260" width="64" height="10" fill="{LG}"/><rect x="296" y="250" width="48" height="10" fill="{WH}"/><rect x="304" y="240" width="32" height="10" fill="{LG}"/>'
     f'<circle cx="320" cy="214" r="18" fill="{Y}"/><circle cx="320" cy="214" r="9" fill="#fff"/></g>')
    glow=f'<rect x="{wx-30}" y="{wy-30}" width="{640*sc+60}" height="{480*sc+60}" fill="{Y}" opacity=".12" filter="url(#b30)"/><rect x="{wx-4}" y="{wy-4}" width="{640*sc+8}" height="{480*sc+8}" fill="{WH}"/>'
    return svg(stars(70,9)+glow+win)
SCENES=dict(w1=w1,w2=w2,w3=w3,w4=w4,w5=w5,abstract=abstract,minimal=minimal,professional=professional,unique=unique)
def render(name,fn):
    p=f"out/_{name}.svg"; open(p,"w").write(fn())
    for wpx in (1920,3840):
        subprocess.run(["rsvg-convert","-w",str(wpx),"-o",f"out/_{name}-{wpx}.png",p],check=True)
if __name__=="__main__":
    for n in (sys.argv[1:] or SCENES): render(n,SCENES[n])
