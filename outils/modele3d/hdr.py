import numpy as np
W,H=256,128
u=(np.arange(W)+.5)/W; v=(np.arange(H)+.5)/H
phi=(u-0.5)*2*np.pi          # azimuth, 0 = toward -Z? we'll treat 0 as front (+Z)
th=(0.5-v)*np.pi             # elevation
P,T=np.meshgrid(phi,th)
d=np.stack([np.cos(T)*np.sin(P),np.sin(T),np.cos(T)*np.cos(P)],-1)
def spot(az,el,sharp,inten):
    a=np.radians(az); e=np.radians(el)
    L=np.array([np.cos(e)*np.sin(a),np.sin(e),np.cos(e)*np.cos(a)])
    c=np.clip(d@L,0,1); return inten*c**sharp
img=0.18+0.10*np.clip(d[...,1],0,1)                    # sky ambient
img=img[...,None]*np.array([1,1,1.04])
img=img+spot(-35,40,60,14)[...,None]*np.array([1,.97,.92])   # key, front-left-top
img=img+spot(60,15,20,2.2)[...,None]*np.array([.9,.95,1])    # fill right
img=img+spot(170,30,30,3.5)[...,None]                         # rim back
img=img*np.where(d[...,1:2]<0,0.55,1)                         # darker ground
def write_hdr(fn,im):
    h,w,_=im.shape; m=np.max(im,axis=2); e=np.ceil(np.log2(np.maximum(m,1e-32))); e=np.where(m<1e-32,-128,e)
    sc=np.where(m<1e-32,0,256.0/np.power(2.0,e))
    rgbe=np.zeros((h,w,4),np.uint8); rgbe[...,:3]=np.clip(im*sc[...,None],0,255).astype(np.uint8); rgbe[...,3]=np.clip(e+128,0,255).astype(np.uint8)
    with open(fn,'wb') as f:
        f.write(b'#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n'+f'-Y {h} +X {w}\n'.encode()); f.write(rgbe.tobytes())
write_hdr('studio.hdr',img.astype(np.float32))
