"""Teste ponta a ponta do sistema MANUTEC (admin + app do motorista) com um Supabase falso em memória."""
import json, re, sys, uuid, threading, http.server, socketserver, functools, os, datetime
from urllib.parse import urlparse, parse_qs, unquote
from playwright.sync_api import sync_playwright

SITE = "/home/claude/site/site"
OUT = "/home/claude/shots"; os.makedirs(OUT, exist_ok=True)
MOCK = "https://mock.supabase.co"
U_MASTER, U_LEI, U_MOT = str(uuid.uuid4()), str(uuid.uuid4()), str(uuid.uuid4())
now = datetime.datetime.now()
D = lambda n: (now + datetime.timedelta(days=n)).strftime("%Y-%m-%d")

DB = {t: [] for t in ["usuarios","clientes","ativos","gastos_ativos","contratos","faturas","locacoes","cotacoes","ordens_servico","atividades","configuracoes","localizacoes"]}
# Leiliane é a PRIMEIRA administradora no banco (criada antes) — reproduz o bug da saudação fixa
DB["usuarios"] += [
  {"id": U_LEI, "created_at": "2026-01-01T00:00:00Z", "nome": "Leiliane Souza", "perfil": "Administrador", "telefone": "62900000001", "email": "62900000001@manutec.app", "ativo": True},
  {"id": U_MASTER, "created_at": "2026-02-01T00:00:00Z", "nome": "Rafael Dono", "perfil": "Master", "telefone": "62900000000", "email": "62900000000@manutec.app", "ativo": True},
  {"id": U_MOT, "created_at": "2026-03-01T00:00:00Z", "nome": "Pedro Motorista", "perfil": "Motorista", "telefone": "62900000002", "email": "62900000002@manutec.app", "ativo": True}]
C1, A_MNK, A_PLT, A_EMP = [str(uuid.uuid4()) for _ in range(4)]
DB["clientes"].append({"id": C1, "created_at": "2026-01-01T00:00:00Z", "nome": "Softys Brasil", "doc": "44.145.845/0034-09", "endereco": "Av. Brasil 100, Anápolis - GO", "tel": "(62) 3328-4100"})
DB["ativos"] += [
  {"id": A_MNK, "created_at": "2026-01-01T00:00:00Z", "tag": "MNK-001", "tipo": "Munck", "descricao": "Caminhão Munck 12t", "modalidade": "KM", "status": "Disponível"},
  {"id": A_PLT, "created_at": "2026-01-02T00:00:00Z", "tag": "PLT-001", "tipo": "Plataforma Elevatória", "descricao": "Plataforma tesoura 10m", "modalidade": "Diária", "status": "Disponível"},
  {"id": A_EMP, "created_at": "2026-01-03T00:00:00Z", "tag": "EMP-001", "tipo": "Empilhadeira", "descricao": "Empilhadeira GLP 3t", "modalidade": "Diária", "status": "Disponível"}]
LOG = []

def rest(method, path, query, body, uid):
    t = path.split("/rest/v1/")[1]
    if t.startswith("rpc/"): return 200, "null"
    rows = DB.setdefault(t, [])
    q = parse_qs(query)
    def match(r):
        for k, v in q.items():
            if k in ("select","order","limit","on_conflict","or"): continue
            v = v[0]
            if v.startswith("eq."):
                if str(r.get(k)) != v[3:]: return False
            elif v.startswith("in.("):
                if str(r.get(k)) not in v[4:-1].split(","): return False
        return True
    if method == "GET":
        out = [r for r in rows if match(r)]
        if t == "usuarios" and "id" in q and uid: pass
        return 200, json.dumps(out)
    if method == "POST":
        items = body if isinstance(body, list) else [body]
        for it in items:
            ex = next((r for r in rows if r.get("id") == it.get("id")), None) if it.get("id") else None
            if ex: ex.update(it)
            else: rows.append(dict(it))
        LOG.append((method, t, len(items)))
        return 201, ""
    if method == "PATCH":
        for r in rows:
            if match(r): r.update(body)
        LOG.append((method, t, body))
        return 204, ""
    if method == "DELETE":
        DB[t] = [r for r in rows if not match(r)]
        return 204, ""
    return 400, "{}"

def handler_factory(uid_holder):
    def handle(route, request):
        u = urlparse(request.url)
        if "/auth/v1/token" in u.path:
            uid = uid_holder["uid"]
            return route.fulfill(status=200, content_type="application/json", body=json.dumps({"access_token": "x", "refresh_token": "y", "expires_in": 3600, "user": {"id": uid}}))
        if "/storage/v1/" in u.path:
            return route.fulfill(status=200, body="{}")
        body = None
        if request.post_data:
            try: body = json.loads(request.post_data)
            except Exception: body = None
        st, b = rest(request.method, u.path, u.query, body, uid_holder["uid"])
        route.fulfill(status=st, content_type="application/json", body=b or "")
    return handle

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), functools.partial(Q, directory=SITE)); PORT = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f"http://127.0.0.1:{PORT}"
RES = []
def check(name, ok, info=""):
    RES.append((name, bool(ok), info)); print(("PASS " if ok else "FAIL ") + name + (f"  [{info}]" if info else ""))

with sync_playwright() as p:
    br = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    # ------------------------------------------------------------------ ADMIN (logado como Master "Rafael")
    holder = {"uid": U_MASTER}
    ctx = br.new_context(viewport={"width": 1440, "height": 950}, accept_downloads=True, service_workers="block")
    ctx.route(re.compile(r"https://mock\.supabase\.co/.*"), handler_factory(holder))
    ctx.route(re.compile(r"https://(fonts|tile|nominatim|viacep|brasilapi).*"), lambda r, q: r.fulfill(status=200, body="[]"))
    ctx.route(f"{BASE}/config.js", lambda r, q: r.fulfill(status=200, content_type="application/javascript", body=f'window.MANUTEC_CFG={{url:"{MOCK}",key:"sb_publishable_x"}};'))
    ctx.add_init_script(f'try{{if(!localStorage.getItem("manutec-auth"))localStorage.setItem("manutec-auth",JSON.stringify({{at:"x",rt:"y",exp:Date.now()+36e5,uid:"{U_MASTER}"}}))}}catch(e){{}}')
    pg = ctx.new_page(); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("dialog", lambda d: d.accept())
    pg.goto(f"{BASE}/manutec.html"); pg.wait_for_timeout(2500)
    hello = pg.inner_text(".cc-hello")
    check("Saudação usa o usuário logado (Rafael), não a 1ª administradora (Leiliane)", "Rafael" in hello and "Leiliane" not in hello, hello)
    pg.screenshot(path=f"{OUT}/01_visao_geral.png")

    E = lambda js: pg.evaluate(js)
    toast = lambda: E('(document.querySelector(".toast")||{}).textContent||""')
    # cria contrato e 3 locações (uma de cada modalidade) pelo mesmo caminho do formulário
    E(f'''()=>{{db.contracts.push({{id:uid(),created_at:new Date().toISOString(),num:genNum("contracts"),cliente:"Softys Brasil",modal:"Todas",ini:"{D(-20)}",fim:"{D(340)}",ciclo:"Mensal",ativo:"",diaria:"",obs:"",fatura:"Pendente de Emissão",dias:361,valor:""}});
      const mk=(tag,e,r,dia,qd,kmv)=>{{const row={{id:uid(),created_at:new Date().toISOString(),num:genNum("rentals"),cliente:"Softys Brasil",ativo:tag,endereco:"Av. Brasil 100, Anápolis - GO",entrega:e,hentrega:"08:00",retirada:r,hretirada:"17:00",diaria:dia,diarias:qd,kmv:kmv||"",km:"",valor:dia*qd,pgto:"Boleto",docT:"Fatura",status:"Pendente",conf:false,canhoto:"",fatura:"Pendente de Emissão",hist:"",contrato:db.contracts[0].num}};db.rentals.push(row);linkEntrega(row,"Pedro Motorista");linkRetirada(row,"Pedro Motorista");return row}};
      mk("MNK-001","{D(-2)}","{D(-2)}",500,1,4);mk("PLT-001","{D(-10)}","{D(-3)}",200,5);mk("EMP-001","{D(-9)}","{D(-4)}",150,4);save();render()}}''')
    pg.wait_for_timeout(1500)
    osM = E('db.os.filter(o=>o.locacao==="LOC-0001").map(o=>o.tipo)')
    osP = E('db.os.filter(o=>o.locacao==="LOC-0002").map(o=>o.tipo)')
    check("Munck gera APENAS uma OS de Serviço (sem entrega/retirada)", osM == ["Serviço"], str(osM))
    check("Plataforma mantém OS de Entrega + Retirada", sorted(osP) == ["Entrega","Retirada"], str(osP))
    check("Banco recebeu contrato, locações (com contrato_id) e OS", len(DB["contratos"]) == 1 and len(DB["locacoes"]) == 3 and all(r.get("contrato_id") for r in DB["locacoes"]), f'{len(DB["contratos"])} ctr / {len(DB["locacoes"])} loc')

    # Revisão do ADM antes de executar
    E('()=>{const i=db.rentals.findIndex(r=>r.num==="LOC-0001");document.body.insertAdjacentHTML("beforeend",`<button id="t_conf" data-act="conf" data-i="${i}">x</button>`);document.getElementById("t_conf").click()}')
    check("Munck: aprovação bloqueada antes da OS executada", "executada" in toast(), toast())
    # OS executada pelo ADM sem detalhamento → locação Executada, mas aprovação bloqueada
    E('()=>{const o=db.os.find(o=>o.locacao==="LOC-0001");o.exec="Realizada";syncOS(o);save();render()}')
    check("OS Munck executada marca a locação como Entregue e NÃO põe o Munck 'Em Locação'", E('db.rentals[0].status')=="Entregue" and E('atv("MNK-001").status')=="Disponível", E('db.rentals[0].status+" / "+atv("MNK-001").status'))
    E('document.getElementById("t_conf")&&document.getElementById("t_conf").remove()')
    E('()=>{document.body.insertAdjacentHTML("beforeend",`<button id="t_conf" data-act="conf" data-i="0">x</button>`);document.getElementById("t_conf").click()}')
    check("Munck: aprovação bloqueada sem detalhamento do serviço", "detalhamento" in toast(), toast())
    # tentativa de emitir cobrança sem aprovação (plataforma entregue)
    E('()=>{const r=db.rentals[1],o=entregaOS(r);o.exec="Realizada";syncOS(o);save();render()}')
    E('()=>{document.body.insertAdjacentHTML("beforeend",`<button id="t_emit" data-act="pdff" data-i="1">x</button>`);document.getElementById("t_emit").click()}')
    t = toast(); check("Locação de contrato não emite cobrança avulsa", "contrato" in t, t)
    E('()=>{db.rentals[2].contrato="";const o=entregaOS(db.rentals[2]);o.exec="Realizada";syncOS(o);save();render();document.body.insertAdjacentHTML("beforeend",`<button id="t_e2" data-act="qm" data-m="emit" data-i="2">x</button>`);document.getElementById("t_e2").click()}')
    t = toast(); check("Empilhadeira entregue mas NÃO aprovada: emissão bloqueada", "revisão" in t and "ADM" in t, t)
    check("Modal de emissão não abriu", E('!qm'))
    # fatura sem aprovação pelo lote (pdffAll)
    E('()=>{selR.clear();selR.add(db.rentals[2].id);document.body.insertAdjacentHTML("beforeend",`<button id="t_e3" data-act="pdffAll">x</button>`);document.getElementById("t_e3").click()}')
    t = toast(); check("PDF Fatura em lote também respeita a aprovação", "bloqueada" in t, t)

    # detalhamento + aprovações
    E('()=>{const o=db.os.find(o=>o.locacao==="LOC-0001");o.detalhe="Início: 08:00 · Término: 10:30\\nIçamento de 3 vigas metálicas no galpão 2";save()}')
    for i in range(3):
        E(f'()=>{{document.querySelectorAll("#t_c{i}").forEach(x=>x.remove());document.body.insertAdjacentHTML("beforeend",`<button id="t_c{i}" data-act="conf" data-i="{i}">x</button>`);document.getElementById("t_c{i}").click()}}')
    check("ADM aprova as 3 locações (confirmação + histórico)", E('db.rentals.every(r=>r.conf)') and "Revisão do ADM: aprovada" in E('db.rentals[0].hist'))
    # editar valor depois de aprovado → aprovação revogada
    E('()=>{const r=db.rentals[2];modal={m:"rentals",i:2,vals:{...r,motorista:"Pedro Motorista"}};render()}')
    pg.fill('form.fm [name=diaria]', '180'); pg.evaluate('()=>{modal.geoOk=document.querySelector("form.fm [name=endereco]").value}')
    pg.click('form.fm button[type=submit]'); pg.wait_for_timeout(600)
    check("Alterar valor de locação aprovada revoga a aprovação do ADM", E('db.rentals[2].conf')==False and "revogada" in E('db.rentals[2].hist'), E('String(db.rentals[2].conf)+" valor="+db.rentals[2].valor'))
    E('()=>{document.body.insertAdjacentHTML("beforeend",`<button id="t_c9" data-act="conf" data-i="2">x</button>`);document.getElementById("t_c9").click()}')
    # avulsa (empilhadeira) → fatura avulsa registrada
    with pg.expect_popup(timeout=20000) as dl:
        E('()=>{document.body.insertAdjacentHTML("beforeend",`<button id="t_e4" data-act="qm" data-m="emit" data-i="2">x</button>`);document.getElementById("t_e4").click()}')
        pg.wait_for_selector("form.qmf"); pg.screenshot(path=f"{OUT}/05_emitir_avulsa.png")
        pg.click('form.qmf button[type=submit]')
    check("Fatura avulsa emitida após aprovação (PDF + registro em Faturas)", len(E('db.faturas'))==1, "PDF aberto em nova aba · fatura "+E('db.faturas[0].num'))

    # Contratos: fatura única do período
    pg.click('[data-nav="Contratos"]'); pg.wait_for_timeout(500); pg.screenshot(path=f"{OUT}/03_contratos.png")
    pg.click('[data-act="cfat"][data-i="0"]'); pg.wait_for_timeout(500)
    # período cobre as 2 locações do contrato (término entre D-3 e D-2)
    pg.fill('form.qmf [name=de]', D(-20)); pg.dispatch_event('form.qmf [name=de]', 'change'); pg.wait_for_timeout(300)
    pg.fill('form.qmf [name=ate]', D(0)); pg.dispatch_event('form.qmf [name=ate]', 'change'); pg.wait_for_timeout(400)
    n_ok = E('document.querySelectorAll("form.qmf [data-cfx]").length')
    check("Modal da fatura única lista as 2 locações aprovadas do contrato", n_ok == 2, str(n_ok))
    pg.screenshot(path=f"{OUT}/04_fatura_unica_modal.png")
    with pg.expect_popup(timeout=20000) as dl:
        pg.click('form.qmf button[type=submit]')
    pg.wait_for_timeout(1500)
    fid = E('db.rentals[0].fatId')
    check("Fatura única emitida e vinculada às 2 locações", fid and fid == E('db.rentals[1].fatId') and E('db.faturas.length')==2, f"fatura {fid}")
    # sobreposição
    E('()=>{qm={t:"cfat",i:0,off:[]};render()}'); pg.wait_for_timeout(300)
    pg.fill('form.qmf [name=de]', D(-5)); pg.dispatch_event('form.qmf [name=de]', 'change'); pg.wait_for_timeout(300)
    err = E('(document.querySelector("form.qmf .err")||{}).textContent||""')
    check("Bloqueia 2ª fatura com período sobreposto no mesmo contrato", "sobrepõe" in err, err)
    E('()=>{qm=null;render()}')
    pg.wait_for_timeout(11000)  # aguarda a sincronização com o "banco"
    lf = [r for r in DB["locacoes"] if r.get("fatura_id")]
    check("Banco: faturas gravadas e locações com fatura_id", len(DB["faturas"]) == 2 and len(lf) == 3, f'{len(DB["faturas"])} faturas, {len(lf)} locações com fatura_id')
    ordem = [x[1] for x in LOG]
    check("Gravação: faturas antes das locações (chave estrangeira)", "faturas" in ordem and ordem.index("faturas") < max(i for i, t in enumerate(ordem) if t == "locacoes"))
    # Faturas: cancelar e liberar
    pg.click('[data-nav="Faturas"]'); pg.wait_for_timeout(500); pg.screenshot(path=f"{OUT}/06_faturas.png")
    pg.click(f'[data-act="fcanc"][data-v="{fid}"]'); pg.wait_for_timeout(500)
    check("Cancelar fatura libera as locações para refaturar", E(f'db.faturas.find(f=>f.num==="{fid}").status')=="Cancelada" and not E('db.rentals[0].fatId') and E('db.rentals[0].fatura')=="Pendente de Emissão")
    pg.screenshot(path=f"{OUT}/07_faturas_cancelada.png")
    # detalhe da locação Munck (painel financeiro)
    pg.click('[data-nav="Locações"]'); pg.wait_for_timeout(300)
    E('()=>{det=0;render()}'); pg.wait_for_timeout(500); pg.screenshot(path=f"{OUT}/02_locacao_munck_detalhe.png", full_page=False)
    E('()=>{det=null;render()}')
    check("Admin sem erros de JavaScript", not errs, "; ".join(errs)[:300])
    ctx.close()

    # ------------------------------------------------------------------ APP DO MOTORISTA
    E2 = []
    holder["uid"] = U_MOT
    # cria uma nova OS Munck pendente para o motorista
    L4 = str(uuid.uuid4()); O4 = str(uuid.uuid4())
    DB["locacoes"].append({"id": L4, "created_at": now.isoformat(), "numero": "LOC-0099", "cliente_id": C1, "ativo_id": A_MNK, "status": "Pendente", "valor_diaria": 500, "qtd_diarias": 1, "valor_km": 4, "valor": 500, "data_entrega": D(0), "data_retirada": D(0), "historico": "[]"})
    DB["ordens_servico"].append({"id": O4, "created_at": now.isoformat(), "numero": "OS-0099", "tipo": "Serviço", "locacao_id": L4, "cliente_id": C1, "ativo_id": A_MNK, "motorista_id": U_MOT, "endereco": "Av. Brasil 100", "data": D(0), "hora": "08:00", "status": "Aberta", "execucao": "Não realizada", "fotos": json.dumps([{"u": "data:image/png;base64,iVBORw0KGgo=", "t": now.isoformat()}])})
    ctx = br.new_context(viewport={"width": 412, "height": 900}, service_workers="block", is_mobile=True)
    ctx.route(re.compile(r"https://mock\.supabase\.co/.*"), handler_factory(holder))
    ctx.route(re.compile(r"https://(fonts|tile|nominatim).*"), lambda r, q: r.fulfill(status=200, body="[]"))
    ctx.route(f"{BASE}/config.js", lambda r, q: r.fulfill(status=200, content_type="application/javascript", body=f'window.MANUTEC_CFG={{url:"{MOCK}",key:"sb_publishable_x"}};'))
    ctx.add_init_script(f'try{{localStorage.setItem("manutec-auth",JSON.stringify({{at:"x",rt:"y",exp:Date.now()+36e5,uid:"{U_MOT}"}}));localStorage.setItem("manutec-profile",JSON.stringify({{id:"{U_MOT}",nome:"Pedro Motorista",perfil:"Motorista"}}));localStorage.setItem("manutec-lastuid","{U_MOT}")}}catch(e){{}}')
    m = ctx.new_page(); m.on("pageerror", lambda e: E2.append(str(e))); m.on("dialog", lambda d: d.accept())
    m.goto(f"{BASE}/motorista.html"); m.wait_for_timeout(2500)
    m.click('[data-a="open"][data-n="OS-0099"]'); m.wait_for_timeout(600)
    check("App: OS Munck mostra Início/Término e detalhamento obrigatório", m.locator("#hini").count()==1 and "obrigatório no munck" in m.inner_text("#app").lower())
    m.fill("#rec", "João Cliente"); m.fill("#km", "120")
    m.click('[data-a="sign"]'); m.wait_for_timeout(400)
    t = m.evaluate('(document.querySelector(".tov")||{}).textContent||""')
    check("App: não coleta assinatura sem início/término do serviço", "início" in t.lower(), t)
    m.fill("#hini", "08:00"); m.fill("#hfim", "10:30"); m.fill("#det", "curto")
    m.click('[data-a="sign"]'); m.wait_for_timeout(400)
    t = m.evaluate('(document.querySelector(".tov")||{}).textContent||""')
    check("App: não coleta assinatura com detalhamento vazio/curto", "detalhamento" in t.lower(), t)
    m.fill("#det", "Içamento de 2 tanques de 3t na doca 4, sem ocorrências")
    m.screenshot(path=f"{OUT}/08_app_motorista_munck.png", full_page=True)
    # conclui como o app faz após as duas assinaturas
    m.evaluate('async()=>{const dr=draft();S.sig={step:1,dr,rec:dr.rec,am:"data:image/png;base64,iVBORw0KGgo=",ac:"data:image/png;base64,iVBORw0KGgo="};await finish()}')
    m.wait_for_timeout(2500)
    os4 = next(o for o in DB["ordens_servico"] if o["id"] == O4); l4 = next(r for r in DB["locacoes"] if r["id"] == L4)
    check("App: OS Munck concluída com detalhamento estruturado", os4.get("execucao") == "Realizada" and str(os4.get("detalhamento","")).startswith("Início: 08:00 · Término: 10:30 · Duração: 2h30"), repr(os4.get("detalhamento"))[:90])
    check("App: locação do Munck marcada como Entregue (executada), sem mexer no status do ativo", l4.get("status") == "Entregue" and next(a for a in DB["ativos"] if a["id"]==A_MNK)["status"] == "Disponível", f'{l4.get("status")} km={l4.get("km_rodados")} valor={l4.get("valor")}')
    # fila não trava quando o banco recusa
    m.evaluate('''()=>{const q=J("manutec-fila",[]);q.push(["ordens_servico","x-bad",{obs_motorista:"a"}]);q.push(["ordens_servico","%s",{obs_motorista:"segue a fila"}]);W("manutec-fila",q)}''' % O4)
    ctx.route(re.compile(r".*ordens_servico\?id=eq\.x-bad.*"), lambda r, q: r.fulfill(status=400, content_type="application/json", body='{"code":"P0001","message":"regra violada"}'))
    m.evaluate("flush()"); m.wait_for_timeout(1500)
    check("App: item recusado pelo banco sai da fila e o resto sincroniza", m.evaluate('J("manutec-fila",[]).length')==0 and os4.get("obs_motorista")=="segue a fila" and m.evaluate('J("manutec-recusadas",[]).length')==1)
    check("App do motorista sem erros de JavaScript", not E2, "; ".join(E2)[:300])
    br.close()
srv.shutdown()
ok = sum(1 for r in RES if r[1]); print(f"\n{ok}/{len(RES)} verificações passaram")
json.dump(RES, open(f"{OUT}/resultado.json", "w"), ensure_ascii=False, indent=1)
sys.exit(0 if ok == len(RES) else 1)
