#!/bin/bash
set -e
cd /home/amell/orca/projects/CVT/ctf-work/nuevo/reto-cid50/
B=https://beb96e04e360.vpd.do
source work/csrf.sh
CT=$(csrf_of work/jar_t.txt); CF=$(csrf_of work/jar_f.txt)
echo "[*] opening AY-4FFV9 as tesoreria"
curl -sS -b work/jar_t.txt -o /dev/null -w "open HTTP %{http_code} -> %{redirect_url}\n" \
  -H "X-CSRF-Token: $CT" --data-urlencode "_csrf=$CT" --data-urlencode "acta=AY-4FFV9" "$B/ceremonias"
ST=$(curl -sS -b work/jar_t.txt -H "Accept: application/json" "$B/ceremonia/estado")
echo "[*] state: $ST"
CID=$(echo "$ST" | python3 -I -c "import sys,json;print(json.load(sys.stdin).get('ceremonia') or '')")
echo "[*] ceremonia id = $CID"
[ -z "$CID" ] && { echo "NO CEREMONY (blocked). abort"; exit 1; }
echo "$CID" > work/cid.txt
echo "[*] fiscalia enters"
curl -sS -b work/jar_f.txt -o /dev/null -w "entrar HTTP %{http_code}\n" \
  -H "X-CSRF-Token: $CF" --data-urlencode "_csrf=$CF" "$B/ceremonia/$CID/entrar"
echo "[*] waiting for fase=clave"
for i in $(seq 1 40); do
  ST=$(curl -sS -b work/jar_t.txt -H "Accept: application/json" "$B/ceremonia/estado")
  F=$(echo "$ST" | python3 -I -c "import sys,json;print(json.load(sys.stdin).get('fase'))")
  echo "   fase=$F"
  [ "$F" = "clave" ] && break
  sleep 2
done
echo "[*] downloading halves"
curl -sS -b work/jar_t.txt "$B/ceremonia/$CID/mitad" -o work/live_tes.apng
curl -sS -b work/jar_f.txt "$B/ceremonia/$CID/mitad" -o work/live_fis.apng
file work/live_tes.apng work/live_fis.apng
python3 -I work/decode_half.py work/live_tes.apng work/live_tes_dec.png
python3 -I work/decode_half.py work/live_fis.apng work/live_fis_dec.png
echo "[*] DONE - view work/live_tes_dec.png and work/live_fis_dec.png"
