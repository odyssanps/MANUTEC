import sys
P = sys.argv[1]
s = open(P, encoding="utf-8").read()
N = 0
def rep(old, new, count=1):
    global s, N
    c = s.count(old)
    if c != count:
        raise SystemExit(f"[ERRO] esperado {count}x, achado {c}x:\n{old[:160]}")
    s = s.replace(old, new)
    N += 1

# 1) Munck: seção estruturada (início/término + detalhamento obrigatório)
rep('const rcv=o.tipo==="Entrega",dis=done?"disabled":"",',
    'const rcv=o.tipo==="Entrega",mkS=!rcv&&o.a.tipo==="Munck",dis=done?"disabled":"",')
rep('${rcv?"":`<label>Detalhamento da atividade <span class="mut">(opcional — sai impresso no comprovante)</span></label>',
    '${rcv?"":`${mkS?`<div class="dr"><div style="flex:1"><label>Início do serviço *</label><input class="in" id="hini" type="time" value="${esc(d.hini||"")}" ${dis}></div><div style="flex:1"><label>Término do serviço *</label><input class="in" id="hfim" type="time" value="${esc(d.hfim||"")}" ${dis}></div></div>`:""}<label>${mkS?\'Detalhamento do serviço realizado <span class="mut">(obrigatório no Munck — sai impresso no comprovante)</span>\':\'Detalhamento da atividade <span class="mut">(opcional — sai impresso no comprovante)</span>\'}</label>')
rep('<div class="card"><h2 style="margin-top:0">${o.tipo==="Retirada"?"Retirada":"Entrega"}</h2>',
    '<div class="card"><h2 style="margin-top:0">${o.tipo==="Serviço"?(o.a.tipo==="Munck"?"Serviço Munck":"Serviço"):o.tipo==="Retirada"?"Retirada":"Entrega"}</h2>')
rep('return{rec:g("rec"),doc:g("doc"),docT:g("docT"),tel:g("tel"),cond:g("cond"),ocor:g("ocor"),det:g("det"),km:g("km")}}',
    'return{rec:g("rec"),doc:g("doc"),docT:g("docT"),tel:g("tel"),cond:g("cond"),ocor:g("ocor"),det:g("det"),km:g("km"),hini:g("hini"),hfim:g("hfim")}}')
rep('if(!dr.rec.trim())return toast("Informe o nome do responsável.");',
    'if(!dr.rec.trim())return toast("Informe o nome do responsável.");{const ov=view(by0(S.sel));if(ov.tipo!=="Entrega"&&ov.a.tipo==="Munck"){if(!dr.hini||!dr.hfim)return toast("Informe o início e o término do serviço do Munck.");if(dr.hfim<=dr.hini)return toast("Informe o término do serviço depois do início.");if(String(dr.det||"").trim().length<10)return toast("Descreva o serviço realizado no Munck (detalhamento obrigatório).")}}')

# 2) Conclusão: compõe o detalhamento estruturado e, no Munck, marca a locação como executada (sem retirada)
rep('async function finish(){const D=J(DONE,{}),o0=by0(S.sel),em=new Date().toISOString();',
    'async function finish(){const D=J(DONE,{}),o0=by0(S.sel),em=new Date().toISOString();{const x=S.sig.dr;if(x.hini&&x.hfim&&!/^Início:/.test(x.det||"")){const mi=t=>{const[h,m]=t.split(":").map(Number);return h*60+m},du=Math.max(0,mi(x.hfim)-mi(x.hini));x.det=`Início: ${x.hini} · Término: ${x.hfim} · Duração: ${Math.floor(du/60)}h${pad(du%60)}\\n${String(x.det||"").trim()}`}}')
rep('if(o0.tipo==="Retirada"){if(a.id)await push("ativos",a.id,{status:"Disponível"});',
    'if(o0.tipo==="Serviço"&&l.id&&a.tipo==="Munck"&&l.status!=="Entregue")await push("locacoes",l.id,{status:"Entregue",historico:rentEv(l,`OS do Munck executada por ${S.drv} (responsável ${dr.rec||"—"}) · ${fotosOf(o0).length} foto(s)`)});if(o0.tipo==="Retirada"){if(a.id)await push("ativos",a.id,{status:"Disponível"});')

# 3) Fila offline: se o banco RECUSAR um item (regra de negócio/permissão), não trava a fila para sempre
rep('}catch(e){SB.set("err",e.message);FLK=false;return}FLK=false;SB.set("on")}',
    '}catch(e){if(/"code":"(P0001|42501|23\\d{3}|22\\d{3})"/.test(e.message)){const q2=J("manutec-fila",[]),it=q2.shift(),rj=J("manutec-recusadas",[]);rj.push({it,err:String(e.message).slice(0,300),em:new Date().toISOString()});W("manutec-recusadas",rj.slice(-50));W("manutec-fila",q2);toast("Erro: o sistema recusou uma alteração — "+((/"message":"([^"]+)"/.exec(e.message)||[])[1]||"verifique com a base")+".");FLK=false;return flush()}SB.set("err",e.message);FLK=false;return}FLK=false;SB.set("on")}')

open(P, "w", encoding="utf-8").write(s)
print("OK", N, "substituições")
