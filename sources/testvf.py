from pathlib import Path
from compression import brotli
from shaping import Font
import ctypes as C
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from PIL import ImageFont
from variable import label
import unicodedata as ud
import sys
samples=['QUARELA ÁGUA RARA QUARTZO','A origem das coisas','Ritmo, céu, raízes e açúcar.','O relógio da cozinha marcava seis e dez.','João e Maria fizeram a travessia de barco.','Oficina de flores e livros fi fl ff ffi ffl','AV Ta To VA Tão “Olá” ÇÃÉÍ','41 1/2 17/32 158,90 2026','R$ 1.580,90. Às três, João já havia saído.']
settings=['','ss01 ss02','ss03','frac onum','smcp','c2sc smcp','tnum','liga=0']
def exercise(p):
 fam='Text' if 'Text' in p.name else 'Display'
 italic='-Italic' in p.stem
 weights=list(range(400,701,25)) if fam=='Text' else list(range(300,401,10))
 t=TTFont(p);ax=t['fvar'].axes[0]
 assert len(t.getGlyphOrder())==652 and ax.axisTag=='wght' and (ax.minValue,ax.maxValue)==(min(weights),max(weights))
 assert bool(t['OS/2'].fsSelection&1)==italic
 assert {'STAT','fvar','gvar','HVAR','GSUB','GPOS'}<=set(t.keys())
 assert sum(bool(v) for v in t['gvar'].variations.values())>=640
 ft=ImageFont.truetype(p,1000)
 inst=Path('work');inst.mkdir(exist_ok=True)
 mismatch=[];prev=None
 for w in weights:
  ft.set_variation_by_axes([w])
  assert ft.getmask(samples[0]).getbbox()
  assert ft.getlength(samples[0])==ft.getlength(ud.normalize('NFD',samples[0]))
  if w%100:continue
  ref=Path('release')/('Quarela'+fam+'-'+label(w,italic).replace(' ','')+'.ttf')
  other=ImageFont.truetype(ref,1000)
  for s in samples:
   for feat in settings:
    a=ft.getlength(s,features=feat.split())
    b=other.getlength(s,features=feat.split())
    if abs(a-b)>.5:mismatch.append((w,s,feat,a-b))
  vf=instantiateVariableFont(t,{'wght':w},inplace=False)
  base=TTFont(ref)
  bad=[n for n in t.getGlyphOrder() if abs(base['hmtx'][n][0]-vf['hmtx'][n][0])>0]
  assert not bad,(p,w,bad[:5])
 print(p,len(weights),'positions',len(mismatch),'differences',mismatch[:2],flush=True)
 assert not mismatch
for p in sorted(Path('variable').glob('*.ttf'))+sorted(Path('variable').glob('*.woff2')):exercise(p)
