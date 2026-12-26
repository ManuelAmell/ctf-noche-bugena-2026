import sys,re,http.cookiejar,urllib.request,urllib.parse,urllib.error,base64,json
BASE="https://2cfdca783cf9.vpd.do"
user,pw,tag=sys.argv[1],sys.argv[2],sys.argv[3]
jar=http.cookiejar.CookieJar()
op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
def req(path, method="GET", data=None, extra=None, redirect=True):
    headers={"User-Agent":"Mozilla/5.0 static-analysis"}
    if extra: headers.update(extra)
    if data is not None:
        headers["Content-Type"]="application/x-www-form-urlencoded"; headers["Referer"]=BASE+"/ingresar"
        data=urllib.parse.urlencode(data).encode()
    r=urllib.request.Request(BASE+path, data=data, headers=headers, method=method)
    try:
        resp=op.open(r,timeout=20)
        return resp.status,dict(resp.headers),resp.read().decode('utf-8','replace')
    except urllib.error.HTTPError as e:
        return e.code,dict(e.headers),e.read().decode('utf-8','replace')
st,h,b=req("/ingresar")
csrf=re.search(r'name="_csrf" value="([^"]+)"',b).group(1)
st,h,b=req("/ingresar","POST",{"_csrf":csrf,"usuario":user,"clave":pw})
for c in jar:
    print("COOKIE",c.name,c.value)
    parts=c.value.split('.')
    try:
        payload=parts[1]; payload+='='*(-len(payload)%4); print("PAYLOAD",base64.urlsafe_b64decode(payload).decode())
    except Exception as e: print("decode err",e)
paths=["/salas","/salas/litoral","/salas/reservada","/escucha","/escucha/AL-7PCW-6WEU","/escucha/AL-7PCW-6WEU/audio","/salas/litoral/abrir","/salas/reservada/abrir","/salas/litoral/piezas","/salas/reservada/piezas","/salas/reservada/cintas","/cintas","/coleccion","/api","/api/salas","/api/escucha","/static/"]
for p in paths:
    st,h,b=req(p,"HEAD")
    print(f"HEAD {p} -> {st} allow={h.get('Allow','')} loc={h.get('Location','')} ct={h.get('Content-Type','')} len={h.get('Content-Length','')}")
