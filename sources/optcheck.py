from shaping import Font
from pathlib import Path
from itertools import product
from PIL import ImageFont
from io import BytesIO
import numpy as np
import unicodedata as u
for path in sorted(Path('release').glob('*.ttf')):
 f=Font(path);t=f.ft;cm=t.getBestCmap()
 orig={n:chr(c) for c,n in cm.items()};new=[n for n in t.getGlyphOrder() if n not in orig and n!='.notdef']
 mapped={0xe000+i:n for i,n in enumerate(new)}
 for table in t['cmap'].tables:
  if table.isUnicode():table.cmap.update(mapped)
 mem=BytesIO();t.save(mem);mem.seek(0);ft=ImageFont.truetype(mem,1000)
 full={**orig,**{v:chr(k) for k,v in mapped.items()}}
 l={};r={}
 for name,c in full.items():
  m,(x,y)=ft.getmask2(c,anchor='ls',features=['-liga'])
  if not m.getbbox():continue
  mm=np.frombuffer(bytes(m),dtype=np.uint8).reshape(m.size[::-1])>127
  rows=np.flatnonzero(mm.any(axis=1)); l[name]=np.full(1300,2000);r[name]=np.full(1300,-2000)
  l[name][1000+y+rows]=x+mm.argmax(axis=1)[rows];r[name][1000+y+rows]=x+mm.shape[1]-mm[:,::-1].argmax(axis=1)[rows]
 tags=['sc','osf','tf','numr','dnom'];sc,osf,tf,nu,de=[[n for n in new if n.endswith('.'+s)] for s in tags]
 lig=[n for n in new if n.startswith('f_')];abc=[n for n,c in orig.items() if c.isalpha() or c in '.,?!()']
 cases=[(sc,sc),(osf,osf),(tf,tf),(nu,nu+['fraction']),(de+['fraction'],de),(abc+lig,lig),(lig,abc),([n for n in abc if orig[n].isupper()],sc)]
 chars=' '.join(orig[a[:-3]]+orig[b[:-3]] for a,b in product(sc,sc));runs=f.run(chars,'c2sc')
 kern={(a,b):w for (a,w,*_), (b,*_) in zip(runs[::3],runs[1::3])}
 issues=[]
 for xset,yset in cases:
  err=[]
  for a,b in product(xset,yset):
   gap=kern.get((a,b),t['hmtx'][a][0])+(l[b]-r[a]).min()
   if gap<23:err.append((int(gap),a,b))
  if err:issues.append((len(err),sorted(err)[:4]))
 print(path.stem,issues,flush=True)
