import re,time,urllib.request,pathlib
O=pathlib.Path(__file__).parent/"raw/grain_pages"; H="https://esmis.nal.usda.gov"
for p in range(0,8):
    f=O/f"p{p}.html"
    if not f.exists(): time.sleep(1); f.write_bytes(urllib.request.urlopen(urllib.request.Request(f"{H}/publication/grain-stocks?page={p}",headers={"User-Agent":"research-script"}),timeout=30).read())
    t=f.read_text(encoding="utf-8",errors="replace"); L=re.findall(r'href="([^"]*release-files[^"]*)"',t); D=re.findall(r'<time[^>]*datetime="(\d{4}-\d\d-\d\d)',t); print(p,len(L),D[:12]); 
    for r in re.findall(r"<tr.*?</tr>",t,re.S):
        l=re.findall(r'href="([^"]*release-files[^"]*)"',r); d=re.findall(r'datetime="(\d{4}-\d\d-\d\d)',r)
        if l and not any(x.lower().endswith(".txt") for x in l): print("  no txt:",d,[x.split("/")[-1] for x in l])
