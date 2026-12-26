import sys, re, http.cookiejar, urllib.request, urllib.parse, urllib.error, json, os

BASE="https://2cfdca783cf9.vpd.do"
user, pw, tag = sys.argv[1], sys.argv[2], sys.argv[3]
paths = sys.argv[4:]
jar = http.cookiejar.CookieJar()
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
def req(path, method="GET", data=None, extra=None):
    headers={"User-Agent":"Mozilla/5.0 static-analysis"}
    if extra: headers.update(extra)
    if data is not None:
        headers["Content-Type"]="application/x-www-form-urlencoded"
        headers["Referer"]=BASE+path
        data=urllib.parse.urlencode(data).encode()
    r=urllib.request.Request(BASE+path, data=data, headers=headers, method=method)
    try:
        resp=op.open(r, timeout=20)
        return resp.status, dict(resp.headers), resp.read().decode('utf-8','replace'), resp.geturl()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read().decode('utf-8','replace'), e.geturl()
st,h,b,u=req("/ingresar")
csrf=re.search(r'name="_csrf" value="([^"]+)"', b).group(1)
st,h,b,u=req("/ingresar", "POST", {"_csrf":csrf,"usuario":user,"clave":pw}, {"Referer":BASE+"/ingresar"})
print(f"LOGIN {tag} status={st} url={u}")
os.makedirs(f"auth-{tag}", exist_ok=True)
for p in paths:
    st,h,b,u=req(p)
    fn=f"auth-{tag}/"+p.strip('/').replace('/','_')+".txt" if p!="/" else f"auth-{tag}/index.txt"
    with open(fn,"w") as f:
        f.write(f"URL: {u}\nSTATUS: {st}\n")
        for k,v in h.items():
            if k.lower() in ('location','set-cookie','content-type','content-length','www-authenticate'): f.write(f"{k}: {v}\n")
        f.write("\n"+b)
    print(f"{tag} GET {p} -> {st} {len(b)} bytes {fn} loc={h.get('Location','')}")
