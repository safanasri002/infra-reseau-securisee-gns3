import ipaddress as I,re,sys
from pathlib import Path
B=Path(sys.argv[1]);R=['R1','R2','AGENCE']
conn={r:{} for r in R};st={r:set() for r in R};ospf={r:[] for r in R};red=set()
def load(f,r):
    i=None
    for l in (B/f).read_text().splitlines():
        l=l.strip()
        if l.startswith('interface'): i=l.split()[1]
        if m:=re.match(r'ip address (\S+) (\S+)',l): conn[r][i]=I.ip_interface('/'.join(m.groups()))
        if m:=re.match(r'(no )?ip route (\S+) (\S+) (\S+)',l):
            x=(I.ip_network(m[2]+'/'+m[3]),I.ip_address(m[4]))
            if m[1]: assert x in st[r],('absente',r,x); st[r].remove(x)
            else: st[r].add(x)
        if m:=re.match(r'network (\S+) (\S+) area 0',l):
            n=I.ip_network(m[1]+'/'+m[2]); assert any(c.ip in n for c in conn[r].values()),('network sans effet',r,n); ospf[r].append(n)
        if l=='redistribute static subnets': red.add(r)
for r in R: load(f'02-adressage/{r}.txt',r)
load('03-vlan/AGENCE.txt','AGENCE')
for r in R: load(f'04-statique/{r}.txt',r)
for r in R:
    for n,h in st[r]: assert any(h in c.network for c in conn[r].values()),(r,n,h)
PF=I.ip_address('10.0.0.1')
def table(r,o):
    t={c.network:('C',None) for c in conn[r].values()}
    for n,h in st[r]: t.setdefault(n,('S',h))
    if o:
        order=R; k=R.index(r)
        for d in R:
            if d==r: continue
            nb=R[k+1] if R.index(d)>k else R[k-1]
            hop=next(c.ip for c in conn[nb].values() for e in conn[r].values() if c.network==e.network)
            for c in conn[d].values():
                if any(c.ip in n for n in ospf[d]): t.setdefault(c.network,('O',hop))
            if d in red:
                for n,_ in st[d]: t.setdefault(n,('O E2',hop))
    return t
def check(o):
    T={r:table(r,o) for r in R}; own={c.ip:r for r in R for c in conn[r].values()}; bad=0
    for s in R:
        for d in ['10.0.0.2','10.0.0.5','10.0.0.6','192.168.100.2','192.168.5.10','192.168.10.100','10.0.0.1','192.168.20.20','192.168.30.10','192.168.50.10']:
            ip=I.ip_address(d);r=s
            for _ in range(5):
                m=[n for n in T[r] if ip in n]
                if not m or ip in own and own[ip]==r: ok=bool(m);break
                h=T[r][max(m,key=lambda n:n.prefixlen)][1]
                if h is None or h==PF: ok=True;break
                r=own[h]
            else: ok=False
            if not ok: bad+=1;print('ECHEC',s,d)
    return bad,T
print('statique, echecs:',check(False)[0])
for r in R: load(f'05-ospf/1-{r}-ospf.txt',r)
for r in R: load(f'05-ospf/2-{r}-nettoyage.txt',r)
b,T=check(True);print('OSPF apres nettoyage, echecs:',b)
for r in R: print(r,{str(n):v[0] for n,v in T[r].items()})
sys.exit(b)
