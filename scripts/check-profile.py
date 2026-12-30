#!/usr/bin/env python3
"""Validate profile references, frame integrity, green assets and verified metrics."""
from pathlib import Path
import hashlib, json, re, xml.etree.ElementTree as ET
from PIL import Image,ImageChops
ROOT=Path(__file__).resolve().parents[1]
readme=(ROOT/'README.md').read_text()
assets=re.findall(r'src="(\./assets/[^"]+)"',readme)
assert len(assets)==25,assets
for a in assets:assert (ROOT/a).is_file(),a
assert 'gan-orbit-alien.svg' not in readme
assert 'github-readme-stats.vercel.app' not in readme and 'img.shields.io' not in readme
assert 'george-nyamema-568418186' in readme
assert not re.search(r'7C3AED|8b5cf6|a78bfa|purple',readme,re.I)
section=readme.split('## Engineering profile',1)[1].split('## Live GitHub signal',1)[0]
assert '```' not in section and '├' not in section and '└' not in section
assert all(v in section for v in ('Software engineering','Data & intelligence','Platform engineering','Delivery','Production ownership'))
gif=ROOT/'assets/gan-cyber-banner.gif'
assert gif.stat().st_size<5_500_000
with Image.open(gif) as im:
    assert im.size==(780,359)
    assert im.n_frames==40
    assert im.info['loop']==0
    frames=[];duration=0
    for n in range(im.n_frames):
        im.seek(n);im.load();duration+=im.info['duration']
        if n in [0,13,26,39]:frames.append(im.convert('RGB'))
    assert duration==5190
    assert all(ImageChops.difference(frames[0],f).getbbox() is not None for f in frames[1:])
with Image.open(ROOT/'assets/gan-cyber-banner.png') as im:assert im.size==(900,414)
for p in (ROOT/'assets/stack-cloud-green.svg',ROOT/'assets/engineering-signal-green.svg',ROOT/'assets/github-activity-green.svg',ROOT/'assets/github-languages-green.svg'):
    ET.parse(p)
    assert not re.search(r'7c3aed|8b5cf6|a78bfa|4c1d95|120b2c|818cf8',p.read_text(),re.I)
for p in (ROOT/'assets/badges').glob('*.svg'):ET.parse(p)
d=json.loads((ROOT/'assets/profile-signal.json').read_text())
assert d['public_repositories']==d['non_fork_public_repositories']+d['forked_public_repositories']
assert d['non_fork_public_repositories']==sum(d['primary_language_counts'].values())+d['repositories_without_primary_language']
assert d['source']=='https://api.github.com/users/GAN-007'
assert d['snapshot_utc'] in (ROOT/'assets/github-activity-green.svg').read_text()
assert d['snapshot_utc'] in (ROOT/'assets/github-languages-green.svg').read_text()
assert len(re.findall(r'<td width="50%"',readme))==8
assert 'Explore more:' in readme
print('PASS: 25 local image references (24 unique assets); 40 frames, 5.19 seconds, loop; source-based enhanced banner; 8 projects retained; wrapped engineering stack; dated and reconciled public GitHub cards.')
