import collections,math,time,json
import os,sys
here=os.path.dirname(os.path.abspath(__file__))
exec(open(here+'/starts.py').read().split("bad=0;tot=0")[0])
P=json.load(open(here+'/places.json'))
t0=time.time();G=48;a=P['allies'];st=(round(a[0]/G),round(a[1]/G));z=a[2]+40
while not hit((st[0]*G,st[1]*G,z-2)) and z>a[2]-200: z-=2
seen={st:z};q=collections.deque([st])
while q and time.time()-t0<50:
    c=q.popleft();z=seen[c]
    for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
        n=(c[0]+dx,c[1]+dy)
        if n in seen: continue
        x,y=n[0]*G,n[1]*G
        for up in (0,12,24,45):
            if not hit((x,y,z+up)) and not hit((x-dx*24,y-dy*24,z+up)): break
        else: continue
        h=z+up
        while h>z-300 and not hit((x,y,h-8)): h-=8
        if h<=z-300: continue
        seen[n]=h;q.append(n)
print('reached',len(seen),'finished' if not q else 'CUT SHORT',round(time.time()-t0),'s')
# Every place a player can walk to must have something drawn under it. python3 src/floors.py [other.bsp], 20 s.
# drawn triangles of the compiled map that face up
V=lump(10,'<3f2f2f3f4B') if False else None
o,n=L[10];size=44;dv=[struct.unpack_from('<3f',b,o+i*size) for i in range(n//size)]
io,inn=L[11];idx=struct.unpack_from('<%di'%(inn//4),b,io)
so,sn=L[13];cover=collections.defaultdict(list);skip=0
for i in range(sn//104):
    s=struct.unpack_from('<12i',b,so+i*104);shd,fog,typ,fv,nv,fi,ni=s[:7];name=sh[shd][0].split(b'\0')[0].decode()
    if typ==2 or 'hard' in name or 'soft' in name or 'turf' in name or sh[shd][1]&0x80: continue
    for k in range(fi,fi+ni,3):
        A,B_,C=[dv[fv+j] for j in idx[k:k+3]];ar=(B_[0]-A[0])*(C[1]-A[1])-(B_[1]-A[1])*(C[0]-A[0])
        if abs(ar)<1: continue
        for i_ in range(math.ceil(min(A[0],B_[0],C[0])/G),math.floor(max(A[0],B_[0],C[0])/G)+1):
            for j_ in range(math.ceil(min(A[1],B_[1],C[1])/G),math.floor(max(A[1],B_[1],C[1])/G)+1):
                if (i_,j_) not in seen: continue
                x,y=i_*G,j_*G;f=lambda p,q_:(q_[0]-p[0])*(y-p[1])-(q_[1]-p[1])*(x-p[0]);u,v,w=f(B_,C)/ar,f(C,A)/ar,f(A,B_)/ar
                if min(u,v,w)>=-.01: cover[i_,j_].append(u*A[2]+v*B_[2]+w*C[2])
bare=[c for c,h in seen.items() if not any(z<h+10 for z in cover[c])];print('bare spots',len(bare))
left=set(bare)
while left:
    c=left.pop();g=[c];k=[c]
    while k:
        x,y=k.pop()
        for d in ((1,0),(-1,0),(0,1),(0,-1)):
            n=(x+d[0],y+d[1])
            if n in left: left.remove(n);g.append(n);k.append(n)
    print(len(g),'spots, x',min(p[0] for p in g)*G,max(p[0] for p in g)*G,'y',min(p[1] for p in g)*G,max(p[1] for p in g)*G,'z',round(seen[g[0]]),[round(v) for v in cover[g[0]]][:5])
print(round(time.time()-t0),'s')
