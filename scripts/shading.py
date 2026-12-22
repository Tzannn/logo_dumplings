"""The dumpling's soft shading in logo-chili.svg: warm, see-through washes in its recesses, like coloured_dumpling.jpg.

field() gives each pixel a depth from 0 (clean) to 1 (deepest), made from the drawing itself, so the washes follow its real edges:
- UNDER:  light blocked by what lies just below, the chili oil and the plate: the belly above the oil and the undersides of the arms
- TOWEL:  a short contact shadow just under the towel
- CREASE: soft halos around the fold lines of the pleated edge, the arms and the towel
- HOLLOW: the inner corners of the outline, such as the scallops of the pleated edge and where an arm meets the body
CLEAN keeps the face and the upper belly unshaded (all but the towel's contact shadow, which sits on the forehead).
trace.py turns the depths into stacked, see-through layers, more of them the stronger the shading is: each adds about 1%, too
little to see as a step, so the washes fade smoothly to nothing. palette.py sets their colour (SHADE) and how strong they are
where deepest (SHADE_OPACITY)."""
import numpy as np, cv2

UNDER=(48,30,1.0)        # how far up it fades, how far it spreads sideways (drawing units), strength
TOWEL=(36,30,1.0)
CREASE=(20,.85)          # blur, strength
HOLLOW=(26,.85)
CLEAN=((1000,452),(470,205),8)                       # centre, half width, half height and tilt of the clean oval
F=4                                                 # worked out at a quarter of the size: it is soft anyway

def field(dough,towel,background,creases,OX,OY):
    """dough, towel: the two shaded parts, each tucked under its outline; background: the open paper around the drawing;
    creases: the fold lines on them. Returns the depth of every pixel, 0 outside the two parts."""
    small=lambda a:cv2.resize(a.astype(np.float32),None,fx=1/F,fy=1/F,interpolation=cv2.INTER_AREA)
    ring=lambda a,n:cv2.dilate(a.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n)))>0
    def blocked(o,up,side,down=True):
        """How much of o lies just below (or above) each pixel: 1 right at its edge, fading over about up."""
        a=cv2.GaussianBlur(small(o),(0,0),side/F); n=int(3*up/F)+1; k=np.exp(-(np.arange(n)/(up/F))**2).astype(np.float32); k/=k.sum()
        return cv2.filter2D(a,-1,k[:,None] if down else k[::-1,None],anchor=(0,0) if down else (0,n-1),borderType=cv2.BORDER_CONSTANT)
    under=blocked(~(dough|towel|background),*UNDER[:2])                                   # the oil, the plate, its rim and the shine
    contact=blocked(ring(towel,25)&~dough,*TOWEL[:2],down=False)*small(dough)             # the towel and its outline, on the forehead only
    crease=np.clip(cv2.GaussianBlur(small(creases),(0,0),CREASE[0]/F)/.28,0,1)
    hollow=np.clip((cv2.GaussianBlur(small(~(dough|towel)),(0,0),HOLLOW[0]/F)-.5)*2.5,0,1)
    (cx,cy),(rx,ry),tilt=CLEAN; y,x=np.mgrid[:under.shape[0],:under.shape[1]]*F; a=np.radians(tilt); dx,dy=x-cx-OX,y-cy-OY
    r=np.hypot((dx*np.cos(a)+dy*np.sin(a))/rx,(dy*np.cos(a)-dx*np.sin(a))/ry); clean=1-np.clip((r-.8)/.4,0,1); clean=clean*clean*(3-2*clean)
    rest=1-(1-UNDER[2]*under)*(1-CREASE[1]*crease)*(1-HOLLOW[1]*hollow)
    depth=1-(1-TOWEL[2]*contact)*(1-rest*(1-clean))
    shaded=depth[(small(dough|towel)>.5)&(depth>.02)]; depth=depth/(np.percentile(shaded,99.8) if shaded.size else 1)      # the deepest folds on the dumpling reach full strength (SHADE_OPACITY)
    return np.clip(cv2.resize(depth,(dough.shape[1],dough.shape[0]),interpolation=cv2.INTER_CUBIC),0,1)*(dough|towel)

def layers(G):
    """The stacked layers for a strength of G, the widest first: the depth where each starts, and its opacity. There is one for every 1%
    (at least 8, at most 60). k of the n layers on top of each other show k/n of the colour, and the whole stack is then shown at G, as one
    group. With G built into every layer instead, each would add so little that programs lose part of it: they store colours in whole steps."""
    n=min(60,max(8,round(G*100))); return [((k-.5)/n,1/(n-k+1)) for k in range(1,n+1)]
