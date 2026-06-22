import re, base64, io, os
from PIL import Image

ASSET_ROOT="."
SWAP={"assets/_shared/pipeline-overview.mp4":"assets/_shared/pipeline-overview-lite.mp4"}
# left as external relative refs (NOT base64-embedded) — big HQ media shipped alongside in the folder/zip
SKIP_EMBED={"assets/buildings/buildings-video.mp4"}
MIME={".png":"image/png",".gif":"image/gif",".jpg":"image/jpeg",".jpeg":"image/jpeg",".mp4":"video/mp4",".json":"application/json"}

# (content src, output file, page-key, <title>)
PAGES=[
  ("_src/pages/index.src.html",                                 "index.html",                              "home",    "EMTD World-Map Animation Docs"),
  ("_src/pages/runpod.src.html",                                "runpod.html",                             "runpod",  "RunPod Setup · EMTD Pipeline Docs"),
  ("_src/pages/comfyui.src.html",                               "comfyui.html",                            "comfyui", "ComfyUI & API Key · EMTD Pipeline Docs"),
  ("_src/pages/world-map.src.html",                             "world-map.html",                          "worldmap","World Map Animation · EMTD Pipeline Docs"),
  ("_src/pages/character-multiple-angles-walking.src.html",     "character-multiple-angles-walking.html",  "walking", "World-Map Walking Pipeline · EMTD Pipeline Docs"),
  ("_src/pages/buildings.src.html",                             "buildings.html",                          "buildings","Buildings Pipeline · EMTD Pipeline Docs"),
  ("_src/pages/buildings-t2i.src.html",                         "buildings-t2i.html",                      "buildingst2i","Buildings T2I (Generate) · EMTD Pipeline Docs"),
  ("_src/pages/buildings-i2i.src.html",                         "buildings-i2i.html",                      "buildingsi2i","Buildings I2I (Refine) · EMTD Pipeline Docs"),
  ("_src/pages/character-views.src.html",                       "character-views.html",                    "charviews","Character Views · EMTD Pipeline Docs"),
  ("_src/pages/character-front-view.src.html",                  "character-front-view.html",               "frontview","Front View · EMTD Pipeline Docs"),
  ("_src/pages/character-multiple-angles.src.html",             "character-multiple-angles.html",          "multiangle","Multiple Angles · EMTD Pipeline Docs"),
]

HEAD=open("_src/partials/head.html",encoding="utf-8").read()
FOOT=open("_src/partials/foot.html",encoding="utf-8").read()

# cache embedded asset URIs so shared assets are only processed once
_cache={}
def embed(p):
    if p in _cache: return _cache[p]
    real=SWAP.get(p,p)
    raw=open(os.path.join(ASSET_ROOT,real),"rb").read()
    ext=os.path.splitext(real)[1].lower()
    mime=MIME[ext]; data=raw
    if ext==".png":
        im=Image.open(io.BytesIO(raw))
        has_alpha = im.mode in ("RGBA","LA") or (im.mode=="P" and "transparency" in im.info)
        w,h=im.size; m=max(w,h)
        if m>1280:
            s=1280/m; im=im.resize((round(w*s),round(h*s)), Image.LANCZOS)
        buf=io.BytesIO()
        if has_alpha:
            im=im.convert("RGBA"); im.save(buf,"PNG",optimize=True); mime="image/png"
        else:
            im=im.convert("RGB"); im.save(buf,"JPEG",quality=84,optimize=True); mime="image/jpeg"
        cand=buf.getvalue()
        if len(cand)<len(raw): data=cand
    uri=f"data:{mime};base64,{base64.b64encode(data).decode()}"
    _cache[p]=(uri,len(raw),len(data))
    return _cache[p]

for srcf,out,key,title in PAGES:
    content=open(srcf,encoding="utf-8").read()
    html=HEAD.replace("{{TITLE}}",title).replace("{{PAGE}}",key)+content+FOOT
    paths=set(re.findall(r'(?:src|poster|href)="(assets/[^"]+)"', html))
    rb=ab=ext=0
    for p in sorted(paths):
        if p in SKIP_EMBED: ext+=1; continue   # leave as external relative ref
        uri,r,a=embed(p); rb+=r; ab+=a
        html=html.replace(f'"{p}"', f'"{uri}"')
    open(out,"w",encoding="utf-8").write(html)
    left=len(re.findall(r'(?:src|poster|href)="assets/', html))-ext
    print(f"{out:46s} {os.path.getsize(out)/1e6:6.1f}MB  assets {len(paths):2d}  raw {rb/1e6:4.1f}->{ab/1e6:4.1f}MB  refs-left {left}  external {ext}")
