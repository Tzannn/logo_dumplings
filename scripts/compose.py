"""Needs: pip install numpy opencv-python-headless scipy

Redraw draft 1 with dumpling_2's arms and dumpling_3's towel, then add the
smile, the shorter plate, the oil shine, the steam and the coriander fan.
Coordinates are in a 2x crop of draft 1: orig = p/2 + (1640,330).
Output: dumpling-composite.png (flat white / ink / red, 2x draft size)."""
import numpy as np, cv2
from scipy.interpolate import CubicSpline
from palette import CHILI
INK=(0,0,0); WHITE=(255,255,255); RED=tuple(int(CHILI[i:i+2],16) for i in (5,3,1))   # BGR
src=cv2.imread('dumpling_1.jpeg')
big=cv2.resize(src,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)
big=cv2.GaussianBlur(big,(0,0),1.8)                 # soften JPEG serration, keeps thick/thin
b,g,r=[big[...,i].astype(int) for i in range(3)]
img=np.full_like(big,255)
red=(r-g>70)&(r>110)                                # saturated only, so grey edge pixels never turn red
img[red]=RED
img[(r<=140)&~red]=INK
OX,OY=3280,660
rng=np.random.default_rng(7)
def curve(pts):
    p=np.array(pts,float); t=np.r_[0,np.cumsum(np.sqrt(np.hypot(*np.diff(p[:,:2],axis=0).T)))]
    s=np.linspace(0,t[-1],600); return CubicSpline(t,p)(s)
def brush(pts,col=INK):
    """pts: (x,y,width). Slight hand wobble in the width."""
    c=curve(pts); n=np.interp(np.linspace(0,1,len(c)),np.linspace(0,1,24),rng.normal(0,.7,24))
    for (x,y,w),d in zip(c,n):
        cv2.circle(img,(int((x+OX)*16),int((y+OY)*16)),int(max(w+d,2)*8),col,-1,cv2.LINE_8,4)
def fill(pts,col,smooth=False):
    p=curve([(*q[:2],0) for q in pts])[:,:2] if smooth else np.array(pts,float)[:,:2]
    cv2.fillPoly(img,[np.round(p+[OX,OY]).astype(np.int32)],col)

# ---- towel (dumpling_3) ----
fill([(880,122),(838,150),(836,200),(850,235),(900,275),(1215,325),(1262,300),(1338,214),(1392,212),(1400,150),(1350,90),(1150,60),(1010,35),(950,60)],WHITE)
a=np.deg2rad(8); R=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])
T=lambda P:[(*(R@((np.array(q[:2])-[515,970])*1.72)+[1122,172]),q[2]) for q in P]
top=T([(392,969,16),(372,974,17),(359,960,18),(378,934,19),(450,913,18),(545,905,20),(612,925,19),(660,955,18),(674,975,18),(666,1000,17),(640,1009,17),(565,1025,18),(503,1041,20),(478,1023,18),(440,987,16),(414,971,15),(392,969,16)])
fill(top,WHITE,True); brush(top)
brush(T([(510,1008,13),(555,992,12),(600,983,11),(650,979,8)]))

# ---- left arm (dumpling_2) ----
fill([(462,350),(380,372),(230,385),(125,460),(92,498),(84,600),(62,655),(82,697),(190,695),(262,640),(330,620),(462,618),(490,600),(470,560),(440,500),(470,440),(490,385)],WHITE)
fill([(40,610),(475,604),(512,662),(440,640),(270,664),(190,705),(80,706),(74,688),(50,650)],RED)
brush([(50,487,20),(200,487,19),(330,486,18)])            # back rim restored
brush([(60,528,8),(220,527,8),(330,528,7)])
brush([(20,613,14),(90,610,13),(200,608,13),(340,605,13),(478,602,12)])
L_out=[(520,304,16),(484,331,19),(468,362,19),(440,402,20),(400,434,20),(335,468,20),(245,525,20),(165,592,20),(105,648,19),(92,684,18)]
L_in=[(92,684,18),(122,696,17),(172,680,16),(222,664,16),(270,668,16),(288,650,16),(290,612,15),(312,574,14),(352,545,10),(378,532,5)]
fill([*curve(L_out)[:,:2],*curve(L_in)[:,:2],(370,562),(420,575),(470,602),(520,645),(497,560),(497,340)],WHITE)
brush(L_out); brush(L_in)
brush([(318,566,13),(370,564,16),(425,578,18),(472,608,19),(508,645,19),(545,674,18),(590,690,17)])

# ---- right arm (dumpling_2) ----
fill([(1545,590),(1520,640),(1535,710),(1560,770),(1420,748),(1318,765),(1318,800),(1335,822),(1400,838),(1470,868),(1560,925),(1600,985),(1600,1060),(1640,1135),(1690,1158),(1735,1135),(1765,1060),(1798,905),(1770,868),(1745,822),(1690,756),(1600,668),(1572,615)],WHITE)
fill([(1318,812),(1480,806),(1530,812),(1590,880),(1590,908),(1540,924),(1440,900)],RED)
brush([(1490,943,14),(1540,928,15),(1600,908,15),(1660,885,14)])   # front rim restored
brush([(1540,1004,14),(1580,992,16),(1660,962,17),(1740,915,18),(1785,880,19)])
brush([(1530,1044,15),(1570,1022,16),(1625,990,15),(1680,955,14)])
R_out=[(1528,482,15),(1548,502,17),(1566,532,18),(1569,565,19),(1569,605,19),(1592,655,20),(1650,722,20),(1715,786,20),(1768,862,20),(1800,945,20),(1806,1005,19)]
R_in=[(1806,1005,19),(1782,1026,18),(1728,1008,17),(1672,990,16),(1622,1000,16),(1596,984,16),(1590,935,16),(1568,880,15),(1536,832,14),(1500,796,12),(1466,774,8),(1436,764,4)]
fill([*curve(R_out)[:,:2],*curve(R_in)[:,:2],(1430,800),(1330,806),(1400,700),(1520,540)],WHITE)
brush(R_out); brush(R_in)
HAND=np.zeros(img.shape[:2],np.uint8)                # the fan tucks in behind this shape
cv2.fillPoly(HAND,[np.round(np.vstack([curve(R_out)[:,:2],curve(R_in)[:,:2]])+[OX,OY]).astype(np.int32)],1)
HAND=cv2.dilate(HAND,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(41,41)))>0
brush([(1230,818,13),(1285,816,17),(1340,810,18),(1400,807,18),(1460,808,16),(1512,818,13)])
fill([(1412,536),(1444,536),(1453,640),(1428,642)],WHITE)
brush([(1424,547,5),(1438,585,11),(1442,630,11),(1458,672,10),(1480,702,5)])   # pleat restored
brush([(1460,601,6),(1482,598,8),(1506,595,5)])

# ---- mouth: a small smile in place of the flat dash (eyes untouched) ----
a=np.deg2rad(14); R=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])   # face tilt
cv2.ellipse(img,(980+OX,484+OY),(58,30),14,0,360,WHITE,-1)
brush([(*(R@np.array(q[:2])+[980,484]),q[2]) for q in [(-58,-14,9),(-34,4,14),(0,13,15),(34,4,14),(58,-14,9)]])

# ---- despeckle: absorb tiny ink/red islands into whatever surrounds them ----
for col in (INK,RED):
    m=(img==col).all(-1).astype(np.uint8)
    n,lab,st,_=cv2.connectedComponentsWithStats(m,connectivity=8)
    small=[i for i in range(1,n) if st[i,4]<150]
    print('specks removed:',len(small))
    for i in small:
        x,y,w,h=st[i,:4]; sl=np.s_[max(y-4,0):y+h+4,max(x-4,0):x+w+4]   # local window only
        s=lab[sl]==i; ring=(cv2.dilate(s.astype(np.uint8),np.ones((7,7)))>0)&~s
        v,c=np.unique(img[sl][ring],axis=0,return_counts=True); img[sl][s]=v[c.argmax()]
# ---- plate: CUT units shorter ----
# Columns are dropped gradually along the near-horizontal middle, so line weight and the round
# left end survive. Chili flakes are lifted out first and put back undistorted.
CUT,B=870,3200                                       # everything right of B (dumpling side) stays put
n,lab,st,_=cv2.connectedComponentsWithStats((img!=RED).any(-1).astype(np.uint8),connectivity=4)
flakes=[]
for i in range(1,n):
    x,y,w,h,area=st[i]
    if area<40000 and x+w<B:
        sl=np.s_[y:y+h,x:x+w]; m=lab[sl]==i
        flakes.append((x,y,w,h,m,img[sl].copy())); img[sl][m]=RED
xs=np.arange(img.shape[1],dtype=float)
q=np.interp(xs,[300,1200,2950,B],[0,1,1,0]); q=q*q*(3-2*q)
shift=CUT*(1-np.cumsum(q)/q.sum())
img=img[:,np.rint(np.interp(xs,xs+shift,xs,left=0)).astype(int)].copy()
for x,y,w,h,m,patch in flakes:
    d=int(round(np.interp(x+w/2,xs,shift))); img[y:y+h,x+d:x+d+w][m]=patch[m]
print('flakes kept:',len(flakes))

# ---- oil shine: paper-coloured glints and floating oil beads, cut only out of the red ----
before=img.copy()
brush([(-1812,1000,4),(-1842,1078,15),(-1762,1148,22),(-1560,1192,24),(-1300,1213,22),(-1000,1221,17),(-770,1214,4)],WHITE)
brush([(-672,1208,5),(-585,1201,15),(-492,1192,5)],WHITE)
brush([(-1020,775,3),(-880,748,11),(-700,724,13),(-520,710,3)],WHITE)
brush([(330,1112,3),(520,1092,11),(700,1069,12),(850,1044,3)],WHITE)
for x,y,r in [(-415,1184,10),(-800,905,25),(-735,948,9),(-868,960,12),(-420,1010,30),(-340,1058,11),(-505,1062,14),(-575,868,9),(60,872,23),(118,912,8),(715,958,17),(768,925,8),(-1585,1010,14),(-1530,1058,8)]:
    c=(x+OX,y+OY)
    if r<19: cv2.circle(img,c,r,WHITE,-1)
    else:                                             # bigger beads: thin ring with a glint inside
        cv2.circle(img,c,r,WHITE,8); cv2.ellipse(img,c,(int(r*.42),int(r*.42)),0,195,285,WHITE,6)
keep=(before!=RED).any(-1); img[keep]=before[keep]

# ---- steam: slow wisps of uneven height and spacing, some breaking off near the top ----
region=lambda old:cv2.dilate((img!=old).any(-1).astype(np.uint8),np.ones((9,9)))>0      # where a part was just drawn
before=img.copy()
RIM=(img==INK).all(-1).argmax(0)-OY                  # top edge of the drawing in every column
def wisp(x,h,amp,w,lean=14,phase=.2,waves=1.05,cut=None,gap=58):
    for t0,t1 in ([(0,1)] if cut is None else [(0,cut),(cut+.09,1)]):
        t=np.linspace(t0,t1,11); k=(t-t0)/(t1-t0)
        px=x+lean*t+amp*(.7+.55*t)*-np.sin(2*np.pi*waves*t+phase)
        py=RIM[x+OX]-gap-h*t
        ww=w if t1-t0>.4 else w*.72
        brush([(*q,3+(ww-3)*np.sin(np.pi*j)**.75) for *q,j in zip(px,py,k)])
wisp(-1765,175,20,10,10,.3,.9)
wisp(-1585,330,33,14,22,.1,1.0)
wisp(-1330,455,42,17,10,.45,1.1)
wisp(-1150,250,24,11,20,.0,.95)
wisp(-945,640,46,18,34,.25,1.3,.66)
wisp(-700,420,40,16,6,.5,1.0)
wisp(-530,650,48,19,30,.1,1.25,.67)
wisp(-330,270,25,11,18,.4,.95)
wisp(-130,500,42,17,26,.2,1.15)
wisp(70,290,28,13,20,.0,.95)
wisp(1668,330,32,14,24,.2,1.05)
wisp(1795,205,22,11,14,.45,.95)
STEAM=region(before)

# ---- coriander fan in the right hand ----
# Each leaflet is a union of round bumps on a wedge: rounded teeth and deep notches, as on real coriander.
BUMPS=[(0,.99,.125),(.16,.89,.115),(.18,.71,.090),(.50,.77,.085),(.62,.66,.115),(.68,.47,.105),(.53,.33,.095)]
WEDGES=[[(0,0),(.11,.40),(.19,.72),(.12,.98),(0,1.02)],[(0,0),(.30,.18),(.56,.30),(.70,.50),(.60,.72),(.48,.76),(.12,.36)]]
def leaflet(base,deg,size):
    """Grows from base; deg 0 = straight down, positive = towards the right."""
    t=np.deg2rad(deg); ax=np.array([np.sin(t),np.cos(t)]); side=np.array([ax[1],-ax[0]])
    put=lambda x,y:np.array(base)+size*(y*ax+x*side)+[OX,OY]
    m=np.zeros(img.shape[:2],np.uint8)
    for sgn in (1,-1):
        for w in WEDGES: cv2.fillPoly(m,[np.round([put(sgn*x,y) for x,y in w]).astype(np.int32)],1)
        for x,y,r in BUMPS:
            c=put(sgn*x+rng.normal(0,.012),y+rng.normal(0,.012))
            cv2.circle(m,tuple(int(v) for v in np.round(c)),int(round(r*size*rng.uniform(.93,1.08))),1,-1)
    img[cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25)))>0]=WHITE   # gap between leaflets
    img[m>0]=INK
    for v in ([(0,.14,10),(.01,.48,9),(0,.84,5)],[(.04,.26,8),(.24,.42,8),(.50,.57,5)],[(-.04,.26,8),(-.24,.42,8),(-.50,.57,5)]):
        brush([(*(put(x,y)-[OX,OY]),w) for x,y,w in v],WHITE)
def along(p,deg,d): t=np.deg2rad(deg); return np.array(p)+d*np.array([np.sin(t),np.cos(t)])
FAN,FORK=50,(1762,1090)                              # slant, and where the side leaflets branch off
before=img.copy()
tip=along(FORK,FAN,100); L=along(FORK,FAN-74,44); Rt=along(FORK,FAN+74,44)
leaflet(L,FAN-74,178); leaflet(Rt,FAN+74,168); leaflet(tip,FAN,212)
img[HAND]=before[HAND]                               # leaves pass behind the hand
brush([(1700,1000,17),(1724,1050,16),(*FORK,14),(*along(tip,FAN,8),11)])
brush([(*FORK,11),(*along(L,FAN-74,8),10)]); brush([(*FORK,11),(*along(Rt,FAN+74,8),10)])
CORIANDER=region(before)

# ---- swish marks: short arcs around the wrist, so the fan looks like it is moving ----
before=img.copy()
def swish(r,a0,a1,w):
    a=np.linspace(a0,a1,7); brush([(*along((1722,1005),d,r),3+(w-3)*np.sin(np.pi*i/6)**.8) for i,d in enumerate(a)])
swish(300,113,135,12); swish(352,111,128,11)
swish(292,-56,-32,12); swish(344,-52,-34,11)
SWISH=region(before)

# ---- light edge smoothing: removes pixel/JPEG serration, moves ~0.02% of pixels ----
cols=[INK,RED,WHITE]
soft=np.stack([cv2.GaussianBlur((img==c).all(-1).astype(np.float32),(0,0),2.5) for c in cols])
img=np.array(cols,np.uint8)[soft.argmax(0)]
cv2.imwrite('dumpling-composite.png',img)
