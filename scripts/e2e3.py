"""Acesso do Master no app do motorista (Master entra e vê todos; Motorista só as dele; Administrador é recusado)."""
import re,sys
from playwright.sync_api import sync_playwright
mock=open('/home/claude/demo/mock.js',encoding='utf-8').read();src=open('/home/claude/site/site/motorista.html',encoding='utf-8').read()
def page(uid,perfil,nome):
    pre=f'window.DEMO_UID="{uid}";try{{localStorage.clear();localStorage.setItem("manutec-profile",JSON.stringify({{id:"{uid}",nome:"{nome}",perfil:"{perfil}"}}));localStorage.setItem("manutec-lastuid","{uid}")}}catch(e){{}};'
    f=f"/tmp/m_{perfil}.html";open(f,'w',encoding='utf-8').write(src.replace('<script src="config.js"></script>','<script>'+pre+mock+'</script>'));return f
RES=[]
def ck(n,ok,i=""):RES.append(ok);print(("PASS " if ok else "FAIL ")+n+(f"  [{i}]" if i else ""))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
    for uid,perf,nome in [("00000000-0000-4000-8000-000000000001","Master","Rafael Martins"),("00000000-0000-4000-8000-000000000003","Motorista","Pedro Gomes"),("00000000-0000-4000-8000-000000000002","Administrador","Leiliane Souza")]:
        ctx=b.new_context(viewport={"width":412,"height":900},is_mobile=True);m=ctx.new_page();er=[]
        m.on("pageerror",lambda e:er.append(str(e)));m.route(re.compile(r"https://(?!fonts).*"),lambda r,q:r.abort())
        m.goto("file://"+page(uid,perf,nome));m.wait_for_timeout(3000)
        if perf=="Master":
            n_all=m.evaluate('mine().length');ck("Master entra no app do motorista",m.evaluate('S.view')=="list" and "Todas as ordens" in m.inner_text("#app"))
            ck("Master vê as OS de todos os motoristas",n_all>=10 and len(set(m.evaluate('mine().map(o=>o.motorista_id)')))>=2,f"{n_all} OS")
            m.select_option("#fmot",label="Luiz Santos");m.wait_for_timeout(300)
            ck("Filtro por motorista funciona",m.evaluate('mine().every(o=>o.motorista_id==="00000000-0000-4000-8000-000000000004")') and m.evaluate('mine().length')>0)
            m.screenshot(path="/home/claude/shots/22_app_master.png")
            h=m.evaluate('rentEv({historico:"[]"},"teste")');ck("Ações do Master ficam registradas como (Master)",'Rafael Martins (Master)' in h,h[:80])
        elif perf=="Motorista":
            ck("Motorista continua vendo só as próprias OS",m.evaluate('mine().every(o=>o.motorista_id===AUTH.uid)') and "Minhas ordens" in m.inner_text("#app"),str(m.evaluate('mine().length'))+" OS")
        else:
            ck("Administrador comum continua sem acesso ao app",m.evaluate('S.view')=="login",m.evaluate('(document.querySelector("#lg_e")||{}).textContent||LGERR||""'))
        ck(f"Sem erros de JavaScript ({perf})",not er,"; ".join(er)[:200]);ctx.close()
    # admin: atalho só para o Master
    ctx=b.new_context(viewport={"width":1440,"height":900});a=ctx.new_page();a.route(re.compile(r"https://(?!fonts).*"),lambda r,q:r.abort())
    a.goto("file:///home/claude/demo/index.html");a.wait_for_timeout(2500)
    ck("Sistema admin mostra 'App do motorista' para o Master",a.locator('a[href="motorista.html"]').count()==1)
    a.screenshot(path="/home/claude/shots/23_admin_atalho_app.png",clip={"x":600,"y":0,"width":840,"height":90})
    b.close()
print(f"\n{sum(RES)}/{len(RES)} verificações passaram");sys.exit(0 if all(RES) else 1)
