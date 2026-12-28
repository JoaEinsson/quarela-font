from PIL import ImageFont
from fontTools.ttLib import TTFont
import unicodedata as u
from pathlib import Path
from base64 import b64encode
import subprocess,re,json
p=Path('release')
html=(p/'index.html').read_text()
for family in sorted(fn.stem for fn in p.glob('*.ttf')):
 cm=TTFont(p/(family+'.ttf')).getBestCmap()
 test=['QUARELA','RARA','REVER','R$ 19,90','A ARTE DA FORMA','Às três, vi João e Célia à sombra do ipê.','CORAÇÃO • PÊSSEGO • ÓPERA • PAÍS','açúcar, canção, avô e memória.']
 results=[]
 for ext in ['ttf','otf','woff2']:
  fn=p/(family+'.'+ext)
  if ext=='woff2':assert b64encode(fn.read_bytes()).decode() in html
  for size in (14,18,24,48,120):
   ft=ImageFont.truetype(fn,size)
   for s in test:
    assert all(ord(c) in cm for c in s)
    assert ft.getmask(s).getbbox()
    assert ft.getlength(s)==ft.getlength(u.normalize('NFD',s))
  assert ft.getlength('QUARELA')!=ft.getlength('QUARELA',features=['-kern'])
  results.append([ft.getlength(s) for s in test])
  blanks=[chr(cp) for cp in cm if not ft.getmask(chr(cp)).getbbox() and not chr(cp).isspace() and cp!=173]
  print(fn,ft.getname(),blanks);assert not blanks
 assert results[0]==results[1]==results[2]
for file in Path('variable').glob('*.woff2'):assert b64encode(file.read_bytes()).decode() in html
js=html.split('<script>')[1].split('</script>')[0]
import html as h
buttons=re.findall(r'data-s="([^"]+)" data-z="([^"]+)"(?: data-preset="([^"]+)")?',html)
a="""const assert=require('node:assert/strict'),innerWidth=375;
const parts={},buttons="""+json.dumps([dict(dataset=dict(s=h.unescape(s),z=z,preset=t)) for s,z,t in buttons])+""";
for(const id of """+json.dumps(re.findall(r' id="([^"]+)"',html))+"""){
 const proof={style:{},replaceChildren(...children){this.nodes=children;this.textContent=children.map(x=>x.textContent||x).join("")}},base={style:{}};
 parts[id]={querySelector:q=>q===".base"?base:proof};
}
const document={createElement:()=>({}),getElementById:id=>parts[id],querySelectorAll:()=>buttons,body:{classList:{toggle:()=>true,remove(){}}}};
"""+js+"""
assert.equal(parts.display.querySelector().textContent,'Quarter past six');
assert(parts.text.querySelector().style.fontFeatureSettings.includes('"ss01" 1'));
assert(buttons.length>=16);
assert(!parts.vd.hidden && parts.display.hidden && !parts.axes.hidden);
wd.value=368;wt.value=584;wt.oninput();assert.equal(parts.vd.querySelector().style.fontVariationSettings,'"wght" 368');assert.equal(parts.vti.querySelector().style.fontWeight,'584');
mode.value='showD';mode.oninput();assert(!parts.vdi.hidden&&parts.vt.hidden);
mode.value='both';mode.oninput();assert(parts.vd.hidden&&!parts.semibolditalic.hidden&&parts.axes.hidden);
mode.value='pairedM';mode.oninput();assert(!parts.medium.hidden&&!parts.mediumitalic.hidden&&parts.italic.hidden);

for(const btn of buttons){btn.onclick();assert.equal(parts.text.querySelector().textContent,btn.dataset.s)}
preset('first');s.value='Água e sol';s.oninput();
assert.equal(parts.text.querySelector().nodes[1].textContent,'Á');assert.equal(parts.text.querySelector().nodes[1].className,'drop');
preset('allcaps');s.oninput();assert(parts.text.querySelector().style.fontFeatureSettings.includes('"ss03" 1'));
preset('ss02');s.oninput();assert(parts.text.querySelector().style.fontFeatureSettings.includes('"ss02" 1'));
s.value='Raízes e açúcar';mode.value='text';caps.checked=true;kern.checked=false;size.value=20;s.oninput();
assert(parts.display.hidden);assert(!parts.text.hidden);
const pr=parts.text.querySelector();assert.equal(pr.textContent,'RAÍZES E AÇÚCAR');assert.equal(pr.style.fontKerning,'none');assert.equal(pr.style.fontSize,'20px');
for(const choice of ['display', 'cursive', 'strongdisplay', 'text', 'italic', 'medium', 'bold', 'bolditalic']){mode.value=choice;mode.oninput();for(const v of ['display', 'cursive', 'strongdisplay', 'text', 'italic', 'medium', 'bold', 'bolditalic'])assert.equal(parts[v].hidden,choice!==v)}
for(const [which,keep] of Object.entries({pairedT:['text','italic'],pairedD:['display','cursive'],pairedB:['bold','bolditalic']})){mode.value=which;mode.oninput();for(const v of ['display', 'cursive', 'strongdisplay', 'text', 'italic', 'medium', 'bold', 'bolditalic'])assert.equal(parts[v].hidden,!keep.includes(v))}
sc.value='all';num.value='tnum';frac.checked=true;cmp.checked=true;sc.oninput();
assert(pr.style.fontFeatureSettings.includes('"c2sc" 1'));assert(pr.style.fontFeatureSettings.includes('"tnum" 1'));assert(pr.style.fontFeatureSettings.includes('"frac" 1'));assert(!parts.text.querySelector('.base').style.fontFeatureSettings.includes(' 1'));
cmp.checked=false;cmp.oninput();assert(parts.text.querySelector('.base').hidden);
parts.theme.onclick({target:parts.theme});assert.equal(parts.theme.textContent,'Light mode');parts.reset.onclick();assert.equal(pr.textContent,'Quarter past six');console.log('OK offline JS');
"""
subprocess.run(['node','-e',a],check=True)
