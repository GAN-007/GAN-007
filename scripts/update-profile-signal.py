#!/usr/bin/env python3
"""Update locally hosted profile metrics from the GitHub REST API.

Public repositories only; language distribution is primary-language counts per
non-fork repo, not language byte counts or claims about private work. Refuse to
replace a verified snapshot unless all paginated rows and totals reconcile.
"""
import collections, datetime, html, json, os, pathlib, tempfile
from urllib.request import Request, urlopen

OWNER="GAN-007"
API="https://api.github.com"
ROOT=pathlib.Path(__file__).resolve().parents[1]
ASSETS=ROOT/"assets"
def fetch(path):
    headers={"Accept":"application/vnd.github+json","X-GitHub-Api-Version":"2022-11-28","User-Agent":"GAN-007-profile-signal"}
    token=os.getenv("GH_TOKEN")
    if token:headers["Authorization"]="Bearer "+token
    with urlopen(Request(API+path,headers=headers),timeout=25) as response:
        return json.load(response),response.headers.get("Link","")
def nonnegative(value):
    if type(value) is not int or value<0:raise ValueError("API metric is missing or invalid")
    return value
def retrieve():
    before,_=fetch(f"/users/{OWNER}")
    if before.get("login")!=OWNER:raise ValueError("Unexpected GitHub user")
    total=nonnegative(before.get("public_repos"));followers=nonnegative(before.get("followers"))
    repos=[];seen=set()
    for page in range(1,51):
        rows,links=fetch(f"/users/{OWNER}/repos?per_page=100&page={page}&type=owner&sort=full_name")
        if not isinstance(rows,list):raise ValueError("Repository list is invalid")
        for r in rows:
            if not isinstance(r,dict) or r.get("owner",{}).get("login")!=OWNER or r.get("private") is not False:
                raise ValueError("Non-public repository or unexpected owner in response")
            if type(r.get("id")) is not int or r["id"] in seen or type(r.get("fork")) is not bool:
                raise ValueError("Missing identity, duplicate or invalid repository row")
            seen.add(r["id"]);nonnegative(r.get("stargazers_count"))
            if r.get("language") is not None and not isinstance(r["language"],str):raise ValueError("Invalid language")
            repos.append(r)
        if 'rel="next"' not in links:break
    else:raise ValueError("Pagination limit reached")
    after,_=fetch(f"/users/{OWNER}")
    if total!=len(repos) or after.get("public_repos")!=total:
        raise ValueError("Repository count changed or pagination incomplete; retain prior snapshot")
    own=[r for r in repos if not r["fork"]]
    languages=collections.Counter(r.get("language") for r in own if r.get("language"))
    language_rows=sorted(languages.items(),key=lambda x:(-x[1],x[0].lower()))
    return {
        "source":"https://api.github.com/users/GAN-007",
        "snapshot_utc":datetime.datetime.now(datetime.timezone.utc).date().isoformat(),
        "public_repositories":total,"non_fork_public_repositories":len(own),
        "forked_public_repositories":total-len(own),"followers":followers,
        "stars_non_fork_public_repositories":sum(r["stargazers_count"] for r in own),
        "primary_language_counts":dict(language_rows),
        "repositories_without_primary_language":len(own)-sum(languages.values()),
        "language_scope":"Primary language per non-fork public repository; not lines of code.",
    }
def svg_head(w,h,title,desc):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc"><title id="title">{html.escape(title)}</title><desc id="desc">{html.escape(desc)}</desc><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="18" fill="#061a11" stroke="#266e46" stroke-width="2"/><path d="M24 22H112 M{w-112} 22H{w-24}" stroke="#42cf7f" stroke-width="3" stroke-linecap="round"/><g font-family="Arial,Helvetica,sans-serif">'
def text(x,y,label,size,color="#d8fbe6",weight="400",extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}" {extra}>{html.escape(str(label))}</text>'
def close(s):return s+"</g></svg>\n"
def activity_card(d):
    s=svg_head(640,378,"GAN-007 public GitHub activity snapshot",
        f'{d["public_repositories"]} public repositories, {d["non_fork_public_repositories"]} non-forks, {d["forked_public_repositories"]} forks, {d["followers"]} followers, {d["stars_non_fork_public_repositories"]} stars on non-forks. Snapshot {d["snapshot_utc"]}.')
    s+=text(28,55,"PUBLIC GITHUB SIGNAL",27,"#a3f6c2","700")
    s+=text(612,54,d["snapshot_utc"]+" UTC",18,"#a4c7ae",extra='text-anchor="end"')
    metrics=[("PUBLIC REPOS",d["public_repositories"]),("NON-FORKS",d["non_fork_public_repositories"]),("FORKS",d["forked_public_repositories"]),("FOLLOWERS",d["followers"])]
    for i,(label,value) in enumerate(metrics):
        x=28+(i%2)*296;y=78+(i//2)*124
        s+=f'<rect x="{x}" y="{y}" width="284" height="112" rx="10" fill="#0d2a1a" stroke="#285c3d"/>'
        s+=text(x+17,y+31,label,24,"#a7d5b8","700")+text(x+17,y+92,value,49,"#d5ffe4","700")
    s+=text(28,352,f'{d["stars_non_fork_public_repositories"]} stars on non-fork public repos',21,"#a3f6c2","700")
    s+=text(612,352,"Public REST API",17,"#9ac5a9",extra='text-anchor="end"')
    return close(s)
def language_card(d):
    data=list(d["primary_language_counts"].items());top=data[:6];other=sum(v for _,v in data[6:])
    if other:top.append(("Other languages",other))
    no_language=d["repositories_without_primary_language"]
    if no_language:top.append(("No primary language",no_language))
    h=154+48*len(top)
    s=svg_head(640,h,"Primary languages in non-fork public repositories",
        ", ".join(f"{k}: {v}" for k,v in top)+". "+d["language_scope"])
    s+=text(28,54,"PRIMARY REPOSITORY LANGUAGES",27,"#a3f6c2","700")
    s+=text(28,87,"Non-fork public repositories • not lines of code",22,"#a4c7ae")
    total=max(1,d["non_fork_public_repositories"])
    for i,(k,v) in enumerate(top):
        y=132+48*i; bar=round(v/total*254)
        color="#57d58e" if k!="No primary language" else "#496f57"
        s+=text(28,y+5,k,24,"#d8fbe6","700")
        s+=f'<rect x="310" y="{y-17}" width="254" height="16" rx="5" fill="#153a24"/>'
        if bar:s+=f'<rect x="310" y="{y-17}" width="{bar}" height="16" rx="5" fill="{color}"/>'
        s+=text(612,y+5,v,26,"#a3f6c2","700",extra='text-anchor="end"')
    s+=text(28,h-22,f'{d["non_fork_public_repositories"]} non-fork public repos • {d["snapshot_utc"]} UTC',20,"#9ac5a9")
    return close(s)
def atomic_write(path,content):
    with tempfile.NamedTemporaryFile(mode="w",encoding="utf-8",dir=path.parent,delete=False) as f:
        f.write(content);tmp=pathlib.Path(f.name)
    try:
        tmp.chmod(0o644);tmp.replace(path)
    finally:
        if tmp.exists():tmp.unlink()
if __name__=="__main__":
    d=retrieve()
    # Render all outputs before replacing any previously verified snapshots.
    outputs={"profile-signal.json":json.dumps(d,indent=2,ensure_ascii=False)+"\n",
             "github-activity-green.svg":activity_card(d),
             "github-languages-green.svg":language_card(d)}
    import xml.etree.ElementTree as ET
    for name,content in outputs.items():
        if name.endswith(".svg"):ET.fromstring(content)
    for name,content in outputs.items():atomic_write(ASSETS/name,content)
    print(f'Updated public metrics: {d["public_repositories"]} repos, {d["non_fork_public_repositories"]} non-forks, {d["forked_public_repositories"]} forks, {d["followers"]} followers.')
