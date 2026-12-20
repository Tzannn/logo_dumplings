"""Build everything:  python scripts/trace.py

Needs: pip install vtracer numpy opencv-python-headless scipy   and Node.js (svgo runs through npx)

compose.py draws dumpling-composite.png, vtracer turns it into dumpling-raw.svg and, part by part,
into dist/logo-*.svg. Each part keeps its name (steam, coriander, face, chili-oil ...), so it can be
selected by name in Inkscape, Illustrator or Figma. preview.html is rebuilt at the end.
"""
import re, shutil, subprocess, numpy as np, cv2, vtracer
import compose as C
from palette import INK, CREAM, CHILI

OPT=dict(hierarchical='cutout',mode='spline',simplify=1.5,filter_speckle=10,corner_threshold=60,length_threshold=4.0,splice_threshold=45,path_precision=2)
img=C.img; ink=(img==C.INK).all(-1); red=(img==C.RED).all(-1)

# whole drawing in one go: ink / red / white
vtracer.Config(clustering='color-cluster',color_precision=8,palette=['#000000',CHILI,'#FFFFFF'],**OPT).convert_file('dumpling-composite.png','dumpling-raw.svg')

# ---- sort the ink into named parts ----
k=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
grow=lambda m,n:cv2.dilate(m.astype(np.uint8),k(n))>0
part={name:np.zeros_like(ink) for name in ('outline','details','face','soup-marks','steam','coriander','swish')}
drawn=C.STEAM|C.CORIANDER|C.SWISH
part['steam']=ink&C.STEAM; part['swish']=ink&C.SWISH; part['coriander']=ink&C.CORIANDER
n,lab,st,cen=cv2.connectedComponentsWithStats((ink&~drawn).astype(np.uint8),connectivity=8)
for i in range(1,n):
    x,y,w,h,area=st[i]; sl=np.s_[max(y-4,0):y+h+4,max(x-4,0):x+w+4]; s=lab[sl]==i
    ring=grow(s,5)&~s; cx,cy=cen[i]-[C.OX,C.OY]
    if area>40000: name='outline'
    elif red[sl][ring].mean()>.5: name='soup-marks'
    elif 770<cx<1270 and 325<cy<520: name='face'
    else: name='details'
    part[name][sl]|=s
part['outline']|=grow(part['outline'],5)&ink          # tiny overlap where the stem meets the hand
print({a:cv2.connectedComponents(m.astype(np.uint8))[0]-1 for a,m in part.items()})

# the red runs 2 units under the outlines and fully under the soup marks, so no hairline gaps show
soup=red|(grow(red,5)&ink)|part['soup-marks']
# one-colour logos: solid soup with the soup marks and oil shine cut out of it
solid=(part['outline']|soup|red)&~grow(part['soup-marks'],5)
mono=solid|part['details']|part['face']|part['steam']|part['coriander']|part['swish']

# ---- trace each part and write the files ----
ys,xs=np.where(ink|red); P=6; x0,y0=xs.min()-P,ys.min()-P; W,H=int(np.ptp(xs))+1+2*P,int(np.ptp(ys))+1+2*P
crop=lambda m:m[y0:y0+H,x0:x0+W]
def trace(mask):
    g=np.where(crop(mask),0,255).astype(np.uint8); rgba=np.dstack([g,g,g,np.full_like(g,255)])
    return ''.join(f'<path d="{d}"/>' for d in re.findall(r'<path d="([^"]+)"',vtracer.Config(clustering='bw',**OPT).convert_pixels(rgba.tobytes(),W,H)))
group=lambda name,d,fill='':f'<g id="{name}"{fill}>{d}</g>'
T={a:trace(m) for a,m in part.items()}; small=''.join(group(a,T[a]) for a in ('details','face','steam','coriander','swish'))
def write(name,body): open(f'dist/{name}.svg','w',encoding='utf8').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">{body}</svg>')
one=group('outline-and-soup',trace(solid))+small
write('logo-black',group('ink',one,f' fill="{INK}"')); write('logo-white',group('ink',one,f' fill="{CREAM}"'))
write('logo-chili',group('chili-oil',trace(soup),f' fill="{CHILI}"')+group('ink',group('outline',T['outline'])+group('soup-marks',T['soup-marks'])+small,f' fill="{INK}"'))
print('viewBox',W,H,'ratio',round(W/H,2))

svgo=[shutil.which('svgo')] if shutil.which('svgo') else [shutil.which('npx'),'--yes','svgo']
subprocess.run([*svgo,'--quiet','--config','scripts/svgo.config.mjs','-f','dist'],check=True)
import preview
