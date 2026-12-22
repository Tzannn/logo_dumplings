"""Build Vernon_Logo_Pack, the folder for the client, from the three logos in dist/:  python scripts/pack.py

Needs: pip install numpy opencv-python-headless   and Chrome or Edge (it prints the overview page to PDF).
The pictures and the print PDFs are drawn straight from the SVGs, so the pack always matches dist/."""
import cmath, math, re, shutil, subprocess, tempfile, time, zlib, xml.etree.ElementTree as ET, numpy as np, cv2
from pathlib import Path
from inks import inks

PACK=Path('Vernon_Logo_Pack'); PHONE,PRINT,WEB='01_Phone_and_Social','02_For_Print_Shops','03_For_Web_and_Designers'
PNG_WIDTH=3000        # pixels: sharp on any screen, and up to 25 cm wide on paper
AVATAR=2000           # pixels, square
CIRCLE=.93            # share of the profile picture's circle that the logo may fill: apps crop the square to a circle

# ---- reading the SVGs ----
NUM=r'[-+]?(?:\d*\.\d+|\d+)(?:e[-+]?\d+)?'; ARC=re.compile(rf'({NUM})[\s,]*({NUM})[\s,]*({NUM})[\s,]*([01])[\s,]*([01])[\s,]*({NUM})[\s,]*({NUM})')
SIZE=dict(M=2,L=2,H=1,V=1,C=6,S=4,Q=4,T=2)
def arc(p,q,rx,ry,turn,large,sweep):
    """An elliptical arc from p to q as curves with two handles."""
    if p==q: return []
    if not rx or not ry: return [('L',q)]
    e=cmath.exp(1j*math.radians(turn)); d=(p-q)/2/e; x,y=d.real/rx,d.imag/ry; far=abs(complex(x,y))
    if far>1: rx,ry,x,y=rx*far,ry*far,x/far,y/far
    c=(1 if large!=sweep else -1)*math.sqrt(max(1/(x*x+y*y)-1,0))*complex(y,-x); a=cmath.phase(complex(x,y)-c); da=cmath.phase(complex(-x,-y)-c)-a
    if sweep and da<0: da+=2*math.pi
    if not sweep and da>0: da-=2*math.pi
    n=max(1,math.ceil(abs(da)/(math.pi/2)-1e-9)); h=4/3*math.tan(da/n/4); at=lambda u:complex(rx*(c+u).real,ry*(c+u).imag)*e+(p+q)/2; out=[]
    for i in range(n):
        u,v=cmath.exp(1j*(a+da*i/n)),cmath.exp(1j*(a+da*(i+1)/n)); out.append(('C',at(u*(1+1j*h)),at(v*(1-1j*h)),q if i==n-1 else at(v)))
    return out
def steps(d):
    """Path data as plain steps in absolute coordinates: M point, L point, C handle handle point, Z. Points are complex numbers."""
    out=[]; p=start=handle=0j; before=''
    for c,args in re.findall(r'([MLHVCSQTAZmlhvcsqtaz])([^A-DF-Za-df-z]*)',d):
        k=c.upper(); rel=c.islower()
        if k=='Z': out.append(('Z',)); p=start; before=k; continue
        v=[float(x) for x in re.findall(NUM,args)]; rows=[[float(x) for x in r] for r in ARC.findall(args)] if k=='A' else [v[i:i+SIZE[k]] for i in range(0,len(v),SIZE[k])]
        for j,r in enumerate(rows):
            o=p if rel else 0j; pts=[o+complex(*r[i:i+2]) for i in range(0,len(r),2)] if k in 'MLCSQT' else []
            if k=='H': q=complex(r[0]+o.real,p.imag); new=[('L',q)]
            elif k=='V': q=complex(p.real,r[0]+o.imag); new=[('L',q)]
            elif k=='A': q=o+complex(*r[5:]); new=arc(p,q,*r[:3],*map(int,r[3:5]))
            else:
                q=pts[-1]
                if k in 'ML': new=[('M' if k=='M' and j==0 else 'L',q)]; start=q if k=='M' and j==0 else start
                else:
                    mirror=2*p-handle if before and before in ('CS' if k in 'CS' else 'QT') else p
                    if k in 'CS': a,b=(pts[0] if k=='C' else mirror),pts[-2]; handle=b
                    else: handle=pts[0] if k=='Q' else mirror; a,b=p+(handle-p)*2/3,q+(handle-q)*2/3
                    new=[('C',a,b,q)]
            out+=new; p=q; before=k
    return out
class Logo:
    """One logo from dist/: its shapes as (colour, steps) in drawing order, the soft spots of the blush, and its size."""
    def __init__(self,name):
        self.name=name; self.file=Path('dist')/f'logo-{name}.svg'; self.text=self.file.read_text(encoding='utf8'); root=ET.fromstring(self.text)
        self.w,self.h=map(float,root.get('viewBox').split()[2:]); self.mm=float(root.get('width').removesuffix('mm'))
        fades={g.get('id'):[(float(s.get('offset')),s.get('stop-color').upper(),float(s.get('stop-opacity',1))) for s in g] for g in root.iter() if g.tag.endswith('radialGradient')}
        self.fill={}; self.spots=[]; self.washes=[]      # colour of every named part; soft spots as (centre x, y, radius x, y, turn, fade);
        self.under=0; drawn=[0]                          # washes as (colour, strength, layers); and how many shapes lie under both: the dumpling's own colours
        def walk(el,fill=None):
            fill=el.get('fill',fill); kind=el.tag.split('}')[-1]
            if el.get('id') and fill: self.fill[el.get('id')]=fill.upper()
            if any(c.get('fill-opacity') for c in el):   # the shading: stacked see-through layers, as (opacity, steps), that are shown together at one strength
                if not self.washes: self.under=drawn[0]
                self.washes.append((fill.upper(),float(el.get('opacity',1)),[(float(p.get('fill-opacity',1)),steps(p.get('d'))) for p in el])); return
            if kind=='path': assert not el.get('transform') and not el.get('fill-opacity'); drawn[0]+=1; yield fill.upper(),steps(el.get('d'))
            if kind=='ellipse':
                if not self.spots and not self.washes: self.under=drawn[0]
                turn=re.fullmatch(r'rotate\(([-\d.]+)[ ,]([-\d.]+)[ ,]([-\d.]+)\)',el.get('transform')); spot=[float(el.get(k)) for k in ('cx','cy','rx','ry')]; assert abs(float(turn[2])-spot[0])+abs(float(turn[3])-spot[1])<1
                self.spots.append((*spot,float(turn[1]),fades[re.fullmatch(r'url\(#(.+)\)',fill)[1]]))
            for c in el: yield from walk(c,fill)
        self.shapes=list(walk(root)); self.colours=list(dict.fromkeys(c for c,_ in self.shapes)); self.colour=self.fill['logo']
    def outlines(self,shape):
        """The shape as closed polygons, fine enough for any size used here."""
        rings=[]
        for s in shape:
            if s[0]=='M': rings.append([s[1]])
            elif s[0]=='L': rings[-1].append(s[1])
            elif s[0]=='C':
                p=rings[-1][-1]; a,b,q=s[1:]; n=int(np.clip((abs(a-p)+abs(b-a)+abs(q-b))/4,4,80)); t=np.linspace(0,1,n+1)[1:]; rings[-1]+=list((1-t)**3*p+3*(1-t)**2*t*a+3*(1-t)*t*t*b+t**3*q)
        return [np.c_[np.real(r),np.imag(r)] for r in rings]
    def circle(self):
        """Circle around the drawing, from the middle of it: centre x, centre y, radius."""
        p=np.vstack([o for _,s in self.shapes for o in self.outlines(s)]); x,y=(p.min(0)+p.max(0))/2; return x,y,np.hypot(*(p-[x,y]).T).max()

# ---- pictures ----
rgb=lambda h:tuple(int(h[i:i+2],16) for i in (1,3,5))
def picture(logo,width,height,scale,left=0,top=0):
    """Draw the logo at 4x size, then shrink it for smooth edges: first the dumpling's own colours, then its shading, then the
    blush, then everything else. Returns its colour and how solid each pixel is (0 to 1)."""
    bgr=lambda h:np.array(rgb(h)[::-1],np.float32)
    def layer(shapes):                                   # colour times how solid, and how solid
        colours=list(dict.fromkeys(c for c,_ in shapes)); big=np.zeros((height*4,width*4),np.uint8)
        for colour,shape in shapes: cv2.fillPoly(big,[np.round((o*scale+[left,top])*64-8).astype(np.int32) for o in logo.outlines(shape)],colours.index(colour)+1,cv2.LINE_8,4)
        cover=[cv2.resize((big==i+1).astype(np.uint8)*255,(width,height),interpolation=cv2.INTER_AREA).astype(np.float32)/255 for i in range(len(colours))]
        return sum((c[...,None]*bgr(h) for c,h in zip(cover,colours)),np.zeros((height,width,3),np.float32)),np.minimum(sum(cover,np.zeros((height,width),np.float32)),1)
    mix,solid=layer(logo.shapes[:logo.under])
    for colour,strength,stack in logo.washes:            # the layers of the shading build up first, then show together
        rings=[[o*scale+[left,top] for o in logo.outlines(s)] for _,s in stack]; p=np.vstack(sum(rings,[]))
        (x0,y0),(x1,y1)=np.maximum(np.floor(p.min(0)).astype(int)-2,0),np.minimum(np.ceil(p.max(0)).astype(int)+2,[width,height]); wash=np.zeros((y1-y0,x1-x0),np.float32)
        for (a,_),r in zip(stack,rings):
            one=np.zeros(wash.shape,np.uint8); cv2.fillPoly(one,[np.round((o-[x0,y0]-.5)*16).astype(np.int32) for o in r],255,cv2.LINE_AA,4); wash+=one.astype(np.float32)/255*a*(1-wash)
        wash*=strength; sl=np.s_[y0:y1,x0:x1]; mix[sl]=wash[...,None]*bgr(colour)+(1-wash[...,None])*mix[sl]; solid[sl]=wash+(1-wash)*solid[sl]
    for cx,cy,rx,ry,turn,fade in logo.spots:             # the blush lies on the shading, under everything else
        a=math.radians(turn); far=max(rx,ry); (x0,x1),(y0,y1)=[[int(np.clip((c+d)*scale+o,0,n)) for d in (-far,far)] for c,o,n in ((cx,left,width),(cy,top,height))]
        x=(np.arange(x0,x1)+.5-left)/scale-cx; y=((np.arange(y0,y1)+.5-top)/scale-cy)[:,None]; r=np.hypot((x*math.cos(a)+y*math.sin(a))/rx,(y*math.cos(a)-x*math.sin(a))/ry)
        glow=np.interp(r,[s[0] for s in fade],[s[2] for s in fade]).astype(np.float32); sl=np.s_[y0:y1,x0:x1]
        mix[sl]=glow[...,None]*bgr(fade[0][1])+(1-glow[...,None])*mix[sl]; solid[sl]=glow+(1-glow)*solid[sl]
    top,cover=layer(logo.shapes[logo.under:]); mix=top+(1-cover[...,None])*mix; solid=cover+(1-cover)*solid
    return np.where(solid[...,None]>0,mix/np.maximum(solid,1e-6)[...,None],bgr(logo.colour)),solid      # see-through pixels keep the logo's colour, so no dark rim can appear
def save(path,img,*options):
    ok,data=cv2.imencode(path.suffix,img,list(options)); assert ok; path.write_bytes(data.tobytes())
def png(logo,path):
    w,h=PNG_WIDTH,round(PNG_WIDTH*logo.h/logo.w); colour,solid=picture(logo,w,h,w/logo.w); save(path,np.round(np.dstack([colour,solid*255])).astype(np.uint8),cv2.IMWRITE_PNG_COMPRESSION,9)
def avatar(logo,path):
    x,y,r=logo.circle(); k=AVATAR/2*CIRCLE/r; colour,solid=picture(logo,AVATAR,AVATAR,k,AVATAR/2-x*k,AVATAR/2-y*k); s=solid[...,None]
    save(path,np.round(colour*s+255*(1-s)).astype(np.uint8),cv2.IMWRITE_JPEG_QUALITY,95,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444)

# ---- PDFs for print shops: only outlines and CMYK inks, no fonts and no pictures ----
on_paper=lambda h,strength:'#%02X%02X%02X'%tuple(round(255+(v-255)*strength) for v in rgb(h))      # how a see-through colour looks on white
def vector_pdf(logo,path):
    k=logo.mm/logo.w*72/25.4; xy=lambda *ps:' '.join(f'{round(v,2):g}' for p in ps for v in (p.real,p.imag)); states=[]; more=[]
    lines=lambda shape:['h' if s[0]=='Z' else f'{xy(*s[1:])} {s[0].lower()}' for s in shape]
    def paint(shapes):
        out=[]; ink=None
        for colour,shape in shapes:
            if colour!=ink: out.append(' '.join(f'{v/100:g}' for v in inks(colour))+' k'); ink=colour
            out+=lines(shape)+['f']
        return out
    def add(head,content): more.append(f'<< {head} /Filter /FlateDecode /Length {len(content)} >>\nstream\n'.encode()+content+b'\nendstream'); return 5+len(more)      # one more object, and its number
    def soft(name,content,resources=''):                 # a soft mask: a grey picture of how much gets through, from 0 to 1
        n=add(f'/Type /XObject /Subtype /Form /BBox [0 0 {logo.w:g} {logo.h:g}] /Group << /S /Transparency /CS /DeviceGray >> /Resources << {resources} >>',zlib.compress('\n'.join(content).encode(),9))
        states.append(f'/{name} << /SMask << /S /Luminosity /G {n} 0 R >> >>'); return f'q /{name} gs'
    draw=[f'{k:.6f} 0 0 {-k:.6f} 0 {logo.h*k:.4f} cm',*paint(logo.shapes[:logo.under])]      # first the dumpling's own colours, then its shading, then the blush, then the rest
    for i,(colour,strength,stack) in enumerate(logo.washes):      # the shading: one ink mix, let through by a mask that holds the finished strength of every layer
        grey=[]; c=0
        for a,s in stack: c+=a*(1-c); grey+=[f'{c*strength:.4f} g',*lines(s),'f']
        draw+=[soft(f'Shade{i}',grey),*paint([(colour,stack[0][1])]),'Q']
    peak=logo.spots[0][5][0][2] if logo.spots else 0
    if peak:                                             # the blush: one ink mix, let through by a soft mask that fades like the gradient. The mix is
        fade=logo.spots[0][5]; tone=fade[0][1]           # halfway between the colour itself and its tint, so the cheeks stay warm both in print and in PDF viewers
        mix=[min((a+b/peak)/2,100)/100 for a,b in zip(inks(tone),inks(on_paper(tone,peak)))]; ink=' '.join(f'{v:.3g}' for v in mix)+' k'; mask=[]; ovals=[]
        for cx,cy,rx,ry,turn,_ in logo.spots:
            c=complex(cx,cy); e=cmath.exp(1j*math.radians(turn)); p,q=c+rx*e,c-rx*e; mask.append(f'q {xy(rx*e,ry*e*1j,c)} cm /Fade sh Q'); ovals+=[f'{xy(p)} m',*(f'{xy(*s[1:])} c' for s in arc(p,q,rx,ry,turn,0,1)+arc(q,p,rx,ry,turn,0,1)),'h f']
        table=b''.join(round(v*65535).to_bytes(2,'big') for v in np.interp(np.linspace(0,1,129),[s[0] for s in fade],[s[2] for s in fade]))
        n=add('/FunctionType 0 /Domain [0 1] /Range [0 1] /Size [129] /BitsPerSample 16',zlib.compress(table,9))
        draw+=[soft('Soft',mask,f'/Shading << /Fade << /ShadingType 3 /ColorSpace /DeviceGray /Coords [0 0 0 0 0 1] /Function {n} 0 R >> >>'),ink,*ovals,'Q']
    draw+=paint(logo.shapes[logo.under:]); extra=f'/ExtGState << {" ".join(states)} >>' if states else ''
    data=zlib.compress('\n'.join(draw).encode(),9); box=f'[0 0 {logo.w*k:.3f} {logo.h*k:.3f}]'; title='\ufeff'+f'抄舒服 logo, {logo.name} version'; group='/Group << /S /Transparency /CS /DeviceCMYK >> ' if states else ''
    objects=[b'<< /Type /Catalog /Pages 2 0 R /ViewerPreferences << /DisplayDocTitle true >> >>',b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>',
             f'<< /Type /Page /Parent 2 0 R /MediaBox {box} /TrimBox {box} {group}/Resources << {extra} >> /Contents 4 0 R >>'.encode(),
             f'<< /Length {len(data)} /Filter /FlateDecode >>\nstream\n'.encode()+data+b'\nendstream',f'<< /Title <{title.encode("utf-16-be").hex()}> >>'.encode(),*more]
    out=b'%PDF-1.4\n%\xe2\xe3\xcf\xd3\n'; at=[]
    for i,o in enumerate(objects,1): at.append(len(out)); out+=b'%d 0 obj\n'%i+o+b'\nendobj\n'
    out+=b'xref\n0 %d\n0000000000 65535 f \n'%(len(objects)+1)+b''.join(b'%010d 00000 n \n'%a for a in at)+b'trailer\n<< /Size %d /Root 1 0 R /Info 5 0 R >>\nstartxref\n%d\n%%%%EOF\n'%(len(objects)+1,len(out))
    path.write_bytes(out)

# ---- the overview page, printed to PDF by the browser ----
CSS='''@page { size: A4; margin: 0 }
* { box-sizing: border-box; margin: 0 }
body { width: 210mm; height: 297mm; padding: 14mm 15mm 0; font: 9.5pt/1.45 "Segoe UI", system-ui, sans-serif; color: #2B2825; -webkit-print-color-adjust: exact; print-color-adjust: exact }
h1 { font-size: 25pt; font-weight: 600; line-height: 1.1; letter-spacing: -.01em }
h2 { margin: 7mm 0 3mm; font-size: 13pt; font-weight: 600 }
.lead { margin: 1.5mm 0 6mm; font-size: 11.5pt; color: #5C5750 }
b { font-weight: 600 }
.panel { display: flex; align-items: center; justify-content: center; border-radius: 2.5mm; overflow: hidden }
.panel svg { display: block }
.main { height: 79mm; border: .25mm solid #DDD7CC } .main svg { width: 112mm }
.three { display: grid; grid-template-columns: repeat(3, 1fr); gap: 0 5mm; margin-top: 5mm }
.three .panel { height: 38mm } .three .panel svg { width: 50mm }
.kraft { background: #D8C3A5 } .dark { background: #161616 } .soft { background: #E9E5DD }
.three .round { width: 33mm; height: 33mm; border-radius: 50%; background: #FFF; overflow: hidden } .three .round svg { width: 33mm }
figcaption { margin-top: 1.8mm } figcaption span { display: block; color: #5C5750 }
.colours { display: grid; grid-template-columns: repeat(5, 1fr); gap: 4mm }
.chip { height: 15mm; margin-bottom: 2mm; border-radius: 2.5mm } .chip.light { border: .25mm solid #DDD7CC }
.hex { font-size: 14pt; font-weight: 600; line-height: 1.25; letter-spacing: .01em } .codes { color: #5C5750; line-height: 1.4 }
.folders { display: grid; grid-template-columns: repeat(3, 1fr); gap: 5mm } .folders div { padding-top: 2mm; border-top: .5mm solid #2B2825 } .folders p { margin-top: 1mm; color: #5C5750 }'''
def overview(logos,path):
    chili,black,white=logos
    def inline(logo,box=None):
        tag=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{box or f"0 0 {logo.w:g} {logo.h:g}"}" role="img" aria-label="{logo.name} logo">'; return re.sub(r'(<(?:g|path)\b[^>]*?) id="[^"]*"',r'\1',re.sub(r'<svg[^>]*>',tag,logo.text,count=1))
    x,y,r=chili.circle(); r/=CIRCLE; red,green,(_,blush,peak)=chili.colour,chili.fill['coriander'],chili.spots[0][5][0]
    def chip(name,h,more=''): return f'<div><div class="chip{" light" if min(rgb(h))>200 else ""}" style="background:{h}"></div><b>{name}</b><div class="hex">{h}</div><div class="codes">RGB {" ".join(map(str,rgb(h)))}<br>CMYK {" ".join(map(str,inks(h)))}{more}</div></div>'
    page=f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Vernon Logo Pack</title><style>{CSS}</style></head><body>
<h1>Vernon Logo Pack</h1>
<p class="lead">Every version of the logo, its colours, and which folder to open.</p>
<figure><div class="panel main">{inline(chili)}</div><figcaption><b>logo-chili</b> <span style="display:inline">The main logo. Use it on white and light backgrounds.</span></figcaption></figure>
<div class="three">
<figure><div class="panel kraft">{inline(black)}</div><figcaption><b>logo-black</b><span>For one-colour printing, stamps and kraft paper.</span></figcaption></figure>
<figure><div class="panel dark">{inline(white)}</div><figcaption><b>logo-white</b><span>For dark backgrounds and photos.</span></figcaption></figure>
<figure><div class="panel soft"><div class="round">{inline(chili,f"{x-r:.0f} {y-r:.0f} {2*r:.0f} {2*r:.0f}")}</div></div><figcaption><b>avatar-chili</b><span>Profile picture for social media and WhatsApp.</span></figcaption></figure>
</div>
<h2>Colours</h2>
<div class="colours">{chip("Chili red",red,f"<br>Cheeks: {blush}, {peak:.0%} fade" if peak else "")}{chip("Dumpling",chili.fill["dumpling"],"".join(f"<br>Shading: {c}, {s:.0%} where deepest" for c,s,_ in chili.washes)) if "dumpling" in chili.fill else ""}{chip("Coriander green",green)}{chip("Black",black.colour)}{chip("Cream white",white.colour)}</div>
<h2>Which folder do I open?</h2>
<div class="folders">
<div><b>{PHONE}</b><p>For everyday use. The PNG logos have a see-through background. On WhatsApp, send them as a document to keep it.</p></div>
<div><b>{PRINT}</b><p>Forward this folder to your print shop for menus, signs, packaging or shirts. The logos stay sharp at any size.</p></div>
<div><b>{WEB}</b><p>Send this folder to your website developer or designer, or upload the logos to Canva.</p></div>
</div>
</body></html>'''
    places=[Path(p) for p in (r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',r'C:\Program Files\Microsoft\Edge\Application\msedge.exe',r'C:\Program Files\Google\Chrome\Application\chrome.exe','/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')]
    browser=next((str(p) for p in places if p.exists()),None) or shutil.which('chromium') or shutil.which('google-chrome')
    if not browser: raise SystemExit('Chrome or Edge is needed to make the overview PDF')
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:                # a browser profile of its own, so yours is not touched
        source,made=Path(tmp)/'overview.html',Path(tmp)/'overview.pdf'; source.write_text(page,encoding='utf8')
        subprocess.run([browser,'--headless=new','--disable-gpu','--no-first-run','--no-pdf-header-footer',f'--user-data-dir={tmp}/profile',f'--print-to-pdf={made}',source.as_uri()],check=True,timeout=60,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        for _ in range(200):                                                            # Edge returns at once and writes the file a moment later
            if made.exists() and made.read_bytes().rstrip().endswith(b'%%EOF'): break
            time.sleep(.2)
        else: raise SystemExit('The browser did not write the overview PDF')
        path.write_bytes(made.read_bytes())

def build():
    logos=[Logo(n) for n in ('chili','black','white')]; chili,black,white=logos
    for folder in (PHONE,PRINT,WEB): (PACK/folder).mkdir(parents=True,exist_ok=True)
    for l in logos: png(l,PACK/PHONE/f'logo-{l.name}-transparent.png'); shutil.copyfile(l.file,PACK/WEB/l.file.name)
    avatar(chili,PACK/PHONE/'avatar-chili-white-bg.jpg')
    for l in (chili,black): vector_pdf(l,PACK/PRINT/f'logo-{l.name}-vector.pdf')
    overview(logos,PACK/'00_Open_Me_First_Preview.pdf')
    for f in sorted(PACK.rglob('*')):
        if f.is_file(): print(f'{f.relative_to(PACK).as_posix():55}{f.stat().st_size/1024:7.0f} KB')
if __name__=='__main__': build()
