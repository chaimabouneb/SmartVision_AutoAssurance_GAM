"""Original procedural 2D test renderer; NOT a photorealistic or physical simulator."""
import cv2
import numpy as np
from PIL import Image, ImageDraw

W,H=640,480
VIEWS=('FRONT','REAR','LEFT','RIGHT')
# Canonical panel coordinates (x0,y0,x1,y1), half-open. Side directions are physical.
PANELS={
 'LEFT': {'FRONT_LEFT_DOOR':(220,230,321,310),'REAR_LEFT_DOOR':(325,230,424,310)},
 'RIGHT':{'FRONT_RIGHT_DOOR':(319,230,420,310),'REAR_RIGHT_DOOR':(216,230,315,310)},
 'FRONT':{'FRONT_BUMPER':(178,302,462,351),'HOOD':(193,227,447,276)},
 'REAR':{'REAR_BUMPER':(178,302,462,351),'TRUNK':(193,227,447,276)}}

def panel_mask(rect):
    x0,y0,x1,y1=rect; a=np.zeros((H,W),np.uint8); a[y0:y1,x0:x1]=255; return a

def base(view, color, plate):
    yy=np.arange(H)[:,None,None]; bg=np.broadcast_to(np.where(yy<340, np.array([174,186,196]),np.array([102,108,115])),(H,W,3)).copy().astype(np.uint8)
    im=Image.fromarray(bg); d=ImageDraw.Draw(im)
    d.ellipse((83,332,557,391),fill=(77,81,87))
    dark=tuple(max(0,c-65) for c in color); light=tuple(min(255,c+28) for c in color)
    if view in ('LEFT','RIGHT'):
        # Build a mirrored shell first, then panel geometry aligned to physical side.
        d.polygon([(79,285),(103,236),(170,223),(228,168),(389,168),(451,220),(532,239),(561,286),(550,326),(88,326)],fill=color,outline=dark,width=3)
        d.polygon([(190,222),(239,178),(315,178),(315,222)],fill=(65,88,105),outline=dark,width=2)
        d.polygon([(324,178),(383,178),(430,222),(324,222)],fill=(65,88,105),outline=dark,width=2)
        for cx in (150,493):
            d.ellipse((cx-44,285,cx+44,373),fill=(31,34,39),outline=(15,15,18),width=3); d.ellipse((cx-25,304,cx+25,354),fill=(161,167,173),outline=(78,83,90),width=3)
        if view=='LEFT': front_x=90; rear_x=525
        else: front_x=525; rear_x=90
        d.rounded_rectangle((front_x,247,front_x+24,264),4,fill=(238,231,184)); d.rounded_rectangle((rear_x,247,rear_x+24,264),4,fill=(165,49,51))
        for rect in PANELS[view].values():
            x0,y0,x1,y1=rect; d.rectangle((x0-1,y0-1,x1,y1),outline=dark,width=2); d.line((x1-24,y0+12,x1-9,y0+12),fill=dark,width=4)
        d.line((192,276,445,276),fill=light,width=2)
    else:
        d.rounded_rectangle((150,215,490,351),26,fill=color,outline=dark,width=3)
        d.polygon([(191,222),(225,155),(414,155),(449,222)],fill=color,outline=dark,width=3)
        d.polygon([(207,211),(236,165),(403,165),(432,211)],fill=(64,89,108),outline=dark,width=2)
        for x in (148,454): d.rounded_rectangle((x,320,x+38,380),8,fill=(30,34,38))
        for x in (171,413): d.rounded_rectangle((x,277,x+56,296),5,fill=(238,231,184) if view=='FRONT' else (170,47,51),outline=dark,width=2)
        if view=='FRONT':
            d.rounded_rectangle((242,279,398,297),4,fill=(43,46,50));
            for y in range(283,297,4): d.line((249,y,391,y),fill=(98,103,108),width=1)
        d.rectangle((277,279 if view=='REAR' else 306,363,297 if view=='REAR' else 324),fill=(225,229,230),outline=dark); d.text((282,281 if view=='REAR' else 308),plate,fill=(28,32,36))
        # Bumper region excludes plate for front, mask excludes it below.
        d.line((178,301,462,301),fill=dark,width=2)
    arr=np.array(im); parts={p:panel_mask(r) for p,r in PANELS[view].items()}
    if view=='FRONT': parts['FRONT_BUMPER'][306:325,277:364]=0
    return arr,parts

def footprint(track, state, view, parts):
    part=track['part_id']; x0,y0,x1,y1=PANELS[view][part]; w=x1-x0; h=y1-y0
    cx=int(x0+track['center'][0]*w); cy=int(y0+track['center'][1]*h)
    rx=max(2,int(state['radius'][0]*w)); ry=max(2,int(state['radius'][1]*h))
    m=np.zeros((H,W),np.uint8); typ=track['damage_type']
    if typ=='DENT': cv2.ellipse(m,(cx,cy),(rx,ry),-12,0,360,255,-1)
    elif typ=='SCRATCH': cv2.polylines(m,[np.array([[cx-rx,cy+ry//2],[cx-rx//3,cy-ry//2],[cx+rx//3,cy],[cx+rx,cy-ry]],np.int32)],False,255,2)
    elif typ=='CRACK':
        cv2.polylines(m,[np.array([[cx-rx,cy],[cx,cy-ry],[cx+rx,cy+ry]],np.int32)],False,255,2); cv2.line(m,(cx,cy-ry),(cx+rx//2,cy-ry-5),255,2)
    elif typ=='BREAKAGE': cv2.fillPoly(m,[np.array([[cx-rx,cy-ry],[cx+rx,cy-ry//2],[cx+rx//2,cy+ry],[cx-rx//2,cy+ry//2]],np.int32)],255)
    else: raise ValueError(typ)
    return cv2.bitwise_and(m,parts[part])

def paint(arr,mask,kind):
    a=arr.astype(np.float32); z=mask>0
    if kind=='DENT':
        dist=cv2.distanceTransform(mask,cv2.DIST_L2,5); scale=dist/max(1.,float(dist.max())); shade=cv2.GaussianBlur(scale,(0,0),2); dy=np.gradient(shade,axis=0); a[z]+=(-43*shade[z]+180*dy[z])[:,None]
    elif kind=='SCRATCH': a[z]=a[z]*.30+np.array([157,157,150])*.70
    elif kind=='CRACK': a[z]*=.22
    else: a[z]=np.array([33,35,38])
    return np.clip(a,0,255).astype(np.uint8)

def acquire(arr, parts, damages, rng, occlude_part=None, lighting=1.0, blur=0):
    # Physical occlusion before camera transform; a neutral opaque object masks the panel.
    occ=np.zeros((H,W),np.uint8)
    if occlude_part:
        x0,y0,x1,y1=next(PANELS[v][occlude_part] for v in VIEWS if occlude_part in PANELS[v]); occ[y0-4:y1+4,x0-4:x1+4]=255; arr[occ>0]=[119,112,98]
    angle=float(rng.uniform(-1.5,1.5)); scale=float(rng.uniform(.96,1.0)); M=cv2.getRotationMatrix2D((W/2,H/2),angle,scale); M[:,2]+=rng.uniform(-5,5,2)
    def warp(x, interp): return cv2.warpAffine(x,M,(W,H),flags=interp,borderMode=cv2.BORDER_CONSTANT,borderValue=0)
    arr=warp(arr,cv2.INTER_LINEAR); occ=warp(occ,cv2.INTER_NEAREST)
    full={p:warp(m,cv2.INTER_NEAREST) for p,m in parts.items()}; visible={p:np.where(occ>0,0,m).astype(np.uint8) for p,m in full.items()}
    full_d={k:warp(m,cv2.INTER_NEAREST) for k,m in damages.items()}; vis_d={k:np.where(occ>0,0,m).astype(np.uint8) for k,m in full_d.items()}
    arr=np.clip(arr.astype(np.float32)*lighting+rng.normal(0,1.5,arr.shape),0,255).astype(np.uint8)
    if blur: arr=cv2.GaussianBlur(arr,(blur,blur),0)
    return arr,full,visible,full_d,vis_d,M,occ
