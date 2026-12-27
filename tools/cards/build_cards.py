import os, pathlib, re, xml.dom.minidom as X
from svgcards import *
from shot import shoot
O=pathlib.Path(R+"/cards"); O.mkdir(exist_ok=True); fs=[]
for k in ["00_card_back"]+sorted(ROLES):
    svg=unique(back() if k.startswith("00") else card(k),k); X.parseString(svg.encode()); p=O/f"{k}.svg"; p.write_text(svg,encoding="utf-8"); fs.append(p)
ids=[i for f in fs for i in re.findall(r' id="([^"]+)"',f.read_text(encoding="utf-8"))]
print(len(fs),"cards, ids unique:",len(ids)==len(set(ids)),"size MB:",round(sum(f.stat().st_size for f in fs)/1e6,1),"live text tags:",sum(f.read_text(encoding='utf-8').count("<text") for f in fs))
shoot([f.as_uri() for f in fs],R+"/roles_source/cards_overview.png",8,290)
