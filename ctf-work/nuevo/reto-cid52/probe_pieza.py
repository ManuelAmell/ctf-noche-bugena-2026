import sys; sys.path.insert(0,".")
import explore as E
op,jar=E.mkopener()
E.login(op,"curaduria","Cinta-Magnetica-2027")
for p in ["/salas/reservada/piezas/RV-003","/salas/reservada/piezas/RV-001","/salas/reservada/piezas/RV-002"]:
    st,hd,body,url=E.req(op,"GET",p)
    fn="curaduria"+p.replace("/","_")+".html"
    E.save(fn,body)
    print(f"GET {p} -> {st} len={len(body)} ct={hd.get('Content-Type','')}")
