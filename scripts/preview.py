"""Rebuild preview.html from dist/. The chili logo is embedded so its red, its green, the dumpling's colour, its shading and the blush can be changed live on the page."""
import re
from palette import CHILI, HERB, SHADE as PEACH, VEIN, RIM, BLUSH_FADE, mix
svg=open('dist/logo-chili.svg',encoding='utf8').read()
box=re.search(r'viewBox="([^"]+)"',svg)[1]; mm=re.search(r'width="[^"]+" height="[^"]+"',svg)[0]; body=re.search(r'<svg[^>]*>(.*)</svg>',svg,re.S)[1]
if 'id="shading"' not in body: body=body.replace('<g id="blush"',f'<g id="shading" fill="{PEACH}" opacity="0"></g><g id="blush"',1)      # SHADE_OPACITY is 0: no layers to show
def live(part,name):
    """Give this part its colour through --name, and return the colour the file has now."""
    global body
    tag=re.search(rf'<[^>]*id="{part}"[^>]*>',body)[0]; now=re.search(r'fill="(#[0-9a-fA-F]{6})"',tag)[1].upper()
    body=body.replace(tag,re.sub(r'fill="[^"]+"',f'fill="var(--{name})"',tag)); return now
RED,GREEN,DOUGH,TOWEL,SHADE=live('logo','chili'),live('coriander','herb'),live('dumpling','dough'),live('towel','towel'),live('shading','shade'); live('leaf-light','herb-light'); live('leaf-veins','herb-dark')
tag=re.search(r'<g id="shading"[^>]*>',body)[0]; now=re.search(r' opacity="([\d.]+)"',tag); STRENGTH=float(now[1]) if now else 1.0      # the shading's strength: the opacity of its group
body=body.replace(tag,(tag.replace(now[0],'') if now else tag).replace('<g ','<g opacity="var(--shade-opacity)" ',1))
greens=lambda h:f'--herb: {h}; --herb-light: {mix(h,*RIM)}; --herb-dark: {mix(h,*VEIN)}'      # a green with its light rims and its veins
centre=re.search(r'<radialGradient id="blush-fade".*?(<stop[^>]*>)',body)[1]; BLUSH=re.search(r'stop-color="([^"]+)"',centre)[1].upper(); BLUSH='same' if BLUSH==RED else BLUSH      # 'same' = the same colour as the red
strong=re.search(r'stop-opacity="([^"]+)"',centre); OPACITY=round(100*float(strong[1])) if strong else 100
fade=lambda name,colour:f'<radialGradient id="{name}">'+''.join(f'<stop offset="{at:g}" stop-color="{colour}" stop-opacity="{share:g}"/>' for at,share in BLUSH_FADE)+'</radialGradient>'      # at full strength: the page multiplies it by the opacity
body=re.sub(r'<radialGradient.*?</radialGradient>',fade('blush-fade','var(--blush)'),body); body=body.replace('<g id="blush"','<g id="blush" fill-opacity="var(--blush-opacity)"')
spots=re.search(r'<g id="blush"[^>]*>(.*?)</g>',body)[1]
REDS=[('Fresh chili oil',CHILI),('Bright street-stall','#E4391A'),('Dark, long-simmered','#A3200F'),('Your first red','#B8291E')]
swatch=''.join(f'<button type="button" data-chili="{h}"><i style="background:{h}"></i>{n} <code>{h}</code></button>' for n,h in REDS)
GREENS=[('Like your picture','#7EAB16','The fresh, light green of coriander_2.'),('Fresh coriander','#438A26','The deeper green from before.'),('Deep herb','#2F6B2A','Darker and calmer. Best on white and kraft paper.'),
        ('Jade','#178A5E','Cooler and more modern.'),('Green Sichuan pepper','#6C7A1F','A muted olive, like 藤椒.')]
choice=''.join(f'''
      <button type="button" class="choice" data-herb="{h}"><svg class="close" viewBox="{box}" style="{greens(h)}" aria-hidden="true"><use href="#chili"/></svg><b>{n}</b><code>{h}</code><span>{t}</span></button>''' for n,h,t in GREENS)
DOUGHS=[('Like your picture','#FEFAF4','The warm white in the middle of coloured_dumpling.'),('Clean white','#FFFFFF','Pure white, the crispest.'),
        ('Off-white','#FCF5EA','A touch warmer.'),('Soft cream','#FAF0E0','Warmer still, like fresh dough.'),('Light yellow','#FAEBCB','The flat yellow from before.')]
doughs=''.join(f'''
      <button type="button" class="choice" data-dough="{h}"><svg class="close" viewBox="{box}" style="--dough: {h}" aria-hidden="true"><use href="#chili"/></svg><b>{n}</b><code>{h}</code><span>{t}</span></button>''' for n,h,t in DOUGHS)
SHADES=[('Warm peach','#D88A3E','Like the shading in coloured_dumpling.'),('Rose peach','#D9785F','Pinker, close to the blush.'),
        ('Honey','#D29B3A','More golden.'),('Soft grey','#9A8F86','Neutral and cooler.')]
shades=''.join(f'''
      <button type="button" class="choice" data-shade="{h}"><svg class="close" viewBox="{box}" style="--shade: {h}" aria-hidden="true"><use href="#chili"/></svg><b>{n}</b><code>{h}</code><span>{t}</span></button>''' for n,h,t in SHADES)
BLUSHES=[('Same as the red','same','Follows your chili red.'),('Rose','#E8476A','Cooler and sweeter.'),('Coral','#FF6B4A','Warmer and brighter.'),
         ('Peach','#FF9A5C','Soft and sunny.'),('Berry','#B5174B','Deeper, like wine.')]
def sample(i,h): return f'<defs>{fade(f"fade-{i}","var(--chili)" if h=="same" else h)}</defs><use href="#dumpling"/><use href="#towel"/><use href="#shading"/><g fill="url(#fade-{i})" fill-opacity="var(--blush-opacity)">{spots}</g><use href="#chili" style="--blush-opacity:0; --dough:none; --towel:none; --shade-opacity:0"/>'      # the dumpling, its own blush, then the rest of the logo
cheeks=''.join(f'''
      <button type="button" class="choice" data-blush="{h}"><svg class="close" viewBox="{box}" aria-hidden="true">{sample(i,h)}</svg><b>{n}</b><code>{RED if h=="same" else h}</code><span>{t}</span></button>''' for i,(n,h,t) in enumerate(BLUSHES))
def cell(n,s):
    if n=='chili': return f'<td><svg class="logo" viewBox="{box}" role="img" aria-label="chili logo, {s}px"><use href="#chili"/></svg></td>'
    return f'<td><img class="logo" src="dist/logo-{n}.svg" alt="{n} logo, {s}px"></td>'
cards=''
for c,t in (('white','White #FFFFFF'),('dark','Dark charcoal #161616'),('kraft','Kraft paper #D8C3A5')):
    rows=''.join(f'\n      <tr class="s{s}"><th scope="row">{s}px</th>'+''.join(cell(n,s) for n in ('black','white','chili'))+'</tr>' for s in (32,80,240))
    cards+=f'''
  <section class="card {c}">
    <h2>{t}</h2>
    <table>
      <thead><tr><td class="corner"></td><th scope="col">logo-black</th><th scope="col">logo-white</th><th scope="col">logo-chili</th></tr></thead>
      <tbody>{rows}
      </tbody>
    </table>
  </section>'''
w,h=box.split()[2:]
open('preview.html','w',encoding='utf8').write(f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Dumpling logo preview</title>
<style>
  :root {{ --chili: {RED}; {greens(GREEN)}; --dough: {DOUGH}; --towel: {TOWEL}; --shade: {SHADE}; --shade-opacity: {STRENGTH:.4f}; --blush: {"var(--chili)" if BLUSH=="same" else BLUSH}; --blush-opacity: {OPACITY/100:g}; }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; padding: 32px 24px 64px; background: #ECEBE8; color: #222; font: 14px/1.5 system-ui, sans-serif; }}
  main {{ max-width: 960px; margin: 0 auto; }}
  h1 {{ margin: 0 0 16px; font-size: 22px; }}
  h2 {{ margin: 0 0 12px; font-size: 14px; font-weight: 600; }}
  .panel {{ margin: 0 0 24px; padding: 16px 24px 20px; border-radius: 12px; background: #F8F7F4; }}
  .row {{ display: flex; flex-wrap: wrap; align-items: center; gap: 8px 12px; margin: 0 0 12px; }}
  .row:last-child {{ margin-bottom: 0; }}
  .keep {{ margin: 0 0 24px; }}
  .keep p {{ flex: 1 1 260px; margin: 0; color: #555; }}
  .choices {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(152px, 1fr)); gap: 12px; }}
  .choice {{ display: flex; flex-direction: column; align-items: flex-start; padding: 8px 8px 12px; text-align: left; }}
  .choice b {{ margin-top: 8px; font-weight: 600; }}
  .choice span {{ margin-top: 4px; font-size: 12px; line-height: 1.4; color: #555; }}
  .close {{ display: block; width: 100%; aspect-ratio: 5 / 4; border-radius: 4px; }}
  button, input[type=text] {{ font: inherit; color: inherit; background: #FFF; border: 1px solid #C9C6BF; border-radius: 8px; padding: 6px 12px; min-height: 36px; }}
  button {{ cursor: pointer; }}
  button:hover {{ border-color: #777; }}
  button[aria-pressed=true] {{ border-color: #222; box-shadow: inset 0 0 0 1px #222; }}
  button i {{ display: inline-block; width: 14px; height: 14px; margin-right: 8px; border-radius: 50%; vertical-align: -2px; }}
  #save {{ background: #222; border-color: #222; color: #FFF; }}
  input[type=color] {{ width: 56px; height: 36px; padding: 2px; border: 1px solid #C9C6BF; border-radius: 8px; background: #FFF; cursor: pointer; }}
  input[type=number] {{ font: inherit; width: 64px; min-height: 36px; padding: 6px 8px; border: 1px solid #C9C6BF; border-radius: 8px; background: #FFF; color: inherit; }}
  input[type=range] {{ width: 200px; height: 36px; margin: 0; accent-color: #222; cursor: pointer; }}
  .opacity {{ display: flex; flex-wrap: wrap; align-items: center; gap: 4px 10px; }}
  .now {{ margin: 0 0 12px; font-size: 12px; color: #555; }}
  input[type=text] {{ width: 104px; font-family: ui-monospace, Consolas, monospace; }}
  input[aria-invalid=true] {{ border-color: #B00020; }}
  fieldset {{ border: 0; margin: 0 0 16px; padding: 0; display: flex; flex-wrap: wrap; gap: 4px 16px; }}
  legend {{ float: left; margin-right: 4px; }}
  .card {{ margin: 0 0 24px; padding: 20px 24px 28px; border-radius: 12px; overflow-x: auto; }}
  .white {{ background: #FFFFFF; color: #444; }}
  .dark  {{ background: #161616; color: #BDBAB3; }}
  .kraft {{ background: #D8C3A5; color: #3D3223; }}
  table {{ border-collapse: collapse; }}
  th {{ font-weight: 400; font-size: 12px; text-align: left; white-space: nowrap; padding: 0 28px 8px 0; }}
  td {{ padding: 12px 28px 12px 0; vertical-align: middle; min-width: 268px; }}
  .corner {{ min-width: 0; padding: 0; }}
  tbody th {{ padding-bottom: 0; }}
  .logo {{ display: block; width: var(--s); height: auto; max-width: none; aspect-ratio: {w} / {h}; }}
  body:has(#by-height:checked) .logo {{ width: auto; height: var(--s); }}
  .s32 {{ --s: 32px; }} .s80 {{ --s: 80px; }} .s240 {{ --s: 240px; }}
</style>
</head>
<body>
<svg width="0" height="0" style="position:absolute" aria-hidden="true"><symbol id="chili" viewBox="{box}">{body}</symbol></svg>
<main>
  <h1>Dumpling logo</h1>
  <section class="panel">
    <h2>Dumpling colour</h2>
    <div class="row">
      <input type="color" id="dough-pick" value="{DOUGH.lower()}" autocomplete="off" aria-label="Pick a dumpling colour">
      <input type="text" id="dough-hex" value="{DOUGH}" autocomplete="off" maxlength="7" spellcheck="false" aria-label="Dumpling colour code">
    </div>
    <div class="choices">{doughs}
    </div>
  </section>
  <section class="panel">
    <h2>Shading</h2>
    <div class="row">
      <input type="color" id="shade-pick" value="{SHADE.lower()}" autocomplete="off" aria-label="Pick a shading colour">
      <input type="text" id="shade-hex" value="{SHADE}" autocomplete="off" maxlength="7" spellcheck="false" aria-label="Shading colour code">
      <div class="opacity">
        <label for="shade-slide">Strength where deepest</label>
        <input type="range" id="shade-slide" min="0" max="100" value="{round(STRENGTH*100)}" autocomplete="off">
        <span><input type="number" id="shade-percent" min="0" max="100" value="{round(STRENGTH*100)}" autocomplete="off" aria-label="Shading strength where deepest, in percent"> %</span>
      </div>
    </div>
    <p class="now">In your logo now: {SHADE}, {round(STRENGTH*100)}% where deepest, fading to nothing. It sits only in the folds and undersides.</p>
    <div class="choices">{shades}
    </div>
  </section>
  <section class="panel">
    <h2>Cheek blush</h2>
    <div class="row">
      <input type="color" id="blush-pick" value="{(RED if BLUSH=="same" else BLUSH).lower()}" autocomplete="off" aria-label="Pick a blush colour">
      <input type="text" id="blush-hex" value="{RED if BLUSH=="same" else BLUSH}" autocomplete="off" maxlength="7" spellcheck="false" aria-label="Blush colour code">
      <div class="opacity">
        <label for="blush-slide">Opacity in the centre</label>
        <input type="range" id="blush-slide" min="0" max="100" value="{OPACITY}" autocomplete="off">
        <span><input type="number" id="blush-percent" min="0" max="100" value="{OPACITY}" autocomplete="off" aria-label="Opacity in the centre, in percent"> %</span>
      </div>
    </div>
    <p class="now">In your logo now: {"same as the red" if BLUSH=="same" else BLUSH}, {OPACITY}% in the centre. It always fades to nothing before the edge; 20 to 30% looks natural.</p>
    <div class="choices">{cheeks}
    </div>
  </section>
  <section class="panel">
    <h2>Coriander green</h2>
    <div class="row">
      <input type="color" id="herb-pick" value="{GREEN.lower()}" autocomplete="off" aria-label="Pick a green">
      <input type="text" id="herb-hex" value="{GREEN}" autocomplete="off" maxlength="7" spellcheck="false" aria-label="Green colour code">
    </div>
    <div class="choices">{choice}
    </div>
  </section>
  <section class="panel">
    <h2>Chili oil red</h2>
    <div class="row">
      <input type="color" id="chili-pick" value="{RED.lower()}" autocomplete="off" aria-label="Pick a red">
      <input type="text" id="chili-hex" value="{RED}" autocomplete="off" maxlength="7" spellcheck="false" aria-label="Red colour code">
    </div>
    <div class="row">{swatch}</div>
  </section>
  <div class="row keep">
    <button type="button" id="save">Download logo-chili.svg</button>
    <p>To keep a choice, write it into <code>scripts/palette.py</code> and rebuild, as <code>HOW_TO_CHANGE_THE_LOGO.md</code> shows. The download is just this one logo with your choices, to try elsewhere. The black and white logos stay one colour.</p>
  </div>
  <fieldset>
    <legend>Measure sizes by</legend>
    <label><input type="radio" name="m" id="by-width" autocomplete="off" checked> width</label>
    <label><input type="radio" name="m" id="by-height" autocomplete="off"> height</label>
  </fieldset>{cards}
</main>
<script>
  const $ = id => document.getElementById(id), root = document.documentElement, colour = {{}}, setters = {{}};
  const mix = (a, b, share) => '#' + [1, 3, 5].map(i => Math.round(parseInt(a.slice(i, i + 2), 16) * (1 - share) + parseInt(b.slice(i, i + 2), 16) * share).toString(16).padStart(2, '0')).join('').toUpperCase();
  const tones = () => ({{ '--herb-light': mix(colour.herb, '{RIM[0]}', {RIM[1]}), '--herb-dark': mix(colour.herb, '{VEIN[0]}', {VEIN[1]}) }});      // light rims and veins, mixed from the green
  function control(name) {{
    const pick = $(name + '-pick'), hex = $(name + '-hex'), options = document.querySelectorAll(`[data-${{name}}]`);
    const set = setters[name] = value => {{
      const same = value === 'same', v = same ? value : value.trim().replace(/^#?/, '#').toUpperCase(), ok = same || /^#[0-9A-F]{{6}}$/.test(v);
      hex.setAttribute('aria-invalid', !ok);
      if (!ok) return;
      colour[name] = v;
      root.style.setProperty('--' + name, same ? 'var(--chili)' : v);
      if (name === 'herb') Object.entries(tones()).forEach(([k, c]) => root.style.setProperty(k, c));
      const shown = same ? colour.chili : v;
      pick.value = shown.toLowerCase();
      if (document.activeElement !== hex) hex.value = shown;
      options.forEach(b => b.setAttribute('aria-pressed', b.dataset[name] === v));
      if (name === 'chili') {{                              // a blush that follows the red changes with it
        document.querySelector('[data-blush=same] code').textContent = v;
        if (colour.blush === 'same') setters.blush('same');
      }}
    }};
    pick.addEventListener('input', e => set(e.target.value));
    hex.addEventListener('input', e => set(e.target.value));
    hex.addEventListener('blur', () => {{ set(colour[name]); hex.value = pick.value.toUpperCase(); }});
    options.forEach(b => b.addEventListener('click', () => {{ set(b.dataset[name]); hex.value = pick.value.toUpperCase(); }}));
  }}
  const slide = $('blush-slide'), percent = $('blush-percent');
  let opacity;
  function strength(value) {{
    if (value === '' || isNaN(value)) return;
    const n = Math.min(100, Math.max(0, Math.round(value)));
    opacity = n / 100;
    root.style.setProperty('--blush-opacity', opacity);
    slide.value = n;
    if (document.activeElement !== percent) percent.value = n;
  }}
  slide.addEventListener('input', e => strength(e.target.value));
  percent.addEventListener('input', e => strength(e.target.value));
  percent.addEventListener('blur', () => {{ percent.value = slide.value; }});
  const shadeSlide = $('shade-slide'), shadePercent = $('shade-percent');
  let shadeAmount;
  function shadeStrength(value) {{
    if (value === '' || isNaN(value)) return;
    const n = Math.min(100, Math.max(0, Math.round(value)));
    shadeAmount = n / 100;
    root.style.setProperty('--shade-opacity', shadeAmount);
    shadeSlide.value = n;
    if (document.activeElement !== shadePercent) shadePercent.value = n;
  }}
  shadeSlide.addEventListener('input', e => shadeStrength(e.target.value));
  shadePercent.addEventListener('input', e => shadeStrength(e.target.value));
  shadePercent.addEventListener('blur', () => {{ shadePercent.value = shadeSlide.value; }});
  function logoFile() {{
    const s = $('chili').cloneNode(true), shade = colour.blush === 'same' ? colour.chili : colour.blush;
    s.querySelectorAll('#blush-fade stop').forEach(stop => {{              // the finished gradient, with colour and opacity built in
      stop.setAttribute('stop-color', shade);
      stop.setAttribute('stop-opacity', +(stop.getAttribute('stop-opacity') * opacity).toFixed(3));
    }});
    s.querySelector('#blush').removeAttribute('fill-opacity');
    s.querySelector('#shading').setAttribute('opacity', shadeAmount);
    return `<svg xmlns="http://www.w3.org/2000/svg" {mm} viewBox="${{s.getAttribute('viewBox')}}">${{s.innerHTML.replace('var(--chili)', colour.chili).replace('var(--herb)', colour.herb).replace('var(--herb-light)', tones()['--herb-light']).replace('var(--herb-dark)', tones()['--herb-dark']).replace('var(--dough)', colour.dough).replace('var(--towel)', '{TOWEL}').replace('var(--shade)', colour.shade)}}</svg>`;
  }}
  // zoom the samples in on the part they show
  const [, , width, height] = $('chili').getAttribute('viewBox').split(' ');
  function zoom(name, id, space) {{
    const samples = document.querySelectorAll(`[data-${{name}}] .close`), part = samples[0].appendChild($(id).cloneNode(true)), at = part.getBBox(), high = Math.max(at.width / 1.25, at.height) * space;
    part.remove();
    samples.forEach(s => {{
      s.setAttribute('viewBox', [at.x + at.width / 2 - high * .625, at.y + at.height / 2 - high / 2, high * 1.25, high].join(' '));
      s.querySelectorAll('use[href="#chili"]').forEach(logo => {{ logo.setAttribute('width', width); logo.setAttribute('height', height); }});
    }});
  }}
  zoom('herb', 'coriander', 1.1); zoom('blush', 'blush', 1.05); zoom('dough', 'dumpling', 1.04); zoom('shade', 'dumpling', 1.04);
  $('save').addEventListener('click', () => {{
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([logoFile()], {{ type: 'image/svg+xml' }}));
    a.download = 'logo-chili.svg';
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  }});
  ['chili', 'herb', 'blush', 'dough', 'shade'].forEach(control);
  setters.chili('{RED}'); setters.herb('{GREEN}'); setters.blush('{BLUSH}'); setters.dough('{DOUGH}'); setters.shade('{SHADE}'); strength({OPACITY}); shadeStrength({round(STRENGTH*100)});
</script>
</body>
</html>
''')
