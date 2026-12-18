# MANUTEC — Auditoria de código e alterações (18/12/2026)

Escopo revisado: `manutec.html` (sistema admin, ~880 KB), `motorista.html` (app/PWA, ~600 KB), `config.js`, `sw.js`, `_headers`, `manifest`, `01_schema_seguro.sql`, `02_criar_master.sql`.
Tudo abaixo foi verificado no código e testado (ver §5); nada foi presumido.

---

## 1. Diagnóstico — o que está pronto

| Módulo | Onde | Situação antes da revisão |
|---|---|---|
| Login (telefone+senha, Supabase Auth) | `AUTH` nos dois apps; `_criar_usuario` no SQL | ✅ Funcional. Motorista é recusado no admin e vice-versa. |
| Sincronização com o banco | `pull/push/Store` (admin), `pullAll/push/flush` (motorista) | ✅ Funcional, envio só de colunas alteradas. ⚠ Fila offline do motorista travava (ver B6). |
| Visão geral / saudação | `dash()` | ❌ Saudação fixa no 1º Administrador do banco (B1). |
| Locações | `FD.rentals`, `pgRentalsL`, `finHTML`, `nextStep` | ✅ Cadastro, disponibilidade do equipamento, OS automáticas, financeiro, comprovantes, recebimento. |
| Ordens de serviço | `FD.os`, `syncOS`, `linkEntrega/linkRetirada`, `ensureEntrega` | ✅ Entrega/Retirada/Serviço. ⚠ Munck tratado igual às demais (B3). |
| App do motorista | `Detail`, `finish`, assinaturas, fotos, GPS, SOS | ✅ Funcional. KM do Munck só na retirada; detalhamento opcional. |
| Conferência (revisão ADM) | ação `conf`, `r.conf` (`conferido`) | ⚠ Existia, mas **nada dependia dela** (B2). |
| Emissão de cobrança/fatura | `qm emit`, `pdff`, `pdffAll`, `gerarFat`, `fatData`, `cfDraw` | ⚠ PDF ok (2 layouts). Sem bloqueio por aprovação, sem registro de fatura (B2, B4). |
| Cotações | `pgQuotesL`, conversão em locação | ✅ Funcional. |
| Contratos | `pgContractsL`, `ctrData` | ❌ **Oculto** (`MOD_CONTRATOS=false`); 1 equipamento × dias, sem vínculo com locações, status da fatura girava num clique (`cdoc`) (B5). |
| Opex, Mapa, Agenda, KPIs, Relatórios, Backup, Atividades | respectivos `pg*` | ✅ Funcionais (não alterados, só ajustes de “retirada atrasada” para o Munck). |
| Banco / RLS | `01_schema_seguro.sql` | ✅ Bom desenho (anon sem nada; motorista só nas OS dele; colunas limitadas). ⚠ Brechas B7–B8. |
| PDFs | `canhotoPDF` (pdf-lib embutido) | ✅ Canhoto, OS, fatura, contrato, cotação. Fatura abre em nova aba. |

**Stubs / código morto encontrado:** `FEATURES`/`NEED` (todas ligadas), `seed()` com dados demo desligados, ações `fat` e `reset` sem botão visível (a `reset` mostrava uma “senha temporária” que **não** era gravada — removida do fluxo efetivo pela tela nova `pgUsersN`, mas ficou no código; não usar), `DEF.users.perfil="Comercial"` (perfil inexistente, inofensivo porque o cadastro usa `usrDlg`).

---

## 2. Achados e bugs

| # | Gravidade | Achado | Correção |
|---|---|---|---|
| **B1** | Alta (visível) | **“Bom dia, Leiliane”**: `dash()` usava `db.users.find(u=>u.perfil==="Administrador").nome` — o 1º administrador cadastrado, para **qualquer** usuário logado. Não há texto fixo no código; o nome vinha do banco. E-mail/WhatsApp/PDF/notificações **não** têm saudação com nome fixo (as mensagens usam o contato do cliente ou o motorista logado — verificado). | `nomeCurto()` lê `AUTH.me.nome` (sessão). Sem nome → só “Bom dia/Boa tarde/Boa noite”. |
| **B2** | Crítica (financeiro) | Fatura emitível **sem revisão do ADM**: `emit`, `pdff`, `pdffAll` e `gerarFat` ignoravam `conferido`; o banco também aceitava. A aprovação podia ser desfeita depois de faturado. | `fatBloq()` + bloqueio em todas as portas; aprovação com confirmação e registro de quem/quando; não desfaz com fatura emitida; editar valores de uma locação aprovada **revoga** a aprovação; mesmo controle no banco (gatilho). |
| **B3** | Alta (processo) | **Munck** recebia OS de entrega + retirada, ficava “Em Locação”, detalhamento opcional e só na retirada. | Munck = **uma OS de Serviço** vinculada à locação, sem retirada, com início/término/KM e **detalhamento obrigatório**; aprovação do ADM exige o detalhamento. Locações antigas de Munck continuam funcionando (compatível). |
| **B4** | Alta (financeiro) | `gerarFat` só numerava a **1ª** locação do lote; lote podia misturar locações já faturadas → **cobrança em duplicidade**; não havia registro da fatura. | Nova tabela `faturas` (nº, cliente, contrato, período, itens, quem emitiu); cada locação aponta para 1 fatura ativa; bloqueio de mistura/duplicidade; cancelamento controlado. |
| **B5** | Média | Contratos ocultos e sem utilidade para faturar (ver §1). | Contratos por cliente com vigência, modalidades, ciclo, equipamento dedicado opcional; **Fatura única por período**. |
| **B6** | Alta (operação) | Fila offline do motorista: **um único item recusado pelo banco travava todos os envios seguintes para sempre** (`flush` parava no 1º erro). | Recusas de regra/permissão (códigos P0001/42501/22xxx/23xxx) saem da fila para “recusadas”, motorista é avisado e o resto sincroniza. Erros de rede continuam reenviando. |
| **B7** | Alta (segurança) | Motorista podia gravar **qualquer `valor`** na locação (coluna liberada no `lim_mot`) e mudar o `status` para qualquer coisa. | Gatilho recalcula o valor no servidor (diárias + KM × valor/KM), bloqueia mudança após aprovação e só aceita status “Entregue”. |
| **B8** | Média (segurança) | Política `fotos_regravar`: qualquer usuário logado (inclusive motorista) podia **sobrescrever** qualquer arquivo do bucket (canhotos assinados). | Só administradores regravam. |
| B9 | Baixa | Alertas de “retirada atrasada” (sino e KPIs) contavam o Munck para sempre. | Passam a usar `retDone()`, que entende o Munck. |
| B10 | Baixa | `usuario_senha`: o `exception when undefined_table` abrange a função inteira — se `auth.sessions` não existisse, a troca de senha seria desfeita em silêncio. No Supabase a tabela existe, então não ocorre hoje. | Não alterado (registrado). |
| B11 | Info | Bucket `fotos` é público por link (canhoto com nome/CPF do recebedor). Links são longos e não listáveis, mas quem tiver o link abre. | Não alterado: decisão de negócio (envio por WhatsApp). Avaliar links assinados com validade. |
| B12 | Info | Plataforma e Empilhadeira: a “Modalidade de cobrança” do equipamento (Diária/KM/**Horas (Horímetro)**/Mensal) **não é usada no cálculo** — toda locação é diária × qtd (+ KM só no Munck). Locação longa que atravessa dois ciclos entra inteira no ciclo do seu término. | Não alterado. Próximo passo sugerido: cobrança por horímetro e medição parcial mensal. |

### Divergências por modalidade (após as mudanças)

| | Munck | Plataforma | Empilhadeira |
|---|---|---|---|
| OS | 1 OS de **Serviço** | Entrega + Retirada | Entrega + Retirada |
| Equipamento “Em Locação” | Não | Sim, até a retirada | Sim, até a retirada |
| Dados de execução | início, término, KM, detalhamento **obrigatório**, fotos, assinaturas | canhoto, fotos, condição; detalhamento opcional na retirada | idem Plataforma |
| Cálculo | diárias + KM × R$/KM (recalculado no servidor) | diárias | diárias (horímetro **não** implementado) |
| Revisão do ADM | exige OS executada **com detalhamento** | exige entrega | exige entrega |
| Contrato / fatura única | Sim | Sim | Sim |

---

## 3. Máquina de estados

```
LOCAÇÃO
 Pendente ──[OS de entrega concluída | Munck: OS de serviço concluída c/ detalhamento]──► Entregue (executada)
 Entregue ──[ADM: “Revisar e aprovar” → conferido=true]──► Aprovada
 Aprovada ──[avulsa: Emitir cobrança | contrato: Fatura do período]──► fatura_status=Gerada (+ fatura_id)
 Gerada   ──[recebimento total]──► Paga
 Gerada   ──[fatura cancelada, sem recebimento]──► Pendente de Emissão (volta a ser faturável)
 Aprovada ──[ADM altera cliente/equipamento/valores]──► Entregue (aprovação revogada, registrada no histórico)

FATURA:  Emitida ──[cancelar, sem recebimento]──► Cancelada (terminal; número não é reutilizado)
```
Bloqueios em três camadas: botão (tela), ação (handler) e banco (`03_atualizacao_contratos_faturas.sql`).

---

## 4. Plano de implementação (ordem aplicada)

1. **Banco primeiro**: rodar `03_atualizacao_contratos_faturas.sql` (idempotente, compatível com dados antigos — as regras de emissão só valem nas transições, então locações já faturadas continuam editáveis).
2. Publicar o `site/` (o `sw.js` foi para `manutec-v6`; os aparelhos pegam a nova versão ao abrir com internet).
3. Motoristas abrem o app online uma vez.
4. Cadastrar contratos e vincular as locações novas.

Arquivos alterados: `site/manutec.html` (81 trechos), `site/motorista.html` (8 trechos), `site/sw.js` (versão do cache), `PASSO-A-PASSO.md`; novo `banco-de-dados/03_atualizacao_contratos_faturas.sql`. Os scripts de alteração (`scripts/patch_adm.py`, `patch_mot.py`) aplicam tudo de novo sobre os originais e param se algum trecho não bater.

---

## 5. Testes executados

**Banco (Postgres 16 com auth/storage simulados, 01→02→03, 03 rodado 2×): 15/15**
recusa OS Munck sem detalhamento · aceita com detalhamento · valor falso do motorista recalculado (R$ 1 → R$ 980) · motorista não volta status · emissão sem aprovação recusada · fatura única criada · período sobreposto recusado · fora da vigência recusado · locação em 2 faturas recusada · desfazer aprovação faturada recusado · troca de cliente em locação de contrato recusada · cancelar fatura com recebimento recusado · cancelar → refaturar ok · reativar cancelada recusado · motorista não lê faturas.

**Navegador (Chrome headless, Supabase falso em memória): 28/28**
saudação “Bom dia, Rafael” com a Leiliane cadastrada antes · Munck gera só OS de Serviço · Plataforma mantém Entrega+Retirada · bloqueios de aprovação (antes da execução / sem detalhamento) · Munck não fica “Em Locação” · bloqueio de emissão sem aprovação (botão, modal e lote) · locação de contrato não fatura avulsa · editar valor revoga aprovação · fatura avulsa · fatura única do período com 2 locações · sobreposição bloqueada · gravação no banco na ordem certa (faturas antes de locações) · cancelamento libera as locações · app do motorista: campos do Munck, validações, detalhamento estruturado gravado, locação marcada executada, fila não trava · zero erros de JavaScript nos dois apps.

### Checklist manual (no ambiente real, antes de liberar)

**Saudação** — [ ] Entrar como Master e como Administrador: cada um vê o próprio nome.
**Munck** — [ ] Nova locação de Munck → só aparece OS de Serviço · [ ] App: sem início/término ou com detalhamento curto não abre assinatura · [ ] Concluir: PDF do comprovante traz “Início/Término/Duração” e o texto · [ ] Locação fica Entregue, Munck continua Disponível · [ ] Total com KM correto no detalhe.
**Plataforma / Empilhadeira** — [ ] Entrega e Retirada pelo app como antes · [ ] Equipamento “Em Locação” até a retirada · [ ] Canhoto e confirmação de retirada nos PDFs.
**Aprovação do ADM** — [ ] Sem aprovação: “Cobrança bloqueada” no detalhe, na lista e em PDF Fatura (lote) · [ ] Aprovar mostra quem/quando no histórico · [ ] Editar diária de locação aprovada → aprovação revogada · [ ] Com fatura emitida, “Desfazer aprovação” é recusado.
**Fatura única** — [ ] Criar contrato (vigência, modalidades, ciclo) · [ ] Locação de outro cliente / fora da vigência / modalidade não coberta é recusada · [ ] Contratos → Fatura do período sugere o próximo ciclo sem buracos · [ ] Só aparecem as aprovadas; bloqueadas listadas com o motivo · [ ] Emitir → PDF com todas as locações; nº sequencial · [ ] Segunda fatura sobreposta é recusada · [ ] Faturas → Cancelar libera; com recebimento, recusa.
**Regressão** — [ ] Cotação → converter em locação · [ ] Recebimento parcial/total e comprovante · [ ] Enviar canhoto por WhatsApp/e-mail (app) · [ ] Backup manual e o automático das 16:30 · [ ] Mapa/SOS · [ ] Locações antigas já faturadas continuam editáveis para registrar pagamento.

---

## 6. Pacote 2 — praticidade (18/12/2026)

| # | Melhoria | Onde |
|---|---|---|
| 1 | **Tela “Revisão ADM”**: todas as locações executadas aguardando aprovação, com valores (diárias, KM, horas) e evidências (canhoto, fotos, detalhamento do Munck); **Aprovar** por linha ou **Aprovar selecionadas** em lote. Contador no menu. | menu Financeiro |
| 2 | **Receber na fatura**: um recebimento (total ou parcial) distribuído entre as locações da fatura, da mais antiga para a mais nova; quita sozinho. | Faturas → Receber |
| 3 | **Contrato automático**: ao escolher cliente/equipamento/data, se houver UM contrato vigente que cobre a modalidade, ele já vem selecionado (também na conversão de cotação). | formulário da locação |
| 4 | **Aviso de ciclo fechado**: no sino e no Modo Foco, “ciclo 01/11 a 30/11 do CTR-0001 fechou: N locações prontas” — o clique abre a fatura do período já preenchida. | sino / Modo Foco |
| 5 | **Formulário de locação mais curto**: tipo/nº do documento, vencimento, previsão, pedido e FR saíram da criação (são pedidos na emissão). Campos e rótulos mudam com o tipo: Munck mostra “Data do serviço / Término do serviço” e preenche o término; KM só no Munck; horímetro só na Empilhadeira. | formulário da locação |
| 6 | **Menu agrupado**: Operação · Comercial · Financeiro · Cadastros. | barra lateral |
| 7 | **Enviar fatura**: mensagem pronta e editável; “Compartilhar PDF + mensagem” (no celular anexa o PDF no WhatsApp/e-mail), abrir WhatsApp, abrir e-mail, baixar PDF, copiar; “Marcar como enviada” registra em todas as locações. | Faturas → Enviar |
| 8 | **Busca rápida** (botão no topo, **Ctrl+K** ou **/**): locações, OS, faturas, contratos, clientes e equipamentos; Enter abre. | topo |
| 9 | **App — Munck**: atalhos de serviço (Içamento, Carga e descarga, Transporte, Posicionamento, Montagem, Remoção) e **“Repetir último serviço deste cliente”**. | app do motorista |
| 10 | **Horímetro (Empilhadeira)**: valor por hora na locação; motorista registra o horímetro na entrega e na retirada; valor = diárias + horas × valor/hora (recalculado também no servidor; leitura de retirada menor é recusada). Sai nos PDFs como “Horas de uso (horímetro)”. | locação + app + banco |

**Bug pré-existente corrigido junto:** a sincronização automática de 10 s podia descartar uma alteração feita durante a busca ao banco. Agora a busca é ignorada se houve gravação local enquanto ela acontecia.

**Banco:** o horímetro entrou no mesmo `03_atualizacao_contratos_faturas.sql` (continua podendo rodar de novo). Se você já rodou a versão anterior do 03, rode este de novo.

**Testes:** banco 17/17 (15 anteriores + 2 de horímetro) · navegador 28/28 (fluxo principal) + 23/23 (as 10 melhorias), 3 rodadas seguidas sem falha.

## 7. Acesso Master em tudo (18/12/2026)
- `04_meu_acesso_master.sql`: cria (ou promove/reativa) o seu login com perfil **Master**.
- App do motorista aceita **Motorista e Master** (Administrador continua recusado). Master vê as OS de todos os motoristas, com filtro por motorista, e pode executá-las; autoria registrada como “(Master)”. As permissões no banco já cobriam isso (o Master passa pelas regras de administrador).
- Sistema admin: botão **App do motorista** no topo, só para o Master, abrindo o app com a mesma sessão.
- Testes: 10/10 (Master, Motorista e Administrador no app) + suítes anteriores 28/28 e 23/23.
