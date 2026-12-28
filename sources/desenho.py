from master import *
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen
from fontTools.svgLib.path import parse_path
from fontTools.pens.roundingPen import RoundingPen
from functools import lru_cache
from string import ascii_uppercase as AZ, ascii_lowercase as az
from fontTools.ttLib import newTable
from fontTools.ttLib.tables.ttProgram import Program
T=IS_TEXT
# Hand-drawn closed outlines in typographic coordinates. Separate optical masters.
display={
'R':'''M55 0V700H318 C471 700 574 641 574 511 C574 399 494 334 374 318
 C435 299 476 223 516 155 C559 81 580 35 624 13 L623 0 H588
 C537 0 510 43 463 127 C399 241 380 310 296 310 H106V0Z
 M106 325H305 C449 325 510 390 510 510 C510 632 447 686 311 686 H106Z''',
'P':'''M55 0V700H318 C471 700 574 641 574 511 C574 380 482 307 315 307H106V0Z
 M106 322H305 C449 322 510 390 510 510 C510 632 447 686 311 686 H106Z''',
'O':'''M372 717 C572 717 714 582 714 350 C714 118 572 -17 372 -17 C175 -17 39 120 39 350 C39 580 175 717 372 717Z
 M372 703 C196 703 90 571 90 350 C90 129 196 -3 372 -3 C550 -3 650 126 650 350 C650 574 550 703 372 703Z''',
'o':'''M275 528 C432 528 524 423 524 257 C524 90 432 -15 275 -15 C126 -15 34 90 34 257 C34 423 126 528 275 528Z
 M275 514 C151 514 85 411 85 257 C85 102 151 -1 275 -1 C399 -1 461 100 461 257 C461 413 399 514 275 514Z''',
'A':'''M36 0L300 700H358L612 0H551L464 239H167L77 0Z M172 253H459L318 642Z''',
'V':'''M22 700H80L330 42L580 700H618L350 0H286Z''',
'W':'''M22 700H79L252 49L448 559H486L674 45L860 700H896L695 0H641L453 501L267 0H212Z''',
'N':'''M55 0V700H120L600 61V700H654V0H600L105 655V0Z''',
'M':'''M55 0V700H123L429 201L723 700H797V0H734V661L425 139H408L105 647V0Z''',
'K':'''M55 0V700H106V259L554 700H590L325 438L611 0H545L286 401L106 225V0Z''',
'E':'''M55 0V700H516V686H106V370H469V356H106V14H516V0Z''',
'F':'''M55 0V700H507V686H106V370H461V356H106V0Z''',
'L':'''M55 0V700H106V14H481V0Z''',
'X':'''M26 0L295 345L22 700H91L332 387L555 700H590L348 366L604 0H536L310 324L60 0Z''',
'Y':'''M16 700H82L329 369L573 700H611L349 344V0H291V341Z''',
'Z':'''M38 0V13L512 686H57V700H557V687L83 14H544V0Z''',
'H':'''M55 0V700H105V359H585V700H649V0H585V345H105V0Z''',
'T':'''M35 700H575V686H334V0H276V686H35Z''',
'B':'''M54 0V700H311C478 700 562 643 562 528C562 441 505 385 410 364C522 347 593 287 593 181C593 62 504 0 337 0Z
 M105 372H316C443 372 500 430 500 527C500 634 441 686 310 686H105Z
 M105 14H329C463 14 530 71 530 183C530 292 461 358 326 358H105Z''',
'D':'''M53 0V700H287C521 700 659 574 659 350C659 126 521 0 287 0Z M104 14H289C493 14 596 138 596 350C596 562 493 686 289 686H104Z''',
'C':'''M641 618L613 594C555 666 480 703 377 703C201 703 92 569 92 350C92 131 201 -3 377 -3C477 -3 564 38 622 118L645 99C584 20 487 -17 377 -17C174 -17 42 126 42 350C42 574 174 717 377 717C490 717 575 689 641 618Z''',
'G':'''M668 618L637 594C576 666 483 703 379 703C199 703 92 569 92 350C92 131 199 -3 379 -3C484 -3 566 33 629 106V329H420V343H691V0H665L632 80C568 16 477 -17 379 -17C171 -17 42 126 42 350C42 574 171 717 379 717C492 717 597 689 668 618Z''',
'S':'''M564 634L539 604C488 669 407 703 308 703C177 703 99 640 99 554C99 462 171 430 320 384C491 331 574 282 574 164C574 47 472 -17 307 -17C207 -17 110 13 43 73L69 103C119 44 211 -3 307 -3C441 -3 528 53 528 147C528 235 451 277 293 324C135 371 54 420 54 534C54 644 156 717 308 717C410 717 502 686 564 634Z''',
'U':'''M55 700H106V260C106 87 195 -3 353 -3C512 -3 593 96 593 260V700H648V257C648 79 529 -17 350 -17C170 -17 55 76 55 257Z''',
'J':'''M371 700H435V195C435 56 360 -17 224 -17C143 -17 78 14 39 69L67 88C102 30 151 -3 216 -3C323 -3 371 63 371 195Z''',
'e':'''M88 267 C88 94 159 -1 278 -1 C349 -1 412 26 450 73 L469 55 C420 7 358 -15 278 -15 C129 -15 38 89 38 257 C38 416 125 528 264 528 C406 528 490 432 490 267Z M88 281H428 C426 422 370 514 264 514 C156 514 93 415 88 281Z''',
}
textforms={
'R':'''M60 0V700H334 C493 700 593 639 593 506 C593 399 529 334 423 307 C460 289 486 248 530 176 L638 0 H554 L462 153 C400 256 376 287 312 287H129V0Z
 M129 338H326C462 338 521 393 521 506C521 605 461 650 330 650H129Z''',
'P':'''M60 0V700H334 C493 700 593 639 593 506 C593 372 495 287 327 287H129V0Z M129 338H326C462 338 521 393 521 506C521 605 461 650 330 650H129Z''',
'O':'''M386 720 C593 720 731 579 731 350 C731 121 593 -20 386 -20 C182 -20 45 121 45 350 C45 579 182 720 386 720Z
 M386 669C216 669 114 545 114 350C114 155 216 31 386 31C557 31 659 155 659 350C659 545 557 669 386 669Z''',
'o':'''M289 574 C440 574 542 460 542 275 C542 90 440 -24 289 -24 C138 -24 38 90 38 275 C38 460 138 574 289 574Z
 M289 523 C175 523 107 430 107 275 C107 120 175 27 289 27 C403 27 471 120 471 275 C471 430 403 523 289 523Z''',
'e':'''M112 269 C114 112 180 27 292 27 C365 27 418 50 455 95 L494 58 C444 4 380 -24 292 -24 C143 -24 42 88 42 275 C42 453 135 574 278 574 C428 574 508 463 508 286 V269Z M113 318H437 C433 441 382 523 278 523 C184 523 121 445 113 318Z''',
'A':'''M36 0L297 700H386L645 0H572L488 237H190L103 0Z M208 287H470L340 649Z''',
'V':'''M29 700H104L342 64L576 700H646L379 0H302Z''',
'W':'''M31 700H105L268 82L450 560H510L694 82L855 700H925L731 0H656L478 467L302 0H228Z''',
'M':'''M59 0V700H149L437 224L720 700H814V0H743V609L462 146H411L128 607V0Z''',
'N':'''M59 0V700H143L592 99V700H676V0H603L128 614V0Z'''.replace('592','606'),
'B':'''M59 0V700H332C492 700 580 644 580 525C580 441 532 389 459 365C553 348 613 285 613 185C613 62 522 0 358 0Z M128 390H329C448 390 509 436 509 522C509 609 450 650 328 650H128Z M128 50H351C477 50 542 95 542 190C542 283 476 340 350 340H128Z''',
'K':'''M59 0V700H129V294L552 700H638L355 425L639 0H555L305 377L129 207V0Z''',
'X':'''M26 0L281 351L31 700H113L328 401L539 700H618L366 351L623 0H540L322 304L105 0Z''',
'Y':'''M18 700H101L335 391L566 700H648L369 334V0H299V334Z''',
'Z':'''M39 0V46L507 650H68V700H586V653L120 50H598V0Z''',
}
manual=textforms if T else display
# direct contour checks and curve fitting of the supporting repertoire
def unit(v): return v/max(1e-9,np.linalg.norm(v))
def rdp(p,e):
 if len(p)<=2:return p
 x,y=unit(p[-1]-p[0]); d=abs((p-p[0])@np.array([-y,x]));i=int(d.argmax())
 if d[i]<=e:return p[[0,-1]]
 return np.vstack((rdp(p[:i+1],e)[:-1],rdp(p[i:],e)))
def fit(p,arr,t1,t2,dep=0):
 if len(p)<=2:arr.lineTo(tuple(p[-1]));return
 d=np.linalg.norm(np.diff(p,axis=0),axis=1);l=d.sum()
 if l<1:return
 a=np.r_[0,np.cumsum(d)]/l;b=1-a
 u=(3*b*b*a)[:,None];v=(3*b*a*a)[:,None]
 m=(b**3)[:,None]*p[0]+(a**3)[:,None]*p[-1]+u*p[0]+v*p[-1]
 h=np.linalg.lstsq(np.column_stack([(u*t1).ravel(),(v*t2).ravel()]),(p-m).ravel(),rcond=None)[0]
 h=np.clip(h,.10*l,.63*l);c1=p[0]+t1*h[0];c2=p[-1]+t2*h[1]
 err=np.linalg.norm(m+u*t1*h[0]+v*t2*h[1]-p,axis=1);ix=np.argmax(err)
 if err[ix]<.95 or dep>=9:
  arr.curveTo(tuple(c1),tuple(c2),tuple(p[-1]));return
 ix=max(1,min(len(p)-2,ix));tan=unit(p[ix+1]-p[ix-1])
 fit(p[:ix+1],arr,t1,-tan,dep+1);fit(p[ix:],arr,tan,t2,dep+1)
def smooth(r,pen):
 p=np.array(r,dtype=float)
 if len(r)<3 or abs(area(r))<5:return
 i=np.argmin(p[:,0]);p=np.roll(p,-i,axis=0);j=np.argmax(np.linalg.norm(p-p[0],axis=1))
 p=np.vstack((rdp(p[:j+1],.52)[:-1],rdp(np.vstack((p[j:],p[0])),.52)[:-1]))
 if len(p)<3:return
 v=np.roll(p,-1,axis=0)-p; length=np.linalg.norm(v,axis=1);v=v/np.maximum(length[:,None],1e-5)
 corners=np.flatnonzero((np.sum(v*np.roll(v,1,axis=0),axis=1)<.88)|(length>83)|(np.roll(length,1)>83))
 if len(corners)<2:corners=np.unique(np.r_[corners,0,len(p)//2])
 pen.moveTo(tuple(p[corners[0]]))
 for i,j in zip(corners,np.r_[corners[1:],corners[0]+len(p)]):
  q=p[np.arange(i,j+1)%len(p)]
  if len(q)<=3:
   for pt in q[1:]:pen.lineTo(tuple(pt))
  else:
   t1=unit(1.5*unit(q[1]-q[0])-.5*unit(q[2]-q[1]));t2=unit(1.5*unit(q[-2]-q[-1])-.5*unit(q[-3]-q[-2]))
   fit(q,pen,t1,t2)
 pen.closePath()
# The Q tail is drawn through the bowl, with a single exterior contour.
display['Q']='''M372 717 C572 717 714 582 714 350 C714 199 652 89 550 31 C608 -14 662 -43 734 -47 L734 -60 C632 -64 576 -34 508 11 C466 -7 422 -17 372 -17 C175 -17 39 120 39 350 C39 580 175 717 372 717Z M372 703 C196 703 90 571 90 350 C90 129 196 -3 372 -3 C418 -3 458 5 492 22 C458 51 420 82 386 115 L400 125 C448 107 492 74 528 47 C609 109 650 210 650 350 C650 574 550 703 372 703Z'''
textforms['Q']='''M386 720 C593 720 731 579 731 350 C731 197 668 84 566 24 L728 -84 H626 L505 -2 C468 -15 429 -20 386 -20 C182 -20 45 121 45 350 C45 579 182 720 386 720Z M386 669 C216 669 114 545 114 350 C114 155 216 31 386 31 C409 31 432 33 451 38 L351 108 L394 151 L515 62 C607 108 659 211 659 350 C659 545 557 669 386 669Z'''
# unify dot weight, ensure readers can distinguish I, l, i in running text
textforms['I']='M47 0V46H102V654H47V700H226V654H171V46H226V0Z'
def dot(p,x,y,r):
 parse_path(f'M{x-r} {y}c0 {r*.55} {r*.45} {r} {r} {r}s{r} {-r*.45} {r} {-r*.999}c0 {-r*.55} {-r*.45} {-r} {-r} {-r}s{-r} {r*.45} {-r} {r}Z',p)
display['I']='M94 0V700H151V0Z'
textforms.update({
 'E':'M59 0V700H543V650H128V380H489V330H128V50H543V0Z',
 'F':'M59 0V700H532V650H128V380H481V330H128V0Z',
 'L':'M59 700H128V50H505V0H59Z',
 'T':'M39 700H599V650H354V0H284V650H39Z',
 'H':'M59 0V700H128V378H595V700H665V0H595V328H128V0Z',
 'D':'M59 0V700H306C541 700 675 578 675 350C675 122 541 0 306 0Z M128 50H305C501 50 603 153 603 350C603 547 501 650 305 650H128Z',
})
if T:
 from weights import interpolate,baseLC
 textforms.update(baseLC)
 interpolate(textforms,MIX)
from cursive import adapt, reinforce
if ITALIC:adapt(manual,LEVEL,NUM)
if DR:
 for key,path in list(manual.items()):manual[key]=reinforce(path,key)
def make(c):
 n=cmap[ord(c)]
 pen=RecordingPen()
 decomp=unicodedata.normalize('NFD',c)
 isacc=len(decomp)==2 and decomp[0] in raw and decomp[1] in accents
 if c in manual:
  parse_path(manual[c],pen)
  if ITALIC and c=='i':
   dot(pen,116 if T else 99, (681 if NUM==600 else [665,666,670,691][LEVEL]),(42 if DR else 66 if NUM==600 else [31,47,58,73][LEVEL]))
 elif isacc and decomp[1] not in ('\u0328','\u0327') or c in 'ŖĶ':
  base,mark=decomp
  if base in manual:parse_path(manual[base],pen)
  elif base in 'ij':
   for r in unify(raw[base][1][0],False):smooth(r,pen)
  else:
   for r in contours[cmap[ord(base)]]:smooth(r,pen)
  w,parts=raw[c]
  if mark in ('\u0308','\u0307'):
   cy=(805 if T else 794) if base.isupper() else (662 if T else 622)
   dx=61 if base in 'iI' else 73
   for off in ([-dx,dx] if mark=='\u0308' else [0]):dot(pen,w/2+off,cy,(45 if NUM==600 else [25,36,42,48][LEVEL]))
  else:
   for part in parts[-len(accents[mark]):]:
    for r in unify(part,False):smooth(r,pen)
 elif c in 'ij.:!?;…•·':
  w,ss=raw[c]
  for i,part in enumerate(ss):
   if (c in 'ij!?' and i==0) or (c==';' and i==0):
    for r in unify(part,False):smooth(r,pen)
   else:
    pp=np.array([pt for a in part for b in a for pt in b]); x,y=(pp.min(axis=0)+pp.max(axis=0))/2
    radius= ((66 if NUM==600 else [28,47,58,74][LEVEL])) if c!='•' else 73
    if c in 'ij':y=(681 if NUM==600 else [666,663,674,689][LEVEL])
    elif y<40:y=radius
    dot(pen,x,y,radius)
 else:
  for r in contours[n]:smooth(r,pen)
 return pen
drawings={cmap[k]:make(chr(k)) for k in sorted(cmap)}
drawings['.notdef']=RecordingPen()
for r in notdef:smooth(r,drawings['.notdef'])
# Extra mark coverage for decomposed input
for mark,paths in accents.items():
 n='uni%04X'%ord(mark); order.append(n);cmap[ord(mark)]=n
 rec=RecordingPen()
 for path in paths:
  for r in unify(stroke(path,-275,0 if mark in '\u0327\u0328' else (608 if T else 561)),False):smooth(r,rec)
 drawings[n]=rec;metrics[n]=(0,0)
# Mathematical punctuation, symbols, small forms and dot widths.
def gn(c):return cmap[ord(c)]
def tobase(c):
 norm=unicodedata.normalize('NFD',c)
 return norm[0] if len(norm)>1 else c
for k,n in cmap.items():
 adv=metrics[n][0]
 if tobase(chr(k))=='R':adv=657+(28 if T else 0)
 if chr(k)=='Q':adv=776+(28 if T else 0)
 if chr(k)=='j':adv+=12
 if T and adv and not chr(k).isspace():
  pad=PAD
  if chr(k) in 'fjilIı?': pad+=round(MIX*5)
  if chr(k) in '.,:;!?':pad=round(PAD*.6)
  if pad:
   temp=RecordingPen();drawings[n].replay(TransformPen(temp,(1,0,0,1,pad,0)));drawings[n]=temp
   adv+=2*pad
 if DR and adv and not chr(k).isspace():
  pad=12 if chr(k).isalnum() else 9
  temp=RecordingPen();drawings[n].replay(TransformPen(temp,(1,0,0,1,pad,0)));drawings[n]=temp;adv+=pad*2
 if ITALIC and not chr(k).isspace():
  a=tobase(chr(k))
  if a=='a':adv+=(33 if NUM==600 else [29,28,30,36][LEVEL])
  if a in 'ilı':adv+=28
  if a=='f':adv+=32
  if a=='t':adv+=8
  if a=='R':adv+=20
  if a=='r':adv+=8
  if a=='g':adv+=6
  if a=='y':adv+=8
  # Correct optical center about the midline. Modest width reduction for cursive cuts.
  sl=math.tan(math.radians(ANGLE));sx=.968 if T else .955
  temp=RecordingPen();drawings[n].replay(TransformPen(temp,(sx,0,sl,1,-sl*265,0)));drawings[n]=temp
  adv=round(adv*sx)
 metrics[n]=(adv,0)
# Kerning in the font, including tracking of the approved uppercase study.
caps={row.split()[0]:int(row.split()[1]) for row in (Path(__file__).parent/'pares.tsv').read_text().splitlines()}
pairs={}; letters=[chr(cp) for cp in cmap if tobase(chr(cp)) in AZ+az]
def extra(a,b):
 if a in AZ and b in AZ:
  k=caps[a+b]
  if a=='R' and b in 'AWVY': k+=12
  if a+b=='AA':k=5
  if a+b in ('KY','XX'):k+=23
  return round(k*(.6 if T else 1))
 if a in 'TVWYF' and b in 'acegmnoqrsuvxyz':
  return {'T':-68,'V':-46,'W':-31,'Y':-61,'F':-32}[a]
 if a in 'LA' and b in 'vwyt':return -20
 if a=='P' and b in 'aeo':return -24
 if a=='r' and b in 'acoedgq':return -15
 if a in 'vyw' and b in 'aeoc':return -12
 if a in 'aceodg' and b in 'vwy':return -9
 if a=='f' and b in 'ijtlhkb':return 19
 if a in 'VWTYFPvrwy' and b in '.,':return -48
 if a in 'OA' and b in '.,':return -11
 return 0
for a in letters:
 for b in letters+['.',',']:
  x,y=tobase(a),tobase(b)
  k=extra(x,y)
  if not(x in AZ and y in AZ):
   if T:k=round(k*.68)
   if y in az and b!=y and x in 'TVWYF':k=max(-15,k)
  if x=='I' and y=='I' and (a!=x or b!=y):k=max(k,-5)
  if a in 'ĭĩîĵïī' and b in 'ĭĩîĵïī':k=max(k,15)
  if a+b=='ĘĮ':k+=25
  if k:pairs[gn(a),gn(b)]=k
if ITALIC:
 for a in letters:
  for b in letters:
   x,y=tobase(a),tobase(b)
   d=0
   if x=='f' and y in 'iblhk':d=9
   if x=='f' and y in 'aeoc':d=-15
   if x in 'hn' and y in 'vwy':d=7
   if x=='R' and y in 'aoe':d=-8
   if x=='a' and y in 'nmr':d=5
   if d:
    z=gn(a),gn(b);v=pairs.get(z,0)+d
    if v:pairs[z]=v
    else:pairs.pop(z,None)
if DR or ITALIC or NUM==600:
 for file in [Path(__file__).parent/(PSNAME+'.spacing')]:
  if file.exists():
   for ln in file.read_text().splitlines():
    cs,m=ln.split();i,j=cs
    value=pairs.get((gn(i),gn(j)),0)+int(m)
    if value:pairs[gn(i),gn(j)]=value
    else:pairs.pop((gn(i),gn(j)),None)
from editorial import extend
from assinatura import install
ot=extend(globals())+"\n"+install(globals())
def features():
 out=['languagesystem DFLT dflt;','languagesystem latn dflt;','feature ccmp {']
 for cp,n in cmap.items():
  dec=unicodedata.normalize('NFD',chr(cp))
  if len(dec)==2 and all(ord(c) in cmap for c in dec):
   out.append(f'sub {gn(dec[0])} {gn(dec[1])} by {n};')
 out+=['} ccmp;',ot,'feature kern {']
 # One explicit pair per rule. Class subtables sharing left glyphs may mask later values.
 for (l,r),v in sorted(pairs.items()):out.append(f'pos {l} {r} {v};')
 out.append('} kern;')
 return '\n'.join(out)
names=dict(familyName=FAMILY,styleName=WEIGHT,typographicFamily=FAMILY,typographicSubfamily=WEIGHT,uniqueFontIdentifier='2.000;QARL;'+PSNAME,fullName=FAMILY+' '+WEIGHT,psName=PSNAME,version='Version 2.000',manufacturer='JoaEinsson',description='Quarela Editorial. Optical cut for '+('reading.' if T else 'headlines.'))
names.update({
 0: "Copyright 2026 JoaEinsson (https://github.com/JoaEinsson)",
 9: "JoaEinsson",
 12: "https://github.com/JoaEinsson",
 13: "This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org",
 14: "https://openfontlicense.org",
})
def build(tt):
 f=FontBuilder(1000,isTTF=tt);f.setupGlyphOrder(order);f.setupCharacterMap(cmap)
 metrics2={}
 glyphs={}
 for n in order:
  rec=drawings[n];width=metrics[n][0]
  if tt:
   pen=TTGlyphPen(None);rec.replay(Cu2QuPen(pen,.55));g=pen.glyph();g.recalcBounds(None);glyphs[n]=g
   bearing=getattr(g,'xMin',0)
  else:
   pen=T2CharStringPen(width,None);rec.replay(ReverseContourPen(pen));glyphs[n]=pen.getCharString()
   bp=BoundsPen(None);rec.replay(bp);bearing=round(bp.bounds[0]) if bp.bounds else 0
  metrics2[n]=(width,bearing)
 if tt:f.setupGlyf(glyphs)
 else:f.setupCFF(PSNAME,{'Notice':names[0],'FullName':names['fullName'],'FamilyName':FAMILY,'Weight':{300:'Light',400:'Regular',500:'Medium',600:'SemiBold',700:'Bold'}[NUM],'ItalicAngle':-ANGLE,'version':'2.000'},glyphs,{'StdVW':STEM,'StdHW':BAR})
 f.font["head"].macStyle=(1 if NUM==700 else 0)+(2 if ITALIC else 0)
 f.setupHorizontalMetrics(metrics2); f.setupHorizontalHeader(ascent=960,descent=-280,caretSlopeRise=(1000 if ITALIC else 1),caretSlopeRun=round(1000*math.tan(math.radians(ANGLE))))
 nameinfo=names.copy()
 if NUM in (500,600):
  nameinfo.update(familyName=FAMILY+(' Medium' if NUM==500 else ' SemiBold'),styleName='Italic' if ITALIC else 'Regular')
 if NUM==300:nameinfo.update(familyName=FAMILY+' Light',styleName='Italic' if ITALIC else 'Regular')
 f.setupNameTable(nameinfo)
 f.setupOS2(version=4,fsType=0,sTypoAscender=960,sTypoDescender=-280,sTypoLineGap=0,usWinAscent=960,usWinDescent=280,usWeightClass=NUM,fsSelection=(128+(32 if NUM==700 else 0)+(1 if ITALIC else 0)+(64 if not ITALIC and NUM!=700 else 0)),achVendID='QARL',sxHeight=(550 if T else 514),sCapHeight=700)
 f.setupPost(italicAngle=-ANGLE,underlinePosition=-110,underlineThickness=44 if T else 27); f.setupMaxp();f.font['head'].fontRevision=2.0
 if tt:
  gasp=newTable('gasp');gasp.version=1;gasp.gaspRange={65535:15};f.font['gasp']=gasp
 addOpenTypeFeaturesFromString(f.font,features())
 dest=OUT/(PSNAME+('.ttf' if tt else '.otf'));f.save(dest)
 if tt:
  ff=TTFont(dest);ff.flavor='woff2';ff.save(dest.with_suffix('.woff2'))
 for fn in [dest]+([dest.with_suffix('.woff2')] if tt else []):
  font=TTFont(fn);assert font.getBestCmap()==cmap
  print(fn,len(cmap),len(pairs),font['head'].yMin,font['head'].yMax)
build(True);build(False)
# Three intersecting symbols need separate strokes for interpolation.
# Static cuts keep their original unified outlines.
for char in ('ð','ŗ','§'):
 if (char=='§')==T:continue
 rec=RecordingPen()
 for part in raw[char][1]:
  for contour in unify(part,False):smooth(contour,rec)
 pad=PAD if T else (9 if DR else 0)
 tilt=math.tan(math.radians(ANGLE));shrink=(.968 if T else .955) if ITALIC else 1
 aux=RecordingPen();rec.replay(TransformPen(aux,(shrink,0,tilt,1,pad*shrink-265*tilt,0)))
 drawings[gn(char)]=aux
import json
work=OUT.parent/'work';work.mkdir(exist_ok=True)
(work/(PSNAME+'.paths')).write_text(json.dumps({n:p.value for n,p in drawings.items()},separators=(',',':')))
# Record the design values independently of the compiled lookup.
import json
inverse={v:chr(k) for k,v in cmap.items()}
(OUT/(PSNAME+'.json')).write_text(json.dumps({inverse[a]+inverse[b]:v for (a,b),v in pairs.items()},sort_keys=True))
