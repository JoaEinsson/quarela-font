from pathlib import Path
import unicodedata as u
try: import brotli
except ImportError: from compression import brotli
from shaping import Font
from string import digits
p=Path('release')
assert len(list(p.glob('*.ttf')))==12
for ttf in sorted(p.glob('*.ttf')):
 tests={}
 for ext in ('ttf','otf','woff2'):
  font=Font(ttf.with_suffix('.'+ext));f=font.ft;cmap=f.getBestCmap()
  assert len(cmap)==352 and len(f.getGlyphOrder())==652
  assert all(f['hmtx'][n][0]>0 for n in f.getGlyphOrder() if n not in cmap.values())
  def run(text,tags=''):
   r=font.run(text,tags);k=text,tags
   if ext=='ttf':tests[k]=r
   else:assert r==tests[k],k
   return [g for g,*_ in r]
  for ss in ('ff','fi','fl','ffi','ffl'):
   assert run(ss)==['_'.join(ss)] and run(ss,'liga=0')==list(ss)
   assert all(n.endswith('.sc') for n in run(ss,'smcp'))
  phrase='São Luís, açúcar, coração. Ação e edição!'
  for code in ['smcp','smcp c2sc','c2sc','']:
   assert run(phrase,code)==run(u.normalize('NFD',phrase),code)
  sc=[chr(i) for i in cmap if chr(i).isupper() and 'LATIN CAPITAL LETTER' in u.name(chr(i),'')]
  assert len(sc)==110
  assert run(''.join(sc),'c2sc')==[cmap[ord(c)]+'.sc' for c in sc]
  assert run('Ação','smcp')==['A','Ccedilla.sc','Atilde.sc','O.sc']
  assert run('Ação','smcp c2sc')[0]=='A.sc'
  for code,suf in [('tnum','.tf'),('onum','.osf'),('numr','.numr'),('dnom','.dnom')]:
   assert run(digits,code)==[cmap[ord(c)]+suf for c in digits]
  assert len(set(g[1] for g in font.run(digits,'tnum')))==1
  for a,b in [('1','2'),('17','64'),('13279','123456'),('7','9')]:
   goal=run(a,'numr')+['fraction']+run(b,'dnom')
   for tag in ['frac','onum frac','tnum frac']:assert run(a+'/'+b,tag)==goal
   assert run(a+'⁄'+b)==goal
  for s in ['25/12/2026','2026/1/9','05/04/21','km/h','1/','/2','1 / 2','1/a','pasta/2026/texto']:
   assert run(s,'frac')==run(s),s
  assert run('3 1/2','frac onum')==['three.osf','space','one.numr','fraction','two.dnom']
  base=[n for n in f.getGlyphOrder() if n.endswith(('.ss01','.ss02'))]
  assert len(base)==34
  ref={n:chr(k) for k,n in cmap.items()}
  for g in base:
   n,tag=g.rsplit('.',1);s=ref[n]
   assert run(s,tag)==[g] and run(s)==[n]
   assert run(u.normalize('NFD',s),tag)==[g]
  for c in sc:
   n=cmap[ord(c)]+'.init'
   assert run(c,'ss03')==[n] and run(c,'ss01 ss03')==[n]
   assert run(u.normalize('NFD',c),'ss03')==[n]
  assert run('á','ss03')==['Aacute.init']
  assert run('ARQGagy','ss01 ss02')==[c+'.ss01' for c in 'ARQG']+[c+'.ss02' for c in 'agy']
  assert run('Açúcar','smcp ss01 ss02')==['A.ss01','Ccedilla.sc','Uacute.sc','C.sc','A.sc','R.sc']
  assert run('Aga','smcp c2sc ss01 ss02')==['A.sc','G.sc','A.sc']
  assert run('Água 1937 1/2 fi','ss01 ss02 onum frac')==['Aacute.ss01','g.ss02','u','a.ss02','space','one.osf','nine.osf','three.osf','seven.osf','space','one.numr','fraction','two.dnom','space','f_i']
  assert all(f['GSUB'].table.FeatureList.FeatureRecord[i].Feature.FeatureParams is not None for i,v in enumerate(f['GSUB'].table.FeatureList.FeatureRecord) if v.FeatureTag.startswith('ss'))
  print(ttf.stem,ext,len(tests),'OK')
