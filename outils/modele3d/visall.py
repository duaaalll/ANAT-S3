import trimesh, numpy as np, json
from trimesh.ray.ray_pyembree import RayMeshIntersector
sc=trimesh.load('raw2.glb')
ico=trimesh.creation.icosphere(subdivisions=3).vertices; ico/=np.linalg.norm(ico,axis=1,keepdims=True)
A=json.load(open('lm_final.json'))
SHORT={'Arcade orbitaire (bord supra-orbitaire)':'Arcade orbitaire','Ligne temporale (crête latérale)':'Ligne temporale',
 'Gouttière du sinus sagittal supérieur':'Gouttière du sinus sagittal sup.','Bord pariétal (supérieur)':'Bord pariétal','Bord sphénoïdal (postérieur)':'Bord sphénoïdal',
 'Face médiale (empreinte du ptérygoïdien médial)':'Empreinte du ptérygoïdien médial','Face latérale (empreinte massétérine)':'Empreinte massétérine',
 'Épines mentonnières (tubercules géniens)':'Épines mentonnières','Cornet inférieur : face latérale (méat inférieur)':'Cornet inf. : face latérale',
 'Cornet inférieur : face médiale':'Cornet inf. : face médiale','Cornet inférieur : tête (antérieure)':'Cornet inf. : tête','Cornet inférieur : queue (postérieure)':'Cornet inf. : queue',
 'Os nasal : bord médial (internasal)':'Os nasal : bord médial','Hiatus maxillaire (ouverture du sinus)':'Hiatus maxillaire','Face orbitaire (plancher de l’orbite)':'Face orbitaire (plancher)',
 'Lame latérale (processus ptérygoïde)':'Lame latérale du ptérygoïde','Lame médiale (processus ptérygoïde)':'Lame médiale du ptérygoïde',
 'Sillons de l’artère méningée moyenne':'Sillons de l’a. méningée moyenne','Canal condylaire (trou condylien postérieur)':'Canal condylaire','Face infra-temporale (grande aile)':'Face infra-temporale (grande aile)','Partie tympanique (os tympanal)':'Partie tympanique','Processus zygomatique (pyramidal)':'Processus zygomatique'}
KEEPN={'Orifice du sinus sphénoïdal','Échancrure ethmoïdale','Fosse ptérygoïde','Foramen magnum','Dos de la selle'}
out={}; meshes={}
for bone,L in A.items():
    res=[]
    for name,v in L.items():
        M=v.get('mesh',bone); 
        if M not in meshes: meshes[M]=(sc.geometry[M],RayMeshIntersector(sc.geometry[M]))
        m,ri=meshes[M]; p=np.array(v['p'],float)
        if name in KEEPN: n=np.array(v['n'],float)
        else:
            sel=np.linalg.norm(m.triangles_center-p,axis=1)<0.003
            n=(m.face_normals[sel]*m.area_faces[sel,None]).sum(0) if sel.any() else np.array(v['n'],float)
        if name=='Foramen rond': n=np.array([-0.25,-0.1,1.0]); p=p+np.array([0,0,0.0025])
        if name=='Foramen cæcum': n=np.array([0,0.6,-0.8]); p=p+np.array([0,0.0012,-0.0008])
        tip=name not in ('Processus clinoïde moyen','Processus vaginal') and name.split(' ')[0] in ('Processus','Sommet','Condyle','Épine','Épines','Angle','Crista','Hamulus','Tubercule','Protubérance','Bord','Ailes') or name.startswith('Cornet inférieur : tête') or name.startswith('Cornet inférieur : queue') or name.startswith('Os nasal : bord')
        if tip and name not in KEEPN:
            loc=m.vertices[np.linalg.norm(m.vertices-p,axis=1)<0.008]
            t=p-loc.mean(0)
            if np.linalg.norm(t)>1e-4: n=t
        n/=np.linalg.norm(n)
        o=np.repeat((p+n*(0.0010 if tip else 0.0008))[None],len(ico),0)
        vis=(~ri.intersects_any(o,ico))&(ico@n>(-1.01 if tip else 0.05))
        bits=''.join('1' if x else '0' for x in vis); hexs=hex(int(bits[::-1],2))[2:] if vis.any() else '0'
        if vis.sum()<8: print('LOW VIS',bone,name,vis.sum())
        res.append([SHORT.get(name,name),[round(float(x),5) for x in p],[round(float(x),3) for x in n],v['f'],hexs])
    out[bone]=res
json.dump(out,open('reps_all.json','w'),ensure_ascii=False)
print({k:len(v) for k,v in out.items()}, sum(len(v) for v in out.values()))
