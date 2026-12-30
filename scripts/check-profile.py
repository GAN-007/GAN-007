#!/usr/bin/env python3
"""Validate profile assets, motion/loop metadata, safe content and README references."""
from pathlib import Path
import re, xml.etree.ElementTree as ET
from PIL import Image, ImageChops
ROOT=Path(__file__).resolve().parents[1]
readme=(ROOT/'README.md').read_text()
assets=re.findall(r'src="(\./assets/[^"]+)"',readme)
assert len(assets)==3,assets
for a in assets:assert (ROOT/a).is_file(),a
assert 'gan-orbit-alien.svg' not in readme
assert 'george-nyamema-568418186' in readme
assert not re.search(r'7C3AED|8b5cf6|a78bfa|purple',readme,re.I)
gif=ROOT/'assets/gan-cyber-banner.gif'
assert gif.stat().st_size<4_000_000
with Image.open(gif) as im:
    assert im.size==(1080,408)
    assert im.n_frames==84
    assert im.info['loop']==0
    frames=[]; duration=0
    for n in range(im.n_frames):
        im.seek(n); im.load(); duration+=im.info['duration']
        if n in [0,21,42,63]:frames.append(im.convert('RGB'))
    assert duration==6720
    assert all(ImageChops.difference(frames[0],f).getbbox() is not None for f in frames[1:])
with Image.open(ROOT/'assets/gan-cyber-banner.png') as im:assert im.size==(1080,408)
for p in (ROOT/'assets/stack-cloud-green.svg',ROOT/'assets/engineering-signal-green.svg'):
    ET.parse(p)
    s=p.read_text()
    assert not re.search(r'7c3aed|8b5cf6|a78bfa|4c1d95|120b2c|818cf8',s,re.I)
assert len(re.findall(r'<td width="50%"',readme))==8
assert 'Explore more:' in readme
print('PASS: 3 local assets, 84 decoded frames; 6.72 s infinite loop with distinct motion; green palette; 8 featured projects retained; corrected contact link.')
