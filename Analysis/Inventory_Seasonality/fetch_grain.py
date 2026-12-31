"""USDA NASS Grain Stocks: text releases from ESMIS (robots.txt allows these paths), one request a second."""
import re,time,urllib.request,pathlib,sys
O=pathlib.Path(sys.argv[1]); H="https://esmis.nal.usda.gov"
def get(u):
    time.sleep(1)
    with urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"research-script"}),timeout=30) as r: return r.read()
L=set()
for p in range(0,10):
    t=get(f"{H}/publication/grain-stocks?page={p}").decode("utf-8","replace"); new=re.findall(r'href="([^"]*release-files[^"]*\.(?:txt|TXT))"',t); L|=set(new); print("page",p,len(new),len(L),flush=True)
for u in sorted(L):
    f=O/(re.sub(r"\W+","_",u.split("release-files/")[1])+".txt")
    if not f.exists(): f.write_bytes(get(u if u.startswith("http") else H+u))
print("files",len(list(O.glob("*.txt"))))
