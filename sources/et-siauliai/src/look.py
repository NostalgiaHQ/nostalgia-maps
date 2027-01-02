# The area turned so that the walk from the square to the sundial runs along one axis: where things lie, and how high.
import json,math
D=json.load(open('dem.json'));E=json.load(open('osm.json'))['elements'];la0,lo0=55.9325,23.3130
xy=lambda p:((p['lon']-lo0)*111320*math.cos(math.radians(la0)),(p['lat']-la0)*110574)
def H(x,y):
  i=min(max((x-D['x0'])/D['step'],0),D['nx']-1.001);j=min(max((y-D['y0'])/D['step'],0),D['ny']-1.001);a,b=i%1,j%1;i,j=int(i),int(j);h=D['h']
  return (h[j][i]*(1-a)+h[j][i+1]*a)*(1-b)+(h[j+1][i]*(1-a)+h[j+1][i+1]*a)*b
A=math.atan2(-196-64,759-242);c,s=math.cos(A),math.sin(A);O=(242,64)
uv=lambda x,y:((x-O[0])*c+(y-O[1])*s,-(x-O[0])*s+(y-O[1])*c)
back=lambda u,v:(O[0]+u*c-v*s,O[1]+u*s+v*c)
if __name__=='__main__':
  print('angle',round(math.degrees(A),1))
  print('heights, rows v from 130 to -130, columns u from -80 by 40');
  for v in range(130,-131,-26): print('%5d'%v,' '.join('%5.0f'%H(*back(u,v)) for u in range(-80,641,40)))
  for e in E:
    t=e.get('tags',{})
    if 'building' in t and 'geometry' in e:
      q=[uv(*xy(p)) for p in e['geometry'][:-1]];u=sum(p[0] for p in q)/len(q);v=sum(p[1] for p in q)/len(q)
      if -90<u<640 and abs(v)<130: print('B %d u %.0f..%.0f v %.0f..%.0f n%d %s %s %s'%(e['id'],min(p[0] for p in q),max(p[0] for p in q),min(p[1] for p in q),max(p[1] for p in q),len(q),t['building'],t.get('building:levels',''),t.get('name') or (t.get('addr:street','')+' '+t.get('addr:housenumber',''))))
