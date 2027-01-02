# Real ground heights (open "terrain tiles" on AWS) for the area, as metres on a grid in our local metre coordinates.
import io,json,math,site,sys,urllib.request
sys.path.append(site.getusersitepackages())
from PIL import Image
la0,lo0,Z=55.9325,23.3130,15
tiles={}
def px(la,lo):
  n=2**Z*256; return ((lo+180)/360*n,(1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n)
def at(ix,iy):
  k=(ix//256,iy//256)
  if k not in tiles:
    u='https://s3.amazonaws.com/elevation-tiles-prod/terrarium/%d/%d/%d.png'%(Z,*k)
    tiles[k]=Image.open(io.BytesIO(urllib.request.urlopen(u,timeout=20).read())).convert('RGB')
  r,g,b=tiles[k].getpixel((ix%256,iy%256)); return r*256+g+b/256-32768
def h(x,y):
  la=la0+y/110574; lo=lo0+x/(111320*math.cos(math.radians(la0))); fx,fy=px(la,lo); i,j=math.floor(fx-.5),math.floor(fy-.5); a,b=fx-.5-i,fy-.5-j
  return (at(i,j)*(1-a)+at(i+1,j)*a)*(1-b)+(at(i,j+1)*(1-a)+at(i+1,j+1)*a)*b
x0,y0,st,nx,ny=100,-400,10,91,66
json.dump(dict(x0=x0,y0=y0,step=st,nx=nx,ny=ny,h=[[round(h(x0+i*st,y0+j*st),2) for i in range(nx)] for j in range(ny)]),open(sys.argv[1],'w'))
print('tiles',len(tiles))
for n,p in dict(square=(242,64),fountain=(222,50),cathedral=(435,24),steps_top=(480,-53),steps_foot=(543,-84),ezero=(659,-138),sundial=(759,-196)).items(): print(n,round(h(*p),1))
