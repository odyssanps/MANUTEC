"""MANUTEC · app do motorista, pacote 3: acesso do MASTER (aplicar depois do patch_mot2.py)."""
import sys
P = sys.argv[1]
s = open(P, encoding="utf-8").read()
N = 0
def rep(old, new, count=1):
    global s, N
    c = s.count(old)
    if c != count:
        raise SystemExit(f"[ERRO] esperado {count}x, achado {c}x:\n{old[:200]}")
    s = s.replace(old, new)
    N += 1

# o Master entra no app (Administrador comum continua sem acesso)
rep('if(u.perfil!=="Motorista"){AUTH.clear();', 'if(u.perfil!=="Motorista"&&u.perfil!=="Master"){AUTH.clear();', count=2)
rep('Este aplicativo é só para motoristas. Administradores usam o sistema administrativo.', 'Este aplicativo é só para motoristas e para o Master. Administradores usam o sistema administrativo.')
rep('if(u&&u.perfil==="Motorista")AUTH.me=u;', 'if(u&&(u.perfil==="Motorista"||u.perfil==="Master"))AUTH.me=u;')
# Master vê as OS de todos os motoristas (com filtro por motorista)
rep('const mine=()=>(T.ordens_servico||[]).map(view).filter(o=>o.motorista_id===AUTH.uid)',
    'const SUP=()=>!!(AUTH.me&&AUTH.me.perfil==="Master");\nconst mine=()=>(T.ordens_servico||[]).map(view).filter(o=>SUP()?(!S.fm||o.motorista_id===S.fm):o.motorista_id===AUTH.uid)')
rep('function List(){return hdr()+`<div class="eb">PAINEL OPERACIONAL</div><h1>Minhas ordens</h1><p class="sub">${esc(S.drv)} · ${new Date().toLocaleDateString("pt-BR",{weekday:"long",day:"numeric",month:"long"})}</p>',
    'function List(){return hdr()+`<div class="eb">PAINEL OPERACIONAL</div><h1>${SUP()?"Todas as ordens":"Minhas ordens"}</h1><p class="sub">${esc(S.drv)}${SUP()?" · Master":""} · ${new Date().toLocaleDateString("pt-BR",{weekday:"long",day:"numeric",month:"long"})}</p>${SUP()?`<div class="supb"><b>Acesso Master</b><span>Você vê e pode executar as ordens de todos os motoristas.</span><select class="in" id="fmot" aria-label="Filtrar por motorista"><option value="">Todos os motoristas</option>${(T.usuarios||[]).filter(u=>u.perfil==="Motorista").map(u=>`<option value="${esc(u.id)}" ${S.fm===u.id?"selected":""}>${esc(u.nome)}</option>`).join("")}</select></div>`:""}')
rep('document.addEventListener("change",e=>{if(e.target.id==="fcam"',
    'document.addEventListener("change",e=>{if(e.target.id==="fmot"){S.fm=e.target.value;fill()}});\ndocument.addEventListener("change",e=>{if(e.target.id==="fcam"')
# autoria correta no histórico e nas atividades
rep('usuario:(S.drv||"Motorista")+" (motorista)"', 'usuario:(S.drv||"Motorista")+(SUP()?" (Master)":" (motorista)")')
rep('u:S.drv+" (motorista)",e}', 'u:S.drv+(SUP()?" (Master)":" (motorista)"),e}')
i = s.find('</style>'); s = s[:i] + '.supb{display:grid;gap:6px;margin:0 0 14px;padding:12px 14px;border:1px solid var(--gold,#e5ae3d);border-radius:12px;background:rgba(229,174,61,.08)}.supb b{color:var(--gold,#e5ae3d);font-size:13px}.supb span{font-size:13px;opacity:.85}' + s[i:]; N += 1

open(P, "w", encoding="utf-8").write(s)
print("OK", N, "substituições")
