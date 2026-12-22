"""Build everything:  python scripts/trace.py

Needs: the Python packages in requirements.txt, and Node.js (svgo runs through npx).
HOW_TO_CHANGE_THE_LOGO.md shows how to install them and run this file.

compose.py draws the logo; it is saved as dumpling-composite.png, and vtracer turns it into
dumpling-raw.svg and, part by part, into dist/logo-*.svg. The three logos are the same drawing in
one colour each: black, cream and chili red. The chili one has a light yellow dumpling, a green coriander
with darker veins and light rims, and a soft blush that fades out (left out of the composite and the raw
trace, as a fade cannot be traced); the one-colour logos have three small lines on each cheek instead. Each part
keeps its name (steam, coriander, face, chili-oil, title ...), so it can be selected by name in Inkscape, Illustrator or Figma. preview.html is
rebuilt at the end, and so is Vernon_Logo_Pack, the folder with PNG, JPG, PDF and SVG files for the client.
"""
import re, shutil, subprocess, numpy as np, cv2, vtracer
from scipy.ndimage import binary_fill_holes
import compose as C
from palette import INK, CREAM, CHILI, HERB, DOUGH, VEIN, RIM, BLUSH, BLUSH_OPACITY, BLUSH_FADE, mix

PRINT_WIDTH=120      # mm: the size the files open and print at by default; scales freely without losing quality

OPT=dict(hierarchical='cutout',mode='spline',simplify=1.5,filter_speckle=10,corner_threshold=60,length_threshold=4.0,splice_threshold=45,path_precision=2)
img=C.img; ink=(img==C.INK).all(-1); red=(img==C.RED).all(-1)

# ---- sort the ink into named parts ----
k=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
grow=lambda m,n:cv2.dilate(m.astype(np.uint8),k(n))>0
part={name:np.zeros_like(ink) for name in ('outline','details','face','soup-marks','steam','title')}
drawn=C.STEAM|C.TITLE
part['steam']=ink&C.STEAM; part['title']=ink&C.TITLE
n,lab,st,cen=cv2.connectedComponentsWithStats((ink&~drawn).astype(np.uint8),connectivity=8)
for i in range(1,n):
    x,y,w,h,area=st[i]; sl=np.s_[max(y-4,0):y+h+4,max(x-4,0):x+w+4]; s=lab[sl]==i
    cx,cy=cen[i]-[C.OX,C.OY]
    if area>40000: name='outline'
    elif (C.MARKS[sl]&s).any(): name='soup-marks'
    elif 770<cx<1270 and 325<cy<520: name='face'
    else: name='details'
    part[name][sl]|=s
print({a:cv2.connectedComponents(m.astype(np.uint8))[0]-1 for a,m in part.items()})

# the soup runs 5 units under the outlines, so no hairline gap shows, and has the ripples and flakes cut out
part['chili-oil']=(red|(grow(red,11)&part['outline']))&~grow(part['soup-marks'],5)
del part['soup-marks']
logo=np.any(list(part.values()),axis=0)

# whole drawing in one go, as a picture and as one raw trace
greens=[(C.CORIANDER,HERB),(C.LIGHT,mix(HERB,*RIM)),(C.VEINS,mix(HERB,*VEIN))]                          # leaves, then their light rims, then their veins

# the dumpling's own colour: the white inside its outline, found from a point inside each piece. It reaches 3 units under the lines
# and the soup, so no hairline gap shows, but never into the other white parts: the towel, the plate, the shine on the soup
paper=~logo&~np.any([m for m,_ in greens],axis=0)
lab=cv2.connectedComponents(paper.astype(np.uint8),connectivity=4)[1]; pieces=[lab[y+C.OY,x+C.OX] for x,y in C.DOUGH_AT]
assert all(pieces) and len(set(pieces))==len(pieces) and lab[0,0] not in pieces, 'a point in DOUGH_AT is not inside the dumpling'
dough=np.isin(lab,pieces); dough=binary_fill_holes(dough|(grow(dough,7)&~grow(paper&~dough,9)))

picture=np.where(logo[...,None],C.RED,C.WHITE).astype(np.uint8)
picture[dough&~logo]=[int(DOUGH[i:i+2],16) for i in (5,3,1)]
for m,h in greens: picture[m&~part['outline']]=[int(h[i:i+2],16) for i in (5,3,1)]
cv2.imwrite('dumpling-composite.png',picture)
vtracer.Config(clustering='color-cluster',color_precision=8,palette=list(dict.fromkeys([CHILI,DOUGH,*(h for _,h in greens),'#FFFFFF'])),**OPT).convert_file('dumpling-composite.png','dumpling-raw.svg')

# ---- trace each part and write the files ----
P=200                 # empty margin around the drawing, about 5% of its width
ys,xs=np.where(logo); x0,y0=xs.min()-P,ys.min()-P
W,H=int(np.ptp(xs))+1+2*P,int(np.ptp(ys))+1+2*P
crop=lambda m:np.pad(m,P)[y0+P:y0+P+H,x0+P:x0+P+W]          # padded, as the margin may reach past the canvas
def trace(mask):
    g=np.where(crop(mask),0,255).astype(np.uint8); rgba=np.dstack([g,g,g,np.full_like(g,255)])
    return ''.join(f'<path d="{d}"/>' for d in re.findall(r'<path d="([^"]+)"',vtracer.Config(clustering='bw',**OPT).convert_pixels(rgba.tobytes(),W,H)))
paths={a:trace(part[a]) for a in ('chili-oil','outline','details','face','steam','title')}      # in drawing order: the hand's outline covers the end of the stem
fade='<defs><radialGradient id="blush-fade">'+''.join(f'<stop offset="{at:g}" stop-color="{BLUSH or CHILI}" stop-opacity="{share*BLUSH_OPACITY:.3f}"/>' for at,share in BLUSH_FADE)+'</radialGradient></defs>'
spots=''.join('<ellipse cx="{0}" cy="{1}" rx="{2:g}" ry="{3:g}" transform="rotate({4} {0} {1})"/>'.format(x+C.OX-x0,y+C.OY-y0,C.CHEEK_SIZE[0]/2,C.CHEEK_SIZE[1]/2,C.CHEEK_TILT) for x,y in C.CHEEKS)
cheek_lines=trace(C.BLUSH_LINES)
(leaves,_),(rims,light),(veins,dark)=[(trace(m),h) for m,h in greens]
sprig=f'<g id="coriander" fill="{HERB}">{leaves}<g id="leaf-light" fill="{light}">{rims}</g><g id="leaf-veins" fill="{dark}">{veins}</g></g>'
sprig_lines=f'<g id="coriander">{trace(C.STUB)}{veins}</g>'
skin=f'<g id="dumpling" fill="{DOUGH}">{trace(dough)}</g>'                                                  # under everything, the blush included
SIZE=f'width="{PRINT_WIDTH}mm" height="{round(PRINT_WIDTH*H/W,1)}mm"'
for name,colour in (('black',INK),('white',CREAM),('chili',CHILI)):
    chili=name=='chili'
    body=f'{skin}<g id="blush" fill="url(#blush-fade)">{spots}</g>' if chili else f'<g id="blush">{cheek_lines}</g>'
    for a,d in paths.items(): body+=f'<g id="{a}">{d}</g>'+(a=='chili-oil')*(sprig if chili else sprig_lines)      # the sprig lies on the soup, under the hand
    open(f'dist/logo-{name}.svg','w',encoding='utf8').write(f'<svg xmlns="http://www.w3.org/2000/svg" {SIZE} viewBox="0 0 {W} {H}">{fade if chili else ""}<g id="logo" fill="{colour}">{body}</g></svg>')
print('viewBox',W,H,'ratio',round(W/H,2))

svgo=[shutil.which('svgo')] if shutil.which('svgo') else [shutil.which('npx'),'--yes','svgo@4.1.0']     # the svgo version that made the current files
subprocess.run([*svgo,'--quiet','--config','scripts/svgo.config.mjs','-f','dist'],check=True)
import preview, pack; pack.build()
