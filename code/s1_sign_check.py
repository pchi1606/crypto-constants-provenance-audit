from sympy import Matrix
a=0x5DEECE66D; c=0xB; m=1<<48; K=16; BND=1<<40
def states_from(t,total):
    x=(t<<16)|0x330E; out=[]
    for _ in range(total):
        x=(a*x+c)%m; out.append(x)
    return out
sts=states_from(880000000, 20*25)
seed_states=sts[20*24:20*25]
y=[x>>40 for x in seed_states]
true_s0=seed_states[0]; true_z0=true_s0-(y[0]<<40)
A=[pow(a,i,m) for i in range(K)]
C=[0]*K; s=0
for i in range(1,K):
    s=(a*s+c)%m; C[i]=s
D=[(A[i]*(y[0]<<40)+C[i]-(y[i]<<40))%m for i in range(K)]
d=K+1; rows=[]
r0=[0]*d; r0[0]=1
for i in range(1,K): r0[i]=A[i]
rows.append(r0)
for i in range(1,K):
    r=[0]*d; r[i]=-m; rows.append(r)
rt=[0]*d
for i in range(1,K): rt[i]=-D[i]
rt[K]=BND; rows.append(rt)
red=Matrix(rows).lll()
print("true z0 =", true_z0)
for r in range(red.rows):
    v=[int(red[r,j]) for j in range(d)]
    if abs(v[K])==BND:
        print("qualifying vector: last coord =", v[K], " first coord =", v[0], " -true_z0 =", -true_z0, " match(-z0):", v[0]==-true_z0, " match(+z0):", v[0]==true_z0)
        print("coords 1..3:", v[1:4], " true z1..z3:", [seed_states[i]-(y[i]<<40) for i in (1,2,3)])
