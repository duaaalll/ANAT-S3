import sys,json; sys.path.insert(0,'/home/claude/m3d')
from tool import *
DB='/home/claude/m3d/lm_all.json'
def loadall():
    try: return json.load(open(DB))
    except: return {}
def saveall(A): json.dump(A,open(DB,'w'),ensure_ascii=False,indent=0)
def P(vp,px,py,name,f,A,bone,nrm=None):
    p,n=pick(vp,px,py)
    A.setdefault(bone,{})[name]={'p':[round(x,5) for x in p],'n':[round(x,3) for x in (nrm or n)],'f':f,'mesh':vp['names']}
