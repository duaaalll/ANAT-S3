import trimesh, numpy as np
from PIL import Image, ImageDraw
from trimesh.ray.ray_pyembree import RayMeshIntersector
sc=trimesh.load('raw2.glb')
def basis(d,up):
    d=np.array(d,float); d/=np.linalg.norm(d); r=np.cross(d,up); r/=np.linalg.norm(r); u=np.cross(r,d); return d,r,u
def render(names,d,up,center,half,N=560,light=None,marks=(),out='/tmp/x.png',grid=True):
    ms=[sc.geometry[n] for n in names]; m=trimesh.util.concatenate(ms)
    d,r,u=basis(d,up); center=np.array(center)
    us=np.linspace(-half,half,N); X,Y=np.meshgrid(us,-us)
    o=center[None]+X.reshape(-1,1)*r+Y.reshape(-1,1)*u-d*0.5
    ri=RayMeshIntersector(m)
    loc,idx,tri=ri.intersects_location(o,np.repeat(d[None],len(o),0),multiple_hits=False)
    img=np.full((N*N,3),25.0)
    n=m.face_normals[tri]; L=np.array(light if light is not None else (u*0.75-d*0.45-r*0.35)); L/=np.linalg.norm(L)
    sh=np.clip(n@L,0,1)*0.8+0.2
    img[idx]=np.c_[sh*235,sh*222,sh*190]
    im=Image.fromarray(img.reshape(N,N,3).astype(np.uint8)); dr=ImageDraw.Draw(im)
    if grid:
        for g in range(0,N,40):
            dr.line([(g,0),(g,N)],fill=(60,90,130)); dr.line([(0,g),(N,g)],fill=(60,90,130))
            dr.text((g+2,2),str(g),fill=(120,200,255)); dr.text((2,g+2),str(g),fill=(120,200,255))
    for p,lab in marks:
        v=np.array(p)-center; px=(v@r+half)/(2*half)*N; py=(half-v@u)/(2*half)*N
        dr.ellipse([px-5,py-5,px+5,py+5],fill=(255,60,60)); dr.text((px+8,py-6),lab,fill=(255,120,120))
    im.save(out)
    def pix2ray(px,py):
        x=px/N*2*half-half; y=half-py/N*2*half
        return center+x*r+y*u-d*0.5, d
    return pix2ray
