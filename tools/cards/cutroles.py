import glob, os, numpy as np, cv2
from PIL import Image, ImageDraw
from key import cutout
from roles import ROLES, key_of
R=str(__import__("pathlib").Path(__file__).resolve().parents[2]).replace("\\", "/"); S=R+"/roles_source/"; OUT=R+"/roles"; os.makedirs(OUT,exist_ok=True)
KEEP={"pair_20_21":(805,330,920,605),"pair_02_03":(885,360,985,416),"pair_08_26":(615,355,750,570)}  # real green objects
done=[]
for f in sorted(x for x in glob.glob(S+"*.jpeg") if "card_back" not in x):
    n=os.path.basename(f)[:-5]; c,_=cutout(Image.open(f),KEEP.get(n)); a=np.asarray(c).copy(); W=a.shape[1]
    if n.startswith("pair_"):
        k,lab,st,ce=cv2.connectedComponentsWithStats((a[...,3]>8).astype(np.uint8),connectivity=8)
        left=np.zeros(k,bool); span=[]
        for i in range(1,k):
            left[i]=ce[i][0]<W/2
            if st[i,0]<W*.42 and st[i,0]+st[i,2]>W*.58: span.append(i)
        if span: print("  touching characters in", n)
        parts=[(key_of(x),np.where(((lab>0)&(left[lab]==want))[...,None],a,0)) for x,want in zip(n.split("_")[1:],(True,False))]
    else: parts=[(n,a)]
    for name,p in parts:
        ys,xs=np.where(p[...,3]>8); x0,x1,y0,y1=max(xs.min()-6,0),min(xs.max()+7,W),max(ys.min()-6,0),p.shape[0]
        im=Image.fromarray(p[y0:y1,x0:x1].astype(np.uint8),"RGBA"); d=f"{OUT}/{name}.png"
        im.save(d); side="" if (xs.min()>1 and xs.max()<W-2 and ys.min()>1) else "  TOUCHES EDGE"
        done.append((name,im)); print(name,im.size,ROLES[name][0],side)
done.sort(); print(len(done),"characters")
cw,ch=300,400; o=Image.new("RGB",(cw*8,ch*-(-len(done)//8)),"white")
cols={"мирные":(44,74,102),"мафия":(110,24,34),"одиночки":(236,226,205),"ведущий":(60,60,66),"якудза":(30,80,80)}
for i,(name,im) in enumerate(done):
    t=Image.new("RGBA",(cw,ch),cols[ROLES[name][1]]+(255,)); m=im.copy(); m.thumbnail((cw-20,ch-30),3); t.alpha_composite(m,((cw-m.width)//2,ch-m.height)); ImageDraw.Draw(t).text((6,5),name,fill="orange")
    o.paste(t.convert("RGB"),(i%8*cw,i//8*ch))
o.save(S+"overview.png")
miss=[k for k in ROLES if k not in dict(done)]; print("missing",len(miss),miss)
