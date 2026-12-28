"""Quarela 2.0. Two drawn masters, interpolation by optical cut and weight."""
import math,re,unicodedata as ud
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from editorial import transform,bounds,path

light={
'A':'''M22 0 L315 707 H341 L624 0 H559 L460 249
 C376 270 286 164 152 190 L79 0 Z
 M159 208 C280 180 369 291 452 269 L318 624 Z''',
'R':'''M55 0 V700 H307 C481 700 562 631 562 514
 C562 414 485 346 349 326
 C476 293 484 84 586 -3 C624 -35 665 -36 711 -5 L720 -19
 C657 -94 547 -70 490 3 C394 126 405 316 276 316 H110 V0 Z
 M110 333 H281 C425 333 499 396 499 512 C499 637 427 684 300 684 H110 Z''',
'Q':'''M369 716 C575 716 700 576 700 351 C700 140 580 10 410 -14
 C482 -47 538 -110 626 -110 C673 -110 717 -92 757 -53 L771 -65
 C737 -126 681 -157 610 -157 C494 -157 444 -48 335 -15
 C151 -3 40 135 40 351 C40 576 171 716 369 716 Z
 M369 700 C203 700 96 565 96 351 C96 137 197 1 369 1 C540 1 637 137 637 351 C637 565 535 700 369 700 Z''',
'G':'''M667 613 L636 585 C577 666 495 700 385 700 C202 700 98 567 98 346
 C98 134 207 0 385 0 C508 0 614 58 614 184 V295 H447 L467 315 H716 V295 H672 V50
 C620 82 537 -17 380 -17 C169 -17 40 125 40 346 C40 578 173 716 382 716 C501 716 592 682 667 613 Z''',
'a':'''M426 426 L474 519 H485 V130 C485 50 505 17 547 12 L544 -2
 C476 0 439 32 431 98 C388 23 321 -15 237 -15 C108 -15 33 88 33 254
 C33 424 122 530 250 530 C331 530 387 498 426 426 Z
 M427 254 C427 407 361 514 258 514 C154 514 91 412 91 254
 C91 96 148 1 247 1 C350 1 427 99 427 254 Z''',
'g':'''M396 485 C422 517 458 534 517 534 L515 493 C475 504 440 497 412 472
 C442 442 456 408 456 373 C456 276 369 215 248 215
 C207 215 171 221 140 233 C98 215 75 189 75 160 C75 117 115 108 182 108
 H338 C460 108 526 63 526 -28 C526 -144 411 -220 243 -220
 C109 -220 23 -170 23 -94 C23 -33 76 9 143 41
 C74 47 40 76 40 126 C40 177 74 217 119 242
 C69 268 43 313 43 370 C43 468 126 531 249 531 C310 531 359 515 396 485 Z
 M250 515 C160 515 98 462 98 374 C98 285 157 232 249 232 C339 232 399 286 399 374 C399 462 338 515 250 515 Z
 M174 42 C104 9 76 -33 76 -86 C76 -162 147 -203 254 -203 C406 -203 490 -142 490 -61
 C490 5 450 42 327 42 Z''',
'y':'''M18 513 H77 L270 50 L441 513 H479 L254 -70
 C218 -164 158 -226 65 -226 C29 -226 1 -216 -18 -201 L-6 -162
 C14 -184 44 -194 77 -194 C144 -194 202 -141 233 -39 L237 -22 Z'''
}
bold={
'A':'''M13 0 L267 703 H389 L636 0 H493 L435 177
 C353 202 295 110 181 132 L135 0 Z
 M212 232 C278 218 345 296 403 273 L318 534 Z''',
'R':'''M43 0 V700 H325 C510 700 607 637 607 496
 C607 393 547 328 448 303
 C530 258 549 105 628 64 C658 48 696 48 736 66 L765 -22
 C661 -94 536 -71 472 9 C390 104 401 250 275 250 H178 V0 Z
 M178 358 H301 C417 358 467 402 467 490 C467 565 418 594 310 594 H178 Z''',
'Q':'''M376 719 C604 719 745 580 745 351 C745 180 674 77 548 17
 C588 -2 626 -24 672 -24 C715 -24 750 -10 780 14 L820 -67
 C786 -108 732 -147 643 -147 C519 -147 487 -60 324 -18
 C124 0 15 138 15 351 C15 580 152 719 376 719 Z
 M376 612 C235 612 154 512 154 351 C154 188 231 87 376 87 C523 87 603 188 603 351 C603 512 517 612 376 612 Z''',
'G':'''M698 620 L616 526 C563 584 494 611 400 611 C243 611 160 511 160 346
 C160 186 246 90 389 90 C476 90 556 119 556 215 V236 H420 L461 338 H738 V236 H691 V47
 C608 78 552 -20 385 -20 C155 -20 19 123 19 346 C19 577 167 720 391 720 C532 720 621 691 698 620 Z''',
'a':'''M417 463 L463 552 H535 V157 C535 106 552 86 593 80 L581 -12
 C501 -14 438 14 419 73 C372 9 319 -23 226 -23 C96 -23 7 80 7 272
 C7 453 95 575 240 575 C322 575 380 545 417 463 Z
 M399 275 C399 397 353 466 270 466 C191 466 145 396 145 275
 C145 149 191 81 268 81 C348 81 399 147 399 275 Z''',
'g':'''M408 541 C437 566 485 579 553 579 L552 488 C521 490 497 489 477 483
 C497 452 504 427 504 392 C504 294 410 220 261 220
 C217 220 182 225 155 235 C125 220 119 210 119 196 C119 177 136 171 183 171
 H357 C507 171 575 102 575 -7 C575 -157 439 -239 259 -239
 C89 -239 1 -183 1 -87 C1 -25 33 20 90 41
 C43 61 18 96 18 138 C18 196 53 239 91 258
 C36 297 21 344 21 392 C21 500 115 577 262 577 C327 577 372 564 408 541 Z
 M262 491 C194 491 151 451 151 396 C151 341 198 304 261 304 C331 304 374 342 374 396 C374 451 330 491 262 491 Z
 M194 42 C154 19 132 -11 132 -49 C132 -114 198 -140 265 -140 C367 -140 443 -102 443 -35
 C443 11 416 42 339 42 Z''',
'y':'''M0 550 H146 L273 177 L390 550 H527 L318 -42
 C270 -180 193 -238 76 -238 C28 -238 -9 -226 -28 -208 L-1 -111
 C17 -122 43 -130 72 -130 C124 -130 161 -97 179 -32 L186 -8 Z'''
}

def interpolate(c,w):
 def tokens(s):return re.findall('[A-Z]|-?[0-9]+',s)
 a,b=tokens(light[c]),tokens(bold[c]);assert len(a)==len(b)
 return path(' '.join(x if x.isalpha() else str(round(int(x)*(1-w)+int(y)*w,2)) for x,y in zip(a,b)))

def ornament(rec):
 # Upright frame and four-point lozenges, including in cursive cuts.
 x0,y0,x1,y1=bounds(rec)
 sy=min(.90,724/(y1-y0));sx=min(sy,744/(x1-x0))
 p=transform(rec,sx,sy,500-sx*(x0+x1)/2,350-sy*(y0+y1)/2)
 # broken-line border with two flowing corners
 border=path('''M58 718 V135 C58 -9 142 -94 287 -94 H865 V-82 H287 C151 -82 70 -1 70 135 V718 Z
 ''' )
 # Keep a clear field for both the accent and the baseline.
 border=transform(border,1,1,-17,-7)
 border.replay(ReverseContourPen(p))
 transform(border,-1,-1,1000,700).replay(ReverseContourPen(p))
 corner=path('''M46 746 C50 773 64 787 91 792 C64 797 50 811 46 838 C42 811 28 797 1 792 C28 787 42 773 46 746 Z''')
 corner.replay(ReverseContourPen(p));transform(corner,-1,-1,1000,700).replay(ReverseContourPen(p))
 return p

def install(env):
 drawings,order,metrics,cmap,pairs=[env[k] for k in ('drawings','order','metrics','cmap','pairs')]
 level=env['LEVEL'];italic=env['ITALIC'];T=env['T'];dr=env['DR']
 sl=math.tan(math.radians(env['ANGLE']));sx=(.968 if T else .955) if italic else 1
 features=[];subs={};orig={n:chr(k) for k,n in cmap.items()}
 def add(n,pen,width):
  assert n not in drawings
  order.append(n);drawings[n]=pen;metrics[n]=(width,0)
 def feature(tag,title,changes):
  rules=[f'sub {a} by {b};' for a,b in changes.items()]
  features.append('feature '+tag+' {\nfeatureNames { name "'+title+'"; };\n'+'\n'.join(rules)+'\n} '+tag+';')
 for group,tag,title in [('ARQG','ss01','Alternate capitals'),('agy','ss02','Alternate lowercase')]:
  swaps={}
  for cp,n in cmap.items():
   c=chr(cp);s=ud.normalize('NFD',c);a=s[0]
   if a not in group or (len(s)>1 and s[1] in ('\u0328','\u0327')):continue
   w=.216 if dr else .805 if env['NUM']==600 else [0,.34,.61,1][level]
   rec=interpolate(a,w)
   if a.islower() and T:
    rec=transform(rec,1,550/(514+36*w))
   x0,y0,x1,y1=bounds(rec)
   # Optical left and right bearings, before the angle is applied.
   base=cmap[ord(a)];advance=metrics[base][0]
   pads={'A':(34,37),'R':(55,32),'Q':(40,30),'G':(41,35),'a':(33,34),'g':(29,35),'y':(22,29)}
   l,r=pads[a]
   if T:l+=6;r+=6
   if dr:l+=6;r+=6
   if a in 'RQ':advance+=round(sx*(27 if a=='Q' else 37))
   if a in 'agy':advance+=round(sx*({'a':32,'g':10,'y':8}[a]))
   scale=(advance/sx-l-r)/(x1-x0)
   p=transform(rec,scale*sx,1,sx*(l-x0*scale)-265*sl,0,sl)
   if len(s)>1:
    # Recover existing accent contours and preserve their attachment.
    mark=RecordingPen()
    for cmd,pts in drawings[n].value:
     if cmd=='moveTo':tmp=RecordingPen()
     tmp.value.append((cmd,pts))
     if cmd=='closePath' and bounds(tmp)[1]>(698 if a.isupper() else 550):
      tmp.replay(mark)
    assert mark.value,(c,n)
    low=bounds(mark)[1];shift=max(0,y1+23-low)
    left=(advance-metrics[n][0])*.5 if a not in 'R' else 0
    transform(mark,x=left+sl*shift,y=shift).replay(p)
   dest=n+'.'+tag
   add(dest,p,advance);swaps[n]=dest
  subs.update(swaps);feature(tag,title,swaps)
 initials={}
 for cp,n in cmap.items():
  c=chr(cp)
  if c.isupper() and 'LATIN CAPITAL LETTER' in ud.name(c,''):
   key=n+'.init';add(key,ornament(drawings[subs.get(n,n)]),1000);initials[n]=key
 mapping=initials.copy()
 for cp,n in cmap.items():
  c=chr(cp);up=c.upper()
  if len(up)==1 and cmap.get(ord(up)) in initials:
   key=initials[cmap[ord(up)]]
   mapping[n]=key
   if n in subs:mapping[subs[n]]=key
   if n+'.sc' in drawings:mapping[n+'.sc']=key
 feature('ss03','Framed initials',mapping)
 # Propagate only applicable pairs, including the cross-set cases.
 adjustments={}
 for (a,b),k in pairs.items():
  for l in [a]+([subs[a]] if a in subs else []):
   for r in [b]+([subs[b]] if b in subs else []):
    if l!=a or r!=b:adjustments[l,r]=k
 otfile=env['Path'](__file__).parent/(env['PSNAME']+'.ajustes')
 if otfile.exists():
  for row in otfile.read_text().splitlines():
   a,b,v=row.split();adjustments[a,b]=int(v)
 features.append('feature kern {\n'+'\n'.join(f'pos {a} {b} {v};' for (a,b),v in sorted(adjustments.items()) if v)+'\n} kern;')
 return '\n'.join(features)
