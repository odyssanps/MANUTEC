"""MANUTEC · app do motorista, pacote 2 (aplicar DEPOIS do patch_mot.py)."""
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

LQ = 'locacoes?select=id,numero,status,valor,pagamento,valor_diaria,qtd_diarias,valor_km,km_rodados,data_entrega,hora_entrega,data_retirada,hora_retirada,historico,canhoto_enviado_em,canhoto_enviado_via'
# horímetro: lê as colunas novas; se o banco ainda não tiver a atualização 03, continua funcionando
rep(f'g("{LQ}")', f'g("{LQ},valor_hora,horimetro_ini,horimetro_fim").catch(()=>g("{LQ}"))')

# 9) Munck: atalhos de serviço + repetir o último serviço do cliente
rep('const rcv=o.tipo==="Entrega",mkS=!rcv&&o.a.tipo==="Munck",',
    'const rcv=o.tipo==="Entrega",mkS=!rcv&&o.a.tipo==="Munck",ult=mkS?(J("manutec-ultdet",{})[o.cliente_id]||""):"",hk=o.a.tipo==="Empilhadeira"&&+lc.valor_hora>0,')
rep('<label>${mkS?\'Detalhamento do serviço realizado',
    '${mkS&&!done?`<div class="chips">${["Içamento de ","Carga e descarga de ","Transporte de ","Posicionamento de ","Montagem / desmontagem de ","Remoção de "].map(x=>`<button type="button" class="chip" data-a="chip" data-v="${esc(x)}">${esc(x.trim())}</button>`).join("")}${ult?`<button type="button" class="chip rep" data-a="ult">Repetir último serviço deste cliente</button>`:""}</div>`:""}<label>${mkS?\'Detalhamento do serviço realizado')
rep('else if(a==="mic"){',
    'else if(a==="chip"){const el=$("#det");if(el){el.value=(el.value.trim()?el.value.trim()+"\\n":"")+t.dataset.v;el.focus();el.setSelectionRange(el.value.length,el.value.length);saveDraft()}return}'
    'else if(a==="ult"){const el=$("#det"),o=view(by0(S.sel)),u=J("manutec-ultdet",{})[o.cliente_id]||"";if(el&&u){el.value=u;saveDraft();toast("Último serviço copiado — ajuste o que mudou.")}return}'
    'else if(a==="mic"){')
rep('{const x=S.sig.dr;if(x.hini&&x.hfim&&!/^Início:/.test(x.det||"")){',
    '{const x=S.sig.dr;if(x.hini&&x.hfim&&!/^Início:/.test(x.det||"")){try{const UL=J("manutec-ultdet",{});UL[o0.cliente_id]=String(x.det||"").trim();W("manutec-ultdet",UL)}catch(e){}')

# 10) Empilhadeira: horímetro na entrega e na retirada
rep('<div class="card"><h2 style="margin-top:0">Fotos ${',
    '${hk?`<div class="card"><h2 style="margin-top:0">Horímetro (Empilhadeira)</h2><div class="kv"><span>Valor por hora</span><b>${brM(lc.valor_hora)}</b>${!rcv&&lc.horimetro_ini!=null&&lc.horimetro_ini!==""?`<span>Na entrega</span><b>${fqn(lc.horimetro_ini)} h</b>`:""}</div><label>${rcv?"Horímetro na entrega (h) *":"Horímetro na retirada (h) *"}</label><input class="in" id="hor" type="number" inputmode="decimal" min="0" step="0.1" value="${esc(d.hor??(rcv?lc.horimetro_ini:lc.horimetro_fim)??"")}" placeholder="Leitura do painel" ${dis}></div>`:""}<div class="card"><h2 style="margin-top:0">Fotos ${')
rep('km:g("km"),hini:g("hini"),hfim:g("hfim")}}', 'km:g("km"),hini:g("hini"),hfim:g("hfim"),hor:g("hor")}}')
rep('if(String(dr.det||"").trim().length<10)return toast("Descreva o serviço realizado no Munck (detalhamento obrigatório).")}}',
    'if(String(dr.det||"").trim().length<10)return toast("Descreva o serviço realizado no Munck (detalhamento obrigatório).")}if(dr.hor!==undefined){if(dr.hor===""||+dr.hor<0)return toast("Informe o horímetro do equipamento (h).");const lh=by("locacoes",ov.locacao_id);if(ov.tipo==="Retirada"&&lh.horimetro_ini!=null&&lh.horimetro_ini!==""&&+dr.hor<+lh.horimetro_ini)return toast("Informe um horímetro de retirada maior ou igual ao da entrega ("+lh.horimetro_ini+" h).")}}')
rep('if(dr.km!==undefined&&lc0.id){',
    'if(dr.hor!==undefined&&dr.hor!==""&&lc0.id){const hv=+dr.hor,Ph=o0.tipo==="Entrega"?{horimetro_ini:hv}:{horimetro_fim:hv};if(o0.tipo!=="Entrega"){const hi=+lc0.horimetro_ini||0,tt=(+lc0.qtd_diarias||0)*(+lc0.valor_diaria||0)+(+lc0.km_rodados||0)*(+lc0.valor_km||0)+Math.max(0,hv-hi)*(+lc0.valor_hora||0);if(tt>0)Ph.valor=Math.round(tt*100)/100}await push("locacoes",lc0.id,Ph)}if(dr.km!==undefined&&lc0.id){')
rep('const itensLoc=(desc,dia,qd,kv,km,total)=>{', 'const itensLoc=(desc,dia,qd,kv,km,total,vh,hr)=>{')
rep('if(+km>0)I.push(["KM rodado",fqn(km)+" km",brM(kv),brM(km*kv)]);if(!I.length)',
    'if(+km>0)I.push(["KM rodado",fqn(km)+" km",brM(kv),brM(km*kv)]);if(+hr>0&&+vh>0)I.push(["Horas de uso (horímetro)",fqn(hr)+" h",brM(vh),brM(hr*vh)]);if(!I.length)')
rep('itensLoc(o.a.descricao||o.a.tag,lc.valor_diaria,lc.qtd_diarias,lc.valor_km,d.km??lc.km_rodados,lc.valor||0)',
    'itensLoc(o.a.descricao||o.a.tag,lc.valor_diaria,lc.qtd_diarias,lc.valor_km,d.km??lc.km_rodados,lc.valor||0,lc.valor_hora,lc.horimetro_ini!=null&&lc.horimetro_ini!==""&&(d.hor??lc.horimetro_fim)!=null&&(d.hor??lc.horimetro_fim)!==""&&o.tipo==="Retirada"?Math.max(0,+(d.hor??lc.horimetro_fim)-+lc.horimetro_ini):0)')
# estilos dos atalhos
i=s.find('</style>');s=s[:i]+'.chips{display:flex;flex-wrap:wrap;gap:6px;margin:12px 0 4px}.chip{border:1px solid var(--line,#3a3935);background:transparent;color:inherit;border-radius:99px;padding:9px 12px;font:700 13px/1 inherit;min-height:38px;cursor:pointer}.chip.rep{border-color:var(--gold,#e5ae3d);color:var(--gold,#e5ae3d)}'+s[i:];N+=1

open(P, "w", encoding="utf-8").write(s)
print("OK", N, "substituições")
