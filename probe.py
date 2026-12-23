import urllib.request,urllib.error,urllib.robotparser,re,gzip,time
UA="Mozilla/5.0 (compatible; BeatIT-deals/1.0; +https://shlomomeisner.github.io/sals-steals-sa/about.html)"
def get(u):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":UA,"Accept":"text/html,*/*","Accept-Language":"en-ZA"}),timeout=40);b=r.read()
        if b[:2]==b"\x1f\x8b":b=gzip.decompress(b)
        return r.status,r.url,b.decode("utf8","replace")
    except urllib.error.HTTPError as e:return e.code,u,e.read().decode("utf8","replace")[:300]
    except Exception as e:return 0,u,repr(e)
P={"https://www.poetrystores.co.za":["/","/products/jiselle-dress/108706213-C29.html"],
"https://www.capeunionmart.co.za":["/","/products/k-way-mens-wedge-shell-jacket/108166160-C99.html"],
"https://www.woolworths.co.za":["/cat/Women/_/N-rxp5fpZ1z12x0o","/browse/quality-sale-specials"]}
for h,ps in P.items():
    s,f,b=get(h+"/robots.txt");print("=====",h,"robots",s,f);print(b[:3500])
    rp=urllib.robotparser.RobotFileParser();rp.parse(b.splitlines() if s==200 else [])
    for p in ps:
        if s!=200 or not rp.can_fetch(UA,h+p):print("--",p,"not allowed, or no robots answer: not opened");continue
        time.sleep(5);c,f,t=get(h+p);print("--",p,c,f,len(t),"R-prices",len(re.findall(r"R\s?\d[\d ,]*\.\d\d",t)))
        L=sorted(set(re.findall(r'href="([^"#?]+)"',t)));print("  product links",[x for x in L if re.search(r"/products?/|/prod/",x)][:6],"other",[x for x in L if re.search(r"(?i)sale|promo|k-way|witchery|special",x)][:25])
        print("  scripts",re.findall(r'<script[^>]*(?:id|type)="([^"]+)"',t)[:12]);m=re.search(r"priceCurrency|wasPrice|R\s?\d[\d ,]*\.\d\d",t);i=m.start() if m else 0;print("  near price:",re.sub(r"\s+"," ",t[max(0,i-900):i+900]))
