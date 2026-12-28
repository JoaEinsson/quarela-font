from fontTools.ttLib import TTFont
from PIL import ImageFont
from pathlib import Path
import numpy as np
for fn in Path('release').glob('*.ttf'):
 font=TTFont(fn);cmap=font.getBestCmap();ft=ImageFont.truetype(fn,1000)
 l={};r={};adv={};kern={}
 for lu in font['GPOS'].table.LookupList.Lookup:
  for sub in lu.SubTable:
   if sub.Format==2:
    for a in sub.Coverage.glyphs:
     for b in cmap.values():
      vv=sub.Class1Record[sub.ClassDef1.classDefs.get(a,0)].Class2Record[sub.ClassDef2.classDefs.get(b,0)].Value1
      if vv and vv.XAdvance:kern[a,b]=vv.XAdvance
    continue
   for a,ps in zip(sub.Coverage.glyphs,sub.PairSet):
    for val in ps.PairValueRecord:
     kern[a,val.SecondGlyph]=val.Value1.XAdvance
 for cp,n in cmap.items():
  c=chr(cp)
  if not (c.isalnum() or c in '.,;:!?()«»“”‘’%&/-–—$€@'):continue
  adv[c]=font['hmtx'][n][0]
  mask,(x,y)=ft.getmask2(c,anchor='ls')
  m=np.frombuffer(bytes(mask),dtype=np.uint8).reshape(mask.size[::-1])>127
  l[c]=np.full(1300,2000);r[c]=np.full(1300,-2000)
  rows=np.flatnonzero(m.any(axis=1))
  l[c][1000+y+rows]=x+m.argmax(axis=1)[rows];r[c][1000+y+rows]=x+m.shape[1]-m[:,::-1].argmax(axis=1)[rows]
 out={}
 for a in adv:
  for b in adv:
   gap=adv[a]+kern.get((cmap[ord(a)],cmap[ord(b)]),0)+(l[b]-r[a]).min()
   if gap<27:out[a+b]=int(gap)
 print('tested',len(adv)**2);print(fn,len(out),sorted(out.items(),key=lambda k:k[1])[:55])
 print('ordinary',[(k,x) for k,x in out.items() if k.isascii()][:60])
 Path(fn.stem+'.gaps').write_text(''.join(f'{k} {x}\n' for k,x in out.items()))
