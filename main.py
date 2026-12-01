import json,os,sys,urllib.request,urllib.error
U=os.environ["MAKEFUN_ENV_URL"]
F="abcdefgh"
D=((1,1),(1,-1),(-1,1),(-1,-1))
def sq(r,f):
 return r*4+(f-(r&1))//2 if 0<=r<8 and 0<=f<8 and (r+f)%2==0 else -1
ST=[];JP=[]
for i in range(32):
 r,f=i//4,(i%4)*2+(i//4&1)
 s=[];j=[]
 for dr,df in D:
  m=sq(r+dr,f+df);l=sq(r+2*dr,f+2*df)
  if m>=0:
   s.append(m)
   if l>=0:j.append((m,l))
 ST.append(tuple(s));JP.append(tuple(j))
JF=[tuple(x for x in j if x[1]//4>i//4)for i,j in enumerate(JP)]
JB=[tuple(x for x in j if x[1]//4<i//4)for i,j in enumerate(JP)]
MR=(108,107,114,121,128,135,142,149)
KC=tuple(9-abs(i//4-3)-abs((i%4)*2+(i//4&1)-3)for i in range(32))
def nm(i):return F[(i%4)*2+(i//4&1)]+str(i//4+1)
def md(a,b):
 r=(a//4+b//4)//2;f=((a%4)*2+(a//4&1)+(b%4)*2+(b//4&1))//2
 return r*4+(f-(r&1))//2
def jmps(B,i,p,s):
 o=[]
 J=JP[i] if abs(p)==2 else JF[i] if s>0 else JB[i]
 for m,l in J:
  if B[m]*s<0 and not B[l]:
   v=100 if abs(B[m])==1 else 180
   if (p==1 and l//4==7)or(p==-1 and l//4==0):o.append(((i,l),v))
   else:
    C=B[:];C[m]=0;C[l]=p;C[i]=0
    t=jmps(C,l,p,s)
    o+=[((i,)+x[0],v+x[1])for x in t] if t else [((i,l),v)]
 return o
def gen(B,s):
 c=[];m=[]
 for i,p in enumerate(B):
  if p*s>0:
   j=jmps(B,i,p,s)
   if j:c+=j
   else:
    for q in ST[i]:
     if not B[q] and (abs(p)==2 or (s>0)==(q//4>i//4)):m.append(((i,q),0))
 return c or m
def ap(B,mo,s):
 C=B[:];p=C[mo[0]];C[mo[0]]=0
 for a,b in zip(mo,mo[1:]):
  if abs(a//4-b//4)==2:C[md(a,b)]=0
 q=mo[-1]
 C[q]=2*s if p==s and ((s>0 and q//4==7)or(s<0 and q//4==0)) else p
 return C
def ev(B):
 n=sum(1 for p in B if p)
 kb=8*(12-n) if n<12 else 0
 t=0
 for i,p in enumerate(B):
  if p:
   v=100+MR[i//4 if p>0 else 7-i//4] if abs(p)==1 else 170+kb+KC[i]
   t+=v if p>0 else -v
 return t
T={};K={};ND=[0];LIM=26000
class NL(Exception):pass
def sr(B,s,d,a,b):
 ND[0]+=1
 if ND[0]>LIM:raise NL
 k=(tuple(B),s);e=T.get(k)
 if e and e[0]>=d:
  if e[2]==0:return e[1]
  if e[2]==1 and e[1]>=b:return e[1]
  if e[2]==-1 and e[1]<=a:return e[1]
 ms=gen(B,s)
 if not ms:return -10000-d
 f=ms[0][0]
 cp=len(f)>2 or abs(f[1]//4-f[0]//4)==2
 if d<=0 and (not cp or d<=-12):return ev(B)*s+3*len(ms)
 ms.sort(key=lambda x:(-x[1],x[0]!=K.get(d)))
 if e and e[3]:
  for n,(m,v) in enumerate(ms):
   if m==e[3]:ms.insert(0,ms.pop(n));break
 bv=-10**9;bm=None;fl=2;a0=a;qv=0
 for m,v in ms:
  sc=-sr(ap(B,m,s),-s,d-1,-b,-a)
  if sc>bv:bv=sc;bm=m;qv=v
  if bv>a:a=bv
  if a>=b:fl=1;break
 if fl==2:fl=0 if bv>a0 else -1
 if fl==1 and not qv:K[d]=bm
 if len(T)>300000:T.clear()
 T[k]=(d,bv,fl,bm)
 return bv
def best(B,s):
 ms=gen(B,s)
 if len(ms)==1:return ms[0][0]
 ND[0]=0;sc={};bb=ms[0][0]
 for d in range(1,13):
  try:
   ms.sort(key=lambda x:-sc.get(x[0],0))
   a=-10**9;bv=-10**9;lb=bb
   for m,v in ms:
    c=-sr(ap(B,m,s),-s,d-1,-10**9,-a)
    sc[m]=c
    if c>bv:bv=c;lb=m
    if bv>a:a=bv
   bb=lb
  except NL:break
 return bb
def post(p,b):
 q=urllib.request.Request(U+p,data=json.dumps(b).encode(),headers={"content-type":"application/json"})
 try:
  with urllib.request.urlopen(q) as r:return json.load(r)
 except urllib.error.HTTPError as e:return {"status":"error","code":e.code}
def parse(pos):
 B=[0]*32
 for i,ch in enumerate(pos.split()[0]):B[i]={"b":1,"B":2,"w":-1,"W":-2}.get(ch,0)
 return B
def main():
 while True:
  g=post("/game",{})
  if g.get("status")=="done":break
  while g.get("status")=="your_move":
   B=parse(g["position"]);s=1 if g["colour"]=="black" else -1
   mv=best(B,s)
   g2=post("/move",{"game":g["game"],"move":"".join(nm(i) for i in mv)})
   if g2.get("status")=="error":g2=post("/move",{"game":g["game"],"move":g["legal_moves"][0]})
   g=g2
  print("game",g.get("game"),g.get("outcome"),g.get("reason"),file=sys.stderr)
 print("done",g.get("wins"),g.get("draws"),g.get("losses"),file=sys.stderr)
if __name__=="__main__":main()
