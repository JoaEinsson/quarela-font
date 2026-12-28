from pathlib import Path
from base64 import b64encode
import json
p=Path('release');v=Path('variable')
styles=[
 ('display','Display','Light',300),('cursive','Display','Light Italic',300),('strongdisplay','Display','Regular',400),('displayitalic','Display','Italic',400),
 ('text','Text','Regular',400),('italic','Text','Italic',400),('medium','Text','Medium',500),('mediumitalic','Text','Medium Italic',500),
 ('semibold','Text','SemiBold',600),('semibolditalic','Text','SemiBold Italic',600),('bold','Text','Bold',700),('bolditalic','Text','Bold Italic',700)]
dynamic=[('vd','Display','Regular','300 400'),('vdi','Display','Italic','300 400'),('vt','Text','Regular','400 700'),('vti','Text','Italic','400 700')]
def filename(fam,sty,var):
 return 'Quarela'+fam+('Variable' if var else '')+'-'+sty.replace(' ','')+'.woff2'
def css(row,var,embed=False):
 key,fam,sty,w=row;name=filename(fam,sty,var)
 url='data:font/woff2;base64,'+b64encode(((v if var else p)/name).read_bytes()).decode() if embed else './'+name
 return '@font-face{font-family:"Quarela '+fam+(' Variable' if var else '')+'";font-weight:'+str(w)+';font-style:'+('italic' if 'Italic' in sty else 'normal')+';font-display:swap;src:url("'+url+'") format("woff2")}'
def cls(row,var):
 key,fam,sty,w=row
 return '.proof.'+key+'{font-family:"Quarela '+fam+(' Variable' if var else '')+'";font-weight:'+str(w).split()[0]+';font-style:'+('italic' if 'Italic' in sty else 'normal')+'}'
def sec(row,i):
 k,f,sty,w=row
 title=f+' '+sty if i>4 else f+' Variable'+(' Italic' if sty=='Italic' else '')
 return f'<section id="{k}"><div class="tag">{title} &nbsp; / &nbsp; <span id="{k}w">{w}</span></div><div class="proof {k}"></div><div class="proof {k} base"></div></section>'
h=Path('tester.html').read_text().replace('OFL_HERE',Path('../OFL.txt').read_text())
rows=dynamic+styles
h=h.replace('FONTS_HERE','\n'.join(css(r,r in dynamic,True)+'\n'+cls(r,r in dynamic) for r in rows))
h=h.replace('OPTIONS_HERE',''.join(f'<option value="{k}">{f} {s}</option>' for k,f,s,w in styles))
h=h.replace('SECTIONS_HERE','\n'.join(sec(r,i+1) for i,r in enumerate(rows)))
h=h.replace('KEYS_HERE',json.dumps([r[0] for r in rows]))
(p/'index.html').write_text(h)
rules=Path('estilos.css').read_text()
(p/'quarela.css').write_text('\n'.join(css(r,False) for r in styles)+'\n'+rules)
(v/'quarela-variable.css').write_text('\n'.join(css(r,True) for r in dynamic)+'\n'+rules.replace('Quarela Display"','Quarela Display Variable"').replace('Quarela Text"','Quarela Text Variable"'))
