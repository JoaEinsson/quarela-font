"""Editorial alternates for Quarela. All coordinates are in units per em."""
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.svgLib.path import parse_path
from cursive import reinforce
import math,unicodedata as ud

def transform(p,sx=1,sy=1,x=0,y=0,sl=0):
 q=RecordingPen();p.replay(TransformPen(q,(sx,0,sl,sy,x,y)));return q
def bounds(p):
 b=BoundsPen(None);p.replay(b);return b.bounds
def path(s):
 q=RecordingPen();parse_path(s,q);return q
def expand(p,wx,wy):
 q=SVGPathPen(None);p.replay(q)
 return path(reinforce(q.getCommands(),'',(wx,wy)))
def extend(env):
 globals().update({k:env[k] for k in ('cmap','gn','order','drawings','metrics','dot','smooth','unify','stroke','D','caps','T','LEVEL','STEM','BAR','NUM','DR','ITALIC','ANGLE','PAD','tobase')})
 fea=[]
 def feat(name,body):
  fea.append('feature '+name+' {\n'+'\n'.join(body)+'\n} '+name+';')
 def add(name,rec,adv):
  assert name not in drawings and adv>0
  order.append(name);drawings[name]=rec;metrics[name]=(round(adv),0)
 sl=math.tan(math.radians(ANGLE))
 sx=(.968 if T else .955) if ITALIC else 1.
 def incline(p):return transform(p,sx,1,-265*sl,0,sl)
 def upright(p):return transform(p,1/sx,1,265*sl/sx,0,-sl/sx)
 def center(name,rec,side):
  a,_,b,_=bounds(rec)
  add(name,incline(transform(rec,x=side-a)),sx*(b-a+2*side))
 # Small capitals. Restore mass in pen space before changing the
 # proportions. The accent is part of the same coordinate system.
 sc={};h=570 if T else 541
 for cp,name in list(cmap.items()):
  c=chr(cp)
  if not (c.isupper() and 'LATIN CAPITAL LETTER' in ud.name(c,'')):continue
  a=tobase(c);n=name+'.sc';sc[c]=n
  wx=(.87 if T else .84)+(.038 if a in 'BEFPSIJL' else -.024 if a in 'WM' else 0)
  ex=(.043 if T else .068)*STEM
  ey=BAR*(.079 if T else .137)
  p=expand(upright(drawings[name]),ex,ey)
  pad=(14 if T else 18)+(5 if a in 'Il' else 0)
  p=transform(p,wx,h/(700+ey*2),pad,h*ey/(700+ey*2))
  add(n,incline(p),metrics[name][0]*wx+2*pad*sx)
 lower=[]
 for cp,name in cmap.items():
  c=chr(cp)
  if c.islower() and c.upper() in sc:lower.append(f'sub {name} by {sc[c.upper()]};')
 lower.append('sub '+gn('ß')+' by S.sc S.sc;')
 feat('smcp',lower);feat('c2sc',[f'sub {gn(c)} by {n};' for c,n in sc.items()])
 # Small capital kerning groups include accented forms.
 groups={}
 for a,n in sc.items():groups.setdefault(tobase(a),[]).append(n)
 for a,ns in groups.items():fea.append('@sc'+gn(a)+' = ['+' '.join(ns)+'];')
 ker=[]
 for ab,k in caps.items():
  a,b=ab;v=round(k*(.47 if T else .78))
  if v:ker.append(f'pos @sc{a} @sc{b} {v};')
 feat('kern',ker)
 # Common ligatures. One contour carries the shared crossbar.
 lig=[]
 for seq in ('ffi','ffl','ff','fi','fl'):
  p,adv=joined(seq)
  add('_'.join(seq),incline(p),adv*sx)
  lig.append('sub '+' '.join(seq)+' by '+'_'.join(seq)+';')
 feat('liga',lig)
 # Figures. Redraw 0, 1 and 2 with open proportions at x-height.
 # The long figures hang or ascend, preserving a common bowl size.
 def number(c,small=False,old=False):
  w,paths=D[c]
  if old and c=='0':w,paths=576,['M288 545 C426 545 506 441 506 268 C506 95 426 -9 288 -9 C149 -9 70 95 70 268 C70 441 149 545 288 545 Z']
  if old and c=='1':w,paths=388,['M52 409 L203 528 L203 0','M54 0 L334 0']
  if old and c=='2':w,paths=542,['M59 438 C103 505 172 541 264 541 C391 541 464 482 464 388 C464 290 383 225 278 156 L59 0 L489 0']
  rings=[]
  for i,s in enumerate(paths):rings+=stroke(s,glyph='X',gwidth=w,part=i,pressure=((1.25 if T else 1.39) if small else (.94 if old else 1)))
  p=RecordingPen()
  for r in unify(rings,False):smooth(r,p)
  return p
 def fit(p,bottom,top,xscale):
  _,b,_,t=bounds(p);scale=(top-bottom)/(t-b)
  return transform(p,xscale,scale,0,bottom-scale*b)
 base=[];old=[];tab=[];numer=[];denom=[]
 tabw=max(metrics[gn(c)][0] for c in '0123456789')+14
 for c in '0123456789':
  g=gn(c);base.append(g);old.append(g+'.osf');tab.append(g+'.tf');numer.append(g+'.numr');denom.append(g+'.dnom')
  lo=-172 if c in '34579' else 0
  hi=(550 if T else 514) if c in '01234579' else 700
  p=fit(number(c,old=True),lo-(14 if c in '035689' else 0),hi+(14 if c in '023689' else 0),.92 if c in '012' else .879)
  center(old[-1],p,43+(5 if T else 0))
  p=upright(drawings[g]);a,_,b,_=bounds(p)
  add(tab[-1],incline(transform(p,x=tabw/(2*sx)-(a+b)/2)),tabw)
  p=fit(number(c,small=True),-5 if c in '035689' else 0,344 if c in '023689' else 339,.504)
  center(numer[-1],transform(p,y=362),29 if T else 25)
  center(denom[-1],p,29 if T else 25)
 # A dedicated fraction slash, with space for digits above and below.
 a=(22 if not T else 30)+.24*BAR
 slash=path(f'M-66 -12 L{290-a} 712 H290 L{-66+a} -12 Z')
 add('fraction',incline(slash),sx*224);cmap[0x2044]='fraction'
 for name,ns in zip(('D','O','T','N','B'),(base,old,tab,numer,denom)):
  fea.append('@'+name+' = ['+' '.join(ns)+'];')
 feat('numr',['sub @D by @N;']);feat('dnom',['sub @D by @B;'])
 # Skip dates with a 1–4 digit middle field. Only a slash immediately
 # flanked by digits triggers the reverse/forward contextual runs.
 rules=[]
 for j in range(1,5):
  ds='@D '*j
  rules.extend(["ignore sub slash "+ds+"slash' @D;", "ignore sub @D slash' "+ds+"slash;"])
 rules.append("sub @D slash' @D by fraction;")
 feat('frac',['lookup SelectBar {']+rules+['} SelectBar;',"""lookup Above {
   rsub @D' [fraction @N] by @N;
  } Above;
  lookup Below {
   sub [fraction @B] @D' by @B;
  } Below;"""])
 feat('onum',['sub @D by @O;']);feat('tnum',['sub @D by @T;','sub @O by @T;'])
 return '\n'.join(fea)

def joined(seq):
 # Draw from left to right along the shoulders, then back along the baseline.
 t=STEM if T else (79 if DR else 56);b=BAR if T else (26 if DR else 15)
 top=550 if T else 514;bottom=top-b
 left=32;start=left+74;step=216+.87*t
 k=seq.count('f');last=seq[-1];x=start
 peak=734 if T else 721
 s=f'M{left} {bottom}V{top}H{x}'
 for i in range(k):
  lastf=i==k-1
  nxt=x+step
  if lastf and last=='l':
   s+=f'V{top+30} C{x} {peak-44} {x+91} {peak} {nxt-18} {peak} H{nxt+t} V{top}'
   break
  tip=x+t+118 if lastf and last=='f' else nxt-42
  s+=f' V{top+20} C{x} {peak-57} {x+67} {peak} {tip-27} {peak} H{tip} V{peak-b} H{tip-15} C{x+t+30} {peak-b} {x+t} {peak-b-25} {x+t} {top+14} V{top}'
  if not lastf:s+=f'H{nxt}';x=nxt
 if last=='f':
  end=x+t+109;s+=f'H{end}V{bottom}H{x+t}'
 else:
  if last=='i':s+=f'H{nxt+t}'
  if ITALIC:
   s+=f'V{b+83}'
   s+=f'C{nxt+t} {b+15} {nxt+t+18} {b-6} {nxt+t+77} {b-2} L{nxt+t+82} 1 C{nxt+24} -28 {nxt} 1 {nxt} 116'
   end=nxt+t+82
  elif last=='i':
   s+=f'V0 H{nxt}';end=nxt+t
  else:
   s+=f'V{b+83} C{nxt+t} {b+15} {nxt+t+18} {b//2} {nxt+t+67} {b//2} V{-b//2} C{nxt+31} {-b//2} {nxt} 22 {nxt} 122'
   end=nxt+t+67
  s+=f'V{bottom} H{x+t}'
 for i in range(k):
  if ITALIC:
   s+=f'V-25 C{x+t} -159 {x+t-68} -220 {x-104} -220 L{x-108} {-220+b} C{x-36} {-220+b} {x} {-158+b} {x} -25'
  else:s+=f'V0 H{x}'
  s+=f'V{bottom}'
  x-=step
  if i<k-1:s+=f'H{x+t}'
 s+='Z'
 if last=='l':
  s+=f'M{nxt-step+t} {top} H{nxt} V{peak-b} C{nxt-step+t+57} {peak-b} {nxt-step+t} {peak-b-47} {nxt-step+t} {top+12} Z'
 p=path(s)
 if last=='i':dot(p,nxt+t/2,peak-49,64 if NUM==600 else [31 if not DR else 42,47,58,70][LEVEL])
 extra=(16 if LEVEL==1 or NUM==500 else 10 if NUM==600 else 0) if ITALIC else 0
 return transform(p,x=extra),end+extra+(73 if last=='i' and not ITALIC else 48)+PAD*.6
