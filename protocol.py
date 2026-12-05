import hashlib, json, secrets, time, hmac, copy
import numpy as np
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

N, Q, BETA, D = 512, 65537, 1.5, 1
# Educational parameters; not a certified security level.
rng = np.random.default_rng()
xs = np.arange(-12, 13, dtype=np.int64)
weights = np.exp(-xs.astype(float)**2/(2*BETA**2)); weights /= weights.sum()
def sample(r=rng): return r.choice(xs, N, p=weights)
def center(a): return (np.asarray(a,dtype=np.int64)+Q//2)%Q-Q//2
def mul(a,b):
    p=np.convolve(a,b); p[:N-1]-=p[N:]; return center(p[:N])
def enc(x):
    if isinstance(x,np.ndarray): return x.astype('<i8').tobytes()
    if isinstance(x,bytes): return x
    return str(x).encode()
def pack(*args): return b''.join(len(enc(x)).to_bytes(4,'big')+enc(x) for x in args)
def H(*args): return hashlib.sha256(pack(*args)).digest()
def hr(label,*args): return np.random.default_rng(int.from_bytes(H(label,*args),'big'))
def H1(*args): return hr('H1',*args).integers(-Q//2+1,Q//2+1,N,dtype=np.int64)
def H2(*args): return sample(hr('H2',*args))
def H4(*args): return hr('H4',*args).integers(-D,D+1,N,dtype=np.int64)
def cha(a): return (np.abs(center(a))>Q//4).astype(np.int64)
def mod2(a,w): return center(a+w*(Q-1)//2)%2
def xor(a,b): return bytes(x^y for x,y in zip(a,b))
def check(ok,reason):
    if not ok: raise ValueError(reason)
def eq(a,b): return hmac.compare_digest(a,b)
def fresh(t,now): check(abs(now-t)<30,'timestamp')
def binary(a):
    a=np.asarray(a,dtype=np.int64)%Q
    return ((a[:,None]>>np.arange(Q.bit_length()))&1).T

def derive(a, ident, master):
    v=np.zeros(N,dtype=np.int64); v[0]=ident
    return H2(np.stack([mul(x,y) for x,y in zip(binary(v),binary(master))]))

def setup():
    a=rng.integers(-Q//2+1,Q//2+1,N,dtype=np.int64)
    s1,s2=sample(),sample()
    return a,(s1,s2),center(mul(a,s1)+2*s2)

def register(a,master,role,ident,boot=0):
    l1,l2=[derive(a,ident,s) for s in master]
    mk=sample(); s,e=(sample(),sample()) if role=='GWN' else (l1,l2)
    pk=center(mul(a,s)+2*e)
    pid=H(ident,s,e,mk,boot) if role!='DU' else H(ident,l1,l2,H('synthetic-biometric',ident))
    out=dict(role=role,ident=ident,l1=l1,l2=l2,s=s,e=e,mk=mk,pk=pk,pid=pid,boot=boot)
    if role=='GWN':
        # Simulation-only self-consistency check, NOT independent TA/GWN authentication.
        k=center(mul(a,l1)+l2); u=H(k,pid); check(eq(u,H(center(mul(a,l1)+l2),pid)),'registration')
    if role=='DU':
        omega=H('synthetic-biometric',ident); pw='demo-password'; key=H(ident,pw,omega); nonce=secrets.token_bytes(12)
        out.update(omega=omega,pw=pw,nonce=nonce,wrapped=AESGCM(key).encrypt(nonce,pack(l1,l2),None),rpw=H(omega,pw,ident,pid))
        for field in ('s','e','l1','l2'): out.pop(field)
    return out

def unlock(u,pw,omega):
    check(eq(H(omega,pw,u['ident'],u['pid']),u['rpw']),'login')
    raw=AESGCM(H(u['ident'],pw,omega)).decrypt(u['nonce'],u['wrapped'],None)
    s=np.frombuffer(raw[4:4+8*N],dtype='<i8').copy()
    e=np.frombuffer(raw[8+8*N:],dtype='<i8').copy()
    return s,e

def offer(a,u,peer_pk,t,extra=(),login=None):
    y1,y2=sample(),sample(); P=center(mul(a,y1)+2*y2)
    if u['role']=='DU':
        pw,omega=login; s,e=unlock(u,pw,omega); c=H4(P,u['pid'],pw,omega)
    else:
        s=u['s']; c=H4(P,u['pid'],u['l1'],u['l2'],u['mk'])
    g=mul(center(mul(s,c)+y1),peer_pk); w=cha(g); sig=mod2(g,w)
    beta=H(u['pid'],*extra,c,w,sig,t)
    return dict(pid=xor(u['pid'],H(sig,t)),P=P,c=c,w=w,beta=beta,t=t,boot=u['boot']),sig

def receive(m,own_s,peer_pk,peer_pid,now,extra=()):
    fresh(m['t'],now)
    g=mul(center(mul(peer_pk,m['c'])+m['P']),own_s)
    sig=mod2(g,m['w']); pid=xor(m['pid'],H(sig,m['t']))
    check(eq(pid,peer_pid),'pseudonym/reconciliation')
    check(eq(m['beta'],H(pid,*extra,m['c'],m['w'],sig,m['t'])),'beta')
    return sig

def run(tamper=None):
    start=time.perf_counter(); a,master,ta_pk=setup()
    setup_end=time.perf_counter()
    reg_times={}
    entities=[]
    for i,role in enumerate(('SD','GWN','DU'),1):
        t0=time.perf_counter()
        entities.append(register(a,master,role,i))
        reg_times[role+'_registration_ms']=(time.perf_counter()-t0)*1000
    sd,gw,du=entities
    registered=time.perf_counter(); now=int(time.time())
    # Trusted public key/PID registry selected by preconfigured peer IDs.
    t0=time.perf_counter()
    m1,ss=offer(a,sd,gw['pk'],now)
    sd_offer_ms=(time.perf_counter()-t0)*1000
    if tamper=='expired': m1['t']-=60
    if tamper=='beta': m1['beta']=xor(m1['beta'],b'\x01'+bytes(31))
    check(m1['boot']>=gw['boot'],'boot time')
    t0=time.perf_counter()
    gs=receive(m1,gw['s'],sd['pk'],sd['pid'],now)
    # GW offer uses P and c to derive reconciliation before PID-star is known.
    m2,sg=offer(a,gw,sd['pk'],now)
    new=secrets.token_bytes(32); star=xor(new,H(sd['pid'],gs,sg))
    m2['beta']=H(gw['pid'],star,m2['c'],m2['w'],sg,now)
    kg=H(gw['pid'],new,m2['c'],m1['c'],sg,gs,m2['beta'],m1['beta'])
    A=H1(kg,gs,sg,new); B=H1(m2['pid'],m2['c'],now)
    gw_auth_ms=(time.perf_counter()-t0)*1000
    t0=time.perf_counter()
    # B is computed from public fields and is not independent proof of GWN identity.
    fresh(m2['t'],now); check(np.array_equal(B,H1(m2['pid'],m2['c'],m2['t'])),'B')
    m3,su=offer(a,du,sd['pk'],now,login=('wrong' if tamper=='password' else du['pw'],du['omega']))
    ku=H(du['pid'],star,m3['c'],m1['c'],su,m3['beta'],m1['beta']); Au=H(ku,su,star)
    # DU obtains c_SD and beta_SD through explicit forwarding (paper omits them).
    # DU forwards GW message to SD, who verifies both key confirmations.
    du_auth_ms=(time.perf_counter()-t0)*1000
    t0=time.perf_counter()
    sg2=receive(m2,sd['s'],gw['pk'],gw['pid'],now,(star,))
    new2=xor(star,H(sd['pid'],ss,sg2))
    ks=H(gw['pid'],new2,m2['c'],m1['c'],sg2,ss,m2['beta'],m1['beta'])
    check(np.array_equal(A,H1(ks,ss,sg2,new2)),'GW confirmation')
    su2=receive(m3,sd['s'],du['pk'],du['pid'],now)
    ks2=H(du['pid'],star,m3['c'],m1['c'],su2,m3['beta'],m1['beta'])
    check(eq(Au,H(ks2,su2,star)),'DU confirmation')
    # Equality below is a simulation-level correctness assertion; PID update is not synchronized across sessions.
    check(eq(kg,ks) and eq(ku,ks2),'key mismatch'); sd['pid']=new2
    authenticated=time.perf_counter()
    sd_auth_ms=sd_offer_ms+(authenticated-t0)*1000
    payload=pack('synthetic heart rate: 72',sd['pid'],now); nonce=secrets.token_bytes(12)
    ct=AESGCM(ks).encrypt(nonce,payload,None)
    if tamper=='ciphertext': ct=xor(ct,b'\x01'+bytes(len(ct)-1))
    check(AESGCM(kg).decrypt(nonce,ct,None)==payload,'data mismatch')
    return dict(gw_key=kg.hex(),du_key=ku.hex(),sd_gw_key=ks.hex(),sd_du_key=ks2.hex(),setup_ms=(setup_end-start)*1000,**reg_times,SD_authentication_ms=sd_auth_ms,GWN_authentication_ms=gw_auth_ms,DU_authentication_ms=du_auth_ms,registration_ms=(registered-start)*1000,authentication_ms=(authenticated-registered)*1000,aes_ms=(time.perf_counter()-authenticated)*1000)
