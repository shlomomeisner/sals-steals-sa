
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
with ThreadPoolExecutor(8) as p: R=list(p.map(one,st))
def wiki(n):
    q={"On":"On running shoes logo","Hoka":"Hoka One One logo","Anta":"Anta Sports logo","Fila":"Fila logo","GANT":"Gant logo clothing","Diesel":"Diesel clothing logo","Falke":"Falke logo","Brooks":"Brooks Sports logo","Vans":"Vans shoes logo","Converse":"Converse shoes logo","PEP":"PEP stores logo"}.get(n,n+" logo")
    u="https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode({"action":"query","format":"json","generator":"search","gsrsearch":q+" filetype:drawing|bitmap","gsrnamespace":6,"gsrlimit":5,"prop":"imageinfo","iiprop":"url","iiurlwidth":500})
    try: P=sorted(json.loads(get(u,UA))["query"]["pages"].values(),key=lambda p:p["index"])
    except Exception as e: return n,0,[]
    out=[]
    for k,p in enumerate([p for p in P if re.search(r"(?i)logo|"+re.escape(n),p["title"])][:3]):
        time.sleep(.5);i=p["imageinfo"][0];r=save(n,"w%d"%k,get(i.get("thumburl") or i["url"],UA),p["title"])
        if r: out.append(r)
    return n,1,out
good=lambda r:any(x and not x[0].endswith("gif") for x in r[2])
R+=[wiki(n) for n in ex+[r[0] for r in R if not good(r)]]
for r in R: print(json.dumps(r))
