#!/usr/bin/env python3
_D='no key is set'
_C='rb'
_B=True
_A=None
import base64,hashlib,io,json,lzma,os,re,shutil,subprocess,sys,tarfile,tempfile
APP='beatit'
SLOTS=['LOCK']
STEPS=[['scan.py',540,_B],['stats.py',60,False]]
SUB='data'
PUBLIC=['deals.json','page.json','first.json','status.json','stats.enc']
INONLY=[]
PRIVATE=['state.json']
HERE=os.path.dirname(os.path.abspath(__file__))
def x():from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey as A,X25519PublicKey as B;from cryptography.hazmat.primitives.ciphers.aead import AESGCM as C;return A,B,C
def keys():
	A,B=os.path.join(os.environ.get('RUNNER_TEMP')or tempfile.gettempdir(),'.k'),[]
	if os.path.exists(A):return[(A,x()[0].from_private_bytes(bytes.fromhex(B)))for(A,B)in json.load(open(A))]
	for C in SLOTS:
		D=(os.environ.get(C)or'').strip()
		if D:B.append((C,hashlib.scrypt(D.encode(),salt=f"lock:{APP}:{C}".encode(),n=2**20,r=8,p=1,maxmem=2**31-1,dklen=32).hex()))
	with open(os.open(A,os.O_WRONLY|os.O_CREAT,384),'w')as E:json.dump(B,E)
	return[(A,x()[0].from_private_bytes(bytes.fromhex(B)))for(A,B)in B]
def raw(pub):return pub.public_bytes_raw()
def mix(shared,a,b):return hashlib.blake2b(shared+a+b,digest_size=32,person=b'lock-v1').digest()
def seal(pub,data):D,E,F=x();A,B=D.generate(),os.urandom(12);C=raw(A.public_key());return C+B+F(mix(A.exchange(E.from_public_bytes(pub)),C,pub)).encrypt(B,lzma.compress(data),_A)
def unseal(priv,box):A=box;F,C,D=x();B,E=A[:32],A[32:44];return lzma.decompress(D(mix(priv.exchange(C.from_public_bytes(B)),B,raw(priv.public_key()))).decrypt(E,A[44:],_A))
def openbox(path):
	A=open(path,_C).read()
	for(C,B)in keys():
		try:return unseal(B,A)
		except Exception:0
def pack(files):
	A=io.BytesIO()
	with tarfile.open(fileobj=A,mode='w')as D:
		for(E,B)in files.items():C=tarfile.TarInfo(E);C.size=len(B);D.addfile(C,io.BytesIO(B))
	return A.getvalue()
def unpack(data,to):
	with tarfile.open(fileobj=io.BytesIO(data))as A:A.extractall(to,filter='data')
def why(text):
	A=[]
	for B in re.split('Traceback \\(most recent call last\\):',text)[1:]:D=re.findall('File "[^"]*?([\\w-]+)\\.py", line (\\d+)',B);C=re.search('^([A-Za-z_][\\w.]*(?:Error|Exception|Exit|Interrupt|Expired))\\b',B,re.M);A.append(f"{C.group(1)if C else"error"} at {" < ".join(f"{A}:{B}"for(A,B)in D[::-1][:3])}")
	return'; '.join(dict.fromkeys(A))[:600]
def go(cmd,cwd,log,limit):
	A={A:B for(A,B)in os.environ.items()if A!='LOCK'};A.update(PYTHONDONTWRITEBYTECODE='1',LOCKED='1')
	try:return subprocess.run(cmd,cwd=cwd,env=A,stdout=log,stderr=subprocess.STDOUT,timeout=limit).returncode
	except subprocess.TimeoutExpired:return'too slow'
def run(data,state):
	S='.new';R='state.bin';H=state;D=data
	if not keys():sys.exit(_D)
	I=openbox(os.path.join(HERE,'app.bin'))
	if I is _A:sys.exit('the lock was made for another key: run the lock job, then publish again')
	B=tempfile.mkdtemp(prefix='w')
	try:
		unpack(I,B);C=os.path.join(B,SUB);os.makedirs(C,exist_ok=_B);E,J=os.path.join(H,R),os.path.exists(os.path.join(H,R))
		if J:
			K=openbox(E)
			if K is _A:print('saved memory was made with another key: starting it fresh')
			else:unpack(K,C)
		for A in PUBLIC+INONLY+([]if J else PRIVATE):
			if os.path.exists(os.path.join(D,A)):shutil.copy(os.path.join(D,A),os.path.join(C,A))
		L=False
		with open(os.path.join(B,'.log'),'w+',encoding='utf-8',errors='replace')as F:
			for(M,N,O)in STEPS:
				P=go([sys.executable,os.path.join(B,M),C],B,F,N);F.flush()
				if P:
					print('step',STEPS.index([M,N,O])+1,'stopped:',P)
					if O:L=_B;break
			F.seek(0)
			if(T:=why(F.read())):print('problems:',T)
		Q=os.path.join(B,'health.txt')
		if os.path.exists(Q):print('health:',re.sub('[^\\w :,./%-]','',open(Q).read())[:600])
		if L:sys.exit('scan failed')
		for A in PUBLIC:
			G,U=(open(A,_C).read()if os.path.exists(A)else _A for A in(os.path.join(C,A),os.path.join(D,A)))
			if G is not _A and G!=U:open(os.path.join(D,A),'wb').write(G)
		V={A:open(os.path.join(C,A),_C).read()for A in PRIVATE if os.path.exists(os.path.join(C,A))}
		with open(E+S,'wb')as A:A.write(seal(raw(keys()[0][1].public_key()),pack(V)))
		os.replace(E+S,E)
		for A in PRIVATE:
			if os.path.exists(os.path.join(D,A)):os.remove(os.path.join(D,A))
		print('scan ok')
	finally:shutil.rmtree(B,ignore_errors=_B)
def key():
	A=[{'slot':A,'pub':base64.b64encode(raw(B.public_key())).decode()}for(A,B)in keys()]
	if not A:sys.exit(_D)
	json.dump({'v':1,'keys':A},open(os.path.join(HERE,'lock.json'),'w'),indent=1);print('keys ready:',len(A))
def check():
	B='out';C=openbox(os.path.join(HERE,'check.bin'))
	if C is _A:sys.exit("can't open the test")
	A=tempfile.mkdtemp(prefix='w');unpack(C,A);os.makedirs(os.path.join(A,B),exist_ok=_B)
	with open(os.path.join(A,B,'log.txt'),'w')as F:print('test finished:',go([sys.executable,os.path.join(A,'main.py')],A,F,780))
	D={}
	for(G,J,H)in os.walk(os.path.join(A,B)):
		for I in H:E=os.path.join(G,I);D[os.path.relpath(E,os.path.join(A,B))]=open(E,_C).read()
	open(os.path.join(HERE,'out.bin'),'wb').write(seal(open(os.path.join(A,'reply.pub'),_C).read(),pack(D)))
if __name__=='__main__':m=sys.argv[1]if len(sys.argv)>1 else'run';{'key':key,'check':check}[m]()if m!='run'else run(sys.argv[2],sys.argv[3])