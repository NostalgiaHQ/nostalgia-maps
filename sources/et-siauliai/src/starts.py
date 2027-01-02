import struct,re,sys,os,math,collections
E=os.path.join(os.path.dirname(os.path.abspath(__file__ if os.path.exists(__file__) else '.')),'../game/etmain/maps/')
b=open(sys.argv[1] if len(sys.argv)>1 else E+'siauliai.bsp','rb').read()
L=[struct.unpack_from('<ii',b,8+i*8) for i in range(17)]
def lump(i,f):
    o,n=L[i];return list(struct.iter_unpack(f,b[o:o+n]))
ents=b[L[0][0]:L[0][0]+L[0][1]].decode('latin1')
sh=lump(1,'<64sii');pl=lump(2,'<4f');models=lump(7,'<6f4i');br=lump(8,'<iii');sd=lump(9,'<ii')
SOLID=1|0x10000|0x2000000
first,n=models[0][8],models[0][9]
B=[]
for fs,ns,s in br[first:first+n]:
    if not sh[s][2]&SOLID: continue
    P=[pl[sd[fs+i][0]] for i in range(ns)]
    B.append((P,sh[s][0].split(b'\0')[0].decode(),sh[s][2]))
print(len(B),'solid blocks',n,'in all')
mins,maxs=(-18,-18,-24),(18,18,48)
# quick boxes: first six sides are axial
def box(P):
    lo=[-1e9]*3;hi=[1e9]*3
    for x,y,z,d in P:
        for k,v in enumerate((x,y,z)):
            if v>.9999999: hi[k]=min(hi[k],d)
            if v<-.9999999: lo[k]=max(lo[k],-d)
    return lo,hi
X=[box(P) for P,_,_ in B]
cell=collections.defaultdict(list)
for i,(lo,hi) in enumerate(X):
    for cx in range(int(max(lo[0],-2e4)//256),int(min(hi[0],2e4)//256)+1):
        for cy in range(int(max(lo[1],-2e4)//256),int(min(hi[1],2e4)//256)+1): cell[cx,cy].append(i)
def hit(o):
    r=set()
    for cx in {int((o[0]-18)//256),int((o[0]+18)//256)}:
        for cy in {int((o[1]-18)//256),int((o[1]+18)//256)}:
            for i in cell[cx,cy]:
                if all(x*(o[0]+(mins[0] if x>0 else maxs[0]))+y*(o[1]+(mins[1] if y>0 else maxs[1]))+z*(o[2]+(mins[2] if z>0 else maxs[2]))<d-.03 for x,y,z,d in B[i][0]): r.add(B[i][1])
    return r
bad=0;tot=0;drops=[]
for e in re.findall(r'\{([^}]*)\}',ents):
    d=dict(re.findall(r'"([^"]*)" "([^"]*)"',e))
    if not re.match('team_CTF_(red|blue)spawn',d.get('classname','')): continue
    tot+=1;o=tuple(float(v) for v in d['origin'].split());h=hit((o[0],o[1],o[2]+9)) or hit(o)
    z=o[2]
    while not h and z>o[2]-200 and not hit((o[0],o[1],z-2)): z-=2
    drops.append(o[2]-z)
    # can he step off: eight ways, 64 units, step 18
    free=sum(not hit((o[0]+64*math.cos(a*.785),o[1]+64*math.sin(a*.785),z+18)) for a in range(8))
    if h or o[2]-z>40 or free<4: bad+=1;print(d['classname'],d.get('targetname'),o,'in',h,'falls',o[2]-z,'free ways',free)
print(tot,'starts',bad,'bad; falls',min(drops),max(drops))
