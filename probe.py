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

def text(t):return re.sub(r"\s+"," ",re.sub(r"<[^>]+>"," ",re.sub(r"(?s)<(script|style).*?</\1>"," ",t)))
for h,want in (("https://www.capeunionmart.co.za",r"cloudburst|k-way.*jacket"),("https://www.poetry.co.za",r"dress|sandal")):
    x=page(h,"/sitemap.xml");L=[u for u in re.findall(r"<loc>([^<]+)",x) if "/products/" in u];kw=[u for u in L if "k-way" in u];print("PRODUCTS",len(L),"k-way",len(kw),L[:3],re.findall(r"<lastmod>([^<]+)",x)[:2])
    pick=[u for u in L if re.search(want,u)];pick=pick[:2]+pick[len(pick)//2:len(pick)//2+2]+pick[-1:]
    for u in pick:
        t=page(h,u[len(h):]);b=text(t);i=b.find(" R ");m=re.search(r"R\s?\d[\d ,]*(?:\.\d\d)?",b);print("   VISIBLE",b[max(0,m.start()-250):m.start()+350] if m else b[:300])
        print("   PRICE KEYS",collections.Counter(re.findall(r'\\?"([A-Za-z_]*(?:[Pp]rice|[Pp]romo)[A-Za-z_]*)\\?"\s*:',t)).most_common(25))
        for k in ("priceRanges","tieredPrices","productPromotions","listPrice","c_[a-zA-Z]*[Pp]rice"):show(t,k,1,300)
        print("   LD",[y[:900] for y in re.findall(r'(?s)application/ld\+json[^>]*>(.*?)</script>',t)][:2])
