# MANUTEC · Colocando no ar (teste de 1 semana)

Pasta **site/** = o que vai para o Netlify. Pasta **banco-de-dados/** = os 3 arquivos SQL do Supabase (NÃO envie para o Netlify).

> **Já tem o sistema no ar?** Faça só isto, nesta ordem: (1) Supabase → SQL Editor → cole e rode `banco-de-dados/03_atualizacao_contratos_faturas.sql`; (2) Netlify → Deploys → arraste a pasta **site/** de novo; (3) peça a cada motorista para abrir o app **com internet** uma vez (atualiza para a nova versão). Se o site for publicado antes do SQL, o sistema avisa “Banco desatualizado: rode o arquivo 03…”.

## 1) Supabase (conta com o e-mail da Manutec)
1. supabase.com → New project. Nome `manutec`, região **South America (São Paulo)**, crie uma senha do banco e guarde.
2. **SQL Editor → New query**: cole todo o `banco-de-dados/01_schema_seguro.sql` → **Run**. (Cria tabelas, regras de acesso, backup e o armazenamento de fotos.)
3. Abra `banco-de-dados/02_criar_master.sql`, troque as 3 linhas (SEU telefone com DDD, seu nome, uma senha forte de 8+ caracteres) → cole no SQL Editor → **Run**. Depois apague essa consulta do editor.
3b. **SQL Editor → New query**: cole todo o `banco-de-dados/03_atualizacao_contratos_faturas.sql` → **Run** (contratos, faturas, revisão do ADM e regras do Munck).
4. **Authentication → Sign In / Providers**: deixe *Email* ligado e **desligue "Allow new users to sign up"** (ninguém de fora consegue criar conta). Em *Password* use mínimo de 8 caracteres.
5. **Settings → API Keys**: copie a **Project URL** e a **Publishable key** (`sb_publishable_...`). **Nunca** use a *secret*/*service_role*.
6. Abra `site/config.js` e cole os dois valores.
7. (Opcional, backup no servidor às 16:30 mesmo sem ninguém logado) **Database → Extensions → pg_cron → enable**; depois, no SQL Editor: `select cron.schedule('backup-diario-1630','30 19 * * *',$$ select public.backup_sistema() $$);` (19:30 UTC = 16:30 de Brasília).

## 2) Netlify (conta com o e-mail da Manutec)
1. app.netlify.com → Add new site → **Deploy manually** (ou app.netlify.com/drop) → arraste a pasta **site/**.
2. Site configuration → **Change site name** (ex.: `manutec-teste`) → seu endereço será `https://manutec-teste.netlify.app`.
3. Admin: `/manutec.html` · Motorista: `/motorista.html` (no celular: abrir → "Instalar o app").
4. Mudou algo no `config.js` ou nos arquivos? Deploys → arraste a pasta de novo.

## 2b) Meu acesso Master (login próprio com acesso total)
- Supabase → SQL Editor → abra `banco-de-dados/04_meu_acesso_master.sql`, troque as 3 linhas marcadas com `<<` (seu telefone, seu nome, sua senha) → **Run** → apague a consulta do editor.
- Se o telefone já existir (ex.: você era Administrador), ele vira **Master**, é reativado e recebe a senha nova. Pode rodar de novo para trocar a senha.
- Entre em `/manutec.html` com esse telefone e senha.
- O **Master entra em tudo**: sistema administrativo completo **e** o app do motorista (`/motorista.html`, ou o botão **App do motorista** no topo do sistema — abre já logado). No app, o Master vê as OS de **todos** os motoristas (com filtro) e pode executá-las; no histórico fica registrado “(Master)”. Administradores comuns continuam só no sistema; motoristas continuam vendo só as próprias OS.

## 3) Primeiro uso
- Entre em `/manutec.html` com seu telefone + senha do passo 3 (perfil **Master**).
- Menu **Usuários → Cadastrar usuário**: informe nome, telefone, perfil e uma senha (o sistema sugere uma). A senha aparece **uma única vez** — passe ao usuário.
- **Master**: tudo, inclusive criar/editar administradores. **Administrador**: tudo no site administrativo, mas só gerencia motoristas. **Motorista**: só o app `/motorista.html` (o site admin recusa o login dele).
- Desativar um usuário (Editar → desmarcar "Usuário ativo") bloqueia o acesso na hora.

## 3b) Fluxo de faturamento (novo)
- **Toda locação** passa por: executada (entrega concluída / OS do Munck concluída) → **Revisão do ADM** (botão “Revisar e aprovar” no detalhe da locação) → emissão da cobrança/fatura → recebimento.
- Sem a aprovação do ADM, nenhum botão emite fatura — e o próprio banco recusa.
- **Munck**: só uma OS de serviço (sem retirada). O motorista informa início, término, KM e o **detalhamento do serviço** (obrigatório).
- **Contratos** (menu Contratos): cliente, vigência, modalidades e ciclo (mensal, quinzenal, semanal ou livre). Ao criar a locação, escolha o contrato. No fim do ciclo, **Contratos → Fatura do período** junta as locações aprovadas numa **fatura única**.
- **Faturas** (menu Faturas): lista tudo o que foi faturado, com as locações de cada fatura; permite reimprimir e **cancelar** (as locações voltam para faturar de novo; o número não é reutilizado).

## 3c) Atalhos do dia a dia
- **Revisão ADM** (menu Financeiro): aprove locações executadas uma a uma ou em lote.
- **Faturas**: Receber (total ou parcial), Enviar (WhatsApp/e-mail com o PDF), PDF, Cancelar.
- **Busca rápida**: botão “Buscar” no topo, **Ctrl+K** ou a tecla **/**.
- **Empilhadeira por hora**: preencha “Valor por hora” na locação; o motorista lê o horímetro na entrega e na retirada.
- Já rodou o `03_...sql` antes? **Rode de novo** a versão nova (inclui o horímetro; é seguro repetir).

## 4) Backup
- Todo dia às **16:30**, com um administrador logado, o sistema baixa um arquivo `.json` com todos os dados (ou grava na pasta escolhida em Configurações → Backup) **e** guarda uma cópia dentro do Supabase (30 dias).
- Assinaturas e canhotos em imagem ficam nas OS/fotos e não entram no backup do servidor (para não pesar); o arquivo baixado contém tudo.
- Restaurar: Supabase → Table Editor → tabela `backups`, ou use o `.json` baixado.

## 5) Segurança — o que está e o que não está
- A *publishable key* aparece no `config.js` (qualquer site que usa Supabase é assim). Sozinha ela **não lê nada**: o banco só responde a quem fez login, e cada perfil só vê o que pode (regras RLS testadas). Sem login, nenhuma tabela, função ou foto privada é acessível.
- Senhas ficam criptografadas (bcrypt) no Supabase; a conta nunca é aberta para cadastro público.
- O site tem cabeçalhos anti-clique-forçado e não é indexado pelo Google.
- Guarde bem a senha do Master e a senha do banco do Supabase.

## 6) Fim da semana de teste
Para comprar os planos: transfira os projetos para a conta do cliente (Supabase: Settings → Transfer project; Netlify: Team → transfer) ou recrie rodando os mesmos passos e restaurando o backup `.json`.
