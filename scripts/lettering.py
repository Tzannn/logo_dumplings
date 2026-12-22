"""The title 抄舒服, lettered by hand for this logo, so no font file is needed.

Each stroke is a centre line of (x, y, width) points, in writing order: thin where the brush lands, thick and
bluntly cut where it stops. A character is 450 units high, y points down, 'c' marks a sharp corner, and the number
after the points tilts the cut. To change the lettering, move a point or a width and run  python scripts/trace.py"""
import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator

SLANT=.16                                            # forward lean
BOLD=1.12                                            # overall weight of the strokes
ADVANCE=(880,850,800)                                # distance from one character to the next
CHAO=[   # 抄
 ([(62,126,10),(176,142,32),(304,112,48)],.2),
 ([(230,-8,11),(220,116,34),(198,226,44),(150,308,48),(70,340,50)],.2),
 ([(334,192,9),(236,228,28),(46,260,48)],-.2),
 ([(564,-8,11),(560,104,38),(541,212,52)],.1),
 ([(488,50,9),(452,120,32),(384,184,50)],.1),
 ([(642,50,9),(698,98,36),(752,166,54)],.0),
 ([(748,226,9),(644,336,30),(462,412,44),(220,440,50),(-20,420,54),(-200,364,56)],.2),
]
SHU=[    # 舒
 ([(222,-14,10),(158,70,30),(12,138,50)],.2),
 ([(200,30,9),(276,80,30),(384,110,46)],-.1),
 ([(124,180,10),(202,182,28),(294,166,40)],.1),
 ([(16,258,10),(186,258,32),(388,228,46)],.1),
 ([(211,182,24),(209,254,30),(206,334,32)],.0),     # starts on the stroke above it, as in 工, not through it as in 土, and runs down to the 口
 ([(96,334,14),(104,384,30),(120,440,38)],.0),
 ([(96,342,16),(204,336,28),(318,318,36,'c'),(312,372,36),(290,434,40)],.0),
 ([(122,436,14),(202,432,26),(282,420,32)],.0),
 ([(436,30,10),(560,34,32),(706,12,42,'c'),(660,74,28),(596,106,9)],.0),
 ([(594,100,9),(632,126,30),(674,170,46)],.0),
 ([(424,262,10),(566,258,34),(756,220,44,'c'),(742,262,34),(700,312,9)],.0),
 ([(600,244,11),(602,332,38),(562,408,46),(456,442,50)],.2),
]
FU=[     # 服
 ([(92,14,10),(92,160,32),(74,296,44),(14,392,50),(-72,422,54)],.2),
 ([(92,38,13),(174,40,30),(276,18,42,'c'),(280,200,42),(262,404,48)],.0),
 ([(132,151,10),(176,153,28),(229,145,36)],.0),
 ([(128,265,10),(172,265,28),(222,257,36)],.0),
 ([(384,26,10),(494,32,32),(644,8,42,'c'),(638,88,36),(610,146,34),(542,158,9)],.0),
 ([(386,16,11),(390,190,36),(382,326,44),(348,434,50)],.1),
 ([(440,246,10),(544,248,32),(680,216,42,'c'),(612,346,32),(448,444,50)],.2),
 ([(458,268,9),(574,374,36),(718,430,50),(888,402,56)],-.2),
]

def smooth(pts,n=160):
    """Centre line as smooth runs of (x, y, width), split at the sharp corners."""
    runs,run=[],[]
    for q in pts:
        run.append(q[:3])
        if len(q)>3: runs.append(run); run=[q[:3]]
    for r in runs+[run]:
        p=np.array(r,float); t=np.r_[0,np.cumsum(np.sqrt(np.hypot(*np.diff(p[:,:2],axis=0).T)))]; s=np.linspace(0,t[-1],n)
        xy=CubicSpline(t,p[:,:2])(s) if len(p)>2 else np.c_[np.interp(s,t,p[:,0]),np.interp(s,t,p[:,1])]
        yield np.c_[xy,PchipInterpolator(t,p[:,2])(s)]

def outline(run,last,cut,rng):
    """Polygon around one run, with a slightly uneven edge. The very end of a stroke is a blunt, chamfered cut, the rest is round."""
    xy,w=run[:,:2],run[:,2].copy(); w+=np.interp(np.linspace(0,1,len(w)),np.linspace(0,1,9),rng.normal(0,1.1,9))*np.clip(w/30,0,1)
    d=np.gradient(xy,axis=0); d/=np.hypot(*d.T)[:,None]; n=np.c_[-d[:,1],d[:,0]]; a,b=xy+n*w[:,None]/2,xy-n*w[:,None]/2
    half=np.linspace(np.pi/2,-np.pi/2,12); e,de,ne,h=xy[-1],d[-1],n[-1],w[-1]/2; s,ds,ns,k=xy[0],d[0],n[0],w[0]/2
    head=[s-ds*k*np.cos(t)-ns*k*np.sin(t) for t in half]
    if not last: return np.vstack([a,[e+de*h*np.cos(t)+ne*h*np.sin(t) for t in half],b[::-1],head])
    c=.42*h; end=[e+ne*h+de*(cut*h-c*.2),e+ne*(h-c)+de*(c*.75+cut*h*.6),e-ne*(h-c)+de*(c*.75-cut*h*.6),e-ne*h-de*(cut*h+c*.2)]
    return np.vstack([a[:-2],end,b[:-2][::-1],head])

def title(edge,x,gap,size):
    """Polygons of the whole title. edge(x) is the height of the plate's lower edge: every point hangs the same distance below it,
    so the title runs in the plate's direction. x = left side of the first character, size 1 = characters 450 high."""
    out=[]
    for glyph,adv in zip((CHAO,SHU,FU),ADVANCE):
        rng=np.random.default_rng(11)
        for pts,cut in glyph:
            runs=list(smooth([(q[0],q[1],q[2]*BOLD if q[2]>16 else q[2],*q[3:]) for q in pts]))
            for i,r in enumerate(runs):
                p=outline(r,i==len(runs)-1,cut,rng); px=x+size*p[:,0]; out.append(np.c_[px+size*SLANT*(450-p[:,1]),edge(px)+gap+size*p[:,1]])
        x+=size*adv
    return out
