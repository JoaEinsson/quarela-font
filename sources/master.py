#!/usr/bin/env python3
"""QUARELA — original typeface. Glyph skeletons and outlines.
Build with Python 3, fontTools, NumPy, libgeos_c and (optional) brotli/libbrotli.
"""
from pathlib import Path
import math, re, ctypes as C, ctypes.util, types, sys, unicodedata
import numpy as np
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.ttLib import TTFont
from fontTools.agl import UV2AGL

PROFILE = sys.argv[1].lower() if len(sys.argv)>1 else 'display'
if PROFILE=='text':PROFILE='regular'
ITALIC=PROFILE.endswith('italic')
DR=PROFILE in ('displayregular','displayitalic')
LEVEL={'displayitalic':0,'mediumitalic':2,'semibold':2,'semibolditalic':2,'display':0,'displayregular':0,'lightitalic':0,'regular':1,'italic':1,'medium':2,'bold':3,'bolditalic':3}[PROFILE]
IS_TEXT=LEVEL!=0
STYLE='Text' if IS_TEXT else 'Display'
WEIGHT=['Light','Regular','Medium','Bold'][LEVEL]
NUM=[300,400,500,700][LEVEL]
STEM=[56,76,99,136][LEVEL]
BAR=[14,54,77,107][LEVEL]
MIX=[0,.094,.434,1][LEVEL]
PAD=[0,0,10,24][LEVEL]
ANGLE=(10.5 if IS_TEXT else 12) if ITALIC else 0
if DR:
    WEIGHT='Regular';NUM=400;STEM=80;BAR=26
if PROFILE.startswith('semibold'):
    WEIGHT='SemiBold';NUM=600;STEM=118;BAR=92;MIX=.717;PAD=17
if ITALIC:WEIGHT=('Italic' if NUM==400 else WEIGHT+' Italic')
FAMILY='Quarela '+STYLE
PSNAME='Quarela'+STYLE+'-'+WEIGHT.replace(' ','')
OUT=Path(__file__).parent/'release'
OUT.mkdir(exist_ok=True)
# All paths authored specifically for this face. Units: 1000 UPM.
# cap height 700, x-height 514, ascenders 700. Widened editorial proportions.
# Deliberate diagonal corner transitions, fine crossbars, and clipped terminals.
D={}
def g(c,w,*paths): D[c]=(w,paths)
# Uppercase
g('A',650,'M55 0 L312 700 L346 700 L600 0','M145 246 L520 246')
g('B',619,'M79 -9 L79 709','M79 700 L327 700 C477 700 531 639 531 522 C531 425 465 369 362 363 L79 363','M362 363 C504 363 562 297 562 180 C562 53 480 0 326 0 L79 0')
g('C',692,'M625 610 L588 645 C534 686 477 710 377 710 C180 710 67 564 67 350 C67 136 183 -10 377 -10 C479 -10 547 18 610 79 L634 105')
g('D',695,'M78 0 L78 700 L300 700 C501 700 627 574 627 350 C627 126 501 0 300 0 Z')
g('E',576,'M516 700 L80 700 L80 0 L516 0','M80 363 L469 363')
g('F',550,'M80 0 L80 700 L507 700','M80 363 L461 363')
g('G',735,'M650 610 L607 652 C548 694 488 710 379 710 C179 710 67 565 67 350 C67 136 179 -10 379 -10 C490 -10 580 24 660 101 L660 336 L420 336','M660 101 L660 0')
g('H',697,'M80 0 L80 700','M617 0 L617 700','M80 352 L617 352')
g('I',245,'M122 0 L122 700')
g('J',482,'M403 700 L403 195 C403 63 347 -10 222 -10 C142 -10 91 15 53 76')
g('K',625,'M80 0 L80 700','M570 700 L80 221','M297 433 L581 0')
g('L',524,'M80 700 L80 0 L481 0')
g('M',845,'M80 0 L80 700 L110 700 L421 175 L733 700 L765 700 L765 0')
g('N',706,'M80 0 L80 700 L106 700 L600 0 L626 0 L626 700')
g('O',750,'M370 710 C476 710 551 672 605 610 C660 545 682 461 682 350 C682 239 660 155 605 90 C551 28 476 -10 370 -10 C264 -10 190 28 136 90 C80 155 64 239 64 350 C64 461 80 545 136 610 C190 672 264 710 370 710 Z')
g('P',603,'M80 0 L80 709','M80 700 L323 700 C480 700 543 629 543 505 C543 383 480 314 323 314 L80 314')
g('Q',765,*D['O'][1],'M447 187 C516 118 602 21 680 -29 L722 -53')
g('R',630,'M80 0 L80 709','M80 700 L323 700 C480 700 543 632 543 509 C543 389 480 318 323 318 L80 318','M334 309 C406 214 492 94 580 0')
g('S',617,'M548 621 L510 653 C457 693 386 710 305 710 C166 710 79 643 79 533 C79 428 154 393 313 350 C472 307 545 264 545 159 C545 52 448 -10 307 -10 C202 -10 105 23 59 82')
g('T',610,'M35 700 L575 700','M305 700 L305 0')
g('U',696,'M80 700 L80 256 C80 83 177 -10 348 -10 C519 -10 616 83 616 256 L616 700')
g('V',650,'M53 700 L312 0 L340 0 L597 700')
g('W',930,'M50 700 L237 0 L265 0 L465 555 L665 0 L693 0 L880 700')
g('X',625,'M55 700 L570 0','M570 700 L55 0')
g('Y',640,'M45 700 L320 351 L595 700','M320 351 L320 0')
g('Z',594,'M57 700 L535 700 L58 0 L544 0')
# Lowercase
g('a',522,'M67 438 C128 496 199 521 272 521 C390 521 446 468 446 366 L446 0','M446 325 L243 325 C116 325 62 257 62 157 C62 51 133 -8 237 -8 C323 -8 405 30 446 100')
g('b',560,'M74 700 L74 0','M74 411 C116 480 175 522 269 522 C406 522 500 422 500 257 C500 92 406 -8 269 -8 C175 -8 116 35 74 104')
g('c',502,'M447 441 L418 469 C372 505 321 521 251 521 C127 521 57 417 57 257 C57 97 127 -8 251 -8 C332 -8 390 20 447 75')
g('d',560,'M486 700 L486 0','M486 411 C444 480 385 522 291 522 C154 522 60 422 60 257 C60 92 154 -8 291 -8 C385 -8 444 35 486 104')
g('e',522,'M63 274 L475 274','M459 274 C459 425 389 521 264 521 C138 521 63 418 63 257 C63 96 145 -8 278 -8 C357 -8 415 15 459 59')
g('f',320,'M112 0 L112 575 C112 672 163 709 240 709 L295 709','M28 506 L291 506')
g('g',560,'M486 514 L486 -15 C486 -147 413 -207 274 -207 C183 -207 119 -182 75 -142','M486 411 C444 480 385 522 291 522 C154 522 60 422 60 257 C60 92 154 -8 291 -8 C385 -8 444 35 486 104')
g('h',543,'M74 700 L74 0','M74 397 C127 482 193 521 278 521 C410 521 469 443 469 315 L469 0')
g('i',215,'M107 0 L107 514','M107 648 L107 684')
g('j',228,'M107 514 L107 -100 C107 -167 80 -205 13 -205 L0 -205','M107 648 L107 684')
g('k',507,'M74 0 L74 700','M450 514 L74 156','M246 320 L465 0')
g('l',238,'M92 700 L92 93 C92 32 118 0 184 0')
g('m',810,'M74 0 L74 514','M74 398 C118 477 180 521 256 521 C357 521 405 445 405 338 L405 0','M405 398 C449 477 511 521 587 521 C688 521 736 445 736 338 L736 0')
g('n',543,'M74 0 L74 514','M74 397 C126 482 193 521 278 521 C410 521 469 443 469 315 L469 0')
g('o',551,'M275 521 C411 521 492 417 492 257 C492 97 411 -8 275 -8 C139 -8 59 97 59 257 C59 417 139 521 275 521 Z')
g('p',560,'M74 514 L74 -205','M74 411 C116 480 175 522 269 522 C406 522 500 422 500 257 C500 92 406 -8 269 -8 C175 -8 116 35 74 104')
g('q',560,'M486 514 L486 -205','M486 411 C444 480 385 522 291 522 C154 522 60 422 60 257 C60 92 154 -8 291 -8 C385 -8 444 35 486 104')
g('r',358,'M74 514 L74 0','M74 382 C128 482 192 521 287 521 L322 518')
g('s',473,'M406 445 L382 468 C347 502 292 521 230 521 C130 521 72 472 72 395 C72 315 133 284 242 254 C347 225 409 187 409 111 C409 34 339 -8 229 -8 C152 -8 88 15 49 62')
g('t',342,'M111 669 L111 123 C111 29 151 -8 232 -8 L304 4','M25 506 L315 506')
g('u',543,'M74 514 L74 207 C74 79 135 -8 267 -8 C351 -8 415 33 469 118','M469 514 L469 0')
g('v',491,'M44 514 L232 0 L258 0 L447 514')
g('w',727,'M43 514 L168 0 L195 0 L363 431 L532 0 L558 0 L684 514')
g('x',486,'M44 514 L444 0','M444 514 L44 0')
g('y',491,'M44 514 L248 0','M447 514 L216 -87 C186 -168 147 -205 65 -205')
g('z',470,'M52 514 L418 514 L52 0 L425 0')
# Lining figures. Open, elegant proportions with more recognisable figure 1.
g('0',618,'M309 710 C472 710 557 573 557 350 C557 127 472 -10 309 -10 C146 -10 61 127 61 350 C61 573 146 710 309 710 Z')
g('1',388,'M51 543 L193 700 L193 0','M53 0 L335 0')
g('2',587,'M62 579 C116 668 193 710 304 710 C443 710 518 632 518 507 C518 401 452 336 348 248 L67 0 L530 0')
g('3',581,'M76 628 C133 684 205 710 289 710 C433 710 511 640 511 528 C511 429 447 368 320 368 L242 368','M320 368 C463 368 526 299 526 184 C526 58 433 -10 289 -10 C186 -10 113 22 61 83')
g('4',590,'M421 0 L421 700 L391 700 L52 220 L549 220')
g('5',581,'M514 700 L110 700 L87 342 C144 382 204 401 283 401 C434 401 521 322 521 197 C521 65 430 -10 283 -10 C183 -10 108 21 57 77')
g('6',611,'M534 647 C480 693 421 710 346 710 C148 710 64 526 64 319 C64 101 153 -10 319 -10','M319 -10 C458 -10 548 78 548 208 C548 340 456 422 319 422 C206 422 119 372 67 273')
g('7',544,'M40 700 L504 700 L193 0')
g('8',608,'M304 710 C442 710 523 642 523 534 C523 423 443 366 304 366 C165 366 85 423 85 534 C85 642 166 710 304 710 Z','M304 366 C458 366 549 294 549 180 C549 64 458 -10 304 -10 C150 -10 59 64 59 180 C59 294 150 366 304 366 Z')
g('9',611,'M77 54 C131 8 190 -10 265 -10 C463 -10 547 174 547 381 C547 599 458 710 292 710','M292 710 C153 710 63 622 63 492 C63 360 155 278 292 278 C405 278 492 328 544 427')
# punctuation and symbols
g(' ',270)
g('.',220,'M110 0 L110 25')
g(',',220,'M123 20 L85 -77')
g(':',220,'M110 0 L110 25','M110 414 L110 439')
g(';',220,'M123 20 L85 -77','M110 414 L110 439')
g('!',244,'M122 700 L122 184','M122 0 L122 25')
g('?',495,'M56 592 C106 670 170 709 257 709 C385 709 442 638 442 529 C442 431 382 384 314 330 C261 287 247 253 247 181','M247 0 L247 25')
g('-',361,'M61 267 L300 267')
g('–',550,'M44 267 L506 267')
g('—',827,'M44 267 L783 267')
g('_',505,'M0 -122 L505 -122')
g('(',316,'M260 748 C134 587 78 408 78 259 C78 104 134 -81 260 -245')
g(')',316,'M56 748 C182 587 238 408 238 259 C238 104 182 -81 56 -245')
g('[',310,'M254 748 L81 748 L81 -245 L254 -245')
g(']',310,'M56 748 L229 748 L229 -245 L56 -245')
g('{',348,'M290 748 L235 748 C165 748 151 704 151 628 L151 391 C151 315 111 268 59 251 C111 234 151 187 151 111 L151 -125 C151 -201 165 -245 235 -245 L290 -245')
g('}',348,'M58 748 L113 748 C183 748 197 704 197 628 L197 391 C197 315 237 268 289 251 C237 234 197 187 197 111 L197 -125 C197 -201 183 -245 113 -245 L58 -245')
g('/',424,'M40 -75 L384 755')
g('\\',424,'M40 755 L384 -75')
g('|',230,'M115 -220 L115 750')
g('+',555,'M67 300 L488 300','M277 89 L277 511')
g('=',555,'M67 225 L488 225','M67 375 L488 375')
g('<',555,'M489 500 L65 300 L489 100')
g('>',555,'M66 500 L490 300 L66 100')
g('×',555,'M99 478 L456 121','M456 478 L99 121')
g('÷',555,'M67 300 L488 300','M277 465 L277 488','M277 112 L277 135')
g('−',555,'M67 300 L488 300')
g('*',390,'M195 700 L195 373','M53 618 L337 455','M53 455 L337 618')
g('^',460,'M62 539 L230 714 L398 539')
g('~',555,'M62 280 C140 401 197 364 278 304 C359 244 415 207 493 328')
g('"',340,'M104 700 L104 550','M236 700 L236 550')
g("'",210,'M105 700 L105 550')
g('‘',220,'M86 700 L129 597')
g('’',220,'M129 700 L86 597')
g('“',340,'M70 700 L112 597','M214 700 L256 597')
g('”',340,'M126 700 L84 597','M270 700 L228 597')
g('«',523,'M251 454 L62 268 L251 86','M456 454 L267 268 L456 86')
g('»',523,'M67 454 L256 268 L67 86','M272 454 L461 268 L272 86')
g('…',600,'M105 0 L105 25','M300 0 L300 25','M495 0 L495 25')
g('•',314,'M157 288 L157 324')
g('@',905,'M598 467 L598 185 C598 116 632 87 689 87 C794 87 836 194 836 316 C836 534 693 682 462 682 C229 682 69 511 69 273 C69 32 229 -110 462 -110 C541 -110 614 -94 675 -67','M598 401 C568 443 520 468 462 468 C350 468 288 390 288 272 C288 149 350 87 455 87 C520 87 570 122 598 174')
g('#',612,'M221 700 L108 0','M499 700 L386 0','M47 240 L563 240','M47 455 L563 455')
g('$',617,*D['S'][1],'M305 790 L305 650','M305 50 L305 -90')
g('%',793,'M126 0 L669 700','M202 710 C278 710 323 649 323 553 C323 457 278 396 202 396 C126 396 81 457 81 553 C81 649 126 710 202 710 Z','M590 304 C666 304 711 243 711 147 C711 51 666 -10 590 -10 C514 -10 469 51 469 147 C469 243 514 304 590 304 Z')
g('&',696,'M620 0 L218 440 C163 500 145 542 145 589 C145 663 199 710 280 710 C365 710 425 656 425 579 C425 497 354 450 252 390 C138 322 69 262 69 155 C69 48 152 -10 268 -10 C442 -10 530 112 598 327')
g('€',655,'M596 638 C543 688 482 710 401 710 C218 710 112 562 112 350 C112 138 218 -10 401 -10 C483 -10 552 19 601 70','M43 411 L462 411','M43 290 L438 290')
g('£',601,'M531 632 C475 686 417 710 343 710 C225 710 165 633 165 503 L165 153 C165 73 142 29 74 0 L538 0','M64 312 L414 312')
g('¥',640,*D['Y'][1],'M114 329 L526 329','M114 216 L526 216')
g('°',316,'M158 724 C216 724 251 686 251 628 C251 570 216 532 158 532 C100 532 65 570 65 628 C65 686 100 724 158 724 Z')
g('ª',365,'M52 674 C98 712 143 729 190 729 C264 729 306 692 306 630 L306 410','M306 601 L161 601 C79 601 48 563 48 505 C48 440 88 405 157 405 C223 405 275 434 306 483','M48 330 L309 330')
g('º',365,'M182 729 C264 729 313 667 313 566 C313 465 264 405 182 405 C100 405 51 465 51 566 C51 667 100 729 182 729 Z','M48 330 L309 330')
g('©',778,'M389 710 C589 710 716 553 716 350 C716 147 589 -10 389 -10 C189 -10 62 147 62 350 C62 553 189 710 389 710 Z','M539 506 C499 545 457 563 395 563 C290 563 229 477 229 350 C229 223 290 137 395 137 C454 137 501 160 539 200')
g('®',778,'M389 710 C589 710 716 553 716 350 C716 147 589 -10 389 -10 C189 -10 62 147 62 350 C62 553 189 710 389 710 Z','M276 138 L276 563','M276 563 L410 563 C499 563 536 517 536 448 C536 379 499 336 410 336 L276 336','M410 336 L551 138')
g('™',740,'M42 700 L323 700','M182 700 L182 376','M384 376 L384 700 L397 700 L536 455 L675 700 L688 700 L688 376')
g('·',220,'M110 260 L110 285')
g('¡',244,'M122 0 L122 516','M122 675 L122 700')
g('¿',495,'M439 108 C389 30 325 -9 238 -9 C110 -9 53 62 53 171 C53 269 113 316 181 370 C234 413 248 447 248 519','M248 675 L248 700')
# Extra Western-European glyphs
g('Æ',869,'M55 0 L312 700 L809 700','M145 246 L483 246','M483 0 L483 700','M483 0 L809 0','M483 363 L775 363')
g('æ',837,'M67 438 C128 496 199 521 272 521 C390 521 434 467 434 366 L434 274 L775 274 C775 426 718 521 608 521 C500 521 434 431 434 257 C434 97 514 -8 625 -8 C697 -8 743 15 775 59','M434 325 L243 325 C116 325 62 257 62 157 C62 51 133 -8 237 -8 C323 -8 396 30 434 100')
g('Œ',984,'M370 710 C264 710 190 672 136 610 C80 545 64 461 64 350 C64 239 80 155 136 90 C190 28 264 -10 370 -10 C460 -10 531 19 590 80 L590 620 C531 681 460 710 370 710','M925 700 L590 700 L590 0 L925 0','M590 363 L881 363')
g('œ',838,'M421 257 C421 417 349 521 240 521 C128 521 59 417 59 257 C59 97 128 -8 240 -8 C349 -8 421 97 421 257 Z','M421 274 L775 274 C775 425 712 521 607 521 C500 521 421 418 421 257 C421 96 500 -8 619 -8 C695 -8 745 15 775 59')
g('ß',559,'M74 -205 L74 498 C74 639 147 709 275 709 C396 709 474 653 474 550 C474 453 394 405 291 365 C419 337 495 275 495 174 C495 55 414 -8 282 -8 L204 -8')
g('Ø',750,*D['O'][1],'M102 -45 L654 745')
g('ø',551,*D['o'][1],'M88 -40 L463 554')
g('Ł',524,*D['L'][1],'M35 235 L301 446')
g('ł',258,'M128 700 L128 0','M38 263 L220 419')
g('ð',551,*D['o'][1],'M164 700 C370 633 492 519 492 257','M208 565 L377 676')
g('Ð',695,*D['D'][1],'M29 350 L276 350')
g('Þ',604,'M80 0 L80 700','M80 536 L322 536 C475 536 544 463 544 344 C544 225 475 152 322 152 L80 152')
g('þ',560,'M74 700 L74 -205',D['b'][1][1])
g('–',550,'M45 267 L505 267')
g('−',555,'M67 300 L488 300')
g('±',555,*D['+'][1],'M67 0 L488 0')
g('‹',310,'M249 454 L60 268 L249 86')
g('›',310,'M61 454 L250 268 L61 86')
g('‚',220,*D[','][1])
g('„',340,'M109 20 L67 -77','M253 20 L211 -77')
g('†',435,'M217 705 L217 -88','M45 486 L390 486')
g('‡',435,*D['†'][1],'M45 120 L390 120')
g('§',510,'M415 607 C365 729 101 745 101 573 C101 442 431 451 431 262 C431 171 381 137 326 118','M95 -36 C145 -158 409 -174 409 -2 C409 129 79 120 79 309 C79 400 129 434 184 453')
g('¶',580,'M495 -100 L495 700 L255 700 C-20 700 -20 310 255 310 L313 310','M313 700 L313 -100')
g('¢',502,*D['c'][1],'M260 640 L260 -120')
g('µ',543,*D['u'][1],'M74 235 L74 -200')
g('¬',555,'M64 365 L491 365 L491 178')
g('¦',230,'M115 -220 L115 192','M115 338 L115 750')
g('¤',600,'M300 523 C561 523 561 113 300 113 C39 113 39 523 300 523 Z','M158 464 L71 551','M442 464 L529 551','M158 172 L71 85','M442 172 L529 85')
g('≠',555,*D['='][1],'M166 40 L389 560')
g('≤',555,'M489 531 L65 340 L489 149','M65 35 L489 35')
g('≥',555,'M65 531 L489 340 L65 149','M65 35 L489 35')
g('↑',610,'M305 15 L305 680','M47 424 L305 682 L563 424')
g('↓',610,'M305 680 L305 15','M47 271 L305 13 L563 271')
g('→',810,'M65 310 L742 310','M484 568 L742 310 L484 52')
g('←',810,'M745 310 L68 310','M326 568 L68 310 L326 52')
g('…',660,'M110 0 L110 25','M330 0 L330 25','M550 0 L550 25')
g('‑',361,*D['-'][1])
g('‐',361,*D['-'][1])
g(chr(173),361,*D['-'][1])
g('‒',620,'M58 267 L562 267')
g(' ',636)
g(' ',155)
g(' ',155)
g(' ',500)
g(' ',1000)
# Build original accents, with optical balance for wide and narrow letters.
accents={
 '\u0300':['M-75 112 L62 15'],
 '\u0301':['M-62 15 L75 112'],
 '\u0302':['M-103 17 L0 113 L103 17'],
 '\u0303':['M-113 45 C-70 102 -35 97 0 62 C35 26 73 23 113 80'],
 '\u0308':['M-67 58 L-67 82','M67 58 L67 82'],
 '\u030A':['M0 126 C45 126 68 100 68 60 C68 20 45 -6 0 -6 C-45 -6 -68 20 -68 60 C-68 100 -45 126 0 126 Z'],
 '\u0327':['M0 0 L-22 -53 C52 -52 64 -95 42 -129 C20 -163 -23 -168 -69 -153'],
 '\u0304':['M-104 55 L104 55'],
 '\u0306':['M-91 100 C-72 9 72 9 91 100'],
 '\u030C':['M-103 110 L0 14 L103 110'],
 '\u0307':['M0 58 L0 82'],
 '\u0328':['M27 0 C-32 -54 -67 -104 -32 -141 C-6 -168 38 -164 75 -136']
}
# Path processing: sample authored Beziers and derive contrast-aware contour polygons.
def path_pts(s):
    tok=re.findall(r'[MLCZ]|-?\d+(?:\.\d+)?',s); i=0; pts=[]; closed=False
    while i<len(tok):
        cmd=tok[i]; i+=1
        if cmd in ('M','L'):
            pts.append(np.array([float(tok[i]),float(tok[i+1])])) ; i+=2
        elif cmd=='C':
            a=pts[-1]; b,c,d=[np.array([float(tok[j]),float(tok[j+1])]) for j in range(i,i+6,2)]; i+=6
            n=max(7,math.ceil((np.linalg.norm(b-a)+np.linalg.norm(c-b)+np.linalg.norm(d-c))/20))
            for t in np.linspace(0,1,n+1)[1:]: pts.append((1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d)
        elif cmd=='Z': closed=True
    if closed and np.linalg.norm(pts[-1]-pts[0])<.01: pts.pop()
    return np.array(pts),closed

def area(p): return sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p)))/2
def stroke(s,dx=0,dy=0,glyph=None,gwidth=0,part=0,pressure=1.):
    p,cl=path_pts(s)
    # The Text master has a larger x-height and broader counters. Ascenders
    # stay fixed. Descenders are maintained, as in an optical-size family.
    if IS_TEXT and glyph in ("[","]","{","}"):p[:,1]=np.maximum(p[:,1],-234)

    if IS_TEXT and glyph and glyph.islower():
        yy=p[:,1].copy()
        p[:,1]=np.where(yy<0,yy,np.where(yy<=514,yy*550/514,550+(yy-514)*(150/186)))
    p+=np.array([dx,dy]); n=len(p)
    seg=(np.roll(p,-1,axis=0)-p) if cl else np.diff(p,axis=0)
    seg=seg/np.linalg.norm(seg,axis=1)[:,None]
    norm=np.column_stack((-seg[:,1],seg[:,0]))
    # A pressure model, not a simple emboldening. Vertical stress is
    # dominant. Rising diagonals are lighter, descending diagonals fuller.
    # Subtle asymmetry across a glyph gives the right side slightly more weight.
    major,minor=(STEM/2,BAR/2) if IS_TEXT else ((40.,12.8) if DR else (28.5,6.7))
    if IS_TEXT:
        if glyph is None:
            major=min(major,47);minor=min(minor,37)
            if cl:major=min(major,34);minor=min(minor,26)
        elif glyph=="*":major=min(major,32);minor=min(minor,28)
        elif glyph in "ªº©®™€%#@§£¥$&{}[]()":
            major=min(major,50);minor=min(minor,40)
        elif glyph in "‘’“”" or glyph==chr(34) or glyph==chr(39):
            major=min(major,51);minor=min(minor,40)
        elif glyph in "sS":
            minor*=1.06
        if glyph in ('C','G','J','U','S','c','s','a','b','d','g','p','q','h','n','m','u','r','f','l','t','j','0','2','3','4','5','6','7','8','9') and LEVEL>1:
            # Keep the tops and bottoms of bowls aligned as their strokes thicken.
            up=(BAR-54)/2
            if glyph in 'cgadbpqumnhsr':
                p[:,1]-=up*np.clip((p[:,1]-300)/245,0,1)*(p[:,1]<590)
            elif glyph in 'CGS023456789f':
                p[:,1]-=up*np.clip((p[:,1]-460)/240,0,1)
            if glyph in 'CGJSU023456789cabdgpsqultj':
                p[:,1]+=up*np.clip((250-p[:,1])/245,0,1)*(p[:,1]>-100)
            if glyph in 'gj':p[:,1]+=up*np.clip((-90-p[:,1])/100,0,1)
            seg=(np.roll(p,-1,axis=0)-p) if cl else np.diff(p,axis=0)
            seg=seg/np.linalg.norm(seg,axis=1)[:,None]
            norm=np.column_stack((-seg[:,1],seg[:,0]))
    widths=np.sqrt((major*norm[:,0])**2+(minor*norm[:,1])**2)
    rise=np.clip(2*seg[:,0]*seg[:,1],-1,1)
    if glyph and (glyph.isalpha() or glyph.isdigit() or glyph in '$&@%'):
        widths*=1-(.055 if IS_TEXT else .29)*rise-(.035 if IS_TEXT else .24)*rise**2
    elif not IS_TEXT:
        # Paired marks should not be heavier merely because they slope
        # in opposite directions. Acute and grave receive equal treatment.
        widths*=1-.10*rise**2
        if glyph in ('/','\\'): widths*=.80
    mids=(p+np.roll(p,-1,axis=0))/2 if cl else (p[:-1]+p[1:])/2
    if glyph and gwidth>0:
        xpos=np.clip(2*(mids[:,0]-dx)/gwidth-1,-1,1)
        widths*=1+(0.025 if IS_TEXT else 0.14)*xpos
    # Keep dots and compact punctuation robust; zero-length / near-vertical
    # markers must not inherit a display hairline thickness.
    if len(p)==2 and np.linalg.norm(p[1]-p[0])<49:
        widths[:]=[0,25,33,42][LEVEL] if IS_TEXT else (23 if DR else 18)
        if IS_TEXT:
            mid=(p[0]+p[1])/2
            if np.linalg.norm(p[1]-p[0])<47:
                p[0]=mid-seg[0]*23.5
                p[1]=mid+seg[0]*23.5
    # Natural tapered terminals on open bowls. The pressure change follows
    # distance along the skeleton, independent of path sampling density.
    if not cl and glyph in ('C','G','S','c','s','e','r','J','j','a') and len(p)>5 and not IS_TEXT:
        ds=np.linalg.norm(np.diff(p,axis=0),axis=1)
        pos=np.cumsum(ds)-ds/2
        # only the stroke's exposed endpoints receive this subtle taper
        taper=1-0.23*np.exp(-pos/64)-0.23*np.exp(-(ds.sum()-pos)/64)
        widths*=taper
    # Pressure transitions between adjacent tangents are continuous on
    # curves, but intentional at sharp corners. Per-segment trapezoids and
    # wedge joins are unioned into one precise outline.
    widths*=pressure
    ns=len(seg)
    start=widths.copy(); end=widths.copy()
    for j in range(n):
        if not cl and j in (0,n-1): continue
        i=(j-1)%ns; k=j%ns
        if np.dot(seg[i],seg[k])>0.93:
            av=(widths[i]+widths[k])/2
            end[i]=av;start[k]=av
    pieces=[]
    def poly(arr):
        arr=[tuple(q) for q in arr]
        if abs(area(arr))>.00001: pieces.append([arr])
    for i in range(ns):
        a=p[i].copy(); b=p[(i+1)%n].copy(); no=norm[i]
        # Slightly overlap internal segments to avoid microscopic cracks
        # from geometric rounding, while preserving exact exterior ends.
        if cl or i>0: a-=seg[i]*1.2
        if cl or i<ns-1: b+=seg[i]*1.2
        poly([a+no*start[i],b+no*end[i],b-no*end[i],a-no*start[i]])
    for j in range(n):
        if not cl and j in (0,n-1): continue
        i=(j-1)%ns; k=j%ns; center=p[j]
        cross=seg[i,0]*seg[k,1]-seg[i,1]*seg[k,0]
        if abs(cross)<1e-8: continue
        sign=-1 if cross>0 else 1
        aa=center+sign*norm[i]*end[i];bb=center+sign*norm[k]*start[k]
        dif=bb-aa
        t=(dif[0]*seg[k,1]-dif[1]*seg[k,0])/cross
        m=aa+t*seg[i]
        # Use a bounded miter: sharply angled letters should have tidy
        # clipped vertices, not excessive spikes or broken joins.
        if np.linalg.norm(m-center)<=2.15*max(end[i],start[k]):
            poly([center,aa,m,bb])
        else:
            poly([center,aa,bb])
    return pieces
# GEOS unions all stroke intersections so exported contours are clean.
lib=C.CDLL(ctypes.util.find_library('geos_c'))
def bind(name,rest,args):
    f=getattr(lib,name); f.restype=rest; f.argtypes=args; return f
P=C.c_void_p; I=C.c_int; U=C.c_uint; S=C.c_char_p
bind('initGEOS',None,[P,P])(None,None)
read=bind('GEOSGeomFromWKT',P,[S]); union=bind('GEOSUnaryUnion',P,[P]); destroy=bind('GEOSGeom_destroy',None,[P])
typ=bind('GEOSGeomTypeId',I,[P]); num=bind('GEOSGetNumGeometries',I,[P]); nth=bind('GEOSGetGeometryN',P,[P,I])
ext=bind('GEOSGetExteriorRing',P,[P]); nint=bind('GEOSGetNumInteriorRings',I,[P]); intr=bind('GEOSGetInteriorRingN',P,[P,I])
seq=bind('GEOSGeom_getCoordSeq',P,[P]); size=bind('GEOSCoordSeq_getSize',I,[P,C.POINTER(U)])
getx=bind('GEOSCoordSeq_getX',I,[P,U,C.POINTER(C.c_double)]); gety=bind('GEOSCoordSeq_getY',I,[P,U,C.POINTER(C.c_double)])
def ring_wkt(p): return '('+','.join(f'{x:.3f} {y:.3f}' for x,y in p+[p[0]])+')'
def poly_wkt(rings): return 'POLYGON ('+','.join(ring_wkt(p) for p in rings)+')'
def coords(r,outer,rounded=True):
    s=seq(r); n=U(); size(s,C.byref(n)); out=[]
    for i in range(n.value-1):
        x=C.c_double(); y=C.c_double(); getx(s,i,C.byref(x)); gety(s,i,C.byref(y))
        xy=(round(x.value),round(y.value)) if rounded else (x.value,y.value)
        if not out or xy!=out[-1]: out.append(xy)
    if (area(out)<0)!=outer: out.reverse()
    return out
def flatten(gg,rounded=True):
    if typ(gg)==3:
        if not ext(gg): return []
        return [coords(ext(gg),True,rounded)]+[coords(intr(gg,i),False,rounded) for i in range(nint(gg))]
    if typ(gg) in (6,7): return [r for i in range(num(gg)) for r in flatten(nth(gg,i),rounded)]
    return []
def unify(rings,rounded=True):
    if not rings:return []
    gg=read(('GEOMETRYCOLLECTION ('+','.join(poly_wkt(r) for r in rings)+')').encode())
    if not gg:raise ValueError('GEOS invalid input')
    merged=union(gg)
    if not merged:
        # Fallback for a rare self-intersection: use make-valid then union.
        valid=bind('GEOSMakeValid',P,[P])(gg)
        merged=union(valid); destroy(valid)
    if not merged:raise ValueError('GEOS union failed')
    out=flatten(merged,rounded); destroy(merged); destroy(gg)
    return [r for r in out if len(r)>=3 and abs(area(r))>3]
# Spacing intentionally preserves open sides; make bearings explicit.
raw={}
for c,(w,paths) in D.items():
    # Text needs reserves for thicker contours plus breathing room.
    pad=14 if IS_TEXT and c!=' ' else 0
    adv=w+(18 if c.isdigit() else 0)+2*pad
    if IS_TEXT and c==' ': adv=288
    raw[c]=(adv,[stroke(s,dx=pad,glyph=c,gwidth=w,part=i) for i,s in enumerate(paths)])
# Accented Latin characters used in Portuguese and the main Western-European languages.
for cp in range(0x00C0,0x0180):
    c=chr(cp)
    if c in raw:continue
    parts=unicodedata.normalize('NFD',c)
    if len(parts)!=2 or parts[0] not in raw or parts[1] not in accents:continue
    base,mark=parts; w,ss=raw[base]
    if base in 'ij' and mark!='\u0327':
        ss=ss[:1]
    center=w/2
    y=0 if mark in ('\u0327','\u0328') else ((752 if IS_TEXT else 738) if base.isupper() or base in 'bdfhklt' else (608 if IS_TEXT else 561))
    if mark=='\u030C' and base in 'dlt':
        anchor={'d':618,'l':211,'t':276}[base]+PAD+(21 if IS_TEXT else 0)
        raw[c]=(round(anchor+62),ss+[stroke('M8 715 L-22 600',anchor,0)])
        continue
    if IS_TEXT and y>0:y+=[0,0,5,10][LEVEL]
    if mark=='\u030A': y+=30 if IS_TEXT else 15
    if mark=='\u0328':
        center={'A':570,'a':446,'E':490,'e':386,'I':122,'i':107,'U':483,'u':469}.get(base,center)
    if base=='g' and mark=='\u0327':
        raw[c]=(w,ss+[stroke('M35 90 L-9 15',center,560)])
        continue
    top=[stroke(p,center,y) for p in accents[mark]]
    if base in 'ijIJ' and mark in ('\u0302','\u0303','\u0304','\u0306','\u030C'):
        top=[[[[((x-center)*.735+center, yy) for x,yy in ring] for ring in piece] for piece in part] for part in top]
    raw[c]=(w,ss+top)
# Latin accents standing alone.
for c,mark in [('´','\u0301'),('`','\u0300'),('¨','\u0308'),('¸','\u0327'),('¯','\u0304')]:
    raw[c]=(330,[stroke(p,165,565 if mark!='\u0327' else 0) for p in accents[mark]])
raw['ı']=(215+(28 if IS_TEXT else 0),[stroke('M107 0 L107 514',dx=(14 if IS_TEXT else 0),glyph='i',gwidth=215)])

raw['\u00a0']=raw[' ']
for digit in '0123456789':
    code='⁰¹²³⁴⁵⁶⁷⁸⁹'[int(digit)]
    w0,ss=raw[digit]
    def scale_paths(ss,dx,dy):
        return [[[[ (x*.57+dx,y*.57+dy) for x,y in ring] for ring in piece] for piece in path] for path in ss]
    raw[code]=(round(w0*.57+35),scale_paths(ss,15,302))
for ch,n,d in [('¼','1','4'),('½','1','2'),('¾','3','4')]:
    raw[ch]=(840,scale_paths(raw[n][1],10,302)+[stroke('M148 -10 L685 710')]+scale_paths(raw[d][1],475,0))
# Explicit notdef, in the same thin style.
notdef=unify(stroke('M70 -10 L70 700 L470 700 L470 -10 Z')+stroke('M100 25 L440 665'))
order=['.notdef']; cmap={}; contours={'.notdef':notdef}; metrics={'.notdef':(540,55)}
for ch,(w,ss) in sorted(raw.items(),key=lambda kv:ord(kv[0])):
    cp=ord(ch); name=UV2AGL.get(cp,f'uni{cp:04X}')
    if name in contours: name=f'uni{cp:04X}'
    rr=unify([poly for paths in ss for poly in paths],rounded=False)
    order.append(name); cmap[cp]=name; contours[name]=rr
    metrics[name]=(w,min((x for r in rr for x,y in r),default=0))
from compression import brotli
