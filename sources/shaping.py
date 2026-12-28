"""Shape with the system HarfBuzz library. Decode WOFF2 via fontTools."""
import ctypes as C, ctypes.util,io
from fontTools.ttLib import TTFont
hb=C.CDLL(ctypes.util.find_library('harfbuzz'))
V=C.c_void_p;I=C.c_int;U=C.c_uint;S=C.c_char_p
def call(name,ret,*args):
 f=getattr(hb,'hb_'+name);f.argtypes=args;f.restype=ret;return f
class Feature(C.Structure):_fields_=[('tag',U),('value',U),('start',U),('end',U)]
class Info(C.Structure):_fields_=[('gid',U),('mask',U),('cluster',U),('a',U),('b',U)]
class Position(C.Structure):_fields_=[('x',I),('y',I),('dx',I),('dy',I),('extra',U)]
blob=call('blob_create',V,S,U,I,V,V);face=call('face_create',V,V,U);font=call('font_create',V,V)
setfunc=call('ot_font_set_funcs',None,V);buf=call('buffer_create',V)
add=call('buffer_add_utf8',None,V,S,I,U,I);guess=call('buffer_guess_segment_properties',None,V)
feat=call('feature_from_string',I,S,I,C.POINTER(Feature));shape=call('shape',None,V,V,C.POINTER(Feature),U)
info=call('buffer_get_glyph_infos',C.POINTER(Info),V,C.POINTER(U))
pos=call('buffer_get_glyph_positions',C.POINTER(Position),V,C.POINTER(U))
free={n:call(n+'_destroy',None,V) for n in ('blob','face','font','buffer')}
class Font:
 def __init__(self,file):
  self.ft=TTFont(file);self.ft.flavor=None;f=io.BytesIO();self.ft.save(f)
  self.data=f.getvalue()
  b=blob(self.data,len(self.data),0,None,None);fa=face(b,0);self.obj=font(fa)
  setfunc(self.obj);free['face'](fa);free['blob'](b)
 def __del__(self):
  if getattr(self,'obj',None):free['font'](self.obj)
 def run(self,text,features=''):
  b=buf();add(b,text.encode(),-1,0,-1);guess(b)
  a=features.split();tags=(Feature*len(a))()
  for i,t in enumerate(a):assert feat(t.encode(),-1,C.byref(tags[i]))
  shape(self.obj,b,tags,len(tags));n=U();inf=info(b,C.byref(n));p=pos(b,C.byref(n))
  out=[(self.ft.getGlyphName(inf[j].gid),p[j].x,p[j].dx,p[j].dy,inf[j].cluster) for j in range(n.value)]
  free['buffer'](b);return out
 def names(self,s,features=''):return [r[0] for r in self.run(s,features)]
