"""Quarela variable font production. Build all static masters before running."""
import sys, json, math
from pathlib import Path
from functools import lru_cache
import numpy as np
from scipy.optimize import linear_sum_assignment
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuMultiPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.ttLib import TTFont
from fontTools.designspaceLib import DesignSpaceDocument
from fontTools.varLib import build, models
from unittest.mock import patch
from fontTools.otlLib.builder import buildStatTable
from compression import brotli

def split(record):
 result=[]
 for cmd,args in record:
  if cmd=='moveTo':q=[]
  q.append((cmd,tuple(map(tuple,args))))
  if cmd=='closePath':result.append(tuple(q))
 return result
@lru_cache(None)
def curve(record):
 pts=[];t=np.linspace(0,1,37)[1:,None]
 for cmd,args in record:
  if cmd in ('moveTo','lineTo'):pts.append(np.array(args[0]))
  elif cmd=='curveTo':
   a,b,c=args
   pts.extend((1-t)**3*pts[-1]+3*(1-t)**2*t*a+3*(1-t)*t*t*b+t**3*c)
 a=np.array(pts,dtype=float)
 a=a[np.linalg.norm(a-np.roll(a,1,0),axis=1)>.0001]
 a=np.vstack((a,a[0]));d=np.diff(a,axis=0)
 ds=np.linalg.norm(d,axis=1);u=np.r_[0,np.cumsum(ds)];u/=u[-1]
 v=d/ds[:,None];turn=np.sum((np.roll(v,1,0)-v)**2,axis=1)
 corners=np.where(turn>.125)[0]
 area=.5*np.sum(a[:-1,0]*a[1:,1]-a[:-1,1]*a[1:,0])
 center=(a.min(0)+a.max(0))*.5
 key=np.r_[center,math.sqrt(abs(area))*.45,math.copysign(1000,area)]
 return u,a,u[corners],key
def sample(q,loc):
 u,a,_,_=q
 return np.stack([np.interp(loc%1,u,ax) for ax in a.T],axis=-1)
def group(records):
 contours=[split(r) for r in records]
 if len(contours[0])>1:
  keys=lambda lines:np.array([curve(v)[-1] for v in lines])
  first=keys(contours[0])
  for k,cc in enumerate(contours[1:],1):
   dif=first[:,None,:]-keys(cc)[None,:,:]
   _,js=linear_sum_assignment((dif*dif).sum(2))
   contours[k]=[cc[j] for j in js]
 assert len(set(map(len,contours)))==1
 return zip(*contours)
def registration(ref,q):
 # Align starts, then align salient changes in tangent along the loop.
 N=128;u=np.arange(N)/N
 a=sample(ref,u);b=sample(q,u)
 a-=a.mean(0);b-=b.mean(0)
 score=sum(np.fft.ifft(np.fft.fft(y)*np.conj(np.fft.fft(x))).real for x,y in zip(a.T,b.T))
 offset=score.argmax()/N
 near=(q[2]-offset+.5)%1-.5
 anchors=[]
 for i,t in enumerate(ref[2]):
  where=(near-t+.5)%1-.5
  if not len(where):continue
  j=abs(where).argmin()
  if abs(where[j])>.068:continue
  if abs((ref[2]-near[j]+.5)%1-.5).argmin()!=i:continue
  anchors.append([t,t+offset+where[j]])
 if anchors:
  t,v=np.array(anchors).T
  if np.all(np.diff(v)>0) and v[-1]<v[0]+1:
   return np.r_[t[-1]-1,t,t[0]+1],np.r_[v[-1]-1,v,v[0]+1]
 return np.array([0.,1.]),np.array([offset,offset+1])
def fitted(recs):
 qs=list(map(curve,recs))
 maps=[(np.array([0.,1.]),np.array([0.,1.]))]+[registration(qs[0],q) for q in qs[1:]]
 # Sample at every original segment boundary and at intervals along long stems.
 loc=[np.linspace(0,1,161)]
 for q,(u,v) in zip(qs,maps):
  pos=q[0][:-1];loc.append(np.interp((pos-v[0])%1+v[0],v,u)%1)
 loc=np.unique(np.round(np.concatenate(loc),7))
 vals=np.array([sample(q,np.interp(loc,u,v)) for q,(u,v) in zip(qs,maps)])
 vals[:,-1]=vals[:,0]
 out=[('moveTo',vals[:,0:1])]
 def fit(i,j):
  a=vals[:,i,None,:];b=vals[:,j,None,:]
  if j<=i+1:out.append(('lineTo',b));return
  s=((loc[i+1:j]-loc[i])/(loc[j]-loc[i]))[None,:,None]
  mid=a+(b-a)*s;dev=vals[:,i+1:j]-mid
  if np.max(np.abs(dev))<.32:out.append(('lineTo',b));return
  w=2*s*(1-s);delta=np.sum(w*dev,axis=1,keepdims=True)/np.sum(w*w)
  err=np.max(np.sum((dev-w*delta)**2,axis=2),axis=0)
  k=np.argmax(err)
  if err[k]<.20 and np.max(abs(delta))<350:
   out.append(('qCurveTo',np.concatenate(((a+b)/2+delta,b),axis=1)));return
  cut=i+1+k
  fit(i,cut);fit(cut,j)
 fit(0,len(loc)-1)
 result=[RecordingPen() for q in qs]
 for cmd,points in out:
  for p,pts in zip(result,points):getattr(p,cmd)(*map(tuple,pts))
 for p in result:p.closePath()
 return result
@lru_cache(None)
def convert(recs):
 # Preserve the original control nodes when masters were drawn in correspondence.
 if len({tuple(c for c,pts in r) for r in recs})==1:
  coords=np.array([[pt for _,pts in r for pt in pts] for r in recs])
  if np.max(np.ptp(coords,axis=0))<146:
   out=[RecordingPen() for r in recs];mp=Cu2QuMultiPen(out,.5)
   for cmds in zip(*recs):
    cmd=cmds[0][0]
    if cmd=='closePath':mp.closePath()
    else:getattr(mp,cmd)([pts for _,pts in cmds])
   return out
 return fitted(recs)

def harmonize(fonts,records):
 for name in fonts[0].getGlyphOrder():
  pens=[TTGlyphPen(None) for _ in fonts]
  for recs in group([r[name] for r in records]):
   for out,pen in zip(convert(recs),pens):out.replay(pen)
  gs=[p.glyph() for p in pens]
  for g in gs:
   if name in ('eth','section','uni0157') and g.numberOfContours:g.flags[0]|=64
  assert len({(str(getattr(g,'endPtsOfContours',[])),bytes(getattr(g,'flags',[]))) for g in gs})==1,name
  for f,g in zip(fonts,gs):
   f['glyf'][name]=g;g.recalcBounds(f['glyf'])
   f['hmtx'][name]=(f['hmtx'][name][0],getattr(g,'xMin',0))
def label(n,italic):
 base={300:'Light',400:'Regular',500:'Medium',600:'SemiBold',700:'Bold'}[n]
 return ('Italic' if n==400 else base+' Italic') if italic else base
def names(f,family,italic):
 name=f['name'];style=label(400,italic)
 full='Quarela '+family+' Variable';ps=full.replace(' ','')+'-'+style
 for id,val in [(1,full),(2,style),(3,'2.000;QARL;'+ps),(4,full+' '+style),(6,ps),(16,full),(17,style),(25,full.replace(' ','')+('It' if italic else 'Upright'))]:
  name.removeNames(nameID=id)
  name.setName(val,id,3,1,1033);name.setName(val,id,1,0,0)
def piecewise(model):
 # Single weight axis, endpoint default. Bound each support to its
 # immediate neighbors to avoid half-unit rounding at named instances.
 coordinates=[loc.get('wght',0) for loc in model.locations]
 assert coordinates[0]==0 and all(len(x)<=1 for x in model.locations)
 model.supports=[{}]
 for x in coordinates[1:]:
  low=max([v for v in coordinates if v<x],default=x)
  high=min([v for v in coordinates if v>x],default=x)
  model.supports.append({'wght':(low,x,high)})
 model._computeDeltaWeights()
def generate(fam,ita):
 axis=[400,500,600,700] if fam=='Text' else [300,400]
 files=['Quarela'+fam+'-'+label(n,ita).replace(' ','') for n in axis]
 fonts=[TTFont('release/'+n+'.ttf') for n in files]
 data=[json.loads(Path('work/'+n+'.paths').read_text()) for n in files]
 harmonize(fonts,data)
 doc=DesignSpaceDocument()
 doc.addAxisDescriptor(name='Weight',tag='wght',minimum=axis[0],maximum=axis[-1],default=400)
 family='Quarela '+fam+' Variable'
 for n,font in zip(axis,fonts):
  nstyle=label(n,ita);ps=(family+'-'+nstyle).replace(' ','')
  doc.addSourceDescriptor(font=font,name=ps,styleName=nstyle,familyName=family,location={'Weight':n})
  doc.addInstanceDescriptor(familyName=family,styleName=nstyle,postScriptFontName=ps,location={'Weight':n})
 with patch.object(models.VariationModel,'_computeMasterSupports',piecewise):
  f,_,_=build(doc,optimize=True)
 names(f,fam,ita)
 st=[dict(value=n,name=label(n,False),flags=2 if n==400 else 0) for n in axis]
 buildStatTable(f,[dict(tag='wght',name='Weight',ordering=0,values=st),dict(tag='ital',name='Italic',ordering=1,values=[dict(value=int(ita),name='Italic' if ita else 'Roman',flags=0 if ita else 2)])])
 dest=Path('variable');dest.mkdir(exist_ok=True)
 path=dest/('Quarela'+fam+'Variable-'+label(400,ita)+'.ttf')
 f.save(path);f=TTFont(path);print(path,len(f['gvar'].variations),len(f['fvar'].instances),flush=True)
 f.flavor='woff2';f.save(path.with_suffix('.woff2'))
if __name__=='__main__':generate(sys.argv[1],sys.argv[2]=='italic')
