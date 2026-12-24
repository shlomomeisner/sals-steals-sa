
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


for n,fs in {"ASICS":["Asics Logo.svg","ASICS logo.svg","Asics logo.svg"],"Saucony":["Saucony Logo.svg","Saucony logo.svg","Saucony-logo.svg"],"Ellesse":["Ellesse logo.svg","Ellesse Logo.svg","Ellesse-logo.svg"],"Umbro":["Umbro logo (current).svg","Umbro logo.svg"],"JD Sports":["JD Sports logo.svg","JD Sports Logo.svg"],"Poetry":["Poetry logo.svg"],"Hoka":["Hoka One One logo.svg"],"On":["On Running logo.svg","On-running-logo.svg"]}.items():
    for k,f in enumerate(fs):
        time.sleep(3);b=get("https://commons.wikimedia.org/wiki/Special:FilePath/"+urllib.parse.quote(f)+"?width=500",UA);print(n,f,len(b),save(n,"c%d"%k,b,f))
print(save("ASICS","f",get("https://www.google.com/s2/favicons?domain=asics.com&sz=256"),""))
t=get("https://www.poetry.co.za").decode("utf8","replace");print(re.findall(r'<img[^>]*>',t)[:4]);print([m[:300] for m in re.findall(r'(?s)<header.*?</header>',t)][:1]);print([u for u in re.findall(r'https?://[^"\\ ]+\.(?:svg|png|webp)[^"\\ ]*',t)][:10])
for k,m in enumerate(list(re.finditer(r"<svg\b.*?</svg>",t,re.S))[:6]): print(k,len(m[0]),m[0][:120]);save("Poetry","i%d"%k,m[0].replace("<svg",'<svg xmlns="http://www.w3.org/2000/svg"',1).encode(),"")
