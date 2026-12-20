"""Build everything:  python scripts/trace.py

Needs: pip install vtracer numpy opencv-python-headless scipy   and Node.js (svgo runs through npx)

compose.py draws the logo; it is saved as dumpling-composite.png, and vtracer turns it into
dumpling-raw.svg and, part by part, into dist/logo-*.svg. The three logos are the same drawing in
one colour each: black, cream and chili red. Each part keeps its name (steam, coriander, face,
chili-oil ...), so it can be selected by name in Inkscape, Illustrator or Figma. preview.html is
rebuilt at the end.
"""
import re, shutil, subprocess, numpy as np, cv2, vtracer
import compose as C
from palette import INK, CREAM, CHILI

PRINT_WIDTH=120      # mm: the size the files open and print at by default; scales freely without losing quality

OPT=dict(hierarchical='cutout',mode='spline',simplify=1.5,filter_speckle=10,corner_threshold=60,length_threshold=4.0,splice_threshold=45,path_precision=2)
img=C.img; ink=(img==C.INK).all(-1); red=(img==C.RED).all(-1)

# ---- sort the ink into named parts ----
k=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
grow=lambda m,n:cv2.dilate(m.astype(np.uint8),k(n))>0
part={name:np.zeros_like(ink) for name in ('outline','details','face','soup-marks','steam','coriander')}
drawn=C.STEAM|C.CORIANDER
part['steam']=ink&C.STEAM; part['coriander']=ink&C.CORIANDER
n,lab,st,cen=cv2.connectedComponentsWithStats((ink&~drawn).astype(np.uint8),connectivity=8)
for i in range(1,n):
    x,y,w,h,area=st[i]; sl=np.s_[max(y-4,0):y+h+4,max(x-4,0):x+w+4]; s=lab[sl]==i
    cx,cy=cen[i]-[C.OX,C.OY]
    if area>40000: name='outline'
    elif (C.MARKS[sl]&s).any(): name='soup-marks'
    elif 770<cx<1270 and 325<cy<520: name='face'
    else: name='details'
    part[name][sl]|=s
part['outline']|=grow(part['outline'],5)&ink          # tiny overlap where the stem meets the hand
print({a:cv2.connectedComponents(m.astype(np.uint8))[0]-1 for a,m in part.items()})

# the soup runs 5 units under the outlines, so no hairline gap shows, and has the ripples and flakes cut out
part['chili-oil']=(red|(grow(red,11)&part['outline']))&~grow(part['soup-marks'],5)
del part['soup-marks']
logo=np.any(list(part.values()),axis=0)

# whole drawing in one go, as a picture and as one raw trace
cv2.imwrite('dumpling-composite.png',np.where(logo[...,None],C.RED,C.WHITE).astype(np.uint8))
vtracer.Config(clustering='color-cluster',color_precision=8,palette=[CHILI,'#FFFFFF'],**OPT).convert_file('dumpling-composite.png','dumpling-raw.svg')

# ---- trace each part and write the files ----
P=200                 # empty margin around the drawing, about 5% of its width
ys,xs=np.where(logo); x0,y0=xs.min()-P,ys.min()-P
W,H=int(np.ptp(xs))+1+2*P,int(np.ptp(ys))+1+2*P
crop=lambda m:np.pad(m,P)[y0+P:y0+P+H,x0+P:x0+P+W]          # padded, as the margin may reach past the canvas
def trace(mask):
    g=np.where(crop(mask),0,255).astype(np.uint8); rgba=np.dstack([g,g,g,np.full_like(g,255)])
    return ''.join(f'<path d="{d}"/>' for d in re.findall(r'<path d="([^"]+)"',vtracer.Config(clustering='bw',**OPT).convert_pixels(rgba.tobytes(),W,H)))
body=''.join(f'<g id="{a}">{trace(part[a])}</g>' for a in ('chili-oil','outline','details','face','steam','coriander'))
SIZE=f'width="{PRINT_WIDTH}mm" height="{round(PRINT_WIDTH*H/W,1)}mm"'
for name,colour in (('black',INK),('white',CREAM),('chili',CHILI)):
    open(f'dist/logo-{name}.svg','w',encoding='utf8').write(f'<svg xmlns="http://www.w3.org/2000/svg" {SIZE} viewBox="0 0 {W} {H}"><g id="logo" fill="{colour}">{body}</g></svg>')
print('viewBox',W,H,'ratio',round(W/H,2))

svgo=[shutil.which('svgo')] if shutil.which('svgo') else [shutil.which('npx'),'--yes','svgo']
subprocess.run([*svgo,'--quiet','--config','scripts/svgo.config.mjs','-f','dist'],check=True)
import preview
