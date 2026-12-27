import numpy as np, cv2
from PIL import Image
R=str(__import__("pathlib").Path(__file__).resolve().parents[2]).replace("\\", "/")
I=np.asarray(Image.open(R+"/roles_source/card_back.jpeg").convert("RGB")).astype(np.float32); H,W=I.shape[:2]
best=None                                                   # centre the art so it matches its own 180-degree rotation
g=cv2.GaussianBlur(I.mean(2),(0,0),1.5)
for dx in range(-10,11):
    for dy in range(-10,11):
        t=np.roll(g,(dy,dx),(0,1)); d=np.abs(t-t[::-1,::-1])[340:908,20:-20].mean()
        if best is None or d<best[0]: best=(d,dx,dy)
d,dx,dy=best; print("shift",dx,dy,"mean diff",round(float(d),1))
I=cv2.warpAffine(I,np.float32([[1,0,dx],[0,1,dy]]),(W,H),borderMode=cv2.BORDER_REPLICATE); J=I[::-1,::-1]
D=cv2.GaussianBlur(np.abs(I-J).sum(2),(0,0),1.2); cy,cx=(H-1)/2,(W-1)/2
TH=np.radians(np.linspace(125,235,441)); RR=np.arange(0,W//2)   # seam from the centre to the left edge, its rotation goes right
c=cv2.remap(D,(cx+RR[:,None]*np.cos(TH)[None]).astype(np.float32),(cy+RR[:,None]*np.sin(TH)[None]).astype(np.float32),1)
acc=c.copy(); bk=np.zeros(c.shape,int)
for r in range(1,len(RR)):
    st=max(1,min(40,int(1.5/(r*(TH[1]-TH[0]))))); p=acc[r-1]
    cand=np.stack([np.roll(p,s)+abs(s)*.5+(1e9*((np.arange(len(p))-s<0)|(np.arange(len(p))-s>=len(p)))) for s in range(-st,st+1)])
    j=cand.argmin(0); acc[r]+=cand[j,np.arange(len(p))]; bk[r]=np.arange(len(p))-(j-st)
k=int(acc[-1].argmin()); path=[0]*len(RR)
for r in range(len(RR)-1,-1,-1): path[r]=k; k=int(bk[r][k]) if r else k
th=TH[np.array(path)]; Y,X=np.mgrid[0:H,0:W]; rad=np.hypot(X-cx,Y-cy); ang=np.arctan2(Y-cy,X-cx)%(2*np.pi)
t0=th[np.clip(rad.astype(int),0,len(th)-1)]; top=(((ang-t0)%(2*np.pi))<np.pi).astype(np.float32)   # screen y grows down: t0..t0+180 is the upper half
m=cv2.GaussianBlur(top,(0,0),1.6); m=(m+(1-m[::-1,::-1]))/2; O=I*m[...,None]+J*(1-m[...,None])
print("symmetry error",float(np.abs(O-O[::-1,::-1]).max().round(2))); o=Image.fromarray(O.round().clip(0,255).astype(np.uint8))
import os; os.makedirs(R+"/roles",exist_ok=True); o.save(R+"/roles/00_card_back.png")
