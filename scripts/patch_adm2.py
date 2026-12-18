"""MANUTEC · pacote 2 de melhorias de usabilidade (aplicar DEPOIS do patch_adm.py)."""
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

# ============ 6) MENU AGRUPADO (Operação · Comercial · Financeiro · Cadastros) + contador da revisão
rep('const NAV=[["Visão geral","dashboard"],["Modo Foco","kpi"],["Agenda","calendar"],["Mapa","pin"],["Ordens de Serviço","os"],["Locações","rent"],["Cotações","quote"],["Contratos","contracts"],["Faturas","finance"],["Equipamentos","equipment"],["Opex","finance"],["Clientes","clients"],["Usuários","user"],["Dashboard - KPIs","kpi"],["Relatórios","pdf"],["Configurações","settings"]];',
    'const NAV=[["Visão geral","dashboard","Operação"],["Modo Foco","kpi","Operação"],["Agenda","calendar","Operação"],["Mapa","pin","Operação"],["Ordens de Serviço","os","Operação"],["Cotações","quote","Comercial"],["Locações","rent","Comercial"],["Contratos","contracts","Comercial"],["Clientes","clients","Comercial"],["Revisão ADM","check","Financeiro"],["Faturas","finance","Financeiro"],["Opex","finance","Financeiro"],["Dashboard - KPIs","kpi","Financeiro"],["Relatórios","pdf","Financeiro"],["Equipamentos","equipment","Cadastros"],["Usuários","user","Cadastros"],["Configurações","settings","Cadastros"]];')
rep('${NAV.filter(([l])=>MOD_CONTRATOS||l!=="Contratos").map(([l,i])=>`<button class="nav-item ${active===l?"active":""}" data-nav="${l}">${ic(i)}<span>${l}</span>${active===l?"<i></i>":""}</button>`).join("")}',
    '${NAV.filter(([l])=>MOD_CONTRATOS||l!=="Contratos").map(([l,i,g],k,A)=>(k===0||A[k-1][2]!==g?`<div class="nav-grp">${g}</div>`:"")+`<button class="nav-item ${active===l?"active":""}" data-nav="${l}">${ic(i)}<span>${l}</span>${l==="Revisão ADM"&&nRev()?`<b class="nbad">${nRev()}</b>`:""}${active===l?"<i></i>":""}</button>`).join("")}')

# ============ 8) BUSCA RÁPIDA no topo (Ctrl+K ou /)
rep('<div class="topbar-actions">${sbPill()}',
    '<div class="topbar-actions"><button class="gsbtn" data-act="gs" title="Busca rápida (Ctrl+K ou /)">${ic("search",17)}<span>Buscar</span><kbd>Ctrl K</kbd></button>${sbPill()}')

# ============ 5) FORMULÁRIO DE LOCAÇÃO MAIS CURTO + 10) HORÍMETRO
rep('["docT","Tipo do documento de cobrança","select",DOCT],["docN","Nº do documento / comprovante (opcional)","text"],["venc","Vencimento da cobrança (padrão: emissão + 30 dias)","date"],["prev","Previsão do dinheiro cair na conta (obrigatória p/ Pedido de compras)","date"],["pedido","Nº do pedido de compra","text"],["fr","FR","text"],["obs","Observações e confirmações importantes (saem na fatura)","text",0,0,1],["contrato"',
    '["obs","Observações e confirmações importantes (saem na fatura)","text",0,0,1],["contrato"')
rep('["km","KM rodados — Munck","number"],["valor","Valor total (R$) — calculado","number",0,1],["pgto","Tipo de pagamento","select",PGTO,1],',
    '["km","KM rodados — Munck","number"],["vhora","Valor por hora (R$) — Empilhadeira por horímetro","number"],["hini","Horímetro na entrega (h)","number"],["hfim","Horímetro na retirada (h)","number"],["valor","Valor total (R$) — calculado","number",0,1],["pgto","Tipo de pagamento","select",PGTO,1],')
rep('if(m==="rentals"&&d.pgto==="Pedido de compras"&&!d.prev)er.push("Pedido de compras: informe a data prevista para o dinheiro cair na conta.");',
    'if(m==="rentals"&&d.hini!==undefined&&d.hini!==""&&d.hfim!==""&&+d.hfim<+d.hini)er.push("Horímetro na retirada menor que na entrega.");')
rep('else if(q<0.5&&!(mun&&kmT>0))er.push(',
    'else if(q<0.5&&!(mun&&kmT>0)&&!(atv(d.ativo).tipo==="Empilhadeira"&&+d.vhora>0))er.push(')
rep('fatEnv:"fatura_enviada_em",fatVia:"fatura_enviada_via",hist:"historico",contrato:',
    'fatEnv:"fatura_enviada_em",fatVia:"fatura_enviada_via",hist:"historico",vhora:"valor_hora",hini:"horimetro_ini",hfim:"horimetro_fim",contrato:')
rep('/faturas|contrato_id|fatura_id|modalidades|ciclo|"fim"|\\.fim/i.test(e.message))',
    '/faturas|contrato_id|fatura_id|modalidades|ciclo|"fim"|\\.fim|horimetro|valor_hora/i.test(e.message))')
rep('["valor","dias","diaria","diarias","kmv","km"].forEach(k=>{if(d[k]!==undefined)d[k]=+d[k]});',
    '["valor","dias","diaria","diarias","kmv","km","vhora"].forEach(k=>{if(d[k]!==undefined)d[k]=+d[k]});["hini","hfim"].forEach(k=>{if(d[k]!==undefined&&d[k]!=="")d[k]=+d[k]});if(m==="rentals"&&i==null)d.docT=d.docT||"Fatura";')
rep('FK=["cliente","ativo","diaria","diarias","kmv","km","valor"]', 'FK=["cliente","ativo","diaria","diarias","kmv","km","vhora","hini","hfim","valor"]')
rep('function calc(f){if(modal&&modal.m==="contracts")return;if(f.dias){f.valor.value=((+f.dias.value||0)*(+f.diaria.value||0)).toFixed(2);return}const mun=atv(f.ativo.value).tipo==="Munck";["kmv","km"].forEach(k=>{const l=f.querySelector(`label[data-k=${k}]`);if(l)l.style.display=mun?"":"none";if(!mun&&f[k])f[k].value=""});const n=k=>+(f[k]&&f[k].value)||0;f.valor.value=(n("diaria")*n("diarias")+(mun?n("kmv")*n("km"):0)).toFixed(2)}',
    '''function calc(f){if(modal&&modal.m==="contracts")return;if(f.dias){f.valor.value=((+f.dias.value||0)*(+f.diaria.value||0)).toFixed(2);return}const tp=atv(f.ativo.value).tipo,mun=tp==="Munck",emp=tp==="Empilhadeira",vis=(ks,on)=>ks.forEach(k=>{const l=f.querySelector(`label[data-k=${k}]`);if(l)l.style.display=on?"":"none";if(!on&&f[k])f[k].value=""});vis(["kmv","km"],mun);vis(["vhora","hini","hfim"],emp);
 /* formulário muda conforme o tipo: no Munck as datas são do SERVIÇO (sem retirada) */
 if(modal&&modal.m==="rentals"){const rl=(k,a,b)=>{const l=f.querySelector(`label[data-k=${k}]`),x=l&&l.firstChild;if(x&&x.nodeType===3){const st=/\\*\\s*$/.test(x.textContent);x.textContent=(mun?a:b)+(st?" *":"")}};rl("entrega","Data do serviço","Data de entrega");rl("hentrega","Horário de início","Horário de entrega");rl("retirada","Data de término do serviço","Data de retirada");rl("hretirada","Horário de término","Horário de retirada");rl("motorista","Motorista da OS do Munck","Motorista da entrega")}
 const n=k=>+(f[k]&&f[k].value)||0,hr=emp&&f.hini&&f.hfim&&f.hini.value!==""&&f.hfim.value!==""?Math.max(0,n("hfim")-n("hini")):0;f.valor.value=(n("diaria")*n("diarias")+(mun?n("kmv")*n("km"):0)+(emp?n("vhora")*hr:0)).toFixed(2)}''')
rep('const itensLoc=(desc,dia,qd,kv,km,total)=>{', 'const itensLoc=(desc,dia,qd,kv,km,total,vh,hr)=>{')
rep('if(+km>0)I.push(["KM rodado",fqn(km)+" km",brM(kv),brM(km*kv)]);if(!I.length)',
    'if(+km>0)I.push(["KM rodado",fqn(km)+" km",brM(kv),brM(km*kv)]);if(+hr>0&&+vh>0)I.push(["Horas de uso (horímetro)",fqn(hr)+" h",brM(vh),brM(hr*vh)]);if(!I.length)')
rep('r.kmv,r.km,r.valor)', 'r.kmv,r.km,r.valor,r.vhora,horasOf(r))', count=4)

# ============ helpers novos (depois dos helpers de regra de negócio)
rep("const emitBtn=(r,i,t)=>",
    '''const horasOf=r=>r&&r.hini!==""&&r.hini!=null&&r.hfim!==""&&r.hfim!=null?Math.max(0,+r.hfim-+r.hini):0;
/* 3) contrato escolhido sozinho: cliente com UM contrato vigente que cobre a modalidade na data */
const ctrAuto=(cl,tag,dt)=>{const tp=atv(tag).tipo,L=db.contracts.filter(c=>c.cliente===cl&&dt&&c.ini<=dt&&dt<=cEnd(c)&&ctrCobre(c,tp));return L.length===1?L[0].num:""};
/* 1) fila de revisão do ADM */
const selV=new Set(),revErr=R=>{if(R.conf)return"já aprovada";if(R.status!=="Entregue")return isMunck(R)?"OS do Munck não executada":"não entregue";if(isMunck(R)){const o=entregaOS(R);if(!o||o.exec!=="Realizada")return"OS do Munck não executada";if(!String(o.detalhe||"").trim())return"OS do Munck sem detalhamento"}return""},nRev=()=>db.rentals.filter(r=>r.status==="Entregue"&&!r.conf).length,aprovar=R=>{R.conf=true;logE(R,"Revisão do ADM: aprovada para faturamento")};
const fatRs=n=>db.rentals.filter(r=>r.fatId===n);
const emitBtn=(r,i,t)=>''')

# ============ 1) TELA "Revisão ADM"  ·  2) RECEBER FATURA  ·  7) ENVIAR FATURA  ·  8) BUSCA
rep('function pgFaturas(){',
    r'''function pgRev(){const L=db.rentals.map((r,i)=>[r,i]).filter(([r])=>r.status==="Entregue"&&!r.conf).sort((a,b)=>String(a[0].retirada).localeCompare(String(b[0].retirada))),ok=L.filter(([r])=>!revErr(r)),sel=L.filter(([r])=>selV.has(r.id)&&!revErr(r)),tot=sel.reduce((s,[r])=>s+ +r.valor,0);
return`<div class="page-head"><div><div class="panel-title">Revisão do ADM</div><p>Locações executadas aguardando aprovação para faturamento. Confira valores e evidências e aprove uma a uma ou em lote.</p></div><div class="btn-row"><button class="primary-button" data-act="revall" ${sel.length?"":"disabled"}>${ic("check",18)}Aprovar selecionadas${sel.length?` (${sel.length} · ${brl(tot)})`:""}</button></div></div>`+
(L.length?"":`<div class="panel" style="padding:30px;text-align:center"><b>Nada para revisar</b><p class="nm">Todas as locações executadas já foram aprovadas.</p></div>`)+
(L.length?tbl([`<input type="checkbox" data-act="revsall" title="Selecionar todas as prontas" ${ok.length&&ok.every(([r])=>selV.has(r.id))?"checked":""}>`,"Locação","Cliente / equipamento","Período","Cobrança","Evidências","Situação",""],L.map(([r,i])=>{const er=revErr(r),eo=entregaOS(r),fo=fotosOf(eo).length+fotosOf(retiradaOS(r)).length,cs=!!canhotoOf(r),dt=isMunck(r)?String((eo||{}).detalhe||"").trim():"",hr=horasOf(r);
return`<tr class="${selV.has(r.id)?"rowsel":""}"><td><input type="checkbox" data-act="revsel" data-i="${i}" ${selV.has(r.id)?"checked":""} ${er?"disabled":""}></td><td style="white-space:nowrap"><b>${r.num}</b>${r.contrato?`<small>${esc(r.contrato)}</small>`:""}</td><td>${esc(r.cliente)}<small>${esc(r.ativo)} · ${esc(atv(r.ativo).tipo||"")}</small></td><td style="white-space:nowrap">${fd(r.entrega).slice(0,5)} → ${fd(r.retirada).slice(0,5)}</td><td style="white-space:nowrap"><b>${brl(r.valor)}</b><small>${+r.diarias>0?fq(r.diarias)+" × "+brl(r.diaria):""}${+r.km>0?" · "+fq(r.km)+" km × "+brl(r.kmv):""}${hr>0?" · "+fq(hr)+" h × "+brl(r.vhora):""}</small></td><td><small>${cs?"✓ canhoto":"✗ sem canhoto"} · ${fo} foto(s)${isMunck(r)?(dt?" · ✓ detalhamento":" · ✗ sem detalhamento"):""}</small>${dt?`<small title="${esc(dt)}">${esc(dt.replace(/^Início:.*\n/,"").slice(0,90))}${dt.length>90?"…":""}</small>`:""}</td><td>${er?`<span class="badge b-r">${esc(er)}</span>`:'<span class="badge b-y">Pronta para aprovar</span>'}</td><td style="white-space:nowrap">${er?"":`<button class="primary-button sm" data-act="revok" data-i="${i}">Aprovar</button> `}<button class="ghost sm" data-act="revdet" data-i="${i}">Abrir</button></td></tr>`})):"")}
const frecHTML=()=>{const f=(db.faturas||[]).find(x=>x.num===qm.v);if(!f)return"";const rs=fatRs(f.num),ab=rs.reduce((s,r)=>s+Math.max(0,+r.valor-recAmt(r)),0),td=off(0);
return`<div class="ov qov"><form class="md fm qmf" style="width:min(520px,94vw)"><h3>Registrar recebimento — fatura ${esc(f.num)}</h3>${qm.err?`<div class="err">${esc(qm.err)}</div>`:""}<div class="qmi">${esc(f.cliente)} · ${rs.length} locação(ões) · total ${brl(f.valor)} · em aberto <b>${brl(ab)}</b></div><div class="fg"><label>Data em que o valor caiu *<input class="in" type="date" name="dt" value="${td}" max="${td}" required></label><label>Valor recebido (R$) *<input class="in" type="number" step="0.01" min="0.01" name="val" value="${ab.toFixed(2)}" required></label><label class="w">Forma de pagamento<select class="in" name="forma">${PGTO.map(p=>`<option ${p===(rs[0]||{}).pgto?"selected":""}>${p}</option>`).join("")}</select></label><label class="w">Nº do comprovante (opcional)<input class="in" name="comp" placeholder="Autorização, NSU, nº do boleto..."></label></div><div class="qmi">O valor é distribuído entre as locações da fatura, da mais antiga para a mais nova. Valor parcial é aceito.</div><div class="btn-row" style="justify-content:flex-end;margin-top:16px"><button type="button" class="ghost" data-act="qmx">Cancelar</button><button type="submit" class="primary-button">Registrar recebimento</button></div></form></div>`};
function frecSubmit(g){const f=db.faturas.find(x=>x.num===qm.v),d=Object.fromEntries(new FormData(g)),rs=fatRs(f.num).sort((a,b)=>String(a.entrega).localeCompare(String(b.entrega)));let x=Math.round(+d.val*100)/100;const ab=rs.reduce((s,r)=>s+Math.max(0,+r.valor-recAmt(r)),0);if(!d.dt||!(x>0)){qm.err="Informe a data e um valor maior que zero.";return render()}if(x>ab+.005){qm.err="O valor é maior que o saldo em aberto da fatura ("+brl(ab)+").";return render()}
 rs.forEach(r=>{const fa=Math.max(0,+r.valor-recAmt(r));if(x<=.005||fa<=.005)return;const p=Math.min(fa,x);x=Math.round((x-p)*100)/100;r.recVal=Math.round((recAmt(r)+p)*100)/100;r.recDt=d.dt;r.pgto=d.forma;if(d.comp&&!r.compNo){r.compNo=d.comp;r.compDt=r.compDt||new Date().toISOString()}r.fatura=+r.valor-r.recVal<=.005?"Paga":"Gerada";logE(r,`Recebimento de ${brl(p)} via ${d.forma} em ${fd(d.dt)} (fatura ${f.num})`)});
 LOGA("Registrou recebimento","Fatura",f.num,brl(+d.val)+" · "+d.forma);qm=null;save();render();toast("Recebimento registrado na fatura "+f.num+".")}
const fatMsg=f=>{const c=cli(f.cliente),rs=fatRs(f.num),v=(rs[0]||{}).venc;return`Olá${c.contato?", "+c.contato.split(" ")[0]:""}! Segue a fatura nº ${f.num} da MANUTEC${f.contrato?` (contrato ${f.contrato}, período ${fd(f.de)} a ${fd(f.ate)})`:""}.\n\nLocações: ${rs.map(r=>r.num).join(", ")}\nValor total: ${brl(f.valor)}${v?`\nVencimento: ${fd(v)}`:""}\n\nO PDF da fatura segue em anexo. Qualquer dúvida, estamos à disposição.\nMANUTEC Locação & Serviços`};
const fenvHTML=()=>{const f=(db.faturas||[]).find(x=>x.num===qm.v);if(!f)return"";const c=cli(f.cliente);
return`<div class="ov qov"><form class="md fm qmf" style="width:min(580px,94vw)"><h3>Enviar fatura ${esc(f.num)} ao cliente</h3><div class="qmi">${esc(f.cliente)} · WhatsApp ${esc(phMask(c.tel)||"não cadastrado")} · e-mail ${esc(c.email||"não cadastrado")}</div><div class="fg"><label class="w">Mensagem (pode editar)<textarea class="in" name="msg" rows="8">${esc(fatMsg(f))}</textarea></label><label>Enviada por<select class="in" name="via"><option>WhatsApp</option><option>E-mail</option><option>Entregue em mãos</option></select></label><label>Data do envio<input class="in" type="date" name="dt" value="${off(0)}" max="${off(0)}"></label></div>
<div class="btn-row" style="margin-top:10px;flex-wrap:wrap"><button type="button" class="primary-button sm" data-act="fshare" data-v="${esc(f.num)}">Compartilhar PDF + mensagem</button><button type="button" class="ghost sm" data-act="fwa" data-v="${esc(f.num)}">Abrir WhatsApp</button><button type="button" class="ghost sm" data-act="fmail" data-v="${esc(f.num)}">Abrir e-mail</button><button type="button" class="ghost sm" data-act="fpdf" data-v="${esc(f.num)}">Baixar PDF</button><button type="button" class="ghost sm" data-act="fcopy">Copiar mensagem</button></div><div class="qmi">No celular, “Compartilhar” já anexa o PDF no WhatsApp ou e-mail. No computador, baixe o PDF e anexe na conversa. Depois, marque como enviada.</div>
<div class="btn-row" style="justify-content:flex-end;margin-top:16px"><button type="button" class="ghost" data-act="qmx">Fechar</button><button type="submit" class="primary-button">Marcar como enviada</button></div></form></div>`};
function fenvSubmit(g){const f=db.faturas.find(x=>x.num===qm.v),d=Object.fromEntries(new FormData(g));fatRs(f.num).forEach(r=>{r.fatEnv=d.dt||off(0);r.fatVia=d.via;logE(r,`Fatura ${f.num} enviada ao cliente (${d.via}) em ${fd(r.fatEnv)}`)});LOGA("Enviou fatura","Fatura",f.num,d.via);qm=null;save();render();toast("Fatura "+f.num+" marcada como enviada.")}
async function fShare(n){const f=db.faturas.find(x=>x.num===n),rs=fatRs(n),msg=(document.querySelector(".qmf [name=msg]")||{}).value||fatMsg(f);try{const by=await canhotoPDF([fatData(rs)]),fl=new File([by],"Fatura-"+n+".pdf",{type:"application/pdf"});if(navigator.canShare&&navigator.canShare({files:[fl]})){await navigator.share({files:[fl],text:msg,title:"Fatura "+n});toast("Compartilhado. Marque como enviada.")}else toast("Este aparelho não compartilha arquivos: use Baixar PDF e Abrir WhatsApp.")}catch(e){if(e&&e.name!=="AbortError")toast("Não foi possível compartilhar: "+(e.message||e))}}
/* 8) busca rápida global */
const gsNorm=s=>String(s??"").toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g,"");
function gsOpen(){if(document.getElementById("gsov"))return;const o=document.createElement("div");o.id="gsov";o.innerHTML=`<div class="gsb" role="dialog" aria-label="Busca rápida"><input id="gsq" type="search" placeholder="Buscar locação, OS, fatura, contrato, cliente, equipamento..." autocomplete="off"><div id="gsr"></div><small>Enter abre o primeiro resultado · Esc fecha · atalho: Ctrl+K ou /</small></div>`;document.body.append(o);const q=o.querySelector("#gsq");q.focus();gsDo("");q.addEventListener("input",()=>gsDo(q.value));q.addEventListener("keydown",e=>{if(e.key==="Escape")gsClose();if(e.key==="Enter"){const b=o.querySelector("[data-gs]");if(b)b.click()}});o.addEventListener("click",e=>{if(e.target===o)return gsClose();const b=e.target.closest("[data-gs]");if(b){gsClose();gsGo(b.dataset.gs)}})}
function gsClose(){const o=document.getElementById("gsov");if(o)o.remove()}
function gsDo(v){const q=gsNorm(v).trim(),R=[],add=(k,t,sb,go)=>R.push({k,t,sb,go}),hit=(...a)=>!q||a.some(x=>gsNorm(x).includes(q));
 db.rentals.map((r,i)=>[r,i]).reverse().forEach(([r,i])=>{if(hit(r.num,r.cliente,r.ativo,r.contrato,r.fatId,r.pedido))add("Locação",r.num+" · "+r.cliente,r.ativo+" · "+fd(r.entrega)+" · "+brl(r.valor)+" · "+(r.conf?"aprovada":r.status),"r:"+i)});
 db.os.map((o,i)=>[o,i]).reverse().forEach(([o,i])=>{if(hit(o.num,o.cliente,o.ativo,o.motorista,o.locacao))add("OS",o.num+" · "+o.tipo,o.cliente+" · "+fd(o.data)+" · "+(o.motorista||"")+" · "+o.status,"o:"+i)});
 (db.faturas||[]).forEach(f=>{if(hit(f.num,f.cliente,f.contrato,f.itens))add("Fatura",f.num+" · "+f.cliente,brl(f.valor)+" · "+f.status+" · "+fd(f.de)+" a "+fd(f.ate),"f:"+f.num)});
 db.contracts.forEach((c,i)=>{if(hit(c.num,c.cliente))add("Contrato",c.num+" · "+c.cliente,(c.modal||"Todas")+" · "+fd(c.ini)+" a "+fd(cEnd(c)),"k:"+i)});
 db.clients.forEach((c,i)=>{if(hit(c.nome,c.doc,c.contato,c.tel))add("Cliente",c.nome,[c.doc,c.contato].filter(Boolean).join(" · "),"c:"+i)});
 db.assets.forEach((a,i)=>{if(hit(a.tag,a.desc,a.tipo,a.serie))add("Equipamento",a.tag+" · "+a.desc,a.tipo+" · "+a.status,"a:"+i)});
 const e=document.getElementById("gsr");if(e)e.innerHTML=(q?"":'<div class="gsh">Recentes</div>')+(R.slice(0,q?40:8).map(x=>`<button type="button" data-gs="${esc(x.go)}"><em>${x.k}</em><b>${esc(x.t)}</b><small>${esc(x.sb)}</small></button>`).join("")||'<p class="nm" style="padding:10px">Nada encontrado.</p>')}
function gsGo(g){const k=g.slice(0,1),v=g.slice(2);modal=null;qm=null;det=null;odet=null;adet=null;menuOpen=false;
 if(k==="r"){active="Locações";det=+v}else if(k==="o"){active="Ordens de Serviço";odet=+v}else if(k==="a"){active="Equipamentos";adet=+v}else if(k==="f"){active="Faturas";F("faturas").q=v}else if(k==="k"){active="Contratos";modal={m:"contracts",i:+v,vals:{...db.contracts[+v]}}}else if(k==="c"){active="Clientes";modal={m:"clients",i:+v,vals:{...db.clients[+v]}}}render()}
document.addEventListener("keydown",e=>{if((e.ctrlKey||e.metaKey)&&String(e.key).toLowerCase()==="k"){e.preventDefault();gsOpen()}else if(e.key==="/"&&!/INPUT|TEXTAREA|SELECT/.test((document.activeElement||{}).tagName||"")&&!document.getElementById("gsov")&&AUTH.ok){e.preventDefault();gsOpen()}});
/* 3) contrato automático no formulário + Munck: término = data do serviço */
document.addEventListener("change",e=>{const t=e.target;if(!modal||modal.m!=="rentals"||!t.form||!t.form.classList.contains("fm")||!["cliente","ativo","entrega"].includes(t.name))return;const f=t.form,k=f.contrato;if(k&&!k.value){const n=ctrAuto(f.cliente.value,f.ativo.value,f.entrega.value);if(n){k.value=n;toast("Contrato "+n+" selecionado automaticamente.")}}if(atv(f.ativo.value).tipo==="Munck"&&f.retirada&&f.entrega.value&&(!f.retirada.value||f.retirada.value<f.entrega.value))f.retirada.value=f.entrega.value});
document.head.insertAdjacentHTML("beforeend",`<style>.nav-grp{padding:14px 13px 5px;color:#6b6960;letter-spacing:.14em;font-size:9px;font-weight:800;text-transform:uppercase}.nav-list{overflow-y:auto;min-height:0;flex:1}.nbad{margin-left:auto;background:var(--gold);color:#111;border-radius:99px;font-size:11px;font-weight:800;padding:1px 8px;line-height:18px}@media(max-height:900px){.sidebar .support-card{display:none}.nav-item{min-height:38px}}
.gsbtn{display:inline-flex;align-items:center;gap:8px;min-height:40px;padding:0 12px;border-radius:10px;border:1px solid var(--line);background:var(--panel);color:var(--muted);font:600 13px Manrope,system-ui,sans-serif;cursor:pointer}.gsbtn:hover{border-color:var(--gold);color:var(--cream)}.gsbtn kbd{font:700 10px Manrope,system-ui,sans-serif;border:1px solid var(--line);border-radius:5px;padding:1px 5px}@media(max-width:900px){.gsbtn span,.gsbtn kbd{display:none}}
#gsov{position:fixed;inset:0;z-index:300;background:rgba(0,0,0,.55);display:grid;place-items:start center;padding:9vh 14px}.gsb{width:min(660px,100%);background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:14px;box-shadow:0 20px 60px rgba(0,0,0,.5);color:var(--cream);font-family:Manrope,system-ui,sans-serif}#gsq{width:100%;min-height:50px;border-radius:10px;border:1px solid var(--line);background:var(--panel-soft);color:var(--cream);padding:0 14px;font:inherit;font-size:16px;outline:0}#gsq:focus{border-color:var(--gold)}#gsr{max-height:58vh;overflow:auto;margin:10px 0 6px}#gsr button{display:grid;grid-template-columns:96px minmax(0,1fr);gap:1px 10px;width:100%;text-align:left;padding:9px 10px;border-radius:8px;background:none;border:0;color:var(--cream);cursor:pointer;font:inherit}#gsr button:hover,#gsr button:focus{background:var(--panel-soft);outline:0}#gsr em{grid-row:span 2;font-style:normal;font-size:11px;font-weight:800;color:var(--gold);align-self:center}#gsr b{font-size:14px}#gsr small,.gsb>small{color:var(--muted);font-size:12px}.gsh{padding:4px 10px;color:var(--muted);font-size:11px;font-weight:800;letter-spacing:.08em;text-transform:uppercase}
.chips-ft{display:flex;gap:6px;flex-wrap:wrap}</style>`);
function pgFaturas(){''')
rep('"Usuários":pgUsersN,Atividades:pgLog,Opex:pgOpex,Faturas:pgFaturas};',
    '"Usuários":pgUsersN,Atividades:pgLog,Opex:pgOpex,Faturas:pgFaturas,"Revisão ADM":pgRev};')
# Faturas: botões Receber / Enviar e estado de envio
rep('<td style="white-space:nowrap">${f.status!=="Cancelada"?`<button class="ghost sm" data-act="fpdf" data-v="${esc(f.num)}">PDF</button> <button class="ghost sm" data-act="fcanc" data-v="${esc(f.num)}">Cancelar</button>`:""}</td></tr>`}))}',
    '<td style="white-space:nowrap">${f.status!=="Cancelada"?(()=>{const rs=fatRs(f.num),ab=rs.reduce((t,r)=>t+Math.max(0,+r.valor-recAmt(r)),0),env=rs.length&&rs.every(r=>r.fatEnv);return`<div class="chips-ft">${ab>.005?`<button class="primary-button sm" data-act="frec" data-v="${esc(f.num)}">Receber ${brl(ab)}</button>`:""}<button class="${env?"ghost sm":"primary-button sm"}" data-act="fenv" data-v="${esc(f.num)}">${env?"Reenviar":"Enviar"}</button><button class="ghost sm" data-act="fpdf" data-v="${esc(f.num)}">PDF</button><button class="ghost sm" data-act="fcanc" data-v="${esc(f.num)}">Cancelar</button></div>${env?`<small>Enviada em ${fd(rs[0].fatEnv)} · ${esc(rs[0].fatVia||"")}</small>`:""}`})():""}</td></tr>`}))}')

# qm: novos modais + envio
rep('if(t==="cfat")return cfatHTML();', 'if(t==="cfat")return cfatHTML();if(t==="frec")return frecHTML();if(t==="fenv")return fenvHTML();')
rep('if(g&&qm&&qm.t==="cfat"){e.preventDefault();cfatSubmit(g);return}',
    'if(g&&qm&&qm.t==="cfat"){e.preventDefault();cfatSubmit(g);return}if(g&&qm&&qm.t==="frec"){e.preventDefault();frecSubmit(g);return}if(g&&qm&&qm.t==="fenv"){e.preventDefault();fenvSubmit(g);return}')
rep('case"osdet":det=null;odet=+v;break;',
    'case"osdet":det=null;odet=+v;break;'
    'case"gs":gsOpen();return;'
    'case"revsel":{const r=db.rentals[i];if(r)selV.has(r.id)?selV.delete(r.id):selV.add(r.id);break}'
    'case"revsall":{const L=db.rentals.filter(r=>r.status==="Entregue"&&!r.conf&&!revErr(r));if(L.length&&L.every(r=>selV.has(r.id)))L.forEach(r=>selV.delete(r.id));else L.forEach(r=>selV.add(r.id));break}'
    'case"revok":{const er=revErr(R);if(er)return toast(R.num+": "+er);aprovar(R);selV.delete(R.id);save();toast(R.num+" aprovada para faturamento.");break}'
    'case"revall":{const L=db.rentals.filter(r=>selV.has(r.id)&&!revErr(r));if(!L.length)return toast("Selecione locações prontas para aprovar.");if(!confirm(`Aprovar ${L.length} locação(ões) — ${brl(L.reduce((s,r)=>s+ +r.valor,0))} — para faturamento?`))return;L.forEach(aprovar);selV.clear();LOGA("Aprovou em lote","Revisão do ADM",L.map(r=>r.num).join(", "),brl(L.reduce((s,r)=>s+ +r.valor,0)));save();toast(L.length+" locação(ões) aprovada(s).");break}'
    'case"revdet":det=i;break;'
    'case"frec":{const f=(db.faturas||[]).find(x=>x.num===v);if(!f)break;qm={t:"frec",v};break}'
    'case"fenv":{const f=(db.faturas||[]).find(x=>x.num===v);if(!f)break;qm={t:"fenv",v};break}'
    'case"fshare":fShare(v);return;'
    'case"fwa":{const f=db.faturas.find(x=>x.num===v),c=cli(f.cliente),n=(phMask(c.tel)||"").replace(/\\D/g,""),msg=(document.querySelector(".qmf [name=msg]")||{}).value||fatMsg(f);LOGA("Abriu WhatsApp (fatura)","Fatura",v,"");window.open("https://wa.me/"+(n?(n.length<=11?"55":"")+n:"")+"?text="+encodeURIComponent(msg),"_blank");return}'
    'case"fmail":{const f=db.faturas.find(x=>x.num===v),c=cli(f.cliente),msg=(document.querySelector(".qmf [name=msg]")||{}).value||fatMsg(f);location.href="mailto:"+encodeURIComponent(c.email||"")+"?subject="+encodeURIComponent("Fatura "+v+" — MANUTEC")+"&body="+encodeURIComponent(msg);return}'
    'case"fcopy":{const t=document.querySelector(".qmf [name=msg]");if(t&&navigator.clipboard)navigator.clipboard.writeText(t.value).then(()=>toast("Mensagem copiada."),()=>toast("Selecione o texto e copie."));return}')

# ============ 4) AVISO DE FIM DE CICLO (sino, Modo Foco) — abre a fatura do período já preenchida
rep('add(db.assets.filter(a=>a.status==="Indisponível").length,"equipamento(s) indisponível(is)"',
    'if(MOD_CONTRATOS)db.contracts.forEach((c,ci)=>{if(c.ciclo==="Período livre"||!c.ini||c.ini>t)return;const[de,ate]=cicloPer(c);if(ate>=t||de>ate)return;const n=cfatSets(c,de,ate).ok.length;if(n)N.push({n,txt:`locação(ões) prontas para faturar — ciclo ${fd(de).slice(0,5)} a ${fd(ate).slice(0,5)} do ${c.num} (${c.cliente}) fechou`,nav:"Contratos",f:{},c:"#e5584d",qm:{t:"cfat",i:ci,off:[],de,ate}})});\n add(db.assets.filter(a=>a.status==="Indisponível").length,"equipamento(s) indisponível(is)"')
rep('active=x.nav}break}case"dedit"', 'active=x.nav;if(x.qm)qm={...x.qm,off:[]}}break}case"dedit"')
rep('add(r.filter(x=>x.status==="Entregue"&&!x.conf).length,"locação(ões) executada(s) aguardando revisão do ADM","Locações",{rentals:{status:"Entregue"}},"#e5ae3d");',
    'add(r.filter(x=>x.status==="Entregue"&&!x.conf).length,"locação(ões) executada(s) aguardando revisão do ADM","Revisão ADM",{},"#e5ae3d");')
# conversão de cotação: já sugere o contrato
rep('entrega:q.ini,retirada:q.fim,endereco:cli(q.cliente).end||""}};break}',
    'entrega:q.ini,retirada:q.fim,endereco:cli(q.cliente).end||"",contrato:ctrAuto(q.cliente,q.ativo,q.ini)}};break}')

# ============ CORREÇÃO (bug pré-existente): sincronização de 10 s podia apagar uma alteração feita durante a busca
rep('const save=()=>{try{audit()}catch(e){console.error("audit",e)}pend++;',
    'let SAVEN=0;const save=()=>{try{audit()}catch(e){console.error("audit",e)}pend++;SAVEN++;')
rep('busy=true;try{const T=await pull();if(sg(T)!==lastSig){',
    'busy=true;const sv0=SAVEN;try{const T=await pull();if(SAVEN===sv0&&pend===0&&sg(T)!==lastSig){')

open(P, "w", encoding="utf-8").write(s)
print("OK", N, "substituições")
