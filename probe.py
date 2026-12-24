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
for h,ps in (("https://www.poetry.co.za",["/products/shelly-lace-dress/108761284-C01.html","/products/tanita-printed-maxi-dress/109136557-C99.html"]),("https://www.capeunionmart.co.za",["/products/k-way-womens-echo-ecotherm-puffer-jacket/108201310-C52.html","/products/k-way-mens-summit-welded-down-puffer-jacket/108151379-C01.html"])):
    for p in ps:
        t=page(h,p);chunks=re.findall(r'self\.__next_f\.push\(\[1,("(?:[^"\\]|\\.)*")\]\)',t);x="".join(json.loads(c) for c in chunks);print("   chunks",len(chunks),len(x))
        print("   prices",collections.Counter(re.findall(r'"list_price":("?[\d.]+"?|null),.{0,200}?"sale_price":("?[\d.]+"?|null)',x)).most_common(6))
        i=x.find('"list_price"');print("   FIRST",x[max(0,i-3500):i+1200]);j=x.find('"list_price"',i+20);print("   SECOND",x[max(0,j-1300):j+900])
