# Boucle aérienne du tremplin du circuit : ligne centrale (x, z, hauteur), relevé, contrôles, plan
import json, math, sys, numpy as np
CTRL = json.load(open(sys.argv[1]))
def chaikin(p, n=5):
    for _ in range(n):
        q = [p[0]]
        for a, b in zip(p, p[1:]):
            q.append(tuple(a[i]*.75+b[i]*.25 for i in range(3))); q.append(tuple(a[i]*.25+b[i]*.75 for i in range(3)))
        q.append(p[-1]); p = q
    return p
def resample(p, step=1.0):
    cum=[0]
    for a,b in zip(p,p[1:]): cum.append(cum[-1]+math.dist(a[:2],b[:2]))
    n=max(2,round(cum[-1]/step)); out=[]; k=0
    for j in range(n+1):
        t=cum[-1]*j/n
        while k<len(p)-2 and cum[k+1]<t: k+=1
        u=(t-cum[k])/((cum[k+1]-cum[k]) or 1)
        out.append(tuple(p[k][i]+(p[k+1][i]-p[k][i])*u for i in range(3)))
    return out
C = resample(chaikin([tuple(c) for c in CTRL['ctrl']]))
n = len(C)
def sc(i):
    vals=[]
    for d in (3,5,7):
        a,b,c=C[max(0,i-d)],C[i],C[min(n-1,i+d)]
        if math.dist(a[:2],b[:2])<.5 or math.dist(b[:2],c[:2])<.5: continue
        h1=math.atan2(b[1]-a[1],b[0]-a[0]); h2=math.atan2(c[1]-b[1],c[0]-b[0])
        vals.append(((h2-h1+math.pi)%(2*math.pi)-math.pi)/(math.dist(a[:2],c[:2]) or 1))
    return max(vals,key=abs) if vals else 0
if 'bankSpeed' in CTRL:
    # relevé vers l'intérieur : au moins bankMin partout, et dans les virages l'angle « idéal » pour bankSpeed m/s
    # (tan θ = v² / (g R)) : plus lent, la voiture glisse vers l'intérieur et tombe
    raw=[]
    for i in range(n):
        k=abs(sc(i)); ideal=6*CTRL['bankSpeed']**2*k/9.81
        raw.append(-min(CTRL['bankMaxAbs'],max(CTRL['bankMin'],ideal)))
    sm=[sum(raw[max(0,i-8):i+9])/len(raw[max(0,i-8):i+9]) for i in range(n)]
    bank=[round(b*max(0,min(1,(i-CTRL.get('bankStart',0))/CTRL['bankFadeIn'],(n-1-i)/CTRL['bankFadeOut'])),3) for i,b in enumerate(sm)]
elif 'bankConst' in CTRL:
    # toute la voie relevée vers l'intérieur de la boucle (bord gauche plus haut), fondu au début et à la fin
    bank=[round(CTRL['bankConst']*max(0,min(1,(i-CTRL.get('bankStart',0))/CTRL['bankFadeIn'],(n-1-i)/CTRL['bankFadeOut'])),3) for i in range(n)]
else:
    raw=[max(-CTRL['bankMax'],min(CTRL['bankMax'],-sc(i)*CTRL['bankGain'])) for i in range(n)]
    bank=[sum(raw[max(0,i-6):i+7])/len(raw[max(0,i-6):i+7]) for i in range(n)]
    bank=[round(b*min(1,i/8,(n-1-i)/8),3) for i,b in enumerate(bank)]
# Lissage : hauteurs et relevé, pour que les bords n'aient pas de bosse qui décolle la voiture à grande vitesse
def gauss(v, sigma, keep=0):
    if not sigma: return v
    r=int(3*sigma); w=[math.exp(-(k/sigma)**2/2) for k in range(-r,r+1)]; out=[]
    for i in range(len(v)):
        acc=tw=0
        for k in range(-r,r+1):
            j=min(len(v)-1,max(0,i+k)); acc+=v[j]*w[k+r]; tw+=w[k+r]
        out.append(acc/tw)
    return out
for _ in range(CTRL.get('smoothPasses',1)):
    H=gauss([c[2] for c in C], CTRL.get('smoothH',0))
    C=[(x,z,h) for (x,z,_),h in zip(C,H)]
    bank=[round(b,3) for b in gauss(bank, CTRL.get('smoothB',0))]
def crest():
    hw=6; worst=[]
    tang=[(C[min(n-1,i+1)][0]-C[max(0,i-1)][0],C[min(n-1,i+1)][1]-C[max(0,i-1)][1]) for i in range(n)]
    for side in (-1,0,1):
        E=[];Y=[]
        for i in range(n):
            tx,tz=tang[i]; l=math.hypot(tx,tz) or 1; nx,nz=-tz/l,tx/l
            E.append((C[i][0]+nx*hw*side,C[i][1]+nz*hw*side)); Y.append(C[i][2]+bank[i]*side)
        for i in range(1,n-1):
            a=math.dist(E[i-1],E[i]) or 1e-3; b=math.dist(E[i],E[i+1]) or 1e-3
            k=((Y[i+1]-Y[i])/b-(Y[i]-Y[i-1])/a)/((a+b)/2)
            worst.append((k,i,side))
    worst.sort(); return worst
cw=crest(); print('bosses (courbure verticale la plus négative : k, i, bord) :',[(round(k,4),i,s) for k,i,s in cw[:4]],'→ vitesse sans décoller ≈',round(math.sqrt(9.81/max(1e-6,-cw[0][0])),1),'m/s')
slope=max(abs(C[i+3][2]-C[i][2])/3 for i in range(n-3)); rad=1/max(abs(sc(i)) for i in range(3,n-3))
cross=[]
for i in range(0,n,2):
    for j in range(i+30,n,2):
        if math.dist(C[i][:2],C[j][:2])<12: cross.append((round(abs(C[i][2]-C[j][2]),1),i,j,[round(v) for v in C[i][:2]]))
cross.sort()
print(f'boucle : {n} m, hauteur {min(c[2] for c in C):.1f}–{max(c[2] for c in C):.1f} m, pente max {slope*100:.0f} %, rayon mini {rad:.1f} m, relevé max {max(map(abs,bank)):.2f} m')
print('croisement le plus serré (écart de hauteur, i, j, lieu) :', cross[:1])
json.dump({'center':[[round(x,2),round(z,2)] for x,z,h in C],'heights':[round(h,2) for x,z,h in C],'bank':bank}, open(CTRL.get('out','loop.out.json'),'w'))
if len(sys.argv)>2:
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    d=json.load(open('map-a.json')); N,half=d['N'],d['half']; g=np.array(d['ground']).reshape(N,N)
    pc=json.load(open('path-a-circuit.json'))['path']
    fig,ax=plt.subplots(figsize=(10,10))
    ax.imshow(np.where(g<-50,np.nan,g),extent=[-half,half,half,-half],cmap='terrain',vmin=-3,vmax=6,alpha=.45)
    for s in d['segs']: ax.plot([s[0],s[2]],[s[1],s[3]],color='#0a0',lw=1.5)
    ax.plot([q[0] for q in pc],[q[1] for q in pc],'b--',lw=1.2,alpha=.6)
    k=CTRL.get('kicker')
    if k:
        ax.add_patch(plt.Rectangle((k['x']-k['w']/2,k['z0']),k['w'],k['z1']-k['z0'],color='orange',alpha=.9)); ax.text(k['x']+7,(k['z0']+k['z1'])/2,'tremplin',fontsize=9,color='#a50')
    order=sorted(range(n-1),key=lambda i:C[i][2])
    for i in order:
        x0,z0,h0=C[i]; x1,z1,h1=C[i+1]
        ax.plot([x0,x1],[z0,z1],color=plt.cm.autumn_r(min(1,h0/10)),lw=11,solid_capstyle='butt')
    for i in range(0,n,12): ax.text(C[i][0],C[i][1],f'{C[i][2]:.1f}',fontsize=7,ha='center',va='center')
    for lab in CTRL.get('labels',[]): ax.text(lab[0],lab[1],lab[2],fontsize=10,weight='bold',color='#800')
    ax.set_xlim(*CTRL.get('xlim',[-90,-10])); ax.set_ylim(*CTRL.get('zlim',[30,-80])); ax.set_aspect('equal'); ax.grid(True,lw=.3)
    plt.savefig(sys.argv[2],dpi=70,bbox_inches='tight')
