import sys, re, http.cookiejar, urllib.request, urllib.parse, os, json

BASE="https://2cfdca783cf9.vpd.do"
UA={"User-Agent":"Mozilla/5.0 static-analysis-readonly"}

def mkopener():
    jar=http.cookiejar.CookieJar()
    op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
    return op, jar

def req(op, method, path, data=None, headers=None, timeout=20):
    h=dict(UA)
    if headers: h.update(headers)
    r=urllib.request.Request(BASE+path, data=data, headers=h, method=method)
    try:
        resp=op.open(r, timeout=timeout)
        body=resp.read()
        return resp.status, dict(resp.headers), body, resp.geturl()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read(), path

def login(op, user, pw):
    st,hd,body,url=req(op,"GET","/ingresar")
    m=re.search(rb'name="_csrf" value="([^"]+)"', body)
    csrf=m.group(1).decode()
    data=urllib.parse.urlencode({"_csrf":csrf,"usuario":user,"clave":pw}).encode()
    st,hd,body,url=req(op,"POST","/ingresar",data=data,
        headers={"Content-Type":"application/x-www-form-urlencoded","Referer":BASE+"/ingresar"})
    return csrf, st, url

def save(name, body):
    path=os.path.join("evidencia", name)
    with open(path,"wb") as f: f.write(body if isinstance(body,bytes) else body.encode())
    return len(body)

if __name__=="__main__":
    user,pw,tag=sys.argv[1],sys.argv[2],sys.argv[3]
    op,jar=mkopener()
    csrf,st,url=login(op,user,pw)
    print(f"# LOGIN {tag}: status={st} url={url} csrf={csrf}")
    for c in jar:
        print(f"# COOKIE {c.name} path={c.path} secure={c.secure} httponly={c.has_nonstandard_attr('HttpOnly')} samesite={c._rest.get('SameSite')}")
    # GET-only read-only probes
    paths=["/","/salas","/escucha"]
    for p in paths:
        st,hd,body,url=req(op,"GET",p)
        fn=f"{tag}{p.rstrip('/').replace('/','_') or '_root'}.html"
        save(fn,body)
        ct=hd.get("Content-Type","")
        print(f"GET {p} -> {st} ct={ct} len={len(body)} loc={hd.get('Location','')} file={fn}")
