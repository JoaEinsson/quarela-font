from PIL import ImageFont
from pathlib import Path
from string import ascii_uppercase
from itertools import product
from fontTools.ttLib import TTFont
import json
p=Path('release')
for name in sorted(fn.stem for fn in p.glob('*.ttf')):
 target=json.loads((p/(name+'.json')).read_text())
 combos={a+b for a,b in product(ascii_uppercase,repeat=2)}
 wanted=combos|set(target)
 for ext in ('ttf','otf','woff2'):
  path=p/(name+'.'+ext)
  ft=ImageFont.truetype(path,1000,layout_engine=ImageFont.Layout.RAQM)
  w={a:ft.getlength(a) for a in set(''.join(wanted))}
  errors=[]
  for s in sorted(wanted):
   actual=ft.getlength(s,features=['-liga'])-w[s[0]]-w[s[1]]
   if actual!=target.get(s,0):errors.append((s,actual,target.get(s,0)))
  print(path,len(combos),'A-Z,',len(target),'nonzero,',len(wanted),'unique,',len(errors),'mismatches',errors[:8],flush=True)
  assert not errors
  if ext!='woff2':
   f=TTFont(path)
   assert abs(f['head'].fontRevision-2.0)<.00002 and '2.000' in f['name'].getDebugName(5)
