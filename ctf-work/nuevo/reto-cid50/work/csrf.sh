csrf_of(){ grep yarumo_sesion "$1" | awk '{print $NF}' | cut -d. -f1 | tr '_-' '/+' | base64 -d 2>/dev/null | python3 -I -c "import sys,json;print(json.load(sys.stdin)['_csrf'])"; }
