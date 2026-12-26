import sys; sys.path.insert(0,".")
import explore as E
for user,pw,tag in [("oyente","Marimba-Al-Alba-2027","oyente"),("curaduria","Cinta-Magnetica-2027","curaduria")]:
    op,jar=E.mkopener()
    E.login(op,user,pw)
    for p in ["/salas/litoral","/salas/reservada"]:
        st,hd,body,url=E.req(op,"GET",p)
        fn=f"{tag}{p.replace('/','_')}.html"
        E.save(fn,body)
        print(f"[{tag}] GET {p} -> {st} len={len(body)} ct={hd.get('Content-Type','')} loc={hd.get('Location','')} -> {fn}")
