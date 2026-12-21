"""The coriander sprig, redrawn as smooth curves from the user's pictures: side leaves from coriander_2.jpeg and coriander_1.jpeg,
and an end leaf shaped like the fan-shaped leaves of coriander_3.jpg and coriander_4.jpg (made by fan_leaf below).

Units: 12 per pixel of coriander_2 (11 per pixel of coriander_1 for the fourth leaf), y points down. Leaves are closed outlines,
'c' marks a sharp notch between two teeth; veins are centre lines of (x, y, width). Place, size, angle and thickness are set in compose.py."""
import numpy as np
from scipy.interpolate import CubicSpline

FORK=(1238,474)                                      # where the three leaves meet the stem
TOP=[(1210,452),(1168,430),(1130,402),(1112,364),(1120,324),(1148,288),(1170,246),(1166,206),(1140,186,'c'),(1141,142),(1126,108),(1096,104),(1064,116,'c'),(1056,74),(1030,48),(990,40),(950,30),(912,50),(893,82),(904,122),(898,160),
     (908,196,'c'),(878,164),(850,114),(820,72),(776,50),(728,50),(684,66),(650,76),(632,98,'c'),(598,90),(560,98),(544,130),(508,148),(490,182),(502,212),(532,232,'c'),(504,250),(500,280),(526,314),(566,346),(640,384),(716,420),
     (782,444),(860,451),(950,436),(1030,424),(1084,438),(1160,476)]
SIDE=[(1206,508),(1228,556),(1241,612),(1236,660),(1196,684),(1146,668),(1086,670),(1040,680),(1027,708),(1020,733,'c'),(984,746),(960,786),(964,816),(978,840,'c'),(953,872),(944,908),(960,938),(1004,956),(1050,968),(1106,942),(1140,916),
      (1168,892,'c'),(1166,932),(1138,970),(1122,1016),(1124,1062),(1146,1106),(1180,1132),(1216,1126),(1252,1098),(1277,1062,'c'),(1298,1100),(1334,1148),(1390,1168),(1438,1178),(1480,1186),(1518,1168),(1546,1120),(1564,1068),(1574,1030,'c'),
      (1612,1018),(1646,1012),(1652,974),(1636,926),(1612,884),(1584,848),(1586,800,'c'),(1630,798),(1676,818),(1736,832),(1784,816),(1802,784),(1782,748),(1750,722,'c'),(1788,694),(1808,658),(1776,632),(1734,612,'c'),(1760,582),(1754,548),
      (1712,530),(1656,538),(1600,562,'c'),(1588,540),(1608,502),(1602,470),(1566,461),(1522,480),(1488,512),(1466,556),(1430,588),(1382,610),(1342,622),(1306,604),(1284,562),(1278,520),(1262,486)]
SLIT=[(1398,716),(1424,722),(1462,766),(1502,806),(1530,832),(1494,822),(1446,788),(1404,748)]      # the gap between two lobes of SIDE
TOP_STALK=[(1130,440,30),(1238,474,48)]                 # the stalks, from FORK
SIDE_STALK=[(1238,474,50),(1250,560,46)]
TOP_VEINS=[[(1150, 438, 12), (1010, 350, 17), (860, 290, 14), (700, 268, 13), (560, 276, 6)], [(1080, 396, 8), (1000, 270, 14), (960, 120, 6)], [(860, 290, 6), (760, 200, 9), (700, 120, 5)]]
SIDE_VEINS=[[(1262, 560, 10), (1300, 690, 15), (1350, 860, 19), (1380, 960, 17), (1386, 1060, 7)], [(1286, 680, 8), (1256, 790, 17), (1204, 920, 8)], [(1370, 900, 6), (1420, 1000, 15), (1466, 1110, 8)], [(1400, 660, 10), (1510, 620, 16), (1640, 592, 7)], [(1440, 656, 6), (1600, 690, 11), (1720, 690, 5)], [(1196, 700, 6), (1100, 760, 9), (1020, 850, 5)], [(1420, 880, 6), (1520, 940, 10), (1600, 984, 5)]]
# the fourth leaf, with a place of its own on the stem
EXTRA_START=(1010,470)                               # where its stalk leaves the stem
EXTRA=[(985,425),(946,396),(922,356),(921,318),(933,284),(937,248),(914,210),(906,172),(893,140),(866,132),(848,106),(818,90),(790,91),(779,114),(774,148),(762,172,'c'),(744,148),(724,114),(698,84),(652,65),(626,76),(618,100,'c'),
       (586,87),(548,76),(518,90),(513,124),(533,168,'c'),(500,180),(483,206),(496,242),(530,270),(566,290,'c'),(540,302),(528,330),(542,362),(592,391),(652,415),(722,423),(792,428),(862,440),(902,458),(930,476)]
EXTRA_STALK=[(1010,470,17),(925,436,19)]             # widths here are already in logo units
EXTRA_VEINS=[[(950,448,12),(840,352,17),(730,246,15),(640,130,6)],[(870,384,7),(846,262,12),(806,140,5)],[(800,316,6),(700,290,10),(575,322,5)],[(716,232,5),(630,200,9),(530,204,5)]]

def fan_leaf(spread=145,lobes=3,length=1.0,side=.86,notch=.56,teeth=4,tooth=.09,seed=7,n=900):
    """A coriander leaflet as a closed outline: a wedge at the base (0,0) and a fan of toothed lobes, pointing down (+y).
    spread: degrees covered by the fan; notch: how deep the cuts between lobes go (share of the length); tooth: depth of the small teeth."""
    rng=np.random.default_rng(seed); S=np.radians(spread); edges=np.linspace(-S/2,S/2,lobes+1); edges[1:-1]+=rng.normal(0,np.radians(2.5),lobes-1)
    t=np.linspace(-S/2,S/2,n); r=np.ones(n)
    for k in range(lobes):                              # each lobe: rounded, the middle one longest
        a,b=edges[k],edges[k+1]; inside=(t>=a)&(t<=b); u=(t[inside]-a)/(b-a); mid=abs(k-(lobes-1)/2)/((lobes-1)/2)
        r[inside]=length*(1-(1-side)*mid)*rng.uniform(.95,1.04)*(.82+.18*np.sin(np.pi*u)**.6)
        cuts=np.linspace(a,b,teeth+1)[1:-1]+rng.normal(0,np.radians(.9),teeth-1)      # small teeth along the lobe
        for c in cuts: r-=tooth*rng.uniform(.75,1.2)*np.exp(-((t-c)/np.radians(1.9))**2)
    for c in edges[1:-1]: r-=notch*np.exp(-((t-c)/np.radians(3.2))**2)                 # deep, narrow cuts between lobes
    edge=np.clip((np.abs(t)-(S/2-np.radians(14)))/np.radians(14),0,1); r*=1-.38*edge*edge*(3-2*edge)              # rounded shoulders where the fan meets its wedge
    outer=np.c_[np.sin(t)*r,np.cos(t)*r]                                                   # angle 0 = straight down
    ends=[outer[0],outer[-1]]; side_l=np.linspace([0,0],ends[0],40)*[1,1]; side_r=np.linspace(ends[1],[0,0],40)
    bow=lambda p,s:p+np.c_[np.sin(np.linspace(0,np.pi,len(p)))*s,np.zeros(len(p))]                 # slightly curved wedge sides
    return np.vstack([bow(side_l,-.04),outer,bow(side_r,.04)])
def fan_veins(spread=145,lobes=3,seed=7):
    """Centre lines (x, y, width share) from the base to each lobe, with a pair of side veins on each."""
    rng=np.random.default_rng(seed); S=np.radians(spread); edges=np.linspace(-S/2,S/2,lobes+1); edges[1:-1]+=rng.normal(0,np.radians(2.5),lobes-1); out=[]
    for k in range(lobes):
        c=(edges[k]+edges[k+1])/2; d=np.array([np.sin(c),np.cos(c)]); out.append([(*(d*.06),.8),(*(d*.45),1),(*(d*.82),.42)])
        for f,s in ((.5,-1),(.62,1)):                    # side veins start well away from the base, so the veins do not crowd there
            p=d*f; q=np.array([np.sin(c+s*.42),np.cos(c+s*.42)])*.24; out.append([(*p,.45),(*(p+q*.55),.42),(*(p+q),.22)])
    return out

def outline(pts,n=14):
    """Closed curve through the points: round everywhere, but sharp at the notches."""
    p=np.array([q[:2] for q in pts],float); N=len(p); sharp=[len(q)>2 for q in pts]; s=np.linspace(0,1,n,endpoint=False)[:,None]; out=[]
    for i in range(N):
        a,b,c,d=p[i-1],p[i],p[(i+1)%N],p[(i+2)%N]; far=np.hypot(*(c-b)); go=lambda v:v/max(np.hypot(*v),1e-6)*far
        leave=(c-b)*.9 if sharp[i] else go(c-a); arrive=(c-b)*.9 if sharp[(i+1)%N] else go(d-b)
        out.append((2*s**3-3*s**2+1)*b+(s**3-2*s**2+s)*leave+(3*s**2-2*s**3)*c+(s**3-s**2)*arrive)
    return np.vstack(out)
def line(pts,n=260):
    """Smooth (x, y, width) along a centre line."""
    p=np.array(pts,float); t=np.r_[0,np.cumsum(np.hypot(*np.diff(p[:,:2],axis=0).T))]; s=np.linspace(0,t[-1],n); xy=CubicSpline(t,p[:,:2])(s) if len(p)>2 else np.c_[np.interp(s,t,p[:,0]),np.interp(s,t,p[:,1])]
    return np.c_[xy,np.interp(s,t,p[:,2])]
