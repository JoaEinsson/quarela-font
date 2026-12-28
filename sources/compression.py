import ctypes as C, ctypes.util, types, sys
import ctypes
I=C.c_int;P=C.c_void_p
# WOFF2 uses Python brotli when present or native libbrotli fallback.
try: import brotli
except ImportError:
    brotli=types.ModuleType('brotli'); brotli.MODE_FONT=2; brotli.MODE_TEXT=1
    enc=C.CDLL(ctypes.util.find_library('brotlienc')); dec=C.CDLL(ctypes.util.find_library('brotlidec'))
    maxsz=enc.BrotliEncoderMaxCompressedSize; maxsz.argtypes=[C.c_size_t]; maxsz.restype=C.c_size_t
    comp=enc.BrotliEncoderCompress; comp.argtypes=[I,I,I,C.c_size_t,P,C.POINTER(C.c_size_t),P]; comp.restype=I
    decomp=dec.BrotliDecoderDecompress; decomp.argtypes=[C.c_size_t,P,C.POINTER(C.c_size_t),P]; decomp.restype=I
    def compress(data,mode=0,**kwargs):
        n=C.c_size_t(maxsz(len(data))); b=C.create_string_buffer(n.value)
        assert comp(11,22,mode,len(data),data,C.byref(n),b)==1
        return b.raw[:n.value]
    def decompress(data):
        cap=max(1024,len(data)*10)
        while cap<100000000:
            b=C.create_string_buffer(cap); n=C.c_size_t(cap)
            if decomp(len(data),data,C.byref(n),b)==1:return b.raw[:n.value]
            cap*=2
        raise ValueError('Brotli decompression failed')
    brotli.compress=compress; brotli.decompress=decompress; sys.modules['brotli']=brotli
import fontTools.ttLib.woff2 as woff
woff.brotli=brotli; woff.haveBrotli=True
