import urllib.request,urllib.error,urllib.robotparser,re,gzip,time,collections
UA="Mozilla/5.0 (compatible; BeatIT-deals/1.0; +https://beatitdeals.co.za/about.html)"
def get(u):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":UA,"Accept":"text/html,*/*","Accept-Language":"en-ZA"}),timeout=60);b=r.read()
        if b[:2]==b"\x1f\x8b":b=gzip.decompress(b)
        return r.status,r.url,b.decode("utf8","replace")
    except urllib.error.HTTPError as e:return e.code,u,""
    except Exception as e:return 0,u,""
R={}
def page(h,p):
    if h not in R:
        c,f,b=get(h+"/robots.txt");rp=urllib.robotparser.RobotFileParser();rp.parse(b.splitlines() if c==200 else ["User-agent: *","Disallow: /"]);R[h]=rp;print(h,"robots",c,re.findall(r"(?i)sitemap:\s*(\S+)",b))
    if not R[h].can_fetch(UA,h+p):print("--",p,"not allowed");return ""
    time.sleep(4);c,f,t=get(h+p);print("--",p,c,f,len(t));return t
def show(t,rx,n=2,w=700):
    for m in list(re.finditer(rx,t))[:n]:print("   >>",re.sub(r"\s+"," ",t[max(0,m.start()-w):m.start()+w]))



import json
h="https://www.woolworths.co.za"
r=urllib.request.Request("https://content.woolworthsstatic.co.za/sitemap/index.xml",headers={"User-Agent":"Mozilla/5.0"})
try:
    x=urllib.request.urlopen(r,timeout=30).read(3000000).decode("utf-8","ignore")
except Exception as e: x="";print("index",e)
L=re.findall(r"<loc>([^<]+)",x);print("INDEX",len(L),L[:40])
got=0
for u in L:
    if not re.search("(?i)prod|fashion|women|cat",u) or got>=6: continue
    got+=1
    try:
        b=urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0"}),timeout=60).read(60000000)
        if b[:2]==b"\x1f\x8b":
            import gzip;b=gzip.decompress(b)
        b=b.decode("utf-8","ignore")
    except Exception as e: print("SM",u,e);continue
    U=re.findall(r"<loc>([^<]+)",b);W=[k for k in U if re.search("(?i)witchery",k)];print("SM",u,len(U),U[:3],"witchery",len(W),W[:5],re.findall("<lastmod>([^<]+)",b)[:2])
    for k in (W[:2] or [z for z in U if "/prod/" in z][:1]):
        t=page(h,k.replace(h,"").replace("http://www.woolworths.co.za",""));print("  KEYS",collections.Counter(re.findall(r'\\?"([A-Za-z_]*(?:[Pp]rice|[Ss]ave|[Pp]romo)[A-Za-z_]*)\\?"\s*:',t)).most_common(25));print("  TEXT",text(t)[:500])
        for y in re.findall(r'(?s)application/ld\+json[^>]*>(.*?)</script>',t)[:3]: print("  LD",y[:900])
        for q in ("wasPrice","priceMax","p10","p30","p_pl"): show(t,q,1,300)
        time.sleep(3)
