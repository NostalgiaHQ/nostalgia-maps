import json,gzip,urllib.request,os
from concurrent.futures import ThreadPoolExecutor
A=json.load(open('found.json')); O=json.load(gzip.open('../objaverse/object-paths.json.gz')); D='../glb'; os.makedirs(D,exist_ok=True)
N=dict(vaz2101='95d34f63',zaz='74cc5d3c',volga='8492f930',moskvich='34d6c2c3',vaz2199='a2053323',euro80='af108d47',uaz='4f45aa2e',raf='fa7d0061',paz='f895bb31',wreckbus='fdf39ca8',kiosk90='a04e69a8',kioskgrim='43ed53ea',kioskrust='882bfc1b',kioskgreen='14e69be7',mast='b179114c',masttall='4b3c733d',shelter='ac13a4ba')
def info(u): return json.load(urllib.request.urlopen(urllib.request.Request('https://api.sketchfab.com/v3/models/'+u,headers={'User-Agent':'model-search/1.0'}),timeout=40))
def go(t):
    n,p=t; u=next(k for k in A if k.startswith(p)); i=info(u); f=D+'/'+n+'.glb'
    if not os.path.exists(f): open(f,'wb').write(urllib.request.urlopen(urllib.request.Request('https://huggingface.co/datasets/allenai/objaverse/resolve/main/'+O[u],headers={'User-Agent':'model-search/1.0'}),timeout=400).read())
    return n,dict(uid=u,title=i['name'],author=i['user']['displayName'],profile=i['user']['profileUrl'],url=i['viewerUrl'],licence=i['license']['label'],licence_url=i['license'].get('url'),tags=[t['name'] for t in i['tags']],text=i.get('description','')[:400],bytes=os.path.getsize(f))
with ThreadPoolExecutor(4) as x: R=dict(x.map(go,N.items()))
json.dump(R,open('sources.json','w'),indent=1)
for n,r in R.items(): print(n,'|',r['title'],'|',r['author'],'|',r['licence'],'|',r['bytes']//1000,'kB |',r['text'][:230].replace('\n',' '))
