#!/usr/bin/env python3
"""Brand the owner's exact source footage, with no synthetic dashboard.
Usage: python scripts/render-terminal-cinematic-v3.py /path/to/original.gif
Keep native geometry, original frame order/timing and local color palette.
Only two phosphor-like identity lines and their localized shadow are added.
"""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops,ImageStat
import argparse,hashlib,json,math,random
ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/'assets'
SOURCE_SHA='7e584297807785a6f59dcd73c545548e0e2dcbb844e521d0fb90d7a901eb4b66'
W,H=540,309
FONTDIR=Path('/usr/share/fonts/truetype')
FONT=FONTDIR/'artifacts/dm-mono/DMMono_400Regular.ttf'
if not FONT.exists():FONT=FONTDIR/'dejavu/DejaVuSansMono.ttf'
TITLE=ImageFont.truetype(str(FONT),20)
HANDLE=ImageFont.truetype(str(FONT),10)
REGION=(128,119,412,181)
def texture(mask,seed,level):
    p=mask.load();rng=random.Random(seed)
    for y in range(REGION[1],REGION[3]):
        for x in range(REGION[0],REGION[2]):
            a=p[x,y]
            if a:p[x,y]=round(a*level*(.84 if y%3==0 else 1.)*(.87+.13*rng.random()))
    return mask
def compose(raw,i):
    # Actual image beneath stays native: no crop, scale, grading or noise filter.
    canvas=raw.convert('RGB')
    hi=Image.new('L',(W,H));line=Image.new('L',(W,H))
    d=ImageDraw.Draw(hi);h=ImageDraw.Draw(line)
    dx=1 if i in (8,16,21) else 0
    dy=-1 if i in (5,13,24) else 0
    cx=W//2+dx
    h.text((cx,131+dy),'GAN-007  /  WHOAMI',fill=230,font=HANDLE,anchor='mm')
    d.text((cx,154+dy),'GEORGE ALFRED NYAMEMA',fill=250,font=TITLE,anchor='mm')
    right=cx+round(TITLE.getlength('GEORGE ALFRED NYAMEMA')/2)+6
    if i%10<7:d.rectangle((right,147+dy,right+6,161+dy),fill=170)
    combined=ImageChops.lighter(hi,line)
    shadow=combined.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(.8)).point(lambda p:round(p*.8))
    canvas=Image.composite(Image.new('RGB',(W,H),(9,15,8)),canvas,shadow)
    bloom=hi.filter(ImageFilter.GaussianBlur(1.45)).point(lambda p:round(p*.15))
    canvas=Image.composite(Image.new('RGB',(W,H),(40,116,52)),canvas,bloom)
    lum=ImageStat.Stat(raw.convert('L').crop(REGION)).mean[0]
    color=(208,201,157) if lum<90 else (186,186,135)
    canvas=Image.composite(Image.new('RGB',(W,H),color),canvas,texture(hi,100+i,.91+.025*math.sin(i*.9)))
    canvas=Image.composite(Image.new('RGB',(W,H),(77,180,88)),canvas,texture(line,200+i,.96))
    return canvas
def main():
    parser=argparse.ArgumentParser();parser.add_argument('source',type=Path);args=parser.parse_args()
    sha=hashlib.sha256(args.source.read_bytes()).hexdigest()
    if sha!=SOURCE_SHA:raise SystemExit('Source SHA-256 mismatch.')
    src=Image.open(args.source)
    assert src.format=='GIF' and src.size==(W,H) and src.n_frames==27
    original=[];frames=[];duration=[]
    for i in range(src.n_frames):
        src.seek(i);raw=src.convert('RGB').copy();original.append(raw)
        duration.append(src.info['duration'])
        q=raw.quantize(colors=256,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE)
        frames.append(compose(raw,i).quantize(palette=q,dither=Image.Dither.NONE))
    assert duration==[60]*27
    out=ASSETS/'gan-terminal-cinematic-v3.gif'
    frames[0].save(out,save_all=True,append_images=frames[1:],duration=duration,loop=0,disposal=1,optimize=False,include_color_table=True)
    checks=[]
    with Image.open(out) as gif:
        assert gif.n_frames==27 and gif.size==(W,H)
        gif.seek(0);gif.convert('RGB').save(ASSETS/'gan-terminal-cinematic-v3.png',optimize=True)
        outside=[(0,0,W,REGION[1]),(0,REGION[3],W,H),(0,REGION[1],REGION[0],REGION[3]),(REGION[2],REGION[1],W,REGION[3])]
        for i,raw in enumerate(original):
            gif.seek(i);diff=ImageChops.difference(raw,gif.convert('RGB'));area=0;total=0
            for box in outside:
                c=diff.crop(box);n=c.width*c.height;area+=n
                total+=sum(ImageStat.Stat(c).mean)/3*n
            mae=total/area;checks.append(round(mae,4))
            assert mae<2.2,f'Outside identity color drift frame {i}: {mae}'
    data={'source_sha256':sha,'source_size':[W,H],'source_frames':27,'source_duration_ms':1620,'output_size':[W,H],'output_frames':27,'output_duration_ms':1620,'identity_region':list(REGION),'source_preservation_mean_rgb_error_outside_identity_per_frame':checks,'source_preservation_max_mean_rgb_error_outside_identity':max(checks),'output_sha256':hashlib.sha256(out.read_bytes()).hexdigest()}
    (ASSETS/'gan-terminal-cinematic-v3-provenance.json').write_text(json.dumps(data,indent=2)+'\n')
    print(json.dumps(data))
if __name__=='__main__':main()
