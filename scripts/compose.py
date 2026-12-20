"""Redraw draft 1 with dumpling_2's arms and dumpling_3's towel.
Coordinates are in a 2x crop of draft 1: orig = p/2 + (1640,330).
Output: dumpling-composite.png (flat white / ink / red, 2x draft size)."""
import numpy as np, cv2
from scipy.interpolate import CubicSpline
INK=(0,0,0); RED=(30,41,184); WHITE=(255,255,255)  # BGR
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
def brush(pts):
    """pts: (x,y,width). Slight hand wobble in the width."""
    c=curve(pts); n=np.interp(np.linspace(0,1,len(c)),np.linspace(0,1,24),rng.normal(0,.7,24))
    for (x,y,w),d in zip(c,n):
        cv2.circle(img,(int((x+OX)*16),int((y+OY)*16)),int(max(w+d,2)*8),INK,-1,cv2.LINE_8,4)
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
brush([(1230,818,13),(1285,816,17),(1340,810,18),(1400,807,18),(1460,808,16),(1512,818,13)])
brush([(1424,547,5),(1438,585,11),(1442,630,11),(1458,672,10),(1480,702,5)])   # pleat restored
brush([(1460,601,6),(1482,598,8),(1506,595,5)])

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
# ---- light edge smoothing: removes pixel/JPEG serration, moves ~0.02% of pixels ----
cols=[INK,RED,WHITE]
soft=np.stack([cv2.GaussianBlur((img==c).all(-1).astype(np.float32),(0,0),2.5) for c in cols])
img=np.array(cols,np.uint8)[soft.argmax(0)]
cv2.imwrite('dumpling-composite.png',img)
