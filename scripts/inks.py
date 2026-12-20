"""Printing inks for any colour: cyan, magenta, yellow and black in %.

INKS in palette.py holds the mixes chosen by hand. Any other colour gets its mix from a small model of an offset press:
the light that comes back from paper and from each ink overprint (SWOP standard), and how far the ink dots spread.
Its colours are about 1.5 steps (Delta E) away from the full print profile, which is hard to see."""
import itertools, numpy as np
from palette import INKS

SOLID=np.array([[.964,1,.825],[.803,.865,.105],[.394,.21,.178],[.357,.199,.032],[.178,.264,.519],[.099,.21,.068],[.064,.044,.137],[.045,.043,.024]])   # paper, Y, M, MY, C, CY, CM, CMY
BLACK=np.array([.011,.012,.01]); SPREAD=np.array([.4,.384,.32,.116]); N=1.75; PLATES=np.array(list(itertools.product((0,1),repeat=3)))
def lab(xyz):
    r=xyz/SOLID[0]; f=np.where(r>(6/29)**3,np.cbrt(r),r/(3*(6/29)**2)+4/29); return np.stack([116*f[...,1]-16,500*(f[...,0]-f[...,1]),200*(f[...,1]-f[...,2])],-1)
def printed(mixes):
    """How these mixes look on paper."""
    c=mixes/100; a=c+SPREAD*c*(1-c); w=np.prod(np.where(PLATES[None]>0,a[:,None,:3],1-a[:,None,:3]),2); k=a[:,3:]; return lab(((1-k)*(w@SOLID**(1/N))+k*BLACK**(1/N))**N)
def on_screen(h):
    v=np.array([int(h[i:i+2],16) for i in (1,3,5)])/255; v=np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4); return lab(np.array([[.43607,.38506,.14308],[.2225,.71688,.06062],[.01393,.0971,.71417]])@v)
def difference(a,b):
    c=np.hypot(a[...,1],a[...,2]); d=a-b; dc=c-np.hypot(b[...,1],b[...,2]); dh=np.maximum(d[...,1]**2+d[...,2]**2-dc**2,0); return np.sqrt(d[...,0]**2+(dc/(1+.045*c))**2+dh/(1+.015*c)**2)
def closest(want,black):
    """Best mix of at most two colours, plus black if allowed: such clean mixes print sharper than four inks on top of each other."""
    best=(1e9,None)
    for left_out in range(3):
        grid=[range(0,101,10)]*4
        for step,reach in ((2,10),(1,2),(0,0)):                              # first every 10%, then closer and closer around the best one
            m=np.array(list(itertools.product(*[[0] if i==left_out or (i==3 and not black) else g for i,g in enumerate(grid)]))); d=difference(want,printed(m)); at=m[d.argmin()]
            if step: grid=[[v for v in range(c-reach,c+reach+1,step) if 0<=v<=100] for c in at]
        if d.min()<best[0]: best=(d.min(),at)
    return tuple(int(v) for v in best[1])
def inks(h):
    if h in INKS: return INKS[h]
    mix=closest(on_screen(h),True); return closest(on_screen(h),False) if 0<mix[3]<10 else mix      # a trace of black only makes a light colour look dirty
