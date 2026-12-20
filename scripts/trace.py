"""dumpling-composite.png -> dumpling-raw.svg (vtracer) -> build/*.svg (cropped, recoloured; svgo runs next)."""
import re, os, numpy as np, cv2, vtracer
OPT=dict(hierarchical='cutout',mode='spline',simplify=1.5,filter_speckle=10,corner_threshold=60,length_threshold=4.0,splice_threshold=45,path_precision=2)
INK,CREAM,CHILI='#141414','#F7F3EB','#B8291E'
os.makedirs('build',exist_ok=True); os.makedirs('dist',exist_ok=True)
img=cv2.imread('dumpling-composite.png')
ink=(img==(0,0,0)).all(-1); red=(img==(30,41,184)).all(-1)

# 1. raw trace: ink / red / white, cutout mode so shapes carry real holes instead of white patches
vtracer.Config(clustering='color-cluster',color_precision=8,palette=['#000000','#B8291E','#FFFFFF'],**OPT).convert_file('dumpling-composite.png','dumpling-raw.svg')
raw=open('dumpling-raw.svg',encoding='utf8').read()
paths=re.findall(r'<path d="([^"]+)" fill="#(\w{6})"',raw)
print('raw paths',len(paths),sorted({f for _,f in paths}))
rgb=lambda h:[int(h[i:i+2],16) for i in (0,2,4)]
inkpaths=[d for d,f in paths if max(rgb(f))<90]        # white (background included) and red dropped

def trace(mask,name):
    cv2.imwrite(f'build/{name}.png',np.where(mask,0,255).astype(np.uint8))
    vtracer.Config(clustering='bw',**OPT).convert_file(f'build/{name}.png',f'build/{name}.svg')
    r=re.findall(r'<path d="([^"]+)" fill="#\w+"',open(f'build/{name}.svg',encoding='utf8').read())
    os.remove(f'build/{name}.png'); os.remove(f'build/{name}.svg'); return r

k=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
# 2. floating ripples/flakes: ink islands sitting in the soup
n,lab,st,_=cv2.connectedComponentsWithStats(ink.astype(np.uint8),connectivity=8)
knock=np.zeros_like(ink)
for i in range(1,n):
    x,y,w,h=st[i,:4]; sl=np.s_[max(y-4,0):y+h+4,max(x-4,0):x+w+4]; s=lab[sl]==i
    ring=(cv2.dilate(s.astype(np.uint8),k(5))>0)&~s
    if red[sl][ring].mean()>.5 and st[i,4]<40000: knock[sl]|=s
print('floating soup marks',len(np.unique(lab[knock])))

# 3. red runs 2 units under the ink outlines and fully under floating marks, so no hairline gap shows between the colours
under=red|((cv2.dilate(red.astype(np.uint8),k(5))>0)&ink)|knock
redpaths=trace(under,'red')

# 4. one-colour: solid soup with those marks knocked out of it
mono=(ink|red)&~(cv2.dilate(knock.astype(np.uint8),k(5))>0)
monopaths=trace(mono,'mono')

ys,xs=np.where(ink|red); P=6
x0,y0,w,h=xs.min()-P,ys.min()-P,np.ptp(xs)+1+2*P,np.ptp(ys)+1+2*P
def write(name,layers):
    g=''.join(f'<g fill="{c}">'+''.join(f'<path d="{d}"/>' for d in ps)+'</g>' for c,ps in layers)
    open(f'build/{name}.svg','w',encoding='utf8').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}"><g transform="translate({-x0} {-y0})">{g}</g></svg>')
write('logo-black',[(INK,monopaths)]); write('logo-white',[(CREAM,monopaths)]); write('logo-chili',[(CHILI,redpaths),(INK,inkpaths)])
np.savez_compressed('build/masks.npz',ink=ink[y0:y0+h,x0:x0+w],red=red[y0:y0+h,x0:x0+w],mono=mono[y0:y0+h,x0:x0+w])
print('viewBox',w,h,'ratio',round(w/h,2))
