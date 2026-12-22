"""Needs: pip install numpy opencv-python-headless scipy

Redraw draft 1 with new arms and dumpling_3's towel, then add the smile, the shorter
plate, the oil shine, the steam, the coriander held in the soup and the title. Left and right are the dumpling's own.
Coordinates are in a 2x crop of draft 1: orig = p/2 + (1640,330).
Result: img, with the soup (RED) and the lines (INK) kept apart, CORIANDER and the blush; trace.py gives them their final colour."""
import numpy as np, cv2
from scipy.interpolate import CubicSpline
from palette import CHILI
from lettering import title
import coriander as sprig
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

# ---- the dumpling's right arm (left side of the picture): from dumpling_right_arm.jpeg, reaching into the soup ----
fill([(462,350),(380,372),(230,385),(125,460),(92,498),(84,600),(62,655),(82,697),(190,695),(262,640),(330,620),(462,618),(490,600),(470,560),(440,500),(470,440),(490,385)],WHITE)
fill([(40,610),(475,604),(512,662),(440,640),(300,655),(286,716),(190,716),(80,706),(74,688),(50,650)],RED)
brush([(50,487,20),(200,487,19),(330,486,18)])            # back rim restored
brush([(60,528,8),(220,527,8),(330,528,7)])
brush([(20,613,14),(90,610,13),(200,608,13),(340,605,13),(478,602,12)])
hold_out=[(520,304,16),(484,331,19),(468,362,19),(440,402,20),(401,431,20),(346,448,20),(287,464,20),(232,494,20),(184,532,20),(141,576,20),(110,616,19),(94,652,18)]
hold_in=[(94,652,18),(98,680,17),(126,686,17),(158,673,16),(193,654,16),(211,647,16),(228,653,16),(247,660,16),(262,642,16),(269,612,15),(281,587,14),(310,563,13),(345,547,9),(374,535,5)]
fill([*curve(hold_out)[:,:2],*curve(hold_in)[:,:2],(370,562),(420,575),(470,602),(520,645),(497,560),(497,340)],WHITE)
brush(hold_out); brush(hold_in)
brush([(300,570,13),(335,563,15),(370,564,16),(425,578,18),(472,608,19),(508,645,19),(545,674,18),(590,690,17)])
HAND=np.zeros(img.shape[:2],np.uint8)                # the stem tucks in behind this shape
cv2.fillPoly(HAND,[np.round(np.vstack([curve(hold_out)[:,:2],curve(hold_in)[:,:2]])+[OX,OY]).astype(np.int32)],1)
INSIDE=HAND>0; HAND=cv2.dilate(HAND,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(19,19)))>0

# ---- the dumpling's left arm (right side of the picture): from dumpling_2, bent at the elbow, forearm resting on the plate's rim ----
fill([(1545,590),(1520,640),(1535,710),(1560,770),(1420,748),(1318,765),(1318,800),(1335,822),(1400,838),(1470,868),(1560,925),(1600,985),(1600,1060),(1640,1135),(1690,1158),(1735,1135),(1765,1060),(1798,905),(1770,868),(1745,822),(1690,756),(1600,668),(1572,615)],WHITE)
fill([(1318,812),(1480,806),(1530,812),(1590,826),(1640,870),(1620,902),(1540,926),(1440,900)],RED)
brush([(1490,943,14),(1540,928,15),(1600,908,15),(1660,885,14)])   # front rim restored
brush([(1540,1004,14),(1580,992,16),(1660,962,17),(1740,915,18),(1785,880,19)])
brush([(1530,1044,15),(1570,1022,16),(1625,990,15),(1680,955,14)])
rest_out=[(1548,500,17),(1566,532,18),(1570,565,19),(1573,605,19),(1600,652,20),(1658,706,20),(1718,764,20),(1762,832,20),(1769,892,20),(1742,946,20),(1688,987,19),(1622,1015,19),(1556,1033,19),(1504,1036,18)]
rest_in=[(1504,1036,18),(1474,1020,17),(1476,994,16),(1506,976,15),(1500,956,15),(1516,936,15),(1556,924,15),(1600,908,15),(1622,888,15),(1612,864,15),(1580,845,15),(1540,824,14),(1500,796,12),(1466,774,8),(1436,764,4)]
fill([*curve(rest_out)[:,:2],*curve(rest_in)[:,:2],(1430,800),(1330,806),(1400,700),(1520,540)],WHITE)
brush(rest_out); brush(rest_in)
keep=rng.bit_generator.state; brush([(1628,886,9),(1650,879,8),(1670,864,4)]); rng.bit_generator.state=keep      # elbow crease; leaves the wobble of later strokes as it was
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

# marks floating in the soup (ripples, chili flakes): remembered before anything else is drawn over it
MARKS=np.zeros(img.shape[:2],bool)
n,lab,st,_=cv2.connectedComponentsWithStats((img==INK).all(-1).astype(np.uint8),connectivity=8)
for i in range(1,n):
    x,y,w,h,area=st[i]
    if area>40000: continue
    sl=np.s_[y-4:y+h+4,x-4:x+w+4]; m=lab[sl]==i; ring=(cv2.dilate(m.astype(np.uint8),np.ones((5,5)))>0)&~m
    if (img[sl][ring]==RED).all(-1).mean()>.5: MARKS[sl]|=m

# the coriander goes where two flakes and a ripple were; the small flake is put back to its right
n,lab,st,cen=cv2.connectedComponentsWithStats(MARKS.astype(np.uint8),connectivity=8)
for x,y in [(309,975),(504,964),(375,670),(1262,902)]:
    far=np.hypot(*(cen[1:]-[x+OX,y+OY]).T); i=far.argmin()+1; assert far.min()<12,(x,y)      # the mark centred there, with the light spots inside it
    m=lab==i; whole=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((41,41)))>0; img[whole]=RED; MARKS[m]=False
before=img.copy(); fill([(621,966),(613,970),(609,977),(612,984),(619,988),(627,989),(635,988),(642,985),(646,980),(643,974),(636,970),(629,966),(621,966)],INK,True); MARKS|=(img!=before).any(-1)

# ---- steam: curves lifted from the user's steam sketch, (width, points) ----
region=lambda old:cv2.dilate((img!=old).any(-1).astype(np.uint8),np.ones((9,9)))>0      # where a part was just drawn
before=img.copy()
WISPS=[
    (12,[(-1218,482),(-1184,427),(-1188,370),(-1238,322),(-1296,298),(-1346,250),(-1344,192),(-1306,137),(-1264,80),(-1256,25)]),
    (10,[(-1129,380),(-1127,358),(-1129,333),(-1138,308),(-1159,287),(-1185,273),(-1208,268)]),
    (10,[(-585,325),(-592,307),(-595,290),(-594,270),(-587,250),(-575,232),(-556,216)]),
    (11,[(-410,420),(-424,368),(-476,315),(-469,259),(-415,218),(-360,192),(-326,140)]),
    (10,[(-310,-197),(-339,-170),(-360,-138),(-372,-107),(-372,-74),(-360,-44),(-337,-15)]),
    (11,[(-304,-78),(-278,-28),(-222,13),(-184,68),(-185,120),(-221,172),(-275,207)]),
    (13,[(329,314),(304,263),(251,208),(232,152),(242,95),(283,40),(337,-15),(372,-70),(387,-125),(384,-180),(353,-235),(293,-284),(249,-345),(244,-401),(267,-455),(320,-501)]),
    (11,[(469,-45),(454,0),(410,47),(359,88),(324,140),(324,188),(347,232)]),
    (10,[(542,-192),(560,-164),(572,-132),(577,-101),(569,-70),(549,-38),(520,-10)]),
    (10,[(1388,-187),(1358,-155),(1348,-120),(1354,-83),(1382,-47),(1396,-13),(1392,20)]),
    (13,[(1550,-334),(1575,-283),(1583,-230),(1571,-175),(1536,-123),(1492,-68),(1479,-14),(1486,40),(1518,95),(1573,147),(1607,202),(1607,255),(1581,307)]),
    (12,[(1834,-113),(1833,-62),(1806,-8),(1750,11),(1698,10),(1649,51),(1642,108),(1667,160),(1687,212),(1678,265),(1630,319),(1601,370)]),
]
for w,pts in WISPS:
    t=np.linspace(0,1,len(pts)); brush([(*q,4+(w-4)*np.sin(np.pi*k)**.6) for q,k in zip(pts,t)])
STEAM=region(before)

# ---- coriander (drawn in coriander.py), held in the dumpling's right hand and hanging into the soup ----
# It is kept out of img, as layers of its own with their own colours. It runs on under the outline of the hand, which is drawn
# over it, so the colours meet without a gap. The one-colour logos show the leaves as bare paper with the veins drawn in.
STEM=[(212,642,17),(230,724,16),(256,790,15),(272,884,14)]      # from the hand down to the end leaf: (x, y, width)
# Leaves along the stem, spread out like a real sprig: where each one starts, its angle in degrees, its size
SIDES={'EXTRA':((244,760),-36,.285),'SIDE':((252,770),-92,.232),'TOP':((264,820),-56,.232)}
END,END_ANGLE,END_SIZE=(272,884),88,145             # the fan-shaped end leaf: where its base is, which way it points (90 = straight down), its length
THICK=1.3                                            # stem and stalks: this many times as thick as in the pictures; the veins get half of that extra,
GROW=2                                               # and every leaf grows by this many units all around
def place(p,start,at,turn,size):
    a=np.deg2rad(turn); return (np.asarray([q[:2] for q in p],float)-start)*size@np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]])+at+[OX,OY]
side=lambda n:lambda p:place(p,sprig.EXTRA_START if n=='EXTRA' else sprig.FORK,*SIDES[n])
a=np.deg2rad(END_ANGLE-90); end=lambda p:np.asarray(p,float)[:,:2]*END_SIZE@np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]])+END+[OX,OY]
sheet=lambda:np.zeros(img.shape[:2],np.uint8); soft=lambda m:cv2.GaussianBlur(m.astype(np.float32),(0,0),2.5)>.5
def shape(m,xy,v=1): cv2.fillPoly(m,[np.round(xy*16).astype(np.int32)],v,cv2.LINE_8,4)
def stroke(m,xy,w):
    for (x,y),k in zip(xy,w): cv2.circle(m,(int(x*16),int(y*16)),int(k*8),1,-1,cv2.LINE_8,4)
def leaf_shape(xy): m=sheet(); shape(m,xy); return cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*GROW+1,2*GROW+1)))
L={n:leaf_shape(side(n)(sprig.outline(getattr(sprig,n)))) for n in SIDES}; L['END']=leaf_shape(end(sprig.fan_leaf())); shape(L['SIDE'],side('SIDE')(sprig.outline(sprig.SLIT)),0)
leaf=L['END']|L['EXTRA']|L['SIDE']|L['TOP']; stub=sheet(); veins=sheet()
q=sprig.line(sprig.TOP_STALK); stroke(leaf,side('TOP')(q),q[:,2]*.232*THICK)                                   # the stalks
q=sprig.line(sprig.SIDE_STALK); stroke(leaf,side('SIDE')(q),q[:,2]*.232*THICK)
q=sprig.line(sprig.EXTRA_STALK); stroke(leaf,side('EXTRA')(q),q[:,2])
q=sprig.line(STEM); stroke(leaf,q[:,:2]+[OX,OY],q[:,2]*THICK)                                                   # the stem, gently curved
q=sprig.line([(150,600,17),(100,574,17),(62,556,17)]); stroke(stub,q[:,:2]+[OX,OY],q[:,2]*THICK)              # its cut end, on the rim behind the hand
for n,group,size in (('TOP',sprig.TOP_VEINS,2*.232),('SIDE',sprig.SIDE_VEINS,2*.232),('EXTRA',sprig.EXTRA_VEINS,1.75*.285)):
    for pts in group: q=sprig.line(pts); stroke(veins,side(n)(q),np.maximum(q[:,2]*size*(1+THICK)/2,6))
for pts in sprig.fan_veins(): q=sprig.line(pts); stroke(veins,end(q),np.maximum(q[:,2]*9*(1+THICK)/2.3,6))
for over,under in (('TOP','END'),('EXTRA','TOP'),('SIDE','END')): veins|=cv2.morphologyEx(L[over],cv2.MORPH_GRADIENT,np.ones((7,7),np.uint8))&L[under]      # where one leaf lies on another
CORIANDER,STUB=soft(leaf|stub)&~INSIDE,soft(stub)&~INSIDE; VEINS=soft(veins)&CORIANDER&~HAND
LIGHT=cv2.morphologyEx((CORIANDER&~np.roll(CORIANDER,(5,6),(0,1))).astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3)))>0      # rims on the side the light comes from
assert not (cv2.dilate(leaf,np.ones((9,9)))>0)[MARKS].any()
before=img.copy(); img[cv2.erode(leaf,np.ones((5,5)))>0]=WHITE; img[HAND]=before[HAND]                       # cut out of the soup, 2 units smaller, so green and red overlap

# ---- title, hanging below the plate and running in its direction ----
x=np.arange(OX-1430,OX+1230,20); edge=np.poly1d(np.polyfit((x-OX)/1000,[np.where((img[:,i]!=255).any(-1))[0].max() for i in x],3))
m=np.zeros(img.shape[:2],np.uint8)
for p in title(lambda x:edge((x-OX)/1000),x=OX-1339,gap=106,size=1.03): cv2.fillPoly(m,[np.round(p*16).astype(np.int32)],255,cv2.LINE_AA,4)
before=img.copy(); img[cv2.GaussianBlur(m,(0,0),4)>127]=INK; TITLE=region(before)

# ---- blush: kept apart, like the coriander, so the face itself stays untouched ----
CHEEKS=[(800,455),(1200,525)]                        # just below and outside each eye
CHEEK_SIZE,CHEEK_TILT=(290,135),11                   # chili logo: soft spots, wider than high, on the tilt of the face; trace.py draws them
a=np.deg2rad(CHEEK_TILT); tilt=np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]])
rng=np.random.default_rng(5); before=img; img=np.full_like(img,255)                # one-colour logos: three small lines on each cheek instead
for c in CHEEKS:
    for x,l in ((-25,14),(0,18),(25,14)): brush([(*(np.array([x-.42*y,y])@tilt+c),w) for y,w in ((l,7),(0,9.5),(-l,7))])
BLUSH_LINES=(img==INK).all(-1); img=before

# ---- the dumpling's own colour (chili logo): trace.py fills each white piece inside its outline that holds one of these points ----
DOUGH_AT=[(700,560),(1404,270),(342,584)]            # body and both arms; two small pockets where outlines meet, at the towel's tip and where the arm enters the soup
TOWEL_AT=(1081,150)                                  # a point inside the towel, which gets its own colour and the shading of its fold

# ---- light edge smoothing: removes pixel/JPEG serration, moves ~0.02% of pixels ----
cols=[INK,RED,WHITE]
soft=np.stack([cv2.GaussianBlur((img==c).all(-1).astype(np.float32),(0,0),2.5) for c in cols])
img=np.array(cols,np.uint8)[soft.argmax(0)]
