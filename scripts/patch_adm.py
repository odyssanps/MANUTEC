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

# ---------------------------------------------------------------- 1. SAUDAÇÃO
rep('nm=((db.users.find(u=>u.perfil==="Administrador")||{}).nome||"").split(" ")[0]',
    'nm=nomeCurto()')
rep('const cap=s=>s[0].toUpperCase()+s.slice(1);',
    'const cap=s=>s[0].toUpperCase()+s.slice(1);\n'
    '/* Saudação: SEMPRE o usuário logado nesta sessão (AUTH.me). Sem nome carregado => só "Bom dia". */\n'
    'const nomeCurto=()=>{try{return String((AUTH.me&&AUTH.me.nome)||"").trim().split(/\\s+/)[0]||""}catch(e){return""}};')

# ---------------------------------------------------------------- 2. CONSTANTES (contratos)
rep('const PERM={Master:',
    'const CMOD=["Todas","Munck","Plataforma Elevatória","Empilhadeira","Munck + Plataforma Elevatória","Munck + Empilhadeira","Plataforma Elevatória + Empilhadeira"],CICLO=["Mensal","Quinzenal","Semanal","Período livre"];\n'
    'const PERM={Master:')
rep('const MOD_CONTRATOS=false;', 'const MOD_CONTRATOS=true;')
rep('["Contratos","contracts"],["Equipamentos","equipment"]',
    '["Contratos","contracts"],["Faturas","finance"],["Equipamentos","equipment"]')

# ---------------------------------------------------------------- 3. MODELO DE DADOS
rep('function seed(){const E={clients:[],assets:[],gastos:[],rentals:[],quotes:[],contracts:[],os:[],users:[],log:[],cfg:[]};',
    'function seed(){const E={clients:[],assets:[],gastos:[],rentals:[],quotes:[],contracts:[],faturas:[],os:[],users:[],log:[],cfg:[]};')
rep('return{clients,assets,gastos:[],rentals,quotes,contracts:[],os,users,log:[]}}',
    'return{clients,assets,gastos:[],rentals,quotes,contracts:[],faturas:[],os,users,log:[]}}')
rep('fatEnv:"fatura_enviada_em",fatVia:"fatura_enviada_via",hist:"historico"}],',
    'fatEnv:"fatura_enviada_em",fatVia:"fatura_enviada_via",hist:"historico",contrato:["contrato_id","contracts","num"],fatId:["fatura_id","faturas","num"]}],')
rep('contracts:["contratos",{num:"numero",cliente:["cliente_id","clients","nome"],ativo:["ativo_id","assets","tag"],dias:"dias",diaria:"valor_diaria",valor:"valor_total",ini:"inicio",docT:"doc_tipo",docN:"doc_numero",fatura:"fatura_status"}],',
    'contracts:["contratos",{num:"numero",cliente:["cliente_id","clients","nome"],ativo:["ativo_id","assets","tag"],dias:"dias",diaria:"valor_diaria",valor:"valor_total",ini:"inicio",fim:"fim",ciclo:"ciclo",modal:"modalidades",obs:"observacao",docT:"doc_tipo",docN:"doc_numero",fatura:"fatura_status"}],\n'
    'faturas:["faturas",{num:"numero",cliente:["cliente_id","clients","nome"],contrato:["contrato_id","contracts","num"],de:"periodo_ini",ate:"periodo_fim",valor:"valor",status:"status",emitida:"emitida_em",por:"emitida_por",itens:"itens",obs:"observacao"}],')
# ordem de gravação: contratos e faturas ANTES das locações (chaves estrangeiras)
rep('ORD=["users","clients","assets","gastos","rentals","quotes","contracts","os","log","cfg"];',
    'ORD=["users","clients","assets","gastos","contracts","faturas","rentals","quotes","os","log","cfg"];')
rep('ordens_servico:"numero",atividades:"id",configuracoes:"id"};',
    'ordens_servico:"numero",faturas:"numero",atividades:"id",configuracoes:"id"};')
# banco sem a atualização 03: mensagem clara em vez de erro técnico
rep('let RW;try{RW=await q()}catch(e){if(k==="gastos"&&m.comp&&/comprovantes/.test(e.message)){',
    'let RW;try{RW=await q()}catch(e){if(/42703|42P01|does not exist|schema cache/i.test(e.message)&&/faturas|contrato_id|fatura_id|modalidades|ciclo|"fim"|\\.fim/i.test(e.message))throw new Error("Banco desatualizado: rode o arquivo 03_atualizacao_contratos_faturas.sql no Supabase (SQL Editor) e recarregue.");if(k==="gastos"&&m.comp&&/comprovantes/.test(e.message)){')
rep('["usuarios","clientes","ativos","locacoes","cotacoes","contratos","ordens_servico","atividades"].map(t=>SB.req',
    '["usuarios","clientes","ativos","locacoes","cotacoes","contratos","faturas","ordens_servico","atividades"].map(t=>SB.req')
rep('const AUDK={clients:"nome",assets:"tag",rentals:"num",quotes:"num",contracts:"num",os:"num",users:"nome"},AUDN={clients:"Cliente",assets:"Equipamento",rentals:"Locação",quotes:"Cotação",contracts:"Contrato",os:"Ordem de serviço",users:"Usuário"}',
    'const AUDK={clients:"nome",assets:"tag",rentals:"num",quotes:"num",contracts:"num",faturas:"num",os:"num",users:"nome"},AUDN={clients:"Cliente",assets:"Equipamento",rentals:"Locação",quotes:"Cotação",contracts:"Contrato",faturas:"Fatura",os:"Ordem de serviço",users:"Usuário"}')
rep('conf:"Conferido",', 'conf:"Aprovação do ADM",fatId:"Fatura",contrato:"Contrato",')

# ---------------------------------------------------------------- 4. MUNCK = só OS (serviço) vinculada à locação
rep('entregaOS=r=>db.os.find(o=>o.locacao===r.num&&o.tipo==="Entrega");',
    'entregaOS=r=>isMunck(r)?(db.os.find(o=>o.locacao===r.num&&o.tipo==="Serviço")||db.os.find(o=>o.locacao===r.num&&o.tipo==="Entrega")):db.os.find(o=>o.locacao===r.num&&o.tipo==="Entrega");')
rep('const linkEntrega=(r,mot)=>{const o=entregaOS(r),f={cliente:r.cliente,ativo:r.ativo,endereco:r.endereco,data:r.entrega,hora:r.hentrega,motorista:mot};if(!o)db.os.push({id:uid(),created_at:new Date().toISOString(),num:nextNum(db.os,"OS"),tipo:"Entrega",',
    'const linkEntrega=(r,mot)=>{const o=entregaOS(r),f={cliente:r.cliente,ativo:r.ativo,endereco:r.endereco,data:r.entrega,hora:r.hentrega,motorista:mot};if(o&&o.exec!=="Realizada")f.tipo=isMunck(r)?"Serviço":"Entrega";if(!o)db.os.push({id:uid(),created_at:new Date().toISOString(),num:nextNum(db.os,"OS"),tipo:isMunck(r)?"Serviço":"Entrega",')
rep('db.rentals.forEach(r=>{if(!entregaOS(r)){const ok=r.status==="Entregue";db.os.push({id:uid(),created_at:new Date().toISOString(),num:nextNum(db.os,"OS"),tipo:"Entrega",',
    'db.rentals.forEach(r=>{if(!entregaOS(r)){const ok=r.status==="Entregue";db.os.push({id:uid(),created_at:new Date().toISOString(),num:nextNum(db.os,"OS"),tipo:isMunck(r)?"Serviço":"Entrega",')
rep('db.rentals.forEach(r=>{if(!retiradaOS(r)){linkRetirada(r,d0?d0.nome:"");ch=1}});return ch};',
    'db.rentals.forEach(r=>{if(!isMunck(r)&&!retiradaOS(r)){linkRetirada(r,d0?d0.nome:"");ch=1}if(isMunck(r)&&r.status!=="Entregue"){const o=entregaOS(r);if(o&&o.exec==="Realizada"){r.status="Entregue";logE(r,"OS do Munck executada ("+o.num+")");ch=1}}});return ch};')
rep('const linkRetirada=(r,mot)=>{const o=retiradaOS(r),',
    'const linkRetirada=(r,mot)=>{if(isMunck(r)){const x=retiradaOS(r);if(x&&x.exec!=="Realizada")db.os.splice(db.os.indexOf(x),1);return}const o=retiradaOS(r),')
rep('const retDone=r=>db.os.some(o=>o.locacao===r.num&&o.tipo==="Retirada"&&o.exec==="Realizada"),',
    'const retDone=r=>{if(isMunck(r)&&!retiradaOS(r)){const o=entregaOS(r);return!!o&&o.exec==="Realizada"}return db.os.some(o=>o.locacao===r.num&&o.tipo==="Retirada"&&o.exec==="Realizada")},')
rep('if(o.tipo==="Entrega"&&r){if(r.status!=="Entregue")logE(r,"Equipamento entregue ao cliente"+(o.motorista?" por "+o.motorista:""));r.status="Entregue";setLoc(r.ativo);',
    'const _mk=o.tipo==="Serviço"&&!!r&&isMunck(r);if((o.tipo==="Entrega"||_mk)&&r){if(r.status!=="Entregue")logE(r,(_mk?"OS do Munck executada":"Equipamento entregue ao cliente")+(o.motorista?" por "+o.motorista:""));r.status="Entregue";if(!_mk)setLoc(r.ativo);')

# helpers novos (logo após cli/atv)
rep('const cli=n=>db.clients.find(c=>c.nome===n)||{},atv=t=>db.assets.find(a=>a.tag===t)||{};',
    'const cli=n=>db.clients.find(c=>c.nome===n)||{},atv=t=>db.assets.find(a=>a.tag===t)||{};\n'
    '/* ===== Regras de negócio: modalidade, revisão do ADM e faturamento ===== */\n'
    'const isMunck=r=>!!r&&atv(r.ativo).tipo==="Munck";\n'
    'const munckSo=r=>isMunck(r)&&!retiradaOS(r);\n'
    '/* Máquina de estados da locação: Pendente → Executada (Entregue) → Aprovada pelo ADM (conf) → Fatura emitida (Gerada) → Paga.\n'
    '   fatBloq devolve o motivo do bloqueio da emissão ("" = pode emitir). Mesmo controle existe no banco (03_atualizacao). */\n'
    'const fatBloq=r=>{if(!r)return"Locação não encontrada.";if(r.status!=="Entregue")return isMunck(r)?"a OS do Munck ainda não foi executada.":"a locação ainda não foi entregue.";if(isMunck(r)){const o=entregaOS(r);if(o&&!String(o.detalhe||"").trim())return"a OS do Munck está sem o detalhamento do serviço."}if(!r.conf)return"aguardando revisão e aprovação do ADM.";return""};\n'
    'const ctrCobre=(c,tipo)=>{const m=String((c&&c.modal)||"Todas");return m==="Todas"||m.split(" + ").includes(tipo)},modSob=(a,b)=>{const L=x=>String(x||"Todas")==="Todas"?TIPOS:String(x).split(" + ");return L(a).some(t=>L(b).includes(t))};\n'
    'const ctrSt=c=>{const t=off(0),e=cEnd(c);return t<c.ini?["A iniciar","b-y"]:t>e?["Encerrado","b-n"]:["Vigente","b-g"]};\n'
    'const refD=r=>r.retirada||r.entrega,addD=(s,n)=>{const d=pd(s);d.setDate(d.getDate()+n);return iso(d)},fatsOf=c=>(db.faturas||[]).filter(f=>f.contrato===c.num&&f.status!=="Cancelada");\n'
    'const lastConf=r=>{const h=hget(r).filter(x=>/^Revisão do ADM: aprovada/.test(x.e)).pop();return h?h.u+" em "+fd(loc16(h.t).slice(0,10)):""};\n'
    'const emitBtn=(r,i,t)=>r.contrato?`<span class="badge b-n" title="Faturada pela fatura única do contrato">Fatura do contrato ${esc(r.contrato)}</span>`:fatBloq(r)?`<button class="ghost sm" disabled title="${esc(fatBloq(r))}">Cobrança bloqueada</button>`:`<button class="primary-button sm" data-act="qm" data-m="emit" data-i="${i}">${t}</button>`;')

# ---------------------------------------------------------------- 5. CONTRATOS: vigência (fim), reserva de equipamento e conflitos
rep('function cEnd(c){const e=pd(c.ini);e.setDate(e.getDate()+(+c.dias||1)-1);return iso(e)}',
    'function cEnd(c){if(c.fim)return c.fim;if(!c.ini)return"";const e=pd(c.ini);e.setDate(e.getDate()+(+c.dias||1)-1);return iso(e)}')
rep('function ocupacao(tag,ign){', 'function ocupacao(tag,ign,ctr){')
rep('db.rentals.forEach(r=>{if(r.ativo!==tag||r.num===ign)return;',
    'db.rentals.forEach(r=>{if(r.ativo!==tag||r.num===ign||(ctr&&r.contrato===ctr))return;')
rep('db.contracts.forEach(c=>{if(c.ativo!==tag||c.num===ign)return;',
    'db.contracts.forEach(c=>{if(!c.ativo||c.ativo!==tag||c.num===ign||c.num===ctr)return;')
rep('const indisp=(tag,ini,fim,ign)=>{', 'const indisp=(tag,ini,fim,ign,ctr)=>{')
rep('const c=ocupacao(tag,ign).find(', 'const c=ocupacao(tag,ign,ctr).find(')
rep('if(!d.ini||!(+d.dias>0))return[];return[d.ini+"T00:00",cEnd(d)+"T23:59"]};',
    'if(!d.ini||!(d.fim||+d.dias>0))return[];return[d.ini+"T00:00",cEnd(d)+"T23:59"]};')
rep(':o.ativo===d.ativo&&o.ini===d.ini&&+o.dias===+d.dias))return"";return indisp(d.ativo,ini,fim,m==="quotes"?"":o?o.num:"")};',
    ':o.ativo===d.ativo&&o.ini===d.ini&&(o.fim||"")===(d.fim||"")&&+o.dias===+d.dias))return"";return indisp(d.ativo,ini,fim,m==="quotes"?"":o?o.num:"",m==="rentals"?d.contrato:m==="contracts"?(o?o.num:""):"")};')
rep('function calc(f){if(f.dias){', 'function calc(f){if(modal&&modal.m==="contracts")return;if(f.dias){')
rep('const K=["rentals","quotes","contracts","os"];if(m==="clients")sw(K,"cliente",o.nome,d.nome);',
    'const K=["rentals","quotes","contracts","os","faturas"];if(m==="clients")sw(K,"cliente",o.nome,d.nome);')
rep('m==="rentals"?db.os.some(x=>x.locacao===r.num)||db.quotes.some(x=>x.conv===r.num):false};',
    'm==="rentals"?db.os.some(x=>x.locacao===r.num)||db.quotes.some(x=>x.conv===r.num):m==="contracts"?db.rentals.some(x=>x.contrato===r.num)||(db.faturas||[]).some(f=>f.contrato===r.num):false};')
rep('o==="m"?db.users.filter(u=>u.perfil==="Motorista"&&u.ativo!==false).map(u=>[u.nome,u.nome]):',
    'o==="m"?db.users.filter(u=>u.perfil==="Motorista"&&u.ativo!==false).map(u=>[u.nome,u.nome]):o==="a0"?[["","— Nenhum (contrato guarda-chuva) —"],...atvOpts()]:o==="k"?[["","— Avulsa (sem contrato) —"],...db.contracts.map(c=>[c.num,`${c.num} — ${c.cliente} · ${c.modal||"Todas"} (${fd(c.ini)} a ${fd(cEnd(c))})`])]:')
# formulários
rep('["obs","Observações e confirmações importantes (saem na fatura)","text",0,0,1],["motorista","Motorista da entrega","select","m",1]],',
    '["obs","Observações e confirmações importantes (saem na fatura)","text",0,0,1],["contrato","Contrato (fatura única por período) — opcional","select","k"],["motorista","Motorista da entrega / da OS do Munck","select","m",1]],')
rep('contracts:[...CA,["ini","Início","date",0,1],["dias","Quantidade de dias","number",0,1],["diaria","Valor da diária (R$)","number",0,1],["valor","Valor total (R$) — calculado","number",0,1],["docT","Tipo do documento de cobrança","select",DOCT],["docN","Nº do documento / comprovante (opcional)","text"]],',
    'contracts:[["cliente","Cliente","select","c",1],["modal","Modalidades cobertas","select",CMOD,1],["ini","Início da vigência","date",0,1],["fim","Fim da vigência","date",0,1],["ciclo","Ciclo da fatura única","select",CICLO,1],["ativo","Equipamento dedicado (opcional — fica reservado na vigência)","select","a0"],["diaria","Valor de referência da diária (R$, opcional)","number"],["obs","Condições / observações do contrato","text",0,0,1]],')
rep('["obsm","Observação registrada pelo motorista","text",0,0,1]],',
    '["obsm","Observação registrada pelo motorista","text",0,0,1],["detalhe","Detalhamento do serviço realizado (obrigatório no Munck)","text",0,0,1]],')
rep('contracts:{docT:"Fatura"},users:', 'contracts:{docT:"Fatura",modal:"Todas",ciclo:"Mensal"},users:')

# validação
rep('if(m==="contracts"){if(!(+d.dias>=1)||+d.dias!==Math.floor(+d.dias))er.push("Quantidade de dias deve ser um número inteiro (mínimo 1).");if(!(+d.diaria>0))er.push("Informe o valor da diária.")}',
    'if(m==="contracts"){if(d.ini&&d.fim&&d.fim<d.ini)er.push("O fim da vigência não pode ser antes do início.");if(d.diaria!==""&&d.diaria!=null&&!(+d.diaria>=0))er.push("Valor de referência inválido.");if(d.ativo&&!ctrCobre(d,atv(d.ativo).tipo))er.push("O equipamento dedicado não é de uma modalidade coberta pelo contrato.");'
    'const me0=i!=null?db.contracts[i]:null,sob=d.ini&&d.fim?db.contracts.find((c,j)=>j!==i&&c.cliente===d.cliente&&c.ini<=d.fim&&d.ini<=cEnd(c)&&modSob(c.modal,d.modal)):null;if(sob)er.push(`Conflito: o contrato ${sob.num} do mesmo cliente já cobre essa modalidade em parte do período (${fd(sob.ini)} a ${fd(cEnd(sob))}).`);'
    'if(me0){const fora=db.rentals.filter(r=>r.contrato===me0.num&&(r.entrega<d.ini||r.entrega>d.fim||r.cliente!==d.cliente||!ctrCobre(d,atv(r.ativo).tipo)));if(fora.length)er.push("Locações vinculadas ficariam fora do contrato: "+fora.map(r=>r.num).join(", ")+".");const fx=fatsOf(me0).find(f=>f.de<d.ini||f.ate>d.fim);if(fx)er.push(`A fatura ${fx.num} (${fd(fx.de)} a ${fd(fx.ate)}) ficaria fora da nova vigência.`)}}\n'
    'if(m==="rentals"){const o0=i!=null?db.rentals[i]:null;if(d.contrato){const c=db.contracts.find(x=>x.num===d.contrato);if(!c)er.push("Contrato não encontrado.");else{if(c.cliente!==d.cliente)er.push(`O contrato ${c.num} é de outro cliente (${c.cliente}).`);if(d.entrega&&(d.entrega<c.ini||d.entrega>cEnd(c)))er.push(`A entrega precisa estar dentro da vigência do contrato ${c.num} (${fd(c.ini)} a ${fd(cEnd(c))}).`);if(d.ativo&&!ctrCobre(c,atv(d.ativo).tipo))er.push(`O contrato ${c.num} não cobre a modalidade ${atv(d.ativo).tipo}.`)}}if(o0&&(o0.fatId||emit(o0))&&(d.contrato||"")!==(o0.contrato||""))er.push("Locação já faturada: o contrato não pode ser alterado.")}')

# gravação: contrato calcula dias; edição de locação aprovada/faturada
rep('const arr=db[m];let mot="";if(m==="rentals"){mot=d.motorista;delete d.motorista}',
    'const arr=db[m];let mot="";if(m==="rentals"){mot=d.motorista;delete d.motorista}\n'
    'if(m==="contracts"){d.dias=Math.round((pd(d.fim)-pd(d.ini))/864e5)+1;d.valor=""}\n'
    'if(m==="rentals"&&i!=null){const o0=arr[i],FK=["cliente","ativo","diaria","diarias","kmv","km","valor"],nv=(x,k)=>k==="cliente"||k==="ativo"?String(x[k]??""):String(Math.round((+x[k]||0)*100)),ch=FK.filter(k=>nv(o0,k)!==nv(d,k));if(ch.length&&emit(o0)){modal.err=["Cobrança já emitida: cliente, equipamento e valores não podem mudar. Cancele a fatura antes (menu Faturas)."];return render()}if(ch.length&&o0.conf){d.conf=false;logE(o0,"Aprovação do ADM revogada automaticamente: valores alterados ("+ch.map(k=>audLab("rentals",k)).join(", ")+")")}}')
rep('toast(m==="rentals"&&i==null?"Locação criada e OS de entrega gerada para o motorista.":ONE[m]+" salvo(a) com sucesso.")});',
    'toast(m==="rentals"&&i==null?(isMunck(arr[arr.length-1])?"Locação de Munck criada: OS de serviço gerada para o motorista.":"Locação criada e OS de entrega gerada para o motorista."):ONE[m]+" salvo(a) com sucesso.")});')
rep("Ao salvar, a OS de entrega do equipamento é criada automaticamente para o motorista escolhido.",
    "Ao salvar, a OS de entrega do equipamento é criada automaticamente para o motorista escolhido. Munck: é criada uma única OS de serviço (sem retirada), com detalhamento obrigatório.")

# ---------------------------------------------------------------- 6. REVISÃO DO ADM + bloqueios de emissão
rep('case"conf":if(R.status!=="Entregue")return toast("Marque a locação como Entregue antes de conferir.");R.conf=!R.conf;logE(R,R.conf?"Conferência realizada":"Conferência desfeita");save();break;',
    'case"conf":{if(!R.conf){if(R.status!=="Entregue")return toast(isMunck(R)?"A OS do Munck precisa estar executada antes da revisão do ADM.":"Marque a locação como Entregue antes da revisão do ADM.");if(isMunck(R)){const o=entregaOS(R);if(!o||o.exec!=="Realizada")return toast("A OS do Munck ainda não foi executada.");if(!String(o.detalhe||"").trim())return toast("Munck: a OS precisa ter o detalhamento do serviço realizado antes da aprovação (edite a OS "+o.num+").")}'
    'if(!confirm("Aprovar a locação "+R.num+" para faturamento?\\n\\nValor: "+brl(R.valor)+(+R.km>0?" · KM: "+fq(R.km):"")+(+R.diarias>0?" · Diárias: "+fq(R.diarias):"")+(canhotoOf(R)?"":"\\nATENÇÃO: sem canhoto/assinatura do cliente.")+"\\n\\nDepois de aprovada, a cobrança poderá ser emitida."))return;R.conf=true;logE(R,"Revisão do ADM: aprovada para faturamento")}'
    'else{if(emit(R)||R.fatId)return toast("Cobrança já emitida: cancele a fatura antes de desfazer a aprovação.");R.conf=false;logE(R,"Revisão do ADM desfeita")}save();break}')
rep('case"fat":R.fatura=FAT[(FAT.indexOf(R.fatura)+1)%3];save();break;',
    'case"fat":return toast("Use o fluxo: revisão do ADM → emitir cobrança → registrar recebimento.");')
rep('case"pdff":if(!emit(R)){qm={t:"emit",i};break}return gerarFat([R]);',
    'case"pdff":if(!emit(R)){if(R.contrato)return toast(R.num+" pertence ao contrato "+R.contrato+": fature pela fatura única do período (Contratos).");if(fatBloq(R))return toast("Cobrança bloqueada: "+fatBloq(R));qm={t:"emit",i};break}return gerarFat([R]);')
rep('case"qm":qm={t:m,v,i};break;',
    'case"qm":{if(m==="emit"&&R){if(R.contrato)return toast(R.num+" pertence ao contrato "+R.contrato+": fature pela fatura única do período (Contratos).");if(fatBloq(R))return toast("Cobrança bloqueada: "+fatBloq(R))}qm={t:m,v,i};break}')
rep('else if(t==="emit"){if(r.pgto==="Pedido de compras"&&!d.prev){',
    'else if(t==="emit"){if(emit(r)){qm=null;return render()}if(r.contrato||fatBloq(r)){qm.err=r.contrato?"Locação de contrato: use a fatura única do período (Contratos).":"Cobrança bloqueada: "+fatBloq(r);return render()}if(r.pgto==="Pedido de compras"&&!d.prev){')
rep('case"tglst":{R.status=R.status==="Pendente"?"Entregue":"Pendente";',
    'case"tglst":{if(R.status==="Pendente"&&isMunck(R))return toast("Munck: a execução é registrada pela OS de serviço (app do motorista ou Ordens de Serviço), com o detalhamento.");if(R.status==="Entregue"&&(R.conf||emit(R)))return toast("Locação já aprovada pelo ADM: desfaça a aprovação antes.");R.status=R.status==="Pendente"?"Entregue":"Pendente";')
rep('if(R.status==="Entregue")setLoc(R.ativo);save();break}',
    'if(R.status==="Entregue"&&!isMunck(R))setLoc(R.ativo);save();break}')
rep('if(m==="rentals"){if(db.os.some(o=>o.locacao===row.num&&o.exec==="Realizada"))return toast("Locação com OS já realizada: não pode ser excluída.");',
    'if(m==="rentals"){if(row.fatId||emit(row))return toast("Locação já faturada: cancele a fatura antes de excluir.");if(db.os.some(o=>o.locacao===row.num&&o.exec==="Realizada"))return toast("Locação com OS já realizada: não pode ser excluída.");')

# gerarFat: fatura única avulsa sem duplicidade, numeração para TODAS as locações
rep('function gerarFat(rs){if(!rs.length)return toast("Nenhuma locação nos filtros atuais.");if(!rs[0].docN||!/\\S/.test(rs[0].docN)){const n=fmtFat(fatNext());rs.forEach(r=>{if(!r.docN)r.docN=n});if(rs[0].docT==="Fatura"||!rs[0].docT)cfgSet("next_fatura",+n+1)}pdfGen(async()=>[fatData(rs)],"Fatura-"+rs[0].num+".pdf","dl");rs.forEach(r=>{if(r.fatura==="Pendente de Emissão"){r.fatura="Gerada";logE(r,"Fatura emitida")}});save();render()}',
    '''/* Emissão de fatura: só locações aprovadas pelo ADM, de um cliente, ainda não faturadas. Cria o registro em "faturas" (rastreabilidade). */
function novaFatura(rs,o){o=o||{};const bq=rs.filter(r=>fatBloq(r));if(bq.length){toast(bq[0].num+": cobrança bloqueada — "+fatBloq(bq[0]));return""}if(rs.some(r=>r.fatId||emit(r))){toast("Há locação já faturada na seleção.");return""}if(new Set(rs.map(r=>r.cliente)).size>1){toast("A fatura só pode agrupar locações de um cliente.");return""}
 db.faturas=db.faturas||[];let n=String(o.num||"").trim();if(n&&db.faturas.some(f=>f.num===n)){toast("Já existe a fatura nº "+n+". Deixe o número em branco para usar o próximo.");return""}if(!n)n=fmtFat(fatNext());
 const de=o.de||rs.map(r=>r.entrega).sort()[0],ate=o.ate||rs.map(refD).sort().pop(),tot=Math.round(rs.reduce((s,r)=>s+ +r.valor,0)*100)/100,now=new Date().toISOString();
 db.faturas.push({id:uid(),created_at:now,num:n,cliente:rs[0].cliente,contrato:o.contrato||"",de,ate,valor:tot,status:"Emitida",emitida:now,por:opUser().nome,itens:JSON.stringify(rs.map(r=>r.num)),obs:""});
 if(/^\\d+$/.test(n))cfgSet("next_fatura",Math.max(+n+1,fatNext()));
 rs.forEach(r=>{r.fatId=n;r.docT="Fatura";r.docN=n;r.fatura="Gerada";if(o.venc)r.venc=o.venc;logE(r,"Fatura "+n+" emitida"+(o.contrato?" — fatura única do contrato "+o.contrato+", período "+fd(de)+" a "+fd(ate):"")+" · "+brl(tot))});
 LOGA("Emitiu fatura","Fatura",n,rs.map(r=>r.num).join(", ")+" · "+brl(tot));
 pdfGen(async()=>[fatData(rs)],"Fatura-"+n+".pdf","dl");return n}
function gerarFat(rs){if(!rs.length)return toast("Nenhuma locação selecionada.");const em=rs.filter(emit),ne=rs.filter(r=>!emit(r));
 if(em.length&&ne.length)return toast("A seleção mistura locações já faturadas e não faturadas. Emita as pendentes separadamente.");
 if(ne.length){const ct=ne.find(r=>r.contrato);if(ct)return toast(ct.num+" pertence ao contrato "+ct.contrato+": fature pela fatura única do período (Contratos).");const n=novaFatura(ne,{num:ne.length===1?ne[0].docN:"",venc:ne[0].venc});if(n){save();render()}return n}
 const ns=[...new Set(em.map(r=>r.fatId||r.docN||""))];if(ns.length>1)return toast("As locações pertencem a documentos diferentes ("+ns.filter(Boolean).join(", ")+"). Reimprima um de cada vez.");
 pdfGen(async()=>[fatData(em)],"Fatura-"+(em[0].docN||em[0].num)+".pdf","dl")}''')
rep('if(d.docT==="Fatura"){qm=null;gerarFat([r]);logE(r,"Dados da fatura: vencimento "+fd(d.venc)+(d.prev?", entrada prevista "+fd(d.prev):""));save();render();return}',
    'if(d.docT==="Fatura"){if(!gerarFat([r])){qm.err="Fatura não emitida — veja o aviso.";return render()}qm=null;logE(r,"Dados da fatura: vencimento "+fd(d.venc)+(d.prev?", entrada prevista "+fd(d.prev):""));save();render();return}')
rep('const fatMax=()=>db.rentals.reduce((m,r)=>{const x=/^\\d+$/.test(String(r.docN||"").trim())&&(r.docT||"Fatura")==="Fatura"?+r.docN:0;return Math.max(m,x)},0),',
    'const fatMax=()=>Math.max(db.rentals.reduce((m,r)=>{const x=/^\\d+$/.test(String(r.docN||"").trim())&&(r.docT||"Fatura")==="Fatura"?+r.docN:0;return Math.max(m,x)},0),(db.faturas||[]).reduce((m,f)=>/^\\d+$/.test(String(f.num||""))?Math.max(m,+f.num):m,0)),')

# ---------------------------------------------------------------- 7. PAINEL FINANCEIRO DA LOCAÇÃO
rep('${!emit(r)?`<button class="primary-button sm" data-act="qm" data-m="emit" data-i="${i}">Cobrança de Locação</button>`:""}',
    '${!emit(r)?emitBtn(r,i,"Cobrança de Locação"):""}')
rep(':"Ainda não emitida",emit(r)?((r.docT||"").startsWith("Cobrança")?`<button class="ghost sm" data-act="qm" data-m="cob" data-i="${i}">Ver mensagem</button>`:`<button class="ghost sm" data-act="pdff" data-i="${i}">Baixar fatura</button>`):`<button class="primary-button sm" data-act="qm" data-m="emit" data-i="${i}">Emitir Cobrança de Locação</button>`),',
    ':(r.contrato?"Pela fatura única do contrato "+esc(r.contrato)+" (Contratos → Fatura do período)":fatBloq(r)?"Bloqueada: "+esc(fatBloq(r)):"Ainda não emitida"),emit(r)?((r.docT||"").startsWith("Cobrança")?`<button class="ghost sm" data-act="qm" data-m="cob" data-i="${i}">Ver mensagem</button>`:`<button class="ghost sm" data-act="pdff" data-i="${i}">Baixar fatura</button>`):emitBtn(r,i,"Emitir Cobrança de Locação")),')
rep('row(r.conf?1:cs?0:2,"Conferência (manual)",r.conf?"Conferido pela administração":cs?"Canhoto recebido — falta conferir":"Disponível após a entrega",cs?`<button class="${r.conf?"ghost sm":"primary-button sm"}" data-act="conf" data-i="${i}">${r.conf?"Desfazer":"Conferir"}</button>`:""),',
    'row(r.conf?1:r.status==="Entregue"?0:2,"Revisão do ADM (libera o faturamento)",r.conf?"Aprovada"+(lastConf(r)?" por "+esc(lastConf(r)):" pela administração"):r.status==="Entregue"?(isMunck(r)&&eo&&!String(eo.detalhe||"").trim()?"Falta o detalhamento do serviço na OS do Munck":"Executada — aguardando revisão e aprovação do ADM"+(cs?"":" (sem canhoto assinado)")):(isMunck(r)?"Disponível após a execução da OS do Munck":"Disponível após a entrega"),r.status==="Entregue"?`<button class="${r.conf?"ghost sm":"primary-button sm"}" data-act="conf" data-i="${i}">${r.conf?"Desfazer aprovação":"Revisar e aprovar"}</button>`:""),')
rep('row(cs?1:0,"Canhoto assinado pelo cliente",',
    'row(cs?1:0,munckSo(r)?"OS do Munck executada e assinada":"Canhoto assinado pelo cliente",')
rep('(()=>{const ro=retiradaOS(r),rcs=!!(ro&&ro.canhoto);return row(rcs?1:0,"Confirmação da atividade (retirada)"',
    'munckSo(r)?"":(()=>{const ro=retiradaOS(r),rcs=!!(ro&&ro.canhoto);return row(rcs?1:0,"Confirmação da atividade (retirada)"')
rep('row(fotosOf(eo).length?1:(r.status==="Entregue"?0:2),"Fotos da entrega",',
    '(isMunck(r)?(()=>{const dt=String((eo||{}).detalhe||"").trim();return row(dt?1:(eo&&eo.exec==="Realizada"?0:2),"Detalhamento do serviço (Munck)",dt?esc(dt.slice(0,260)):(eo&&eo.exec==="Realizada"?"OS executada SEM detalhamento — edite a OS e descreva o serviço":"Preenchido pelo motorista ao concluir a OS"),eo?`<button class="ghost sm" data-act="osdet" data-v="${db.os.indexOf(eo)}">Abrir OS</button>`:"")})():""),\n'
    'row(fotosOf(eo).length?1:(r.status==="Entregue"?0:2),munckSo(r)?"Fotos do serviço":"Fotos da entrega",')
rep('row(fotosOf(ro).length?1:(ro&&ro.exec==="Realizada"?0:2),"Fotos da retirada",',
    'munckSo(r)?"":row(fotosOf(ro).length?1:(ro&&ro.exec==="Realizada"?0:2),"Fotos da retirada",')
rep('row(ro&&ro.exec==="Realizada"?1:2,"Retirada do equipamento",',
    'munckSo(r)?"":row(ro&&ro.exec==="Realizada"?1:2,"Retirada do equipamento",')
rep('${kv("Conferência",r.conf?"Conferido":"Pendente de conferência")}',
    '${kv("Revisão do ADM",r.conf?"Aprovada"+(lastConf(r)?" — "+esc(lastConf(r)):""):"Pendente")}${kv("Contrato",esc(r.contrato||""))}${kv("Fatura",esc(r.fatId||""))}')

# próximos passos / andamento / notificações
rep('PL=["Entregue","Conferido","Canhoto enviado","Fatura enviada","Recebido"];',
    'PL=["Entregue","Aprovado ADM","Canhoto enviado","Fatura enviada","Recebido"];')
rep('if(r.status!=="Entregue")return b("tglst","Marcar entregue");if(!r.conf)return b("conf","Conferir");if(!emit(r))return q("emit","Emitir Cobrança de Locação");',
    'if(r.status!=="Entregue")return isMunck(r)?\'<span class="badge b-o">Aguardando execução da OS</span>\':b("tglst","Marcar entregue");if(!r.conf)return b("conf","Revisar (ADM)");if(!emit(r))return r.contrato?`<span class="badge b-n">Aguarda fatura do contrato ${esc(r.contrato)}</span>`:q("emit","Emitir Cobrança de Locação");')
rep('<td>${esc(r.cliente)}<small>${esc(r.ativo)} · ${esc(atv(r.ativo).desc||"")}</small></td><td style="white-space:nowrap">${fd(r.entrega).slice(0,5)} ${r.hentrega||""} → ',
    '<td>${esc(r.cliente)}<small>${esc(r.ativo)} · ${esc(atv(r.ativo).desc||"")}${r.contrato?" · "+esc(r.contrato):""}${r.fatId?" · fatura "+esc(r.fatId):""}</small></td><td style="white-space:nowrap">${fd(r.entrega).slice(0,5)} ${r.hentrega||""} → ')
rep('add(r.filter(x=>x.status==="Entregue"&&x.retirada<t&&!o.some(y=>y.locacao===x.num&&y.tipo==="Retirada"&&y.exec==="Realizada")).length,',
    'add(r.filter(x=>x.status==="Entregue"&&x.retirada<t&&!retDone(x)).length,')
rep('add(r.filter(x=>x.status==="Entregue"&&!x.conf).length,"locação(ões) entregue(s) aguardando conferência",',
    'add(r.filter(x=>x.status==="Entregue"&&!x.conf).length,"locação(ões) executada(s) aguardando revisão do ADM",')
rep('add(r.filter(x=>x.fatura==="Pendente de Emissão").length,"documento(s) de cobrança pendente(s) de emissão",',
    'add(r.filter(x=>x.fatura==="Pendente de Emissão"&&x.conf&&!x.contrato).length,"locação(ões) aprovada(s) pelo ADM com cobrança a emitir",')
rep('if(MOD_CONTRATOS)add(db.contracts.filter(c=>c.fatura==="Pendente de Emissão").length,"contrato(s) sem documento emitido","Contratos",{},"#e58a2f");',
    'if(MOD_CONTRATOS)add(r.filter(x=>x.contrato&&x.conf&&!emit(x)).length,"locação(ões) de contrato aprovada(s) aguardando a fatura única do período","Contratos",{},"#e58a2f");')
rep('const atr=db.rentals.filter(r=>ok(r.ativo)&&r.status==="Entregue"&&r.retirada<hj&&!db.os.some(o=>o.locacao===r.num&&o.tipo==="Retirada"&&o.status==="Concluída"));',
    'const atr=db.rentals.filter(r=>ok(r.ativo)&&r.status==="Entregue"&&r.retirada<hj&&!retDone(r));')

# ---------------------------------------------------------------- 8. TELAS: Contratos e Faturas
rep('''function pgContractsL(){const L=qf("contracts",db.contracts.map((r,i)=>[r,i])),t=off(0);
return head("Contratos de locação","Um contrato por equipamento: dias × valor da diária","Novo contrato","contracts",vt("contracts"))+`<div class="filters">${search("contracts")}</div>`+
tbl(["Nº","Cliente","Ativo","Valor total","Início","Término","Documento",""],L.map(([r,i])=>{const e=cEnd(r),st=t<r.ini?["A iniciar","b-y"]:t>e?["Encerrado","b-n"]:["Vigente","b-g"];return`<tr><td><b>${r.num}</b></td><td>${esc(r.cliente)}</td><td>${esc(r.ativo)}<small>${esc(atv(r.ativo).desc||"")}</small></td><td>${brl(r.valor)}<small>${r.dias} dia(s) × ${brl(r.diaria)}</small></td><td>${fd(r.ini)}</td><td>${fd(e)}<small><span class="badge ${st[1]}">${st[0]}</span></small></td><td><button class="badge ${faCls(r.fatura||"Pendente de Emissão")}" data-act="cdoc" data-i="${i}">${r.fatura||"Pendente de Emissão"}</button>${r.docT||r.docN?`<small>${esc((r.docT||"").split(" (")[0])}${r.docN?" nº "+esc(r.docN):""}</small>`:""}</td>${acts("contracts",i,mini("pdfk",i,"Baixar contrato (PDF)","pdf"))}</tr>`}))}''',
    '''function pgContractsL(){const L=qf("contracts",db.contracts.map((r,i)=>[r,i]));
return head("Contratos","Contrato por cliente: vigência, modalidades (Munck, Plataforma, Empilhadeira) e ciclo da fatura única por período","Novo contrato","contracts",vt("contracts"))+`<div class="filters">${search("contracts")}</div>`+
tbl(["Nº","Cliente","Modalidades","Vigência","Ciclo","Locações","Última fatura",""],L.map(([r,i])=>{const e=cEnd(r),st=ctrSt(r),LC=db.rentals.filter(x=>x.contrato===r.num),pf=LC.filter(x=>!emit(x)),ap=pf.filter(x=>!fatBloq(x)).length,uf=fatsOf(r).sort((a,b)=>String(a.ate).localeCompare(String(b.ate))).pop();return`<tr><td><b>${r.num}</b></td><td>${esc(r.cliente)}${r.ativo?`<small>Equip. dedicado: ${esc(r.ativo)}</small>`:""}</td><td>${esc(r.modal||"Todas")}</td><td style="white-space:nowrap">${fd(r.ini)} → ${fd(e)}<small><span class="badge ${st[1]}">${st[0]}</span></small></td><td>${esc(r.ciclo||"Mensal")}</td><td>${LC.length}<small>${pf.length?pf.length+" a faturar · "+ap+" aprovada(s)":"nada a faturar"}</small></td><td>${uf?esc(uf.num)+`<small>${fd(uf.de).slice(0,5)} → ${fd(uf.ate).slice(0,5)}</small>`:"—"}</td>${acts("contracts",i,`<button class="${ap?"primary-button sm":"ghost sm"}" data-act="cfat" data-i="${i}">Fatura do período</button>`+mini("pdfk",i,"Baixar contrato (PDF)","pdf"))}</tr>`}))}
function pgFaturas(){const F0=F("faturas"),q=(F0.q||"").toLowerCase(),L=(db.faturas||[]).slice().sort((a,b)=>String(b.emitida||"").localeCompare(String(a.emitida||""))).filter(f=>!q||JSON.stringify(f).toLowerCase().includes(q)),st=f=>{if(f.status==="Cancelada")return["Cancelada","b-r"];const rs=db.rentals.filter(r=>r.fatId===f.num);if(rs.length&&rs.every(r=>r.fatura==="Paga"))return["Paga","b-g"];if(rs.some(r=>recAmt(r)>0))return["Parcial","b-y"];return["Emitida","b-y"]},its=f=>{try{return JSON.parse(f.itens||"[]")}catch(e){return[]}};
return`<div class="page-head"><div><div class="panel-title">Faturas</div><p>Faturas emitidas (avulsas e únicas por período de contrato), com as locações incluídas: rastreabilidade, reimpressão e cancelamento.</p></div></div><div class="filters">${fin("faturas:q","Buscar","search",F0.q||"","Nº, cliente, contrato, locação...")}</div>`+
tbl(["Nº","Cliente","Contrato","Período","Locações","Valor","Emitida","Situação",""],L.map(f=>{const s=st(f);return`<tr><td><b>${esc(f.num)}</b></td><td>${esc(f.cliente)}</td><td>${f.contrato?esc(f.contrato):"<small>avulsa</small>"}</td><td style="white-space:nowrap">${fd(f.de)} → ${fd(f.ate)}</td><td>${its(f).map(esc).join(", ")}</td><td style="white-space:nowrap"><b>${brl(f.valor)}</b></td><td style="white-space:nowrap">${f.emitida?fd(loc16(f.emitida).slice(0,10)):"—"}<small>${esc(f.por||"")}</small></td><td><span class="badge ${s[1]}">${s[0]}</span>${f.obs?`<small>${esc(f.obs)}</small>`:""}</td><td style="white-space:nowrap">${f.status!=="Cancelada"?`<button class="ghost sm" data-act="fpdf" data-v="${esc(f.num)}">PDF</button> <button class="ghost sm" data-act="fcanc" data-v="${esc(f.num)}">Cancelar</button>`:""}</td></tr>`}))}
/* ===== Fatura única por período (contrato) ===== */
function cicloPer(c){const last=fatsOf(c).map(f=>f.ate).sort().pop();let de=last?addD(last,1):c.ini;const d=pd(de);let ate;if(c.ciclo==="Semanal")ate=addD(de,6);else if(c.ciclo==="Quinzenal")ate=d.getDate()<=15?iso(new Date(d.getFullYear(),d.getMonth(),15)):iso(new Date(d.getFullYear(),d.getMonth()+1,0));else if(c.ciclo==="Período livre")ate=off(0);else ate=iso(new Date(d.getFullYear(),d.getMonth()+1,0));const e=cEnd(c);if(ate>e)ate=e;if(ate<de)ate=de;return[de,ate]}
function cfatSets(c,de,ate){const L=db.rentals.filter(r=>r.contrato===c.num&&!r.fatId&&!emit(r)),inP=L.filter(r=>refD(r)>=de&&refD(r)<=ate);return{ok:inP.filter(r=>!fatBloq(r)),bl:inP.filter(r=>fatBloq(r)),fora:L.length-inP.length}}
function cfatErr(c,de,ate){if(!de||!ate)return"Informe o período.";if(ate<de)return"O fim do período não pode ser antes do início.";if(de<c.ini||ate>cEnd(c))return`O período precisa estar dentro da vigência do contrato (${fd(c.ini)} a ${fd(cEnd(c))}).`;const ov=fatsOf(c).find(f=>f.de<=ate&&de<=f.ate);return ov?`Período sobrepõe a fatura ${ov.num} (${fd(ov.de)} a ${fd(ov.ate)}) deste contrato. Cancele-a ou escolha outro período.`:""}
const cfatHTML=()=>{const c=db.contracts[qm.i];if(!c)return"";if(!qm.de){[qm.de,qm.ate]=cicloPer(c);qm.off=qm.off||[]}const er=cfatErr(c,qm.de,qm.ate),S=er?{ok:[],bl:[],fora:0}:cfatSets(c,qm.de,qm.ate),sel=S.ok.filter(r=>!qm.off.includes(r.num)),tot=sel.reduce((s,r)=>s+ +r.valor,0);
return`<div class="ov qov"><form class="md fm qmf" data-cf="1" style="width:min(680px,96vw)"><h3>Fatura única do período — ${esc(c.num)}</h3><div class="qmi">${esc(c.cliente)} · ${esc(c.modal||"Todas")} · ciclo ${esc(c.ciclo||"Mensal")} · vigência ${fd(c.ini)} a ${fd(cEnd(c))}</div>${qm.err||er?`<div class="err">${esc(qm.err||er)}</div>`:""}
<div class="fg"><label>Período de *<input class="in" type="date" name="de" value="${qm.de}" min="${c.ini}" max="${cEnd(c)}" required></label><label>até *<input class="in" type="date" name="ate" value="${qm.ate}" min="${c.ini}" max="${cEnd(c)}" required></label><label>Vencimento *<input class="in" type="date" name="venc" value="${qm.venc||off(30)}" required></label></div>
<div class="qmi">Entram as locações do contrato <b>aprovadas pelo ADM</b>, ainda não faturadas, com término (retirada / fim do serviço) dentro do período.</div>
<table class="tbl dtt"><thead><tr><th></th><th>Locação</th><th>Equipamento</th><th>Término</th><th>Valor</th></tr></thead><tbody>${S.ok.map(r=>`<tr><td><input type="checkbox" data-cfx="${esc(r.num)}" ${qm.off.includes(r.num)?"":"checked"}></td><td><b>${r.num}</b></td><td>${esc(r.ativo)} <small>${esc(atv(r.ativo).tipo||"")}</small></td><td>${fd(refD(r))}</td><td>${brl(r.valor)}</td></tr>`).join("")||`<tr><td colspan="5" class="nm">Nenhuma locação apta neste período.</td></tr>`}</tbody></table>
${S.bl.length?`<div class="qmi" style="color:#e5584d"><b>${S.bl.length} bloqueada(s):</b> ${S.bl.map(r=>esc(r.num+" — "+fatBloq(r))).join(" · ")}</div>`:""}${S.fora?`<div class="qmi">${S.fora} locação(ões) do contrato fora deste período aguardam outro ciclo.</div>`:""}
<div class="qmi">Total: <b>${brl(tot)}</b> · ${sel.length} locação(ões)</div>
<div class="btn-row" style="justify-content:flex-end;margin-top:16px"><button type="button" class="ghost" data-act="qmx">Cancelar</button><button type="submit" class="primary-button" ${er||!sel.length?"disabled":""}>Emitir fatura única</button></div></form></div>`};
function cfatSubmit(g){const c=db.contracts[qm.i],d=Object.fromEntries(new FormData(g));Object.assign(qm,{de:d.de,ate:d.ate,venc:d.venc,err:""});const er=cfatErr(c,d.de,d.ate);if(er){qm.err=er;return render()}if(!d.venc){qm.err="Informe o vencimento.";return render()}const rs=cfatSets(c,d.de,d.ate).ok.filter(r=>!qm.off.includes(r.num));if(!rs.length){qm.err="Selecione ao menos uma locação apta.";return render()}
 const n=novaFatura(rs,{contrato:c.num,de:d.de,ate:d.ate,venc:d.venc});if(!n)return render();qm=null;save();render();toast("Fatura "+n+" emitida com "+rs.length+" locação(ões).")}
document.addEventListener("change",e=>{const t=e.target;if(!qm||qm.t!=="cfat")return;if(t.dataset&&t.dataset.cfx){const n=t.dataset.cfx;qm.off=t.checked?qm.off.filter(x=>x!==n):[...qm.off,n];return render()}if(t.form&&t.form.dataset.cf&&["de","ate","venc"].includes(t.name)){qm[t.name]=t.value;qm.err="";if(t.name!=="venc")render()}});''')
rep('const card=([r,i])=>{const e=cEnd(r),k=t<r.ini?0:t>e?2:1,c=[NC.pk,NC.gr,NC.vi][k];return nc({c,ed:"contracts:"+i,t:r.num,p:["A iniciar","Vigente","Encerrado"][k],s:esc(r.cliente),l:[["Ativo",esc(r.ativo)+" · "+esc(atv(r.ativo).desc||"")],["Valor",brl(r.valor)+" · "+r.dias+" dia(s) × "+brl(r.diaria)],["Período",fd(r.ini).slice(0,5)+" → "+fd(e).slice(0,5)],["Documento",(r.fatura||"Pendente de Emissão")+(r.docN?" · nº "+esc(r.docN):"")]],n:`<button class="mini" data-act="pdfk" data-i="${i}" title="Baixar contrato (PDF)">${ic("pdf",15)}</button><button class="badge ${faCls(r.fatura||"Pendente de Emissão")}" data-act="cdoc" data-i="${i}">${r.fatura||"Pendente de Emissão"}</button>`})};',
    'const card=([r,i])=>{const e=cEnd(r),k=t<r.ini?0:t>e?2:1,c=[NC.pk,NC.gr,NC.vi][k],LC=db.rentals.filter(x=>x.contrato===r.num),pf=LC.filter(x=>!emit(x)).length;return nc({c,ed:"contracts:"+i,t:r.num,p:["A iniciar","Vigente","Encerrado"][k],s:esc(r.cliente),l:[["Modalidades",esc(r.modal||"Todas")],["Vigência",fd(r.ini).slice(0,5)+" → "+fd(e).slice(0,5)],["Ciclo",esc(r.ciclo||"Mensal")],["Locações",LC.length+(pf?" · "+pf+" a faturar":"")]],n:`<button class="mini" data-act="pdfk" data-i="${i}" title="Baixar contrato (PDF)">${ic("pdf",15)}</button><button class="ghost sm" data-act="cfat" data-i="${i}">Fatura do período</button>`})};')
rep('"Usuários":pgUsersN,Atividades:pgLog,Opex:pgOpex};', '"Usuários":pgUsersN,Atividades:pgLog,Opex:pgOpex,Faturas:pgFaturas};')

# modal rápido + ações
rep('if(t==="foto")return lbHTML();const r=db.rentals[i];', 'if(t==="foto")return lbHTML();if(t==="cfat")return cfatHTML();const r=db.rentals[i];')
rep('const g=e.target.closest("form.qmf");if(g&&qm&&qm.t==="who"){e.preventDefault();acctSave(g);return}',
    'const g=e.target.closest("form.qmf");if(g&&qm&&qm.t==="who"){e.preventDefault();acctSave(g);return}if(g&&qm&&qm.t==="cfat"){e.preventDefault();cfatSubmit(g);return}')
rep('case"cdoc":{const c=db.contracts[i];c.fatura=FAT[(FAT.indexOf(c.fatura)+1)%3];save();break}',
    'case"cdoc":return toast("Use “Fatura do período” no contrato.");'
    'case"cfat":{if(!db.contracts[i])break;qm={t:"cfat",i,off:[]};break}'
    'case"osdet":det=null;odet=+v;break;'
    'case"fpdf":{const f=(db.faturas||[]).find(x=>x.num===v);if(!f)break;const rs=db.rentals.filter(r=>r.fatId===f.num);if(!rs.length)return toast("Fatura sem locações vinculadas.");LOGA("Reimprimiu fatura","Fatura",f.num,"");return pdfGen(async()=>[fatData(rs)],"Fatura-"+f.num+".pdf","dl")}'
    'case"fcanc":{const f=(db.faturas||[]).find(x=>x.num===v);if(!f||f.status==="Cancelada")break;const rs=db.rentals.filter(r=>r.fatId===f.num);if(rs.some(r=>recAmt(r)>0))return toast("Há recebimento registrado em locação desta fatura: desfaça o recebimento antes de cancelar.");'
    'if(!confirm(`Cancelar a fatura ${f.num} (${brl(f.valor)})?\\n\\nAs ${rs.length} locação(ões) voltam para "Pendente de emissão" e poderão ser faturadas de novo. O número ${f.num} não será reutilizado.`))return;'
    'f.status="Cancelada";f.obs=[f.obs,"Cancelada em "+fd(off(0))+" por "+opUser().nome].filter(Boolean).join(" · ");rs.forEach(r=>{r.fatId="";r.fatura="Pendente de Emissão";r.docN="";r.fatEnv="";r.fatVia="";logE(r,"Fatura "+f.num+" cancelada — locação liberada para novo faturamento")});LOGA("Cancelou fatura","Fatura",f.num,rs.map(r=>r.num).join(", "));save();break}')
rep('function ctrData(c){const a=atv(c.ativo),k=cli(c.cliente);return{titulo:"CONTRATO DE LOCAÇÃO",blocks:[empBlk(),{t:"Contrato",rows:[["Nº do contrato",c.num],["Início",fd(c.ini)],["Término",fd(cEnd(c))],["Duração",`${c.dias} dia(s)`],["Documento",dcur(c)],["Situação",c.fatura||"Pendente de Emissão"]]},',
    'function ctrData(c){const a=c.ativo?atv(c.ativo):{},k=cli(c.cliente);return{titulo:"CONTRATO DE LOCAÇÃO",blocks:[empBlk(),{t:"Contrato",rows:[["Nº do contrato",c.num],["Vigência",fd(c.ini)+" a "+fd(cEnd(c))],["Modalidades cobertas",c.modal||"Todas"],["Ciclo de faturamento",(c.ciclo||"Mensal")+" — fatura única por período"],["Valor de referência da diária",+c.diaria>0?brM(c.diaria):""],["Condições",c.obs||""]]},')
rep('{t:"Equipamento",rows:[["Tag",c.ativo],["Descrição",(a.desc||"")+(a.tipo?" ("+a.tipo+")":"")]]}],itens:[[`Diária — ${a.desc||c.ativo}`,`${c.dias} ${+c.dias===1?"diária":"diárias"}`,brM(c.diaria),brM(c.valor)]],total:c.valor,',
    '...(c.ativo?[{t:"Equipamento dedicado",rows:[["Tag",c.ativo],["Descrição",(a.desc||"")+(a.tipo?" ("+a.tipo+")":"")]]}]:[])],itens:[],total:0,')

rep('if((c.fatura||"Pendente de Emissão")==="Pendente de Emissão")al.push(["#e5ae3d",`Documento do contrato ${c.num} ainda não emitido`])});',
    '{const n=db.rentals.filter(x=>x.contrato===c.num&&x.conf&&!emit(x)).length;if(n)al.push(["#e5ae3d",`Contrato ${c.num}: ${n} locação(ões) aprovada(s) aguardando a fatura única do período`])}});')
rep(':"Aguardando a entrega e a assinatura do cliente",cs?`<button class="ghost sm" data-act="pdfc"',
    ':munckSo(r)?"Aguardando a execução da OS e a assinatura do cliente":"Aguardando a entrega e a assinatura do cliente",cs?`<button class="ghost sm" data-act="pdfc"')
open(P, "w", encoding="utf-8").write(s)
print("OK", N, "substituições")
