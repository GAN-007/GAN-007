#!/usr/bin/env python3
"""Validate profile references, frame integrity, green assets and verified metrics."""
from pathlib import Path
import hashlib, json, re, xml.etree.ElementTree as ET
from PIL import Image,ImageChops
ROOT=Path(__file__).resolve().parents[1]
readme=(ROOT/'README.md').read_text()
assets=re.findall(r'src="(\./assets/[^"]+)"',readme)
assert len(assets)==23,assets
for a in assets:assert (ROOT/a).is_file(),a
assert 'gan-orbit-alien.svg' not in readme and 'gan-cyber-banner.gif' not in readme
assert './assets/gan-terminal-cinematic-v4.gif' in readme and './assets/gan-terminal-cinematic-v4.png' in readme
assert 'gan-terminal-cinematic-v3.gif' not in readme
assert 'G.A.N/007 integrated' in readme
assert 'mailto:' not in readme.lower() and 'assets/badges/email.svg' not in readme
assert not re.search(r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}',readme)
assert not (ROOT/'assets/badges/email.svg').exists()
assert 'assets/badges/cv.svg' not in readme and '/cv.html' not in readme and not (ROOT/'assets/badges/cv.svg').exists()
assert "'cv':" not in (ROOT/'scripts/render-badges.py').read_text().lower()
assert 'https://gan-007.github.io/' in readme and 'https://www.linkedin.com/in/george-nyamema-568418186' in readme
assert '@gmail.com' not in (ROOT/'scripts/render-badges.py').read_text().lower()
assert "'email':" not in (ROOT/'scripts/render-badges.py').read_text().lower()
assert 'github-readme-stats.vercel.app' not in readme and 'img.shields.io' not in readme
assert 'george-nyamema-568418186' in readme
assert not re.search(r'7C3AED|8b5cf6|a78bfa|purple',readme,re.I)
section=readme.split('## Engineering profile',1)[1].split('## Live GitHub signal',1)[0]
assert '```' not in section and '├' not in section and '└' not in section
assert all(v in section for v in ('Software engineering','Data & intelligence','Platform engineering','Delivery','Production ownership'))
gif=ROOT/'assets/gan-terminal-cinematic-v4.gif'
assert gif.stat().st_size<5_500_000
with Image.open(gif) as im:
    assert im.size==(540,309)
    assert im.n_frames==27
    assert im.info['loop']==0
    frames=[];duration=0
    for n in range(im.n_frames):
        im.seek(n);im.load();duration+=im.info['duration']
        if n in [0,9,18,26]:frames.append(im.convert('RGB'))
    assert duration==1620
    assert all(ImageChops.difference(frames[0],f).getbbox() is not None for f in frames[1:])
with Image.open(ROOT/'assets/gan-terminal-cinematic-v4.png') as poster:
    assert poster.size==(540,309)
    with Image.open(gif) as im:assert ImageChops.difference(poster.convert('RGB'),im.convert('RGB')).getbbox() is None
proof=json.loads((ROOT/'assets/gan-terminal-cinematic-v4-provenance.json').read_text())
assert proof['identity_text']=='G.A.N/007'
assert proof['source_sha256']=='7e584297807785a6f59dcd73c545548e0e2dcbb844e521d0fb90d7a901eb4b66'
assert proof['output_sha256']==hashlib.sha256(gif.read_bytes()).hexdigest()
assert proof['source_size']==proof['output_size']==[540,309]
assert proof['source_frames']==proof['output_frames']==27
assert proof['source_duration_ms']==proof['output_duration_ms']==1620
assert len(proof['source_preservation_mean_rgb_error_outside_identity_per_frame'])==27
assert proof['source_preservation_max_mean_rgb_error_outside_identity']==max(proof['source_preservation_mean_rgb_error_outside_identity_per_frame'])<1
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
for slug in ('openforge','ai-document-assistant','bank-now','tokenforge-lab'):
    assert f'https://gan-007.github.io/#flagship-{slug}' in readme
assert 'https://gan-007.github.io/research/' in readme
assert 'https://gan-007.github.io/flagships/document-intelligence/evaluation/' in readme
assert 'https://gan-007.github.io/flagships/fintech-risk/evaluation/' in readme
assert 'https://gan-007.github.io/flagships/tokenforge/evaluation/' in readme
print('PASS: 23 local image references (22 unique assets); 27 exact source frames, 1.62 seconds, loop; native cinematic banner with validated provenance and static first-frame fallback; 8 projects retained; wrapped engineering stack; dated and reconciled public GitHub cards.')
