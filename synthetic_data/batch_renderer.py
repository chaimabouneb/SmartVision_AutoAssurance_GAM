"""Schematic camera simulator. Shared pilot lineage: never use for real-image accuracy claims."""
import cv2
import numpy as np
from .renderer import base,footprint,paint,PANELS,W,H
from .scenarios import WHEEL
OW,OH=320,240
VIEWS=('FRONT','REAR','LEFT','RIGHT')
# Canonical geometry is reused; aspect variants are NOT independent asset families.
VARIANTS=((1.,1.),(.95,1.08),(1.04,.91),(.91,.96),(1.05,1.05))
def panel_scene(view,color,plate,tracks,idx,variant, omit=False):
    img,parts=base(view,color,plate)
    if view=='LEFT':
        m=np.zeros((H,W),np.uint8);cv2.circle(m,(150,329),35,255,-1);parts[WHEEL]=m
    ds={}
    for t in tracks:
        s=t['states'][idx]; p=t['part_id']
        if s is None or p not in parts: continue
        if p==WHEEL:
            m=np.zeros((H,W),np.uint8);cv2.ellipse(m,(150,329),(int(s['radius'][0]*75),int(s['radius'][1]*75)),0,0,360,255,-1);m=cv2.bitwise_and(m,parts[p])
        else:
            m=footprint(dict(part_id=p,center=t['center'],damage_type=s['damage_type']),s,view,parts)
        ds[t['key']]=m
        if not omit: img=paint(img,m,s['damage_type'])
    return img,parts,ds

def acquire_scene(img,parts,ds,rng,variant,mode='normal',angle=0):
    sx,sy=VARIANTS[variant]; occ=np.zeros((H,W),np.uint8)
    if mode.startswith('occlude:'):
        p=mode.split(':',1)[1]
        if p in parts:
            occ=cv2.dilate(parts[p],np.ones((9,9),np.uint8)); img[occ>0]=[115,108,93]
    if mode=='unusable': occ[:]=255;img[:]=[27,26,29]
    if mode=='artifact': cv2.line(img,(210,244),(390,245),(222,225,225),3)
    if mode=='glare':
        lay=img.copy();cv2.ellipse(lay,(250,323),(115,21),-8,0,360,(245,245,240),-1);img=cv2.addWeighted(img,.55,lay,.45,0)
    # Near-angle projection is an artificial planar homography, not a real 3D camera pose.
    jitter=float(rng.uniform(-1.5,1.5)); M=cv2.getRotationMatrix2D((W/2,H/2),jitter,0.95); M[:,2]+=rng.uniform(-4,4,2)
    T=np.vstack([M,[0.,0.,1.]])@np.array([[sx,0,(1-sx)*W/2],[0,sy,(1-sy)*H/2],[0,0,1.]])
    if angle:
        corners=np.float32([[0,0],[W-1,0],[W-1,H-1],[0,H-1]])
        offset=abs(angle)*2; dst=np.float32([[offset,abs(angle)],[W-1-offset,0],[W-1-offset,H-1],[offset,H-1-abs(angle)]])
        if angle<0: dst[:,1]=dst[[1,0,3,2],1]
        T=cv2.getPerspectiveTransform(corners,dst)@T
    T=np.diag([OW/W,OH/H,1.])@T
    def warp(a,interp):return cv2.warpPerspective(a,T,(OW,OH),flags=interp,borderMode=cv2.BORDER_CONSTANT)
    img=warp(img,cv2.INTER_LINEAR);occ=warp(occ,cv2.INTER_NEAREST)
    if mode=='unusable': occ[:]=255
    fp={p:warp(m,cv2.INTER_NEAREST) for p,m in parts.items()}; fd={k:warp(m,cv2.INTER_NEAREST) for k,m in ds.items()}
    vp={p:np.where(occ>0,0,m).astype(np.uint8) for p,m in fp.items()};vd={k:np.where(occ>0,0,m).astype(np.uint8) for k,m in fd.items()}
    lighting=float(rng.uniform(.9,1.07)); blur=0
    if mode in ('night','unusable'): lighting=.30 if mode=='night' else .1;blur=7 if mode=='night' else 13
    if mode=='blur':blur=9
    if mode=='incompatible':blur=17;lighting=.18;occ[:]=255;vp={p:np.zeros_like(m) for p,m in fp.items()};vd={k:np.zeros_like(m) for k,m in fd.items()}
    if mode=='rain':
        lay=img.copy()
        for _ in range(70):
            x=int(rng.integers(0,OW));y=int(rng.integers(0,OH));cv2.line(lay,(x,y),(x+3,y+10),(180,190,205),1)
        img=cv2.addWeighted(img,.72,lay,.28,0)
    if mode=='dirt':
        lay=img.copy();cv2.ellipse(lay,(160,150),(80,15),0,0,360,(105,90,65),-1);img=cv2.addWeighted(img,.65,lay,.35,0)
    img=np.clip(img.astype(np.float32)*lighting+rng.normal(0,1.0,img.shape),0,255).astype(np.uint8)
    if blur:img=cv2.GaussianBlur(img,(blur,blur),0)
    return img,fp,vp,fd,vd,occ,T,dict(mode=mode,lighting_factor=lighting,blur_kernel=blur,angle_proxy=angle)
