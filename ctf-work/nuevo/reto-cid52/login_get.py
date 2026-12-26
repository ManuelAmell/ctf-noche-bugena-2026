import sys, re, http.cookiejar, urllib.request, urllib.parse, os

BASE="https://2cfdca783cf9.vpd.do"
user, pw, tag = sys.argv[1], sys.argv[2], sys.argv[3]
jar = http.cookiejar.CookieJar()
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
def get(path):
    req=urllib.request.Request(BASE+path, headers={"User-Agent":"Mozilla/5.0 static-analysis"})
    return op.open(req, timeout=20).read().decode('utf-8','replace')
html=get("/ingresar")
m=re.search(r'name="_csrf" value="([^"]+)"', html)
csrf=m.group(1)
data=urllib.parse.urlencode({"_csrf":csrf,"usuario":user,"clave":pw}).encode()
req=urllib.request.Request(BASE+"/ingresar", data=data, headers={"User-Agent":"Mozilla/5.0 static-analysis","Content-Type":"application/x-www-form-urlencoded","Referer":BASE+"/ingresar"})
resp=op.open(req, timeout=20)
body=resp.read().decode('utf-8','replace')
open(f"after-login-{tag}.html","w").write(body)
print("URL", resp.geturl(), "status", resp.status)
for c in jar:
    print("COOKIE", c.name, "path="+c.path, "secure="+str(c.secure), "httponly="+str(c.has_nonstandard_attr('HttpOnly')))
print("LEN", len(body))
print(body[:2500])
