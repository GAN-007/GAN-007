#!/usr/bin/env python3
"""Create local emerald profile badges with no external service dependency."""
from pathlib import Path
from html import escape
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'assets/badges'
CONTACT={
 'portfolio':('PORTFOLIO','gan-007.github.io'),
 'linkedin':('LINKEDIN','George Nyamema'),
 'email':('EMAIL','georgenyamema@gmail.com'),
 'cv':('CV','View / Download'),
}
SKILLS={
 'python':('Python','Expert'),'django':('Django','Production'),
 'fastapi':('FastAPI','APIs'),'react':('React','Frontend'),
 'javascript':('JavaScript','ESNext'),'postgresql':('PostgreSQL','Advanced SQL'),
 'docker':('Docker','Containers'),'kubernetes':('Kubernetes','Orchestration'),
 'aws':('AWS','Cloud'),'gcp':('GCP','Cloud'),
 'pytorch':('PyTorch','ML'),'tensorflow':('TensorFlow','ML'),
 'hugging-face':('Hugging Face','LLMs'),'linux':('Linux','Systems'),
 'github-actions':('GitHub Actions','CI/CD')
}
def badge(name,label,value,contact=False):
    h=30 if contact else 24
    font=12 if contact else 11
    left=max(42,round(len(label)*font*.63)+22); right=max(45,round(len(value)*font*.57)+20)
    w=left+right
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title"><title id="title">{escape(label)} / {escape(value)}</title><rect width="{w}" height="{h}" rx="5" fill="#165c39"/><path d="M5 0H{left}V{h}H5Q0 {h} 0 {h-5}V5Q0 0 5 0" fill="#0a2d1a"/><g font-family="Arial,Helvetica,sans-serif" font-size="{font}" font-weight="700" text-anchor="middle" fill="#e6ffed"><text x="{left/2}" y="{h/2+font*.34:.1f}">{escape(label)}</text><text x="{left+right/2}" y="{h/2+font*.34:.1f}">{escape(value)}</text></g></svg>\n'''
OUT.mkdir(parents=True,exist_ok=True)
for name,(label,value) in CONTACT.items(): (OUT/f"{name}.svg").write_text(badge(name,label,value,True))
for name,(label,value) in SKILLS.items(): (OUT/f"{name}.svg").write_text(badge(name,label,value))
print(f"Rendered {len(CONTACT)+len(SKILLS)} local badges")
