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
h="https://www.woolworths.co.za"
for n in ("country-road-trenery-witchery-politix-sale",):
    c,f,b=get("https://content.woolworthsstatic.co.za/sitemap/"+n+".xml");U=re.findall(r"<loc>([^<]+)",b);W=[k for k in U if re.search("(?i)witchery",k)];print("SM",n,c,len(U),U[:4],"witchery",len(W),W[:12])
    for k in [z for z in W if z.endswith("/witchery") or "witchery/women/clothing/dresses" in z][:2]:
        t=page(h,k.replace(h,""));b=text(t);print("  KEYS",collections.Counter(re.findall(r'\\?"([A-Za-z_]*(?:[Pp]rice|[Ss]ave)[A-Za-z_]*)\\?"\s*:',t)).most_common(25),"prod links",len(set(re.findall(r'/prod/[^"\\ ]+',t))),list(set(re.findall(r'/prod/[^"\\ ]+',t)))[:3],"rands",re.findall(r"R\s?\d[\d ,.]+",b)[:12]);print("  TEXT",b[:300])
for p in ("/cat/Women/_/N-rxp5fpZ1z12x0o",):
    t=page(h,p);b=text(t);print("  prod links",list(set(re.findall(r'/prod/[^"\\ ]+',t)))[:3],"rands",re.findall(r"R\s?\d[\d ,.]+",b)[:12])
