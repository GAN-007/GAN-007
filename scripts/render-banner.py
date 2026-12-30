#!/usr/bin/env python3
"""Render the GAN-007 silent, GitHub-compatible motion banner.

Original fictional interface graphics inspired by green phosphor terminals.
All log entries are illustrative engineering/defensive-security demo data.
Requires Pillow. No downloads, private source images or network calls.
"""
from pathlib import Path
import math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W,H=1080,408
FPS,COUNT=12.5,84
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"assets"
FONTS=Path("/usr/share/fonts/truetype")
def font(relative, fallback, size):
    f=FONTS/relative
    return ImageFont.truetype(str(f if f.exists() else FONTS/fallback),size)
mono=lambda n:font("artifacts/dm-mono/DMMono_400Regular.ttf","dejavu/DejaVuSansMono.ttf",n)
bold=lambda n:font("artifacts/space-grotesk/SpaceGrotesk_700Bold.ttf","dejavu/DejaVuSans-Bold.ttf",n)
reg=lambda n:font("artifacts/inter/Inter_400Regular.ttf","dejavu/DejaVuSans.ttf",n)
F={n:mono(n) for n in [8,9,10,11,12,13,14,15]}
TITLE=bold(50)
SUB=reg(17)
HANDLE=bold(26)
GREEN=(71,241,153)
MINT=(194,255,219)
SOFT=(100,191,143)
DIM=(47,116,78)
BORDER=(28,107,66)
DARK=(3,18,11)

def rgba(rgb,a): return (*rgb,int(a))
def txt(d,xy,s,f,fill,anchor=None):d.text(xy,s,font=f,fill=fill,anchor=anchor)
def gauss(x,y,cx,cy,sx,sy): return math.exp(-((x-cx)/sx)**2-((y-cy)/sy)**2)

# Dim terminal phosphor and warm emerald lighting, unobtrusive fine texture.
bg=Image.new("RGB",(W,H)); p=bg.load(); rnd=random.Random(170)
for y in range(H):
    for x in range(W):
        v=gauss(x,y,540,190,470,215)
        w=gauss(x,y,55,345,250,165)+gauss(x,y,1030,55,210,130)
        grain=rnd.choice([-1,0,0,0,1,2])
        p[x,y]=(max(0,3+int(4*v)+grain),max(0,7+int(17*v+11*w)+grain),max(0,6+int(8*v+7*w)+grain))
d=ImageDraw.Draw(bg)
for x in range(0,W,27): d.line((x,28,x,H-30),fill=(10,34,22))
for y in range(28,H-25,18): d.line((0,y,W,y),fill=(10,34,22))
# Architectural perspective grid at foot.
for sx in range(-480,1560,120):d.line((540+(sx-540)*.24,302,sx,H),fill=(12,48,27))
for y in (320,337,361,390):d.line((0,y,W,y),fill=(11,45,27))

# Each card depicts a locally generated safe engineering/defensive-security visualization.
panels=[
 (22,46,250,126,"01 / BUILD TERMINAL","terminal"),
 (33,186,235,155,"02 / DATA PIPELINE","pipeline"),
 (817,46,241,135,"03 / SECURITY MONITOR","security"),
 (833,191,222,151,"04 / SERVICE TOPOLOGY","network"),
 (304,22,471,63,"CONTROL PLANE  /  ENGINEERING WORKSPACE","telemetry"),
 (308,326,463,52,"05 / VALIDATION & DEPLOYMENT","deploy"),
]

def smooth(t):return t*t*(3-2*t)
def lines(d,x,y,data,amount,width,color=SOFT,spacing=13):
    for j,s in enumerate(data):
        a=max(0,min(1,amount-j*.14))
        if a<=0:continue
        # Writing and scrolling are confined to the individual interface.
        chars=max(1,min(len(s),int(a*len(s))))
        txt(d,(x,y+j*spacing),s[:chars],F[10],color)
def trace(d,pts,color,width=1):d.line(pts,fill=color,width=width,joint="curve")
def panel(im,idx,phase):
    x,y,w,h,label,kind=panels[idx]
    # Overlapping pane stage entrances, then suspended glass panels.
    age=(phase*1.0-idx*.047)%1
    intro=smooth(min(1,age/.12))
    shift=round((1-intro)*19)
    y+=shift+round(1.4*math.sin(2*math.pi*phase+idx*.7))
    # Keep each panel present throughout; dark outline and subtle luminous shadow.
    opacity=.72+.28*intro
    box=(x,y,x+w,y+h)
    u=Image.new("RGBA",(W,H))
    q=ImageDraw.Draw(u)
    q.rounded_rectangle((x-2,y+3,x+w+3,y+h+5),radius=6,fill=(0,0,0,150))
    q.rounded_rectangle(box,radius=6,fill=rgba((2,16,10),229*opacity),outline=rgba(BORDER,255*opacity),width=1)
    q.rectangle((x+1,y+8,x+w-1,y+25),fill=rgba((8,45,26),225*opacity))
    q.line((x+1,y+25,x+w-1,y+25),fill=rgba(BORDER,180*opacity))
    txt(q,(x+9,y+12),label,F[10],rgba(MINT,220*opacity))
    for j in range(3):q.ellipse((x+w-28+j*7,y+15,x+w-24+j*7,y+19),fill=rgba(GREEN if j==0 else DIM,200*opacity))
    x0,y0=x+10,y+34
    pulse=(math.sin(phase*math.tau+idx)+1)/2
    if kind=="terminal":
        data=["$ python -m pytest -q","[OK] integration checks","$ git diff --check","[OK] clean patch","$ python -m build","[OK] artifact staged"]
        # All commands concern local testing/build, no offensive operations.
        for j,s in enumerate(data):
            color=GREEN if s.startswith("[OK]") else SOFT
            txt(q,(x0,y0+j*13),s,F[10],rgba(color,180+45*(j==int(phase*6)%6)))
        cy=y0+min(5,int(phase*6))*13
        q.rectangle((x+w-18,cy+1,x+w-13,cy+10),fill=rgba(GREEN,130+int(80*pulse)))
    elif kind=="pipeline":
        labels=["ingest","validate","transform","publish"]; colors=[SOFT,GREEN,SOFT,SOFT]
        for j,(s,c) in enumerate(zip(labels,colors)):
            yy=y0+j*19
            q.ellipse((x0,yy+2,x0+6,yy+8),fill=rgba(c,255 if int(phase*4)==j else 145))
            if j<3:q.line((x0+3,yy+10,x0+3,yy+20),fill=rgba(DIM,220))
            txt(q,(x0+14,yy),s,F[11],rgba(SOFT,229))
            xbar=x0+91; q.rectangle((xbar,yy+4,x+w-12,yy+8),fill=rgba((16,57,35),220))
            a=.48+.36*(math.sin(phase*math.tau+2*j)+1)/2
            q.rectangle((xbar,yy+4,xbar+int((x+w-12-xbar)*a),yy+8),fill=rgba(GREEN,160))
        txt(q,(x0,y+h-21),"schema / contracts / quality",F[9],rgba(DIM,255))
    elif kind=="security":
        data=[("TLS","VERIFIED"),("RBAC","POLICY OK"),("audit","LOGGED"),("integrity","PASS")]
        for j,(k,v) in enumerate(data):
            yv=y0+j*18
            txt(q,(x0,yv),k.upper(),F[10],rgba(SOFT,230))
            txt(q,(x+w-11,yv),v,F[10],rgba(GREEN,230),anchor="ra")
            q.line((x0,yv+13,x+w-11,yv+13),fill=rgba(DIM,130))
        txt(q,(x0,y+h-19),"DEFENSIVE CONTROL DEMO",F[9],rgba(DIM,255))
    elif kind=="network":
        nodes=[(x+34,y+68),(x+109,y+51),(x+187,y+64),(x+109,y+100),(x+42,y+118),(x+178,y+120)]
        edges=[(0,1),(1,2),(0,3),(1,3),(2,3),(3,4),(3,5),(4,5)]
        for a,b in edges:
            q.line((*nodes[a],*nodes[b]),fill=rgba(DIM,210),width=1)
            k=(phase+(.14*a))%1
            xx=nodes[a][0]+(nodes[b][0]-nodes[a][0])*k
            yy=nodes[a][1]+(nodes[b][1]-nodes[a][1])*k
            q.ellipse((xx-2,yy-2,xx+2,yy+2),fill=rgba(GREEN,220))
        for i,(xx,yy) in enumerate(nodes):
            q.ellipse((xx-5,yy-5,xx+5,yy+5),fill=rgba((5,45,23),255),outline=rgba(GREEN,220),width=1)
            q.ellipse((xx-1,yy-1,xx+1,yy+1),fill=rgba(MINT,255))
        txt(q,(x0,y+h-17),"API / WORKERS / DATA STORE",F[9],rgba(DIM,255))
    elif kind=="telemetry":
        txt(q,(x0,y0+1),"EVENT STREAM",F[10],rgba(SOFT,240))
        for i in range(5):
            bx=x0+105+i*68
            q.rectangle((bx,y0,bx+64,y0+19),fill=rgba((7,33,19),220))
            pts=[(bx+3+j*5,y0+10+int(5*math.sin(j*.9+i+phase*math.tau))) for j in range(12)]
            q.line(pts,fill=rgba(GREEN,200),width=1)
    elif kind=="deploy":
        # Each label fits even on the narrow panel.
        for i,s in enumerate(["BUILD","TEST","REVIEW","DEPLOY"]):
            bx=x+12+i*112; a=(int(phase*4)==i)
            q.ellipse((bx,y0+3,bx+6,y0+9),fill=rgba(MINT if a else GREEN,220 if a else 120))
            txt(q,(bx+12,y0+1),s,F[10],rgba(SOFT,240))
    return Image.alpha_composite(im,u)

def make_frame(i):
    phase=i/COUNT; a=phase*math.tau
    im=bg.convert("RGBA")
    # Thin moving trace and scan-like reflections: no flicker, no falling glyphs.
    u=Image.new("RGBA",(W,H)); d=ImageDraw.Draw(u)
    x=round(28+(W-56)*(.5+.5*math.sin(a)))
    for k in range(-7,8):
        for yy in (20,388):
            d.line((x+k,yy-2,x+k,yy+2),fill=rgba(GREEN,max(0,155-15*abs(k))))
    d.line((20,20,1060,20),fill=rgba(DIM,160))
    d.line((20,388,1060,388),fill=rgba(DIM,160))
    for xx in (20,1060):
        d.line((xx,20,xx,388),fill=rgba(DIM,140))
    for j in range(6):
        xx=278+j*104
        d.line((xx,105,xx,305),fill=rgba(DIM,55))
    im=Image.alpha_composite(im,u)
    for idx in range(len(panels)): im=panel(im,idx,phase)
    # Center stage dark gradient preserves high contrast over console windows.
    fade=Image.new("RGBA",(W,H)); fp=fade.load()
    for y in range(87,319):
        ay=min(1,(y-87)/25,(319-y)/25)
        for x in range(100,W-100):
            ax=min(1,(x-100)/105,(W-100-x)/105)
            fp[x,y]=(2,12,8,max(0,int(233*ax*ay)))
    im=Image.alpha_composite(im,fade)
    d=ImageDraw.Draw(im)
    dy=round(4*math.sin(a)); cx=W//2
    # Strong small identity pill with no purple.
    d.rounded_rectangle((cx-93,99+dy,cx+93,130+dy),radius=5,fill=rgba((8,43,24),255),outline=rgba(GREEN,165))
    txt(d,(cx,114+dy),"GAN-007",HANDLE,rgba(MINT,255),anchor="mm")
    # Title remains readable at every frame; soft bloom only, never strobing.
    glow=Image.new("RGBA",(W,H)); gd=ImageDraw.Draw(glow)
    txt(gd,(cx,182+dy),"GEORGE ALFRED NYAMEMA",TITLE,rgba(GREEN,168),anchor="mm")
    glow=glow.filter(ImageFilter.GaussianBlur(7))
    im=Image.alpha_composite(im,glow); d=ImageDraw.Draw(im)
    txt(d,(cx,180+dy),"GEORGE ALFRED NYAMEMA",TITLE,(222,253,231,255),anchor="mm")
    # Subtitle retains the user's engineering, security and data focus.
    txt(d,(cx,225+dy),"SOFTWARE ENGINEERING   /   DATA & AI   /   CYBERSECURITY",SUB,(148,235,187,255),anchor="mm")
    d.line((cx-181,252+dy,cx+181,252+dy),fill=rgba(DIM,222))
    wave=int(cx-177+(354*(.5+.5*math.sin(a))))
    d.line((wave-15,252+dy,wave+15,252+dy),fill=rgba(GREEN,235),width=2)
    txt(d,(cx,274+dy),"BUILD  /  VALIDATE  /  SECURE  /  DEPLOY",F[13],rgba(SOFT,255),anchor="mm")
    txt(d,(20,400),"GAN-TECH  /  ENGINEERING SYSTEMS",F[10],rgba(SOFT,255),anchor="ls")
    txt(d,(1061,400),"ILLUSTRATIVE CONTROL INTERFACE",F[9],rgba(DIM,255),anchor="rs")
    # Sparse scanlines, very low strength, typography unaffected.
    return im.convert("RGB")

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    frames=[make_frame(i) for i in range(COUNT)]
    poster=frames[0]
    poster.save(OUT/"gan-cyber-banner.png",optimize=True)
    # Use a single color palette to eliminate palette flickering and reduce size.
    contact=Image.new("RGB",(W,H*4))
    for j,frame in enumerate(frames[::COUNT//4][:4]):contact.paste(frame,(0,j*H))
    palette=contact.quantize(colors=96,method=Image.Quantize.MEDIANCUT)
    seq=[f.quantize(palette=palette,dither=Image.Dither.NONE) for f in frames]
    seq[0].save(OUT/"gan-cyber-banner.gif",save_all=True,append_images=seq[1:],duration=round(1000/FPS),loop=0,optimize=True,disposal=1)
    # Optional video master, outside the repo, can be created using ffmpeg from the GIF.

if __name__=="__main__":main()
