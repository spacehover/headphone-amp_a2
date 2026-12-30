import heapq
sys.path.insert(0,str(Path('../../.a2-cad').resolve()))
import numpy as np
S=4;A=52*S+1;B=82*S+1;N=A*B
def idx(x,y):return round(x*S)+round(y*S)*A
def xy(i):return (i%A/S,i%N//A/S)
fixed=[];points={};copper=[];vias=[]
def occupy(s,x,y,dx,dy,both,kind):
    # rectangular pad / round track or via
    l=max(0,int((x-dx-1.3)*S));h=min(A,int((x+dx+1.3)*S)+1)
    u=max(0,int((y-dy-1.3)*S));v=min(B,int((y+dy+1.3)*S)+1)
    yy,xx=np.mgrid[u:v,l:h]
    dist=np.hypot(np.maximum(abs(xx/S-x)-dx,0),np.maximum(abs(yy/S-y)-dy,0)) if kind=='pad' else np.hypot(xx/S-x,yy/S-y)-dx
    ii=xx+A*yy
    def flat(d):
        j=ii[dist<d]
        return np.r_[j,j+N] if both else j+kind*N if kind!='pad' else j
    fixed.append((s,flat(.345),flat(.425),ii[dist<.56],kind))
for s,x,y,w,h,th,ref in pads:
    if s=='#':w=h=2.95
    occupy(s,x,y,w,h,th,'pad')
    if s!='#':points.setdefault(s,[]).append((idx(x,y),th))
def masks(s,width):
    wall=np.zeros((2,B,A),bool);wall[:,:4,:]=wall[:,-4:,:]=wall[:,:,:4]=wall[:,:,-4:]=True
    wall=wall.ravel();stop=wall[:N].copy()
    for k,narrow,wide,holes,kind in fixed:
        if k!=s:wall[narrow if width==.2 else wide]=True
        if k!=s or kind in ('pad','via'):stop[holes]=True
    return wall.tolist(),stop.tolist()
def search(s,sources,goal,through,width):
    wall,stop=masks(s,width)
    gx=goal%A;gy=goal//A
    def cost(i):
        x,y=abs(i%A-gx),abs(i%N//A-gy)
        return 10*max(x,y)+4*min(x,y)
    best={i:0 for i in sources};prev={};queue=[(cost(i),0,i,0) for i in sources];heapq.heapify(queue)
    while queue:
        _,g,i,old=heapq.heappop(queue)
        if g!=best[i]:continue
        if i==goal or through and i==goal+N:
            path=[i]
            while i in prev:i=prev[i];path.append(i)
            return path
        for d in (1,-1,A,-A,A+1,A-1,1-A,-1-A,N if i<N else -N):
            j=i+d
            if wall[j]:continue
            if abs(d)==N:
                if stop[i%N]:continue
                v=g+155
            else:v=g+(10 if abs(d) in (1,A) else 14)+(7 if old and old!=d else 0)
            if v<best.get(j,1e9):
                best[j]=v;prev[j]=i;heapq.heappush(queue,(v+cost(j),v,j,d))
def route_net(s):
    pp=points[s].copy()
    a,t=pp.pop(0);tree={a}
    if t:tree.add(a+N)
    width=.35 if s in ('BUS','COIL') or s.endswith(('_NC','_COM','_NO')) else .2
    while pp:
        goal,th=min(pp,key=lambda p:min(math.dist(xy(p[0]),xy(i)) for i in tree))
        pp.remove((goal,th))
        path=search(s,tree,goal,th,width)
        if not path:
            print('FAIL',s,xy(goal));continue
        tree.update(path)
        if th:tree.update([goal,goal+N])
        for i in path:occupy(s,*xy(i),width/2,0,False,i//N)
        i=0
        while i<len(path)-1:
            j=i+1;step=path[j]-path[i]
            if abs(step)==N:
                via(s,xy(path[i]));occupy(s,*xy(path[i]),.325,0,True,'via');vias.append(s)
            else:
                while j+1<len(path) and path[j+1]-path[j]==step:j+=1
                trace(s,path[i]//N,xy(path[i]),xy(path[j]),width)
            i=j
for s in sorted(points,key=lambda s: (0 if s.endswith(('_NC','_COM','_NO')) else 1,len(points[s]))):route_net(s)
print('vias',len(vias))
