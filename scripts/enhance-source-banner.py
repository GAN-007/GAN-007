#!/usr/bin/env python3
"""Composite the user's original 27-frame terminal animation into the profile banner.

Usage: python scripts/enhance-source-banner.py /path/to/original.gif
The original remains in the owner's Library; only finished animation/poster are published.
Pillow only. No downloader, external screenshots or synthetic replacement of source motion.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance
from PIL import ImageChops
import argparse, math, hashlib

W,H=900,414
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"assets"
SOURCE_SHA="7e584297807785a6f59dcd73c545548e0e2dcbb844e521d0fb90d7a901eb4b66"
FONTS=Path("/usr/share/fonts/truetype")
def font(relative,fallback,size):
    f=FONTS/relative
    return ImageFont.truetype(str(f if f.exists() else FONTS/fallback),size)
TITLE=font("artifacts/space-grotesk/SpaceGrotesk_700Bold.ttf","dejavu/DejaVuSans-Bold.ttf",44)
HANDLE=font("artifacts/space-grotesk/SpaceGrotesk_700Bold.ttf","dejavu/DejaVuSans-Bold.ttf",22)
MONO={n:font("artifacts/dm-mono/DMMono_400Regular.ttf","dejavu/DejaVuSansMono.ttf",n) for n in (8,9,10,11,12)}
SUB=font("artifacts/inter/Inter_400Regular.ttf","dejavu/DejaVuSans.ttf",13)
GREEN=(53,231,130); MINT=(202,255,218)
def rgba(c,a): return (*c,int(a))
def txt(d,xy,text,f,fill,anchor=None):d.text(xy,text,font=f,fill=fill,anchor=anchor)
def ease(t):t=max(0,min(1,t));return t*t*(3-2*t)

def prepare(raw):
    # Scale the actual 540:309 image to 900×515, center-cropped to the
    # banner's aspect ratio. Retain the full set of original temporal frames.
    im=ImageOps.fit(raw.convert("RGB"),(W,H),method=Image.Resampling.LANCZOS,centering=(.5,.5))
    # Preserve the real texture and terminal keystrokes; suppress the original
    # full-screen light flare via a smooth luminance shoulder, not a hard cut.
    im=ImageEnhance.Color(im).enhance(.82)
    r,g,b=im.split()
    def shoulder(v,scale):
        return round(2+scale*(v/(v+78))*170)
    im=Image.merge("RGB",(r.point(lambda v:shoulder(v,.69)),g.point(lambda v:shoulder(v,1.18)),b.point(lambda v:shoulder(v,.77))))
    # A lightly green-tinted phosphor base keeps the reference recognizable.
    return im

cards=[
    (14,37,220,116,"01   /   LOCAL BUILD",["$ python -m pytest -q","[OK] fixtures loaded","[OK] regression checks","$ git diff --check","[OK] patch verified"],.055,-22,-11),
    (663,38,222,124,"02   /   DATA QUALITY",["SELECT id, status","FROM audit_events","WHERE verified = true;","[OK] schema validated","[OK] contracts enforced"],.16,22,-11),
    (20,254,230,121,"03   /   SECURITY CONTROLS",["TLS       VERIFIED","RBAC      POLICY OK","AUDIT     EVENT LOGGED","HASH      VERIFIED","LOCAL DEMO / NO TARGET"],.29,-23,15),
    (655,258,229,117,"04   /   SERVICE TELEMETRY",["api       health: OK","worker    queue: READY","storage   status: OK","[OK] metrics sampled","[OK] release staged"],.42,25,15),
]
def panel(im,idx,phase):
    x,y,w,h,title,lines,delay,dx,dy=cards[idx]
    # Open in stages as the original source builds its own windows, then retract.
    show=ease((phase-delay)/.115)*ease((.98-phase)/.12)
    if show<.025:return im
    x+=round(dx*(1-show));y+=round(dy*(1-show))
    lay=Image.new("RGBA",(W,H));d=ImageDraw.Draw(lay)
    # Low-opacity pane keeps original animation visible underneath.
    d.rounded_rectangle((x-2,y+2,x+w+3,y+h+4),radius=4,fill=(0,0,0,int(110*show)))
    d.rounded_rectangle((x,y,x+w,y+h),radius=4,fill=(2,20,11,int(182*show)),outline=rgba(GREEN,130*show),width=1)
    d.rectangle((x+1,y+1,x+w-1,y+18),fill=(5,55,28,int(210*show)))
    txt(d,(x+7,y+5),title,MONO[9],rgba(MINT,245*show))
    for j in range(3):
        q=x+w-20+j*6;d.rectangle((q,y+6,q+3,y+9),fill=rgba(GREEN,show*(230 if j==0 else 85)))
    for i,s in enumerate(lines):
        # Type actual benign local engineering snippets as the terminal opens.
        amount=ease((phase-delay-.06-i*.027)/.085)
        n=round(len(s)*amount)
        if n:
            col=GREEN if s.startswith("[OK]") or "VERIFIED" in s else MINT
            txt(d,(x+8,y+25+i*15),s[:n],MONO[10],rgba(col,show*(210 if i!=int(phase*12)%len(lines) else 255)))
    # A thin vertical active-pane signal rather than flashing tiles.
    if show>.8:d.rectangle((x+w-4,y+22,x+w-2,y+h-5),fill=rgba(GREEN,150*show))
    return Image.alpha_composite(im,lay)

# The center scrim is soft-edged, narrow and translucent; the uploaded animation remains
# visible on all sides and even behind the name. The title never disappears.
def center_scrim():
    mask=Image.new("L",(W,H));d=ImageDraw.Draw(mask)
    d.rounded_rectangle((97,127,W-97,283),radius=20,fill=230)
    mask=mask.filter(ImageFilter.GaussianBlur(18))
    layer=Image.new("RGBA",(W,H),(1,11,6,0));layer.putalpha(mask)
    return layer
SCRIM=center_scrim()

def compose(raw,idx,count):
    phase=idx/count; a=math.tau*phase; im=raw.convert("RGBA")
    # Glitch-like horizontal displacement of short edge-only bands (not screen flashes).
    if idx%14 in (4,5):
        for y,h in ((46+idx%3*6,3),(303+idx%4*5,4)):
            left=im.crop((0,y,350,y+h))
            im.paste(ImageChops.offset(left,9 if idx%2 else -9,0),(0,y))
            right=im.crop((570,y,W,y+h))
            im.paste(ImageChops.offset(right,-11 if idx%2 else 11,0),(570,y))
    d=ImageDraw.Draw(im)
    # Fine scan traces, bounded to top and bottom.
    d.line((13,27,W-13,27),fill=rgba((35,119,65),170))
    d.line((13,H-21,W-13,H-21),fill=rgba((35,119,65),170))
    d.line((13,27,13,H-21),fill=rgba((35,119,65),100))
    d.line((W-13,27,W-13,H-21),fill=rgba((35,119,65),100))
    xp=round(22+(W-44)*(.5+.5*math.sin(a)))
    d.line((xp-15,27,xp+15,27),fill=rgba(GREEN,225),width=2)
    txt(d,(19,13),"GAN-TECH   //   SYSTEM WORKSPACE",MONO[10],MINT)
    txt(d,(W-19,13),"SOURCE MOTION  /  ENGINEERING DEMO",MONO[9],MINT,anchor="ra")
    for j in range(4):im=panel(im,j,phase)
    im=Image.alpha_composite(im,SCRIM);d=ImageDraw.Draw(im)
    dy=round(3*math.sin(a));cx=W//2
    d.rounded_rectangle((cx-73,126+dy,cx+73,155+dy),radius=4,fill=(2,32,14,232),outline=(58,226,130,210),width=1)
    txt(d,(cx,140+dy),"GAN-007",HANDLE,MINT,anchor="mm")
    # Slight phosphor shadow, high contrast, non-flashing central identity.
    glow=Image.new("RGBA",(W,H));g=ImageDraw.Draw(glow)
    txt(g,(cx,181+dy),"GEORGE ALFRED NYAMEMA",TITLE,rgba(GREEN,145),anchor="mm")
    im=Image.alpha_composite(im,glow.filter(ImageFilter.GaussianBlur(5)));d=ImageDraw.Draw(im)
    txt(d,(cx,180+dy),"GEORGE ALFRED NYAMEMA",TITLE,(229,255,237,255),anchor="mm")
    txt(d,(cx,219+dy),"SOFTWARE ENGINEERING   /   DATA & AI   /   CYBERSECURITY",SUB,(188,249,204,255),anchor="mm")
    d.line((cx-148,242+dy,cx+148,242+dy),fill=(37,118,73,230))
    prog=round(cx-143+286*(.5+.5*math.sin(a)))
    d.line((prog-9,242+dy,prog+9,242+dy),fill=GREEN,width=2)
    txt(d,(cx,259+dy),"BUILD  /  VALIDATE  /  SECURE  /  DEPLOY",MONO[11],MINT,anchor="mm")
    # Rotating status line retains natural movement without claiming real security events.
    txt(d,(22,H-14),"LOCAL ENGINEERING  /  ILLUSTRATIVE TELEMETRY",MONO[9],MINT)
    txt(d,(W-21,H-14),"GAN-007  //  CONTROL PLANE",MONO[9],MINT,anchor="ra")
    return im.convert("RGB")

def main():
    parser=argparse.ArgumentParser();parser.add_argument("source",type=Path);args=parser.parse_args()
    sha=hashlib.sha256(args.source.read_bytes()).hexdigest()
    if sha!=SOURCE_SHA:raise SystemExit("Expected the exact user-provided animation (SHA-256 mismatch).")
    source=Image.open(args.source)
    assert source.format=="GIF" and source.size==(540,309) and source.n_frames==27
    bases=[]; durations=[]
    for i in range(source.n_frames):
        source.seek(i);bases.append(prepare(source.copy()));durations.append(source.info["duration"])
    assert sum(durations)==1620
    # Play the entire source in order, then reverse it for a graceful retraction.
    # Every uploaded frame is retained in the forward sequence; the reverse
    # samples every other frame to keep mobile download size reasonable.
    order=list(range(27))+list(range(25,0,-2))
    frames=[compose(bases[j],i,len(order)) for i,j in enumerate(order)]
    # Poster from actual mid-sequence, not a new synthetic banner.
    frames[20].save(OUT/"gan-cyber-banner.png",optimize=True)
    # Shared palette and no dithering preserve text, control file size, and avoid
    # palette flashes. The uploaded grain is already part of the source.
    mosaic=Image.new("RGB",(W,H*4))
    for k,j in enumerate((0,8,17,26)):mosaic.paste(frames[j],(0,k*H))
    palette=mosaic.quantize(colors=32,method=Image.Quantize.MEDIANCUT)
    sequence=[f.resize((780,359),Image.Resampling.LANCZOS).quantize(palette=palette,dither=Image.Dither.NONE) for f in frames]
    sequence[0].save(OUT/"gan-cyber-banner.gif",save_all=True,append_images=sequence[1:],duration=[120]*27+[150]*13,loop=0,optimize=True,disposal=1)
    print(f"exact source {sha}; {len(bases)} frames, {sum(durations)}ms source; {len(sequence)} composited frames, 5190ms GIF")
if __name__=="__main__": main()
