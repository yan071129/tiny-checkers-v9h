import os,json;import urllib.request
def send(p,o):return json.loads(urllib.request.urlopen(urllib.request.Request(os.environ["MAKEFUN_ENV_URL"].rstrip("/")+p,json.dumps(o).encode(),{"Content-Type":"application/json"}),timeout=9).read())
def idxof(x,y):return y*4+x//2 if 0<=x<8 and 0<=y<8 and (x+y)%2==0 else -1
XY=[(2*(i%4)+(i//4)%2,i//4) for i in range(32)]
NB=[tuple((idxof(x+a,y+b),idxof(x+2*a,y+2*b)) for a,b in ((1,1),(-1,1),(1,-1),(-1,-1))) for x,y in XY]
CT=[(4-(abs(2*x-7)+abs(2*y-7))//4)*2 for x,y in XY]
MN=[100+2*y+c+7*(y<1) for (x,y),c in zip(XY,CT)]
KN=[165+c for c in CT]
def caps(bd,sd):
 out=[];kg="BW"[sd=="w"]
 def jump(pos,path,pc,st):
  moved=False
  ds=NB[pos] if pc=="B" or pc=="W" else NB[pos][:2] if sd=="b" else NB[pos][2:]
  for nr,fr in ds:
   if nr<0 or fr<0:continue
   if st[nr] in ("wW" if sd=="b" else "bB") and st[fr]==".":
    moved=True
    nx=st[:];nx[pos]=nx[nr]="."
    if pc==sd and fr//4==(7 if sd=="b" else 0):nx[fr]=kg;out.append((path+[fr],nx))
    else:nx[fr]=pc;jump(fr,path+[fr],pc,nx)
  if not moved and len(path)>1:out.append((path,st))
 for i,pc in enumerate(bd):
  if pc==sd or pc==kg:jump(i,[i],pc,bd)
 return out
def quiets(bd,sd):
 out=[];kg="BW"[sd=="w"]
 for i,pc in enumerate(bd):
  if pc!=sd and pc!=kg:continue
  ds=NB[i] if pc==kg else NB[i][:2] if sd=="b" else NB[i][2:]
  for nr,fr in ds:
   if nr>=0 and bd[nr]==".":
    nx=bd[:];nx[i]=".";nx[nr]=kg if pc==sd and nr//4==(7 if sd=="b" else 0) else pc;out.append(([i,nr],nx))
 return out
def allmoves(bd,sd):return caps(bd,sd) or quiets(bd,sd)
def evl(bd):
 t=0;n=0;k=0
 for i,p in enumerate(bd):
  if p==".":continue
  n+=1
  if p=="b":t+=MN[i]
  elif p=="B":t+=KN[i];k+=1
  elif p=="w":t-=MN[31-i]
  else:t-=KN[31-i];k-=1
 return t+(k*35 if n<=10 else 0)
ND=0;SF=0;TT={};KK={};HH={}
def search(bd,sd,dp,al,be,nc):
 global ND,SF
 ND+=1
 if nc>=40:return 0
 if ND>=20000:
  SF=1;return evl(bd)
 key=(tuple(bd),sd,dp,nc*(nc+dp>=40))
 e=TT.get(key)
 if e and (e[1]==0 or e[1]==1 and e[0]>=be or e[1]==-1 and e[0]<=al):return e[0]
 ms=allmoves(bd,sd)
 if not ms:return -30000 if sd=="b" else 30000
 cap=abs(ms[0][0][1]//4-ms[0][0][0]//4)==2
 if dp<=0 and not cap:return evl(bd)
 ms.sort(key=lambda m:(len(m[0]),int(bd[m[0][0]]==sd and m[0][-1]//4==(7 if sd=="b" else 0)),m[0]==KK.get(dp),HH.get((m[0][0],m[0][-1]),0),CT[m[0][-1]]),reverse=True)
 op="bw"[sd=="b"]
 a0=al;b0=be
 best=-40000 if sd=="b" else 40000
 for path,nx in ms:
  if SF:break
  jp=abs(path[1]//4-path[0]//4)==2
  v=search(nx,op,max(0,dp-1),al,be,(nc+1)*(not jp))
  if sd=="b":best=max(best,v);al=max(al,best)
  else:best=min(best,v);be=min(be,best)
  if al>=be:
   if not jp:KK[dp]=path;hk=(path[0],path[-1]);HH[hk]=HH.get(hk,0)+dp*dp
   break
 if not SF:TT[key]=(best,-1 if best<=a0 else 1 if best>=b0 else 0)
 return best
def mtext(p):return "".join("%c%d"%(97+XY[i][0],XY[i][1]+1) for i in p)
def apply(bd,path):
 st=bd[:];pc=st[path[0]];st[path[0]]="."
 for a,c in zip(path,path[1:]):
  if abs(c//4-a//4)==2:st[idxof((XY[a][0]+XY[c][0])//2,(a//4+c//4)//2)]="."
  if pc=="b" and c//4==7:pc="B"
  elif pc=="w" and c//4==0:pc="W"
 st[path[-1]]=pc
 return st
def pick(bd,sd,legal,nc):
 global ND,SF,TT,KK,HH
 paths=[[idxof(ord(t[k])-97,int(t[k+1])-1) for k in range(0,len(t),2)] for t in legal]
 if len(paths)==1:return legal[0]
 opts=[(p,apply(bd,p)) for p in paths]
 ND=0;SF=0;TT={};KK={};HH={}
 op="bw"[sd=="b"]
 best=paths[0]
 for dp in range(1,9):
  if ND>20000:break
  opts.sort(key=lambda o:(len(o[0]),evl(o[1])*(1 if sd=="b" else -1)),reverse=True)
  bv=-40000 if sd=="b" else 40000
  cur=None
  for p,af in opts:
   if SF:break
   jp=abs(p[1]//4-p[0]//4)==2
   v=search(af,op,dp-1,-40000,40000,(nc+1)*(not jp))
   if v>bv if sd=="b" else v<bv:bv=v;cur=p
  if not SF and cur is not None:best=cur
 return mtext(best)
while True:
 g=send("/game",{})
 if g.get("status")=="done":break
 if g.get("status")!="your_move":continue
 while g.get("status")=="your_move":
  q=g["position"].split();bd=list(q[0]);sd=q[1]
  mv=pick(bd,sd,g["legal_moves"],int(q[2]))
  g=send("/move",{"game":g["game"],"move":mv})
