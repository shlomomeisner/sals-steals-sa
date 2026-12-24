
import json,re,os,time,urllib.request,html,io,subprocess
from concurrent.futures import ThreadPoolExecutor
import collections
C=json.load(open("cand.json"));os.makedirs("o",exist_ok=True)
UA="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36"
def get(u):
    try:return urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":UA,"Accept":"image/jpeg,image/png,*/*"}),timeout=30).read(6000000)
    except Exception as e:return b""
def one(store):
    r=[]
    for c in [c for c in C if c["s"]==store]:
        u=c["im"];u="https:"+u if u.startswith("//") else u
        u=u+("&" if "?" in u else "?")+"width=360" if "cdn.shopify" in u else u.replace("$large$","w=360")
        b=get(u);desc=""
        if b:open("o/%s.img"%c["id"],"wb").write(b)
        if "?variant=" in c["u"] and c["k"]!="top":
            time.sleep(.6)
            try:
                j=json.loads(get(c["u"].split("?")[0]+".js"));desc=re.sub(r"\s+"," ",html.unescape(re.sub("<[^>]+>"," ",j.get("description") or "")))[:900]
            except Exception:pass
        r.append(dict(id=c["id"],d=desc,ok=bool(b)));time.sleep(.2)
    return r
with ThreadPoolExecutor(12) as p:R=[x for l in p.map(one,sorted({c["s"] for c in C})) for x in l]
json.dump(R,open("o/desc.json","w"));print(len(R),sum(x["ok"] for x in R),sum(bool(x["d"]) for x in R))
