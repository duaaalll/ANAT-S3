import trimesh, numpy as np, json, struct, sys, time
from trimesh.ray.ray_pyembree import RayMeshIntersector
D='/home/claude/kevin-mattheus-moerman/bodyparts3d/assets/BodyParts3D_data/stl/'
B={'frontal':'FMA52734','occipital':'FMA52735','sphenoide':'FMA52736','ethmoide':'FMA52740','mandibule':'FMA52748',
 'parietal_d':'FMA52788','parietal_g':'FMA52789','temporal_d':'FMA52738','temporal_g':'FMA52739',
 'maxillaire_d':'FMA53649','maxillaire_g':'FMA53650','zygomatique_d':'FMA52892','zygomatique_g':'FMA52893',
 'palatin_d':'FMA53655','palatin_g':'FMA53656','lacrymal_d':'FMA53645','lacrymal_g':'FMA53646',
 'nasal_d':'FMA53647','nasal_g':'FMA53648','cornet_inf_d':'FMA54737','cornet_inf_g':'FMA54738','vomer':'FMA9710'}
SUB=int(sys.argv[1]) if len(sys.argv)>1 else 1
TARGET=float(sys.argv[2]) if len(sys.argv)>2 else 2.0   # faces factor vs original
rng=np.random.default_rng(0)
def hemi(n,k):
    # k cosine-weighted directions around normals n (N,3) -> (N,k,3)
    u=rng.random((len(n),k)); v=rng.random((len(n),k))
    r=np.sqrt(u); th=2*np.pi*v
    x=r*np.cos(th); y=r*np.sin(th); z=np.sqrt(1-u)
    a=np.where(np.abs(n[:,0:1])<0.9,np.array([[1,0,0]]),np.array([[0,1,0]]))
    t=np.cross(n,a); t/=np.linalg.norm(t,axis=1,keepdims=True); b=np.cross(n,t)
    return x[...,None]*t[:,None]+y[...,None]*b[:,None]+z[...,None]*n[:,None]
def noise3(p,scale):
    # cheap smooth value noise: sum of sines
    s=np.zeros(len(p))
    for f,w in [(1,1),(2.3,.5),(5.1,.25)]:
        k=rng.normal(size=3)*scale*f; ph=rng.random()*6.28
        s+=w*np.sin(p@k+ph)
    return s/1.75
meshes={}
allv=[]
for k,f in B.items():
    m=trimesh.load(D+f+'.stl'); v=m.vertices; m.vertices=np.c_[v[:,0],v[:,2],-v[:,1]]
    meshes[k]=m; allv.append(m.vertices)
allv=np.vstack(allv); c=(allv.min(0)+allv.max(0))/2
info={}; out=trimesh.Scene()
t0=time.time()
import os
for k,m in meshes.items():
    m.vertices=(m.vertices-c)   # mm
    if os.path.exists(f'/home/claude/m3d/override_{k}.npz'):
        o=np.load(f'/home/claude/m3d/override_{k}.npz'); m=trimesh.Trimesh(o['v']*1000.0,o['f'],process=True); print('override',k,len(m.faces))
    nf0=len(m.faces)
    for _ in range(SUB):
        v,f=trimesh.remesh.subdivide_loop(m.vertices,m.faces,iterations=1); m=trimesh.Trimesh(v,f,process=True)
    trimesh.smoothing.filter_taubin(m,lamb=0.5,nu=-0.53,iterations=6)
    tgt=int(nf0*TARGET)
    if len(m.faces)>tgt:
        import fast_simplification
        v,f=fast_simplification.simplify(m.vertices.astype(np.float32),m.faces.astype(np.int32),target_count=tgt)
        m=trimesh.Trimesh(v,f,process=True)
    m.fix_normals()
    n=m.vertex_normals; p=m.vertices+n*0.05
    K=48; d=hemi(n,K).reshape(-1,3); o=np.repeat(p,K,axis=0)
    ri=RayMeshIntersector(m)
    locs,idx,_=ri.intersects_location(o,d,multiple_hits=False)
    dist=np.full(len(o),np.inf); dist[idx]=np.linalg.norm(locs-o[idx],axis=1)
    occ=(np.exp(-dist/6.0)).reshape(-1,K).mean(1)   # distance-weighted occlusion, 6 mm falloff
    ao=1-occ
    # smooth AO over neighbours
    A=m.vertex_adjacency_graph
    import scipy.sparse as sp
    L=trimesh.smoothing.laplacian_calculation(m,equal_weight=True)
    for _ in range(3): ao=0.5*ao+0.5*(L@ao)
    # cavity (fine detail): displacement from neighbour mean along normal
    lap=(L@m.vertices)-m.vertices; cav=np.einsum('ij,ij->i',lap,n)   # >0 concave
    cav=np.clip(cav/ (np.percentile(np.abs(cav),95)+1e-9),-1,1)
    nz=noise3(m.vertices,1/9.0)
    sh=np.clip(0.30+0.70*ao**1.3 -0.10*cav,0.18,1.0)*(1+0.05*nz)
    base=np.array([0.97,0.94,0.87]); dark=np.array([0.62,0.50,0.38])
    col=(sh[:,None]*base+(1-sh[:,None])*dark*0.55)
    col=np.clip(col,0,1)
    m.visual=trimesh.visual.ColorVisuals(m,vertex_colors=(np.c_[col,np.ones(len(col))]*255).astype(np.uint8))
    m.vertices=m.vertices/1000.0
    out.add_geometry(m,node_name=k,geom_name=k)
    lo,hi=m.bounds; cc=(lo+hi)/2; info[k]=[round(float(x),4) for x in cc]+[round(float(np.linalg.norm(hi-lo)/2),4)]
    print(k,nf0,len(m.faces),round(time.time()-t0,1),flush=True)
lo,hi=out.bounds; info['_crane']=[round(float(x),4) for x in (lo+hi)/2]+[round(float(np.linalg.norm(hi-lo)/2),4)]
g=trimesh.exchange.gltf.export_glb(out,include_normals=True)
# rewrite materials: one named material per mesh
jl=struct.unpack('<I',g[12:16])[0]; j=json.loads(g[20:20+jl]); rest=g[20+jl:]
j['materials']=[]
for i,me in enumerate(j['meshes']):
    j['materials'].append({'name':me['name'],'pbrMetallicRoughness':{'baseColorFactor':[1,1,1,1],'metallicFactor':0.0,'roughnessFactor':0.72},'doubleSided':True})
    for pr in me['primitives']: pr['material']=i
js=json.dumps(j,separators=(',',':')).encode(); js+=b' '*((4-len(js)%4)%4)
body=struct.pack('<I',len(js))+b'JSON'+js+rest
open('raw2.glb','wb').write(b'glTF'+struct.pack('<II',2,12+len(body))+body)
json.dump(info,open('info2.json','w'))
