"""Measure all alternative-to-base pairs using shaped advances and actual scanlines."""
from pathlib import Path
from PIL import ImageFont
from io import BytesIO
import numpy as np
import sys
from shaping import Font
def assess(path):
 f=Font(path);t=f.ft;cm=t.getBestCmap()
 orig={n:chr(c) for c,n in cm.items()};alt=[n for n in t.getGlyphOrder() if n.endswith(('.ss01','.ss02'))]
 lig=[n for n in t.getGlyphOrder() if n.startswith('f_')]
 ini=[n for n in t.getGlyphOrder() if n.endswith('.init')]
 mapped={0xe000+i:n for i,n in enumerate(alt+lig+ini)}
 for table in t['cmap'].tables:
  if table.isUnicode():table.cmap.update(mapped)
 mem=BytesIO();t.save(mem);mem.seek(0);ft=ImageFont.truetype(mem,1000,layout_engine=ImageFont.Layout.BASIC)
 # Use the compiled font for advances. The temporary cmap maps the exact
 # unencoded alternates, allowing tests of mixed original and alternate pairs.
 import tempfile
 with tempfile.NamedTemporaryFile(suffix='.ttf') as temp:
  temp.write(mem.getvalue());temp.flush();shaper=Font(temp.name)
 full={**orig,**{v:chr(k) for k,v in mapped.items()}}
 letters=[n for n,c in orig.items() if c.isalnum() or c in '.,;:!?()«»“”‘’%&/-–—$€@']+lig
 left={};right={}
 for name in letters+alt+ini:
  m,(x,y)=ft.getmask2(full[name],anchor='ls')
  assert m.getbbox(),name
  mm=np.frombuffer(bytes(m),dtype=np.uint8).reshape(m.size[::-1])>127
  rows=np.flatnonzero(mm.any(axis=1));left[name]=np.full(1300,2000);right[name]=np.full(1300,-2000)
  left[name][1000+y+rows]=x+mm.argmax(axis=1)[rows];right[name][1000+y+rows]=x+mm.shape[1]-mm[:,::-1].argmax(axis=1)[rows]
  if name in ini:
   assert min(left[name])>=0 and max(right[name])<1000
 pairs=[(a,b) for a in alt for b in letters+alt]+[(a,b) for a in letters for b in alt]
 seq=' '.join(full[a]+full[b] for a,b in pairs)
 runs=shaper.run(seq,'liga=0')
 assert len(runs)==len(pairs)*3-1
 err=[];pending={}
 for i,(a,b) in enumerate(pairs):
  assert runs[3*i][0]==a and runs[3*i+1][0]==b
  adv=runs[3*i][1]
  gap=adv+(left[b]-right[a]).min()
  if gap<27:
   err.append((int(gap),a,b))
   pending[a,b]=int(adv-t['hmtx'][a][0]+32-gap)
 print(path.stem,len(pairs),len(pending),sorted(err)[:6],flush=True)
 if '--adjust' in sys.argv:
  outfile=Path(path.stem+'.ajustes')
  old={}
  if outfile.exists():
   for line in outfile.read_text().splitlines():
    a,b,v=line.split();old[a,b]=int(v)
  old.update(pending)
  if old:outfile.write_text(''.join(f'{a} {b} {v}\n' for (a,b),v in sorted(old.items())))
 else:assert not err
if __name__=='__main__':
 for p in sorted(Path('release').glob('*.ttf')):assess(p)
