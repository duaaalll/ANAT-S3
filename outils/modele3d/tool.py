import trimesh, numpy as np, json, sys, os
from PIL import Image, ImageDraw
from trimesh.ray.ray_pyembree import RayMeshIntersector
sc=trimesh.load('/home/claude/m3d/raw2.glb')
N=420
DIRS={'ant':([0,0,-1],[0,1,0]),'post':([0,0,1],[0,1,0]),'latd':([1,0,0],[0,1,0]),'latg':([-1,0,0],[0,1,0]),
 'inf':([0,1,0],[0,0,1]),'sup':([0,-1,0],[0,0,1]),'med':([-1,0,0],[0,1,0])}
def basis(d,up):
    d=np.array(d,float); d/=np.linalg.norm(d); r=np.cross(d,up); r/=np.linalg.norm(r); u=np.cross(r,d); return d,r,u
def mesh(names): return trimesh.util.concatenate([sc.geometry[n] for n in names.split('+')])
def view_params(names,d,up,center=None,half=None,pad=1.08):
    m=mesh(names); d,r,u=basis(d,up)
    if center is None: center=m.bounds.mean(0)
    center=np.array(center,float)
    if half is None:
        P=m.vertices-center; half=max(np.abs(P@r).max(),np.abs(P@u).max())*pad
    return dict(names=names,d=d.tolist(),r=r.tolist(),u=u.tolist(),c=center.tolist(),half=float(half))
def render(vp,light=None,marks=(),grid=True,occl=True):
    m=mesh(vp['names']); d,r,u,c,half=[np.array(vp[k]) for k in ('d','r','u','c')]+[vp['half']]
    us=np.linspace(-half,half,N); X,Y=np.meshgrid(us,-us)
    o=c[None]+X.reshape(-1,1)*r+Y.reshape(-1,1)*u-d*0.6
    ri=RayMeshIntersector(m)
    loc,idx,tri=ri.intersects_location(o,np.repeat(d[None],len(o),0),multiple_hits=False)
    img=np.full((N*N,3),25.0)
    n=m.face_normals[tri]
    L=np.array(light if light is not None else (u*0.7-d*0.5-r*0.4)); L/=np.linalg.norm(L)
    sh=np.clip(n@L,0,1)*0.8+0.2
    img[idx]=np.c_[sh*235,sh*222,sh*190]
    im=Image.fromarray(img.reshape(N,N,3).astype(np.uint8)); dr=ImageDraw.Draw(im)
    if grid:
        for g in range(0,N,42):
            dr.line([(g,0),(g,N)],fill=(55,85,125)); dr.line([(0,g),(N,g)],fill=(55,85,125))
            dr.text((g+2,1),str(g),fill=(120,200,255)); dr.text((1,g+2),str(g),fill=(120,200,255))
    for p,lab in marks:
        p=np.array(p); v=p-c; px=(v@r+half)/(2*half)*N; py=(half-v@u)/(2*half)*N
        vis=True
        if occl:
            hits=ri.intersects_any([p-d*0.0012],[-d])
            vis=not hits[0]
        col=(255,60,60) if vis else (90,90,255)
        dr.ellipse([px-4,py-4,px+4,py+4],fill=col); dr.text((px+6,py-6),lab,fill=col)
    return im
def pick(vp,px,py):
    m=mesh(vp['names']); ri=RayMeshIntersector(m)
    d,r,u,c,half=[np.array(vp[k]) for k in ('d','r','u','c')]+[vp['half']]
    for rad in range(0,24,2):
        for dx,dy in [(0,0),(rad,0),(-rad,0),(0,rad),(0,-rad)]:
            x=(px+dx)/N*2*half-half; y=half-(py+dy)/N*2*half
            o=c+x*r+y*u-d*0.6
            loc,idx,tri=ri.intersects_location([o],[d],multiple_hits=True)
            if len(loc):
                k=np.argmin(np.linalg.norm(loc-o,axis=1)); return loc[k].tolist(),m.face_normals[tri[k]].tolist()
    raise Exception(f'miss {px} {py}')
def sheet(vps,out,marks=(),grid=True,cols=2,lights=None):
    ims=[render(v,marks=marks,grid=grid,light=(lights or {}).get(i)) for i,v in enumerate(vps)]
    rows=(len(ims)+cols-1)//cols
    o=Image.new('RGB',(cols*N+(cols-1)*8,rows*N+(rows-1)*8),'white')
    for i,im in enumerate(ims): o.paste(im,((i%cols)*(N+8),(i//cols)*(N+8)))
    o.save(out)
