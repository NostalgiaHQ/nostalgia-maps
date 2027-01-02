# raw/<name> (conv.mjs) -> src/models/<name>.json + pictures: turned to z up, nose to +x, scaled to the map, wheels on the ground
import site,sys; sys.path.append(site.getusersitepackages())
import json,math,os,random,glob
here=os.path.dirname(os.path.abspath(__file__))
import numpy as np
from PIL import Image,ImageFilter,ImageChops,ImageDraw
S=os.environ['WORK']+'/'; OUT=here+'/../models/'   # WORK: the folder with raw/ (conv.mjs)
# name: length in units along the long side, quarter turns so that the nose points to +x, picture size, pieces to leave out
M=dict(vaz2101=(166,0,512),zaz=(156,0,512),volga=(190,0,512),moskvich=(164,0,512),vaz2199=(168,0,512),euro80=(162,0,512),uaz=(176,0,512),raf=(196,0,256),paz=(300,0,256),wreckbus=(452,0,512),kiosk90=(150,0,256),kioskrust=(140,0,512),kioskgreen=(110,0,512),mast=(0,0,256),shelter=(176,0,256),burnt_vaz2101=(166,0,256),burnt_zaz=(156,0,256),burnt_vaz2199=(168,0,256),burnt_raf=(196,0,256))
TURN=json.load(open(S+'work/turn.json')) if os.path.exists(S+'work/turn.json') else {}
def worn(c,n=256,seed=1):
    R=np.random.default_rng(seed); a=np.zeros((n,n)); 
    for k in (4,8,16,32,64): a+=np.asarray(Image.fromarray((R.random((k,k))*255).astype('uint8')).resize((n,n),Image.BICUBIC),float)/255/5
    g=np.clip((a-.5)*.7,-.14,.14)[...,None]; im=np.array(c,float)[None,None]*(1+g); rust=np.clip((a-.69)*9,0,.8)[...,None]; im=im*(1-rust*.75)+np.array((104,62,38))*rust*.75; return Image.fromarray(np.clip(im,0,255).astype('uint8'))
def burn(f):
    im=np.asarray(Image.open(f).convert('RGB'),float); h,w=im.shape[:2]; R=np.random.default_rng(len(f)); a=np.zeros((h,w))
    for k in (5,11,23,47,95): a+=np.asarray(Image.fromarray((R.random((k,k))*255).astype('uint8')).resize((w,h),Image.BICUBIC),float)/255/5
    a=((a-a.min())/np.ptp(a))[...,None]; g=im.mean(2,keepdims=True); rust=np.array((132,74,44))*(.45+g/255*.8); ash=np.array((58,54,50))*(.5+g/255); t=np.clip((a-.38)*3.2,0,1); out=rust*t+ash*(1-t); out=out*.88+im*.12; Image.fromarray(out.clip(0,255).astype('uint8')).save(f,quality=88)
srgb=lambda c:tuple(int(255*(max(0,min(1,v))**(1/2.2))) for v in c[:3])
def go(n):
    L,_,size=M[n]; P=json.load(open(S+'raw/'+n+'/mesh.json')); allp=np.concatenate([np.array(p['pos']).reshape(-1,3) for p in P]); conv=lambda a:np.stack([a[:,0],-a[:,2],a[:,1]],1); A=conv(allp); lo,hi=A.min(0),A.max(0); d=hi-lo
    q=TURN.get(n,0)+(1 if d[1]>d[0] and L else 0); r=q*math.pi/2; rot=np.array([[math.cos(r),-math.sin(r),0],[math.sin(r),math.cos(r),0],[0,0,1]]); k=L/max(d[0],d[1]) if L else 700/d[2]; c=(lo+hi)/2; c[2]=lo[2]; mats={}; info=[]
    for i,p in enumerate(P):
        X=((conv(np.array(p['pos']).reshape(-1,3))-c)*k)@rot.T; I=np.array(p['idx']).reshape(-1,3); N=conv(np.array(p['nor']).reshape(-1,3))@rot.T if p['nor'] else None; fn=np.cross(X[I[:,1]]-X[I[:,0]],X[I[:,2]]-X[I[:,0]]); ok=(np.linalg.norm(fn,axis=1)>1e-6)&~((n=='uaz')&(X[I][:,:,2].max(1)<1.5)&(np.linalg.norm(fn,axis=1)>2000)); I,fn=I[ok],fn[ok]
        if N is None: N=np.zeros_like(X); [np.add.at(N,I[:,j],fn) for j in range(3)]
        N=N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9); flip=(fn*N[I].mean(1)).sum(1)<0; I[flip]=I[flip][:,::-1]
        glass=p['alpha']=='BLEND' and (len(P)>1); U=np.array(p['uv']).reshape(-1,2)*[1,-1]+[0,1] if p['uv'] and p['image']>=0 else None
        if glass: mat='charred' if n[:5]=='burnt' else 'seeglass' if n=='shelter' else 'glass'
        elif p['image']>=0:
            mat='x_%s%d'%(n,p['image']); f=glob.glob(S+'raw/%s/img%d.*'%(n,p['image']))[0]; im=Image.open(f); a=im.convert('RGBA').getchannel('A'); rgb=im.convert('RGB'); col=p['colour'] or [1,1,1,1]
            if min(col[:3])<.98: rgb=Image.fromarray((np.asarray(rgb)*np.array([v**(1/2.2) for v in col[:3]])).clip(0,255).astype('uint8'))
            holes=p['alpha']=='MASK' and np.mean(np.asarray(a)<128)>.01; s=[min(size,2**round(math.log2(v))) for v in im.size]; rgb=rgb.resize(s,Image.LANCZOS)
            if holes: rgb.putalpha(a.resize(s)); rgb.save(OUT+mat+'.tga')
            else: rgb.save(OUT+mat+'.jpg',quality=88)
        else:
            col=srgb(p['colour'] or [1,1,1]); mat='x_%s_c%d'%(n,i); worn(col,128,i).save(OUT+mat+'.jpg',quality=88); ax=np.abs(N).argmax(1)
        if U is None or glass:   # one corner for each face, laid on from the side the face looks to
            X,N=X[I].reshape(-1,3),N[I].reshape(-1,3); fn=np.repeat(np.abs(np.cross(X[1::3]-X[::3],X[2::3]-X[::3])),3,0); k_=fn.argmax(1); U=np.where((k_==0)[:,None],X[:,[1,2]],np.where((k_==1)[:,None],X[:,[0,2]],X[:,[0,1]]))/110; I=np.arange(len(X)).reshape(-1,3)
        info.append((mat,len(I),p['mat'][:14],p['alpha'],None if p['image']>=0 else [round(v,2) for v in p['colour'] or []]))
        mats.setdefault(mat,[]).append(dict(pos=X.round(2).tolist(),nor=N.round(3).tolist(),uv=U.round(4).tolist(),idx=I.tolist()))
    if n[:5]=='burnt':
        for m in mats:
            f=OUT+m+'.jpg'
            if m[:2]=='x_' and os.path.exists(f): burn(f)
    json.dump(mats,open(OUT+n+'.json','w')); Y=(A-c)*k@rot.T; print(n,'size',[round(float(v)) for v in Y.max(0)-Y.min(0)],info); return n
def draw(n,az=35,el=14,W=430,H=300):
    mats=json.load(open(OUT+n+'.json')); a,e=math.radians(az),math.radians(el); f=np.array([-math.cos(a)*math.cos(e),-math.sin(a)*math.cos(e),-math.sin(e)]); r=np.array([-math.sin(a),math.cos(a),0]); u=np.cross(r,f); Z=np.full((H,W),1e9); im=np.full((H,W,3),(150,160,170),float); X0=np.concatenate([np.array(p['pos']) for L in mats.values() for p in L]); mid=(X0.min(0)+X0.max(0))/2; q=(X0-mid); s=min(W/np.ptp(q@r),H/np.ptp(q@u))*.92
    for m,L in mats.items():
        t=None
        for e_ in('.jpg','.tga'):
            if os.path.exists(OUT+m+e_): t=np.asarray(Image.open(OUT+m+e_).convert('RGB'),float)
        for p in L:
            X=np.array(p['pos'])-mid; Nn=np.array(p['nor']); U=np.array(p['uv']); x=W/2+(X@r)*s; y=H/2-(X@u)*s; z=X@f
            for I in p['idx']:
                xs,ys=x[I],y[I]; det=(xs[1]-xs[0])*(ys[2]-ys[0])-(xs[2]-xs[0])*(ys[1]-ys[0])
                if det>=0: continue
                x0,x1,y0,y1=max(0,int(xs.min())),min(W-1,int(xs.max())+1),max(0,int(ys.min())),min(H-1,int(ys.max())+1)
                if x1<x0 or y1<y0: continue
                gx,gy=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1)); b=((gx-xs[0])*(ys[2]-ys[0])-(xs[2]-xs[0])*(gy-ys[0]))/det; c=((xs[1]-xs[0])*(gy-ys[0])-(gx-xs[0])*(ys[1]-ys[0]))/det; o=(b>=-.01)&(c>=-.01)&(b+c<=1.01)
                if not o.any(): continue
                zz=z[I[0]]+b*(z[I[1]]-z[I[0]])+c*(z[I[2]]-z[I[0]]); o&=zz<Z[y0:y1+1,x0:x1+1]
                n_=(Nn[I[0]]+Nn[I[1]]+Nn[I[2]])/3; l=.45+.6*max(0,float(n_@np.array((.45,.35,.8)))); uv=[U[I[0]][j]+b*(U[I[1]][j]-U[I[0]][j])+c*(U[I[2]][j]-U[I[0]][j]) for j in(0,1)]
                C=np.full(gx.shape+(3,),45.) if t is None else t[((1-uv[1])%1*t.shape[0]).astype(int)%t.shape[0],(uv[0]%1*t.shape[1]).astype(int)%t.shape[1]]
                im[y0:y1+1,x0:x1+1][o]=(C*l).clip(0,255)[o]; Z[y0:y1+1,x0:x1+1][o]=zz[o]
    return Image.fromarray(im.astype('uint8'))
def both(n): go(n); return n,draw(n,35),draw(n,215)
if __name__=='__main__':
    from multiprocessing import Pool
    names=sys.argv[1:] or list(M)
    with Pool(4) as p: R=p.map(both,names,1)
    c=4; im=Image.new('RGB',(c*430,-(-len(R)*2//c)*300)); d=ImageDraw.Draw(im)
    for i,(n,a,b) in enumerate(R):
        for j,t in enumerate((a,b)): k=i*2+j; im.paste(t,(k%c*430,k//c*300)); d.text((k%c*430+5,k//c*300+5),n+(' nose?' if j==0 else ' back'),fill='yellow')
    im.save(S+'models.jpg',quality=86)
