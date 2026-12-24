
import json,re,os,time,urllib.request,urllib.parse,html,gzip,subprocess
from concurrent.futures import ThreadPoolExecutor
UA="BeatIT-deals/1.0 (https://beatitdeals.co.za; beatitdeals@gmail.com)"
BR="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36"
def get(u,ua=BR):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":ua,"Accept":"*/*"}),timeout=25);b=r.read(6000000)
        return gzip.decompress(b) if b[:2]==b"\x1f\x8b" else b
    except Exception as e: return b""
os.makedirs("o",exist_ok=True)
st,ex=json.load(open("names.json"));slug=lambda n:re.sub(r"[^a-z0-9]+","-",n.lower()).strip("-")
def save(n,k,b,src):
    if len(b)<150: return None
    e="svg" if b"<svg" in b[:3000] else "png" if b[:4]==b"\x89PNG" else "jpg" if b[:2]==b"\xff\xd8" else "webp" if b[8:12]==b"WEBP" else "avif" if b[4:8]==b"ftyp" else "gif" if b[:3]==b"GIF" else ""
    if not e: return None
    f=f"{slug(n)}__{k}.{e}";open("o/"+f,"wb").write(b);return (f,src[:200])
def attr(t,k):
    m=re.search(r"(?i)(?<![\w-])"+k+r"\s*=\s*([\"'])(.*?)\1",t,re.S);return html.unescape(m[2]) if m else ""
def one(x):
    n,d=x;base="https://"+d;t=get(base+"/").decode("utf8","replace");out=[];c=[]
    if d.startswith(("bathu","levi")) or True:
        for m in re.finditer(r"<img\b[^>]*>",t):
            g=m[0]
            if re.search(r"(?i)logo",g) or n.lower() in attr(g,"alt").lower() and m.start()<len(t)*.4 and "header" in t[max(0,m.start()-1500):m.start()].lower():
                s=attr(g,"src") or attr(g,"data-src") or attr(g,"srcset").split(" ")[0]
                if s and not s.startswith("data:") and not re.search("(?i)payfast|visa|payflex|mastercard|payjust|footer-pay|trust",g): c.append(urllib.parse.urljoin(base,s))
        for m in re.findall(r'"logo"\s*:\s*(?:\{[^{}]*?"url"\s*:\s*)?"([^"]+)"',t): c.append(urllib.parse.urljoin(base,m.replace("\\/","/")))
        k=0
        for u in dict.fromkeys(c):
            if k>=3: break
            u=re.sub(r"([?&])width=\d+",r"\1width=600",u);r=save(n,"s%d"%k,get(u),u)
            if r: out.append(r);k+=1
        k=0
        for m in re.finditer(r"<svg\b.*?</svg>",t,re.S):
            near=t[max(0,m.start()-500):m.start()]+m[0][:400]
            if re.search(r"(?i)logo",near) and len(m[0])>500 and k<2:
                v=m[0]
                if "xmlns=" not in v[:v.find(">")]: v=v.replace("<svg",'<svg xmlns="http://www.w3.org/2000/svg"',1)
                out.append(save(n,"i%d"%k,v.encode(),"inline svg"));k+=1
    return n,len(t),out

Q={"Nike":["Logo NIKE.svg","Nike swoosh logo svg"],"ASICS":["Asics Logo","asics logo svg"],"Anta":["Anta Sports logo","ANTA logo svg"],"Crocs":["Crocs wordmark","Crocs logo svg"],"Ellesse":["Ellesse logo","ellesse svg"],"Falke":["Falke logo","FALKE KGaA"],"On":["On Running logo","On (company) logo","On Holding logo"],"Saucony":["Saucony logo","saucony svg"],"Umbro":["Umbro logo","umbro svg"],"Vans":["Vans logo svg","Vans-logo"],"JD Sports":["JD Sports logo","JD sports fashion logo"],"Hugo Boss":["Hugo Boss logo","BOSS logo svg Hugo"],"The Athlete's Foot":["Athlete's Foot logo"],"Tekkie Town":["Tekkie Town logo"],"Fila":["Fila logo svg"],"Timberland":["Timberland logo svg"]}
D={"Poetry":"www.poetry.co.za","JD Sports":"www.jdsports.co.za","The Athlete's Foot":"theathletesfoot.co.za","Anta":"anta.com","Umbro":"umbro.com","Ellesse":"ellesse.com","Falke":"falke.com","Saucony":"saucony.com","Vans":"vans.com","On":"on.com","Crocs":"crocs.com","Hugo Boss":"hugoboss.com","Tekkie Town":"tekkietown.co.za","Studio 88":"studio-88.co.za"}
for n,qs in Q.items():
    k=0
    for q in qs:
        time.sleep(2)
        b=get("https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode({"action":"query","format":"json","generator":"search","gsrsearch":q,"gsrnamespace":6,"gsrlimit":8,"prop":"imageinfo","iiprop":"url","iiurlwidth":500}),UA)
        try:P=sorted(json.loads(b)["query"]["pages"].values(),key=lambda p:p["index"])
        except Exception: print(n,q,b[:150]);continue
        for p in P:
            if k<4 and re.search(r"(?i)\.(svg|png)$",p["title"]) and re.search("(?i)"+re.escape(n.split(" ")[0].replace("The","Athlete")),p["title"]):
                time.sleep(1);i=p["imageinfo"][0];r=save(n,"w%d"%k,get(i.get("thumburl") or i["url"],UA),p["title"])
                if r:print(n,r);k+=1
for n,d in D.items():
    r=save(n,"f",get("https://www.google.com/s2/favicons?domain="+d+"&sz=256"),d);print(n,r)
for n,h in (("Poetry","https://www.poetry.co.za"),("JD Sports","https://www.jdsports.co.za"),("The Athlete's Foot","https://theathletesfoot.co.za"),("Tekkie Town","https://www.tekkietown.co.za"),("Hugo Boss","https://www.hugoboss.com/za/en/home")):
    t=get(h).decode("utf8","replace");print(n,len(t),list(dict.fromkeys(re.findall(r'(?i)[^"\'\s(\\]*logo[^"\'\s)\\]*\.(?:svg|png|webp|jpg)[^"\'\s)\\]*',t)))[:14],[m[:200] for m in re.findall(r'<link[^>]*icon[^>]*>',t)][:5])
    k=0
    for m in re.finditer(r"<svg\b.*?</svg>",t,re.S):
        vb=re.search(r'viewBox="[\d.\-]+ [\d.\-]+ ([\d.]+) ([\d.]+)"',m[0])
        if vb and float(vb[1])>2.2*float(vb[2]) and len(m[0])>900 and k<4:
            v=m[0]
            if "xmlns=" not in v[:v.find(">")]: v=v.replace("<svg",'<svg xmlns="http://www.w3.org/2000/svg"',1)
            save(n,"i%d"%k,v.encode(),"");k+=1
