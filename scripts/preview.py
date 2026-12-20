"""Rebuild preview.html from dist/. The chili logo is embedded so its red and green can be changed live on the page."""
import re
from palette import CHILI, HERB
svg=open('dist/logo-chili.svg',encoding='utf8').read()
box=re.search(r'viewBox="([^"]+)"',svg)[1]; mm=re.search(r'width="[^"]+" height="[^"]+"',svg)[0]; body=re.search(r'<svg[^>]*>(.*)</svg>',svg,re.S)[1]
def live(part,name):
    """Give this part its colour through --name, and return the colour the file has now."""
    global body
    tag=re.search(rf'<[^>]*id="{part}"[^>]*>',body)[0]; now=re.search(r'fill="(#[0-9a-fA-F]{6})"',tag)[1].upper()
    body=body.replace(tag,re.sub(r'fill="[^"]+"',f'fill="var(--{name})"',tag)); return now
RED,GREEN=live('logo','chili'),live('coriander','herb')
REDS=[('Fresh chili oil',CHILI),('Bright street-stall','#E4391A'),('Dark, long-simmered','#A3200F'),('Your first red','#B8291E')]
swatch=''.join(f'<button type="button" data-chili="{h}"><i style="background:{h}"></i>{n} <code>{h}</code></button>' for n,h in REDS)
GREENS=[('Fresh coriander',HERB,'Recommended. A warm leaf green, clear on all three backgrounds.'),('Deep herb','#2F6B2A','Darker and calmer. Best on white and kraft paper.'),
        ('Spring onion','#7CB32A','The brightest. Best on dark backgrounds.'),('Jade','#178A5E','Cooler and more modern.'),('Green Sichuan pepper','#6C7A1F','A muted olive, like 藤椒.')]
choice=''.join(f'''
      <button type="button" class="choice" data-herb="{h}"><svg class="close" viewBox="{box}" style="--herb:{h}" aria-hidden="true"><use href="#chili"/></svg><b>{n}</b><code>{h}</code><span>{t}</span></button>''' for n,h,t in GREENS)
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
  :root {{ --chili: {RED}; --herb: {GREEN}; }}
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
    <p>To keep new colours, download the file and replace <code>dist/logo-chili.svg</code> with it. The black and white logos stay one colour.</p>
  </div>
  <fieldset>
    <legend>Measure sizes by</legend>
    <label><input type="radio" name="m" id="by-width" autocomplete="off" checked> width</label>
    <label><input type="radio" name="m" id="by-height" autocomplete="off"> height</label>
  </fieldset>{cards}
</main>
<script>
  const $ = id => document.getElementById(id), colour = {{}};
  function control(name) {{
    const pick = $(name + '-pick'), hex = $(name + '-hex'), options = document.querySelectorAll(`[data-${{name}}]`);
    function set(value) {{
      const v = value.trim().replace(/^#?/, '#').toUpperCase(), ok = /^#[0-9A-F]{{6}}$/.test(v);
      hex.setAttribute('aria-invalid', !ok);
      if (!ok) return;
      colour[name] = v;
      document.documentElement.style.setProperty('--' + name, v);
      pick.value = v.toLowerCase();
      if (document.activeElement !== hex) hex.value = v;
      options.forEach(b => b.setAttribute('aria-pressed', b.dataset[name].toUpperCase() === v));
    }}
    pick.addEventListener('input', e => set(e.target.value));
    hex.addEventListener('input', e => set(e.target.value));
    hex.addEventListener('blur', () => {{ hex.value = colour[name]; set(colour[name]); }});
    options.forEach(b => b.addEventListener('click', () => set(b.dataset[name])));
    set(pick.value);
  }}
  function logoFile() {{
    const s = $('chili');
    return `<svg xmlns="http://www.w3.org/2000/svg" {mm} viewBox="${{s.getAttribute('viewBox')}}">${{s.innerHTML.replace('var(--chili)', colour.chili).replace('var(--herb)', colour.herb)}}</svg>`;
  }}
  // zoom the five samples in on the coriander
  const samples = document.querySelectorAll('.close'), part = samples[0].appendChild($('coriander').cloneNode(true)), at = part.getBBox(), side = Math.max(at.width, at.height) * 1.3;
  part.remove();
  samples.forEach(s => {{
    s.setAttribute('viewBox', [at.x + at.width / 2 - side * .625, at.y + at.height / 2 - side / 2, side * 1.25, side].join(' '));
    const [, , w, h] = $('chili').getAttribute('viewBox').split(' ');
    s.firstElementChild.setAttribute('width', w); s.firstElementChild.setAttribute('height', h);
  }});
  $('save').addEventListener('click', () => {{
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([logoFile()], {{ type: 'image/svg+xml' }}));
    a.download = 'logo-chili.svg';
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  }});
  control('chili'); control('herb');
</script>
</body>
</html>
''')
