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
for h in ("https://www.poetry.co.za","https://www.capeunionmart.co.za"):
    print("=====",h);t=page(h,"/sitemap.xml");subs=re.findall(r"<loc>([^<]+)",t);print(len(subs),subs[:12]);cats=[] if subs and subs[0].endswith(".xml") else subs
    for u in subs[:6]:
        if u.endswith(".xml") and u.startswith(h):
            x=page(h,u[len(h):]);L=re.findall(r"<loc>([^<]+)",x);o=[y for y in L if "/products/" not in y];print("   total",len(L),"not products",len(o),o[:12]);cats+=o
    S=[c for c in cats if re.search(r"(?i)sale|promo|clearance|k-?way",c)];print("SALE-LIKE",S[:40])
    home=page(h,"/");L=sorted(set(re.findall(r'href=\\?"(/[^"\\?#]*)',home)));print("home links",L[:70])
    pick=[c[len(h):] for c in S if c.startswith(h)] or [x for x in L if re.search("(?i)sale|promo",x)]
    for p in pick[:1]:
        t=page(h,p);print("product urls",len(set(re.findall(r"/products/[^\"\\ ?<]+\.html",t))),collections.Counter(re.findall(r'\\?"([A-Za-z_]*[Pp]rice[A-Za-z_]*)\\?"',t)).most_common(20));show(t,r"/products/[^\"\\ ?<]+\.html",2,900);show(t,r"(?i)strikethrough|listPrice|salePrice|wasPrice",2,500)
h="https://www.woolworths.co.za";print("=====",h);t=page(h,"/browse/quality-sale-specials");print("witchery",len(re.findall("(?i)witchery",t)),collections.Counter(re.findall(r'\\?"([A-Za-z_]*[Pp]rice[A-Za-z_]*)\\?"',t)).most_common(20));show(t,"(?i)witchery",2,400)
