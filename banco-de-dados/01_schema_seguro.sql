-- =====================================================================================
-- MANUTEC · Banco de dados SEGURO (Supabase) · rode este arquivo UMA vez, inteiro, no SQL Editor
-- Projeto novo e vazio. Depois rode o 02_criar_master.sql (depois de editar telefone e senha).
--
-- Perfis:  Master (dono, tudo) · Administrador (tudo no sistema, exceto gerir administradores) · Motorista (só o app do motorista)
-- Segurança: nada é acessível sem login. Cada perfil só enxerga o que precisa (RLS). O motorista só vê as próprias ordens.
-- =====================================================================================
create extension if not exists pgcrypto with schema extensions;

-- ---------- TABELAS ----------
create table if not exists public.usuarios (
  id uuid primary key references auth.users(id) on delete cascade,   -- mesmo id do login
  nome text not null,
  telefone text not null unique,          -- só dígitos (DDD + número): é o "usuário" do login
  email text not null unique,             -- interno (telefone@manutec.app); ninguém digita isso
  perfil text not null check (perfil in ('Master','Administrador','Motorista')),
  ativo boolean not null default true,
  created_at timestamptz not null default now()
);
create table if not exists public.clientes (
  id uuid primary key default gen_random_uuid(), created_at timestamptz not null default now(),
  nome text not null, doc text not null unique, ie text, contato text, tel text, email text, endereco text
);
create table if not exists public.ativos (
  id uuid primary key default gen_random_uuid(), created_at timestamptz not null default now(),
  tag text not null unique, tipo text not null, descricao text, modalidade text, status text not null default 'Disponível', numero_serie text
);
create table if not exists public.locacoes (
  id uuid primary key default gen_random_uuid(), created_at timestamptz not null default now(),
  numero text not null unique,
  cliente_id uuid not null references public.clientes(id) on delete restrict,
  ativo_id uuid not null references public.ativos(id) on delete restrict,
  endereco_entrega text, data_entrega date, hora_entrega time, data_retirada date, hora_retirada time,
  pagamento text, valor_diaria numeric(12,2), qtd_diarias numeric(8,1), valor_km numeric(12,2), km_rodados numeric(10,1),
  valor numeric(12,2), status text not null default 'Pendente', conferido boolean not null default false,
  canhoto_url text, fatura_status text not null default 'Pendente de Emissão',
  doc_tipo text, doc_numero text, vencimento date, previsao_recebimento date, pedido_compra text, fr text, observacao text,
  comprovante_url text, comprovante_numero text, comprovante_nome text, comprovante_em text,
  data_recebimento date, valor_recebido numeric(12,2), canhoto_enviado_em date, canhoto_enviado_via text,
  fatura_enviada_em date, fatura_enviada_via text, historico text
);
create table if not exists public.cotacoes (
  id uuid primary key default gen_random_uuid(), created_at timestamptz not null default now(),
  numero text not null unique,
  cliente_id uuid not null references public.clientes(id) on delete restrict,
  ativo_id uuid not null references public.ativos(id) on delete restrict,
  valor_diaria numeric(12,2), qtd_diarias numeric(8,1), valor_km numeric(12,2), km_rodados numeric(10,1),
  valor numeric(12,2), inicio date, fim date, validade date, status text not null default 'Pendente',
  locacao_id uuid references public.locacoes(id) on delete set null, modalidade_pgto text default 'Fatura'
);
create table if not exists public.contratos (
  id uuid primary key default gen_random_uuid(), created_at timestamptz not null default now(),
  numero text not null unique,
  cliente_id uuid not null references public.clientes(id) on delete restrict,
  ativo_id uuid not null references public.ativos(id) on delete restrict,
  inicio date, dias int, valor_diaria numeric(12,2), valor_total numeric(12,2), doc_tipo text, doc_numero text,
  fatura_status text default 'Pendente de Emissão'
);
create table if not exists public.ordens_servico (
  id uuid primary key default gen_random_uuid(), created_at timestamptz not null default now(),
  numero text not null unique, tipo text not null,
  locacao_id uuid references public.locacoes(id) on delete restrict,
  cliente_id uuid not null references public.clientes(id) on delete restrict,
  ativo_id uuid not null references public.ativos(id) on delete restrict,
  motorista_id uuid references public.usuarios(id) on delete set null,
  endereco text, data date, hora time,
  status text not null default 'Aberta', execucao text not null default 'Não realizada', executada_em timestamptz,
  canhoto_url text, recebedor_nome text, recebedor_doc text, recebedor_doc_tipo text, recebedor_tel text,
  condicao text, ocorrencias text, ass_motorista text, ass_cliente text, observacoes text, fotos text,
  obs_motorista text, detalhamento text
);
create table if not exists public.gastos_ativos (
  id uuid primary key default gen_random_uuid(), created_at timestamptz not null default now(),
  ativo_id uuid not null references public.ativos(id) on delete cascade,
  categoria text not null, valor numeric(12,2) not null default 0, data date not null default current_date,
  descricao text, comprovantes text
);
create table if not exists public.atividades (
  id uuid primary key default gen_random_uuid(), created_at timestamptz not null default now(),
  usuario text, acao text, entidade text, referencia text, detalhe text
);
create table if not exists public.configuracoes (
  id uuid primary key default gen_random_uuid(), created_at timestamptz not null default now(),
  chave text unique, valor text
);
create table if not exists public.localizacoes (
  motorista_id uuid primary key references public.usuarios(id) on delete cascade,
  created_at timestamptz not null default now(), motorista text, lat double precision, lng double precision,
  precisao real, velocidade real, bateria int, os_numero text, ativo boolean default true, sos boolean default false,
  sos_em timestamptz, atualizado_em timestamptz not null default now(),
  chegada_os text, chegada_cli text, chegada_em timestamptz
);
create table if not exists public.backups (
  id bigint generated always as identity primary key,
  criado_em timestamptz not null default now(),
  dia date not null default ((now() at time zone 'America/Sao_Paulo')::date),
  tipo text not null default 'manual',          -- 'auto' (16:30) ou 'manual'
  criado_por text,
  dados jsonb not null
);
create index if not exists idx_locacoes_cliente on public.locacoes(cliente_id);
create index if not exists idx_locacoes_ativo on public.locacoes(ativo_id);
create index if not exists idx_os_motorista on public.ordens_servico(motorista_id, data);
create index if not exists idx_os_locacao on public.ordens_servico(locacao_id);
create index if not exists idx_atividades_data on public.atividades(created_at desc);
create index if not exists idx_backups_dia on public.backups(dia, tipo);

-- ---------- FUNÇÕES DE PERFIL (usadas pelas regras) ----------
create or replace function public.meu_perfil() returns text language sql stable security definer set search_path = public as
$$ select perfil from public.usuarios where id = auth.uid() and ativo $$;
create or replace function public.eh_admin() returns boolean language sql stable security definer set search_path = public as
$$ select coalesce((select perfil in ('Master','Administrador') from public.usuarios where id = auth.uid() and ativo), false) $$;
create or replace function public.eh_master() returns boolean language sql stable security definer set search_path = public as
$$ select coalesce((select perfil = 'Master' from public.usuarios where id = auth.uid() and ativo), false) $$;
create or replace function public.eh_motorista() returns boolean language sql stable security definer set search_path = public as
$$ select coalesce((select perfil = 'Motorista' from public.usuarios where id = auth.uid() and ativo), false) $$;

-- ---------- PERMISSÕES BÁSICAS: anônimo não tem NADA ----------
revoke all on all tables in schema public from anon, authenticated, public;
revoke all on all functions in schema public from anon, public;
revoke usage on schema public from anon;
alter default privileges in schema public revoke all on tables from anon;
alter default privileges in schema public revoke all on functions from anon, public;
grant usage on schema public to authenticated;
grant select, insert, update, delete on public.clientes, public.ativos, public.locacoes, public.cotacoes, public.contratos,
  public.ordens_servico, public.gastos_ativos, public.configuracoes, public.localizacoes to authenticated;
grant select, insert on public.atividades to authenticated;
grant delete on public.atividades to authenticated;
grant select on public.usuarios, public.backups to authenticated;   -- escrita só pelas funções abaixo
grant execute on function public.meu_perfil(), public.eh_admin(), public.eh_master(), public.eh_motorista() to authenticated;

-- ---------- REGRAS (RLS) ----------
do $$ declare t text; begin
  foreach t in array array['usuarios','clientes','ativos','locacoes','cotacoes','contratos','ordens_servico','gastos_ativos','atividades','configuracoes','localizacoes','backups'] loop
    execute format('alter table public.%I enable row level security', t);
  end loop; end $$;

-- Administrador e Master: tudo nas tabelas operacionais
do $$ declare t text; begin
  foreach t in array array['clientes','ativos','locacoes','cotacoes','contratos','ordens_servico','gastos_ativos','configuracoes','localizacoes'] loop
    execute format('drop policy if exists adm_tudo on public.%I', t);
    execute format('create policy adm_tudo on public.%I for all to authenticated using ((select public.eh_admin())) with check ((select public.eh_admin()))', t);
  end loop; end $$;

-- usuários: cada um vê a si mesmo; administradores veem todos (e só mudam via funções)
drop policy if exists usr_ver on public.usuarios;
create policy usr_ver on public.usuarios for select to authenticated using (id = auth.uid() or (select public.eh_admin()));

-- atividades: qualquer usuário ativo registra; só administradores leem/apagam
drop policy if exists atv_ins on public.atividades; drop policy if exists atv_ver on public.atividades; drop policy if exists atv_del on public.atividades;
create policy atv_ins on public.atividades for insert to authenticated with check ((select public.meu_perfil()) is not null);
create policy atv_ver on public.atividades for select to authenticated using ((select public.eh_admin()));
create policy atv_del on public.atividades for delete to authenticated using ((select public.eh_admin()));

-- configurações: usuários ativos leem (endereço da empresa, telefone do SOS...); só administradores gravam (política adm_tudo)
drop policy if exists cfg_ler on public.configuracoes;
create policy cfg_ler on public.configuracoes for select to authenticated using ((select public.meu_perfil()) is not null);

-- backups: só administradores leem (criação só pela função)
drop policy if exists bkp_ver on public.backups;
create policy bkp_ver on public.backups for select to authenticated using ((select public.eh_admin()));

-- MOTORISTA: só o que está ligado às ordens dele
drop policy if exists mot_os_ver on public.ordens_servico; drop policy if exists mot_os_upd on public.ordens_servico;
create policy mot_os_ver on public.ordens_servico for select to authenticated using (motorista_id = auth.uid() and (select public.eh_motorista()));
create policy mot_os_upd on public.ordens_servico for update to authenticated using (motorista_id = auth.uid() and (select public.eh_motorista())) with check (motorista_id = auth.uid() and (select public.eh_motorista()));
drop policy if exists mot_cli_ver on public.clientes;
create policy mot_cli_ver on public.clientes for select to authenticated using ((select public.eh_motorista()) and exists (select 1 from public.ordens_servico o where o.cliente_id = clientes.id and o.motorista_id = auth.uid()));
drop policy if exists mot_ativ_ver on public.ativos; drop policy if exists mot_ativ_upd on public.ativos;
create policy mot_ativ_ver on public.ativos for select to authenticated using ((select public.eh_motorista()) and exists (select 1 from public.ordens_servico o where o.ativo_id = ativos.id and o.motorista_id = auth.uid()));
create policy mot_ativ_upd on public.ativos for update to authenticated using ((select public.eh_motorista()) and exists (select 1 from public.ordens_servico o where o.ativo_id = ativos.id and o.motorista_id = auth.uid())) with check ((select public.eh_motorista()));
drop policy if exists mot_loc_ver on public.locacoes; drop policy if exists mot_loc_upd on public.locacoes;
create policy mot_loc_ver on public.locacoes for select to authenticated using ((select public.eh_motorista()) and exists (select 1 from public.ordens_servico o where o.locacao_id = locacoes.id and o.motorista_id = auth.uid()));
create policy mot_loc_upd on public.locacoes for update to authenticated using ((select public.eh_motorista()) and exists (select 1 from public.ordens_servico o where o.locacao_id = locacoes.id and o.motorista_id = auth.uid())) with check ((select public.eh_motorista()));
drop policy if exists mot_loc_gps on public.localizacoes;
create policy mot_loc_gps on public.localizacoes for all to authenticated using (motorista_id = auth.uid() and (select public.eh_motorista())) with check (motorista_id = auth.uid() and (select public.eh_motorista()));
-- Motorista só pode alterar colunas específicas (mesmo dentro das linhas dele)
create or replace function public.trg_limita_motorista() returns trigger language plpgsql security definer set search_path = public as $$
declare perm text[] := string_to_array(TG_ARGV[0], ','); antes jsonb := to_jsonb(old); depois jsonb := to_jsonb(new); k text;
begin
  if public.eh_admin() then return new; end if;
  if not public.eh_motorista() then raise exception 'sem permissão' using errcode = '42501'; end if;
  for k in select jsonb_object_keys(depois) loop
    if not (k = any(perm)) and (antes -> k) is distinct from (depois -> k) then
      raise exception 'o motorista não pode alterar a coluna %', k using errcode = '42501';
    end if;
  end loop;
  return new;
end $$;
revoke all on function public.trg_limita_motorista() from public, anon, authenticated;
drop trigger if exists lim_mot on public.ordens_servico;
create trigger lim_mot before update on public.ordens_servico for each row execute function public.trg_limita_motorista('execucao,status,executada_em,canhoto_url,recebedor_nome,recebedor_doc,recebedor_doc_tipo,recebedor_tel,condicao,ocorrencias,ass_motorista,ass_cliente,fotos,obs_motorista,detalhamento');
drop trigger if exists lim_mot on public.ativos;
create trigger lim_mot before update on public.ativos for each row execute function public.trg_limita_motorista('status');
drop trigger if exists lim_mot on public.locacoes;
create trigger lim_mot before update on public.locacoes for each row execute function public.trg_limita_motorista('status,historico,canhoto_enviado_em,canhoto_enviado_via,km_rodados,valor');

-- Registro de atividades: o nome do autor vem do login (não pode ser falsificado pelo motorista)
create or replace function public.trg_atividade_autor() returns trigger language plpgsql security definer set search_path = public as $$
begin
  if public.eh_motorista() then new.usuario := (select nome from public.usuarios where id = auth.uid()) || ' (motorista)'; end if;
  return new;
end $$;
revoke all on function public.trg_atividade_autor() from public, anon, authenticated;
drop trigger if exists autor on public.atividades;
create trigger autor before insert on public.atividades for each row execute function public.trg_atividade_autor();

-- ---------- GESTÃO DE USUÁRIOS (únicas portas para criar/alterar logins) ----------
create or replace function public._tel_digitos(p text) returns text language sql immutable as $$
  select case when length(regexp_replace(coalesce(p,''),'\D','','g')) > 11 and left(regexp_replace(p,'\D','','g'),2) = '55'
              then substr(regexp_replace(p,'\D','','g'),3) else regexp_replace(coalesce(p,''),'\D','','g') end $$;

create or replace function public._criar_usuario(p_nome text, p_telefone text, p_perfil text, p_senha text) returns uuid
language plpgsql security definer set search_path = public, extensions, auth as $$
declare v_id uuid := gen_random_uuid(); v_tel text := public._tel_digitos(p_telefone); v_email text;
begin
  if length(trim(coalesce(p_nome,''))) < 2 then raise exception 'Informe o nome.'; end if;
  if v_tel !~ '^\d{10,11}$' then raise exception 'Telefone inválido: use DDD + número (10 ou 11 dígitos).'; end if;
  if length(coalesce(p_senha,'')) < 8 then raise exception 'A senha precisa ter pelo menos 8 caracteres.'; end if;
  if p_perfil not in ('Master','Administrador','Motorista') then raise exception 'Perfil inválido.'; end if;
  if exists (select 1 from public.usuarios where telefone = v_tel) then raise exception 'Já existe um usuário com este telefone.'; end if;
  v_email := v_tel || '@manutec.app';
  insert into auth.users (instance_id, id, aud, role, email, encrypted_password, email_confirmed_at, raw_app_meta_data, raw_user_meta_data,
     created_at, updated_at, confirmation_token, recovery_token, email_change_token_new, email_change, email_change_token_current, phone_change, phone_change_token, reauthentication_token)
  values ('00000000-0000-0000-0000-000000000000', v_id, 'authenticated', 'authenticated', v_email, extensions.crypt(p_senha, extensions.gen_salt('bf')), now(),
     '{"provider":"email","providers":["email"]}', jsonb_build_object('nome', trim(p_nome)), now(), now(), '', '', '', '', '', '', '', '');
  insert into auth.identities (provider_id, user_id, identity_data, provider, last_sign_in_at, created_at, updated_at)
  values (v_id::text, v_id, jsonb_build_object('sub', v_id::text, 'email', v_email, 'email_verified', true, 'phone_verified', false), 'email', now(), now(), now());
  insert into public.usuarios (id, nome, telefone, email, perfil) values (v_id, trim(p_nome), v_tel, v_email, p_perfil);
  return v_id;
end $$;
revoke all on function public._criar_usuario(text,text,text,text) from public, anon, authenticated;

-- quem pode mexer em quem: Master em todos; Administrador só em Motoristas
create or replace function public._pode_gerir(p_alvo uuid) returns boolean language sql stable security definer set search_path = public as $$
  select case when public.eh_master() then true
              when public.eh_admin() then coalesce((select perfil = 'Motorista' from public.usuarios where id = p_alvo), false)
              else false end $$;
revoke all on function public._pode_gerir(uuid) from public, anon, authenticated;

create or replace function public.usuario_criar(p_nome text, p_telefone text, p_perfil text, p_senha text) returns uuid
language plpgsql security definer set search_path = public as $$
begin
  if not public.eh_admin() then raise exception 'Sem permissão.' using errcode = '42501'; end if;
  if p_perfil <> 'Motorista' and not public.eh_master() then raise exception 'Só o Master cria Administradores.' using errcode = '42501'; end if;
  return public._criar_usuario(p_nome, p_telefone, p_perfil, p_senha);
end $$;

create or replace function public.usuario_editar(p_id uuid, p_nome text, p_telefone text, p_perfil text, p_ativo boolean) returns void
language plpgsql security definer set search_path = public, auth as $$
declare v_tel text := public._tel_digitos(p_telefone); v_old public.usuarios; v_email text;
begin
  select * into v_old from public.usuarios where id = p_id;
  if not found then raise exception 'Usuário não encontrado.'; end if;
  if not public._pode_gerir(p_id) then raise exception 'Sem permissão para alterar este usuário.' using errcode = '42501'; end if;
  if p_perfil <> v_old.perfil and not public.eh_master() then raise exception 'Só o Master altera o perfil.' using errcode = '42501'; end if;
  if p_perfil not in ('Master','Administrador','Motorista') then raise exception 'Perfil inválido.'; end if;
  if length(trim(coalesce(p_nome,''))) < 2 then raise exception 'Informe o nome.'; end if;
  if v_tel !~ '^\d{10,11}$' then raise exception 'Telefone inválido: use DDD + número.'; end if;
  if exists (select 1 from public.usuarios where telefone = v_tel and id <> p_id) then raise exception 'Já existe um usuário com este telefone.'; end if;
  if p_id = auth.uid() and (p_ativo is false or p_perfil <> v_old.perfil) then raise exception 'Você não pode desativar nem rebaixar a si mesmo.'; end if;
  if v_old.perfil = 'Master' and (p_ativo is false or p_perfil <> 'Master') and (select count(*) from public.usuarios where perfil = 'Master' and ativo) <= 1 then
    raise exception 'Não é possível remover o último Master.'; end if;
  v_email := v_tel || '@manutec.app';
  update public.usuarios set nome = trim(p_nome), telefone = v_tel, email = v_email, perfil = p_perfil, ativo = coalesce(p_ativo, true) where id = p_id;
  update auth.users set email = v_email, raw_user_meta_data = jsonb_build_object('nome', trim(p_nome)),
         banned_until = case when coalesce(p_ativo, true) then null else '2999-12-31'::timestamptz end, updated_at = now() where id = p_id;
  update auth.identities set identity_data = jsonb_set(identity_data, '{email}', to_jsonb(v_email)), updated_at = now() where user_id = p_id and provider = 'email';
end $$;

create or replace function public.usuario_senha(p_id uuid, p_senha text) returns void
language plpgsql security definer set search_path = public, extensions, auth as $$
begin
  if not public._pode_gerir(p_id) then raise exception 'Sem permissão para alterar este usuário.' using errcode = '42501'; end if;
  if length(coalesce(p_senha,'')) < 8 then raise exception 'A senha precisa ter pelo menos 8 caracteres.'; end if;
  update auth.users set encrypted_password = extensions.crypt(p_senha, extensions.gen_salt('bf')), updated_at = now() where id = p_id;
  delete from auth.sessions where user_id = p_id;   -- derruba sessões abertas (se a tabela existir)
exception when undefined_table then null;
end $$;

create or replace function public.minha_senha(p_atual text, p_nova text) returns void
language plpgsql security definer set search_path = public, extensions, auth as $$
begin
  if auth.uid() is null or public.meu_perfil() is null then raise exception 'Sem permissão.' using errcode = '42501'; end if;
  if length(coalesce(p_nova,'')) < 8 then raise exception 'A nova senha precisa ter pelo menos 8 caracteres.'; end if;
  if not exists (select 1 from auth.users where id = auth.uid() and encrypted_password = extensions.crypt(p_atual, encrypted_password)) then
    raise exception 'A senha atual está incorreta.'; end if;
  update auth.users set encrypted_password = extensions.crypt(p_nova, extensions.gen_salt('bf')), updated_at = now() where id = auth.uid();
end $$;

create or replace function public.usuario_excluir(p_id uuid) returns void
language plpgsql security definer set search_path = public, auth as $$
declare v_old public.usuarios;
begin
  select * into v_old from public.usuarios where id = p_id;
  if not found then raise exception 'Usuário não encontrado.'; end if;
  if not public._pode_gerir(p_id) then raise exception 'Sem permissão para excluir este usuário.' using errcode = '42501'; end if;
  if p_id = auth.uid() then raise exception 'Você não pode excluir a si mesmo.'; end if;
  if v_old.perfil = 'Master' and (select count(*) from public.usuarios where perfil = 'Master' and ativo) <= 1 then raise exception 'Não é possível excluir o último Master.'; end if;
  if exists (select 1 from public.ordens_servico where motorista_id = p_id) then raise exception 'Este usuário tem ordens de serviço no histórico. Desative-o em vez de excluir.'; end if;
  delete from auth.users where id = p_id;     -- apaga também a linha em usuarios (cascata)
end $$;

create or replace function public.criar_master(p_telefone text, p_nome text, p_senha text) returns uuid
language plpgsql security definer set search_path = public as $$
begin
  if exists (select 1 from public.usuarios where perfil = 'Master') then raise exception 'Já existe um Master.'; end if;
  return public._criar_usuario(p_nome, p_telefone, 'Master', p_senha);
end $$;

revoke all on function public.usuario_criar(text,text,text,text), public.usuario_editar(uuid,text,text,text,boolean), public.usuario_senha(uuid,text),
  public.minha_senha(text,text), public.usuario_excluir(uuid), public.criar_master(text,text,text) from public, anon, authenticated;
grant execute on function public.usuario_criar(text,text,text,text), public.usuario_editar(uuid,text,text,text,boolean), public.usuario_senha(uuid,text),
  public.minha_senha(text,text), public.usuario_excluir(uuid) to authenticated;
-- criar_master só roda aqui no SQL Editor (ninguém pelo app/API)

-- ---------- BACKUP ----------
create or replace function public._backup_core(p_tipo text, p_quem text) returns bigint language plpgsql security definer set search_path = public as $$
declare v_id bigint; v_dados jsonb;
begin
  v_dados := jsonb_build_object('gerado_em', now(), 'versao', 1,
    'usuarios', coalesce((select jsonb_agg(to_jsonb(t)) from public.usuarios t), '[]'),
    'clientes', coalesce((select jsonb_agg(to_jsonb(t)) from public.clientes t), '[]'),
    'ativos', coalesce((select jsonb_agg(to_jsonb(t)) from public.ativos t), '[]'),
    'locacoes', coalesce((select jsonb_agg(to_jsonb(t)) from public.locacoes t), '[]'),
    'cotacoes', coalesce((select jsonb_agg(to_jsonb(t)) from public.cotacoes t), '[]'),
    'contratos', coalesce((select jsonb_agg(to_jsonb(t)) from public.contratos t), '[]'),
    'ordens_servico', coalesce((select jsonb_agg(to_jsonb(t) - 'ass_motorista' - 'ass_cliente' - 'canhoto_url') from public.ordens_servico t), '[]'),
    'gastos_ativos', coalesce((select jsonb_agg(to_jsonb(t)) from public.gastos_ativos t), '[]'),
    'configuracoes', coalesce((select jsonb_agg(to_jsonb(t)) from public.configuracoes t), '[]'),
    'atividades', coalesce((select jsonb_agg(to_jsonb(t)) from (select * from public.atividades order by created_at desc limit 5000) t), '[]'));
  insert into public.backups (tipo, criado_por, dados) values (p_tipo, p_quem, v_dados) returning id into v_id;
  delete from public.backups where criado_em < now() - interval '30 days';
  return v_id;
end $$;
revoke all on function public._backup_core(text,text) from public, anon, authenticated;

create or replace function public.backup_fazer(p_tipo text default 'manual') returns bigint language plpgsql security definer set search_path = public as $$
declare v_id bigint; v_hoje date := (now() at time zone 'America/Sao_Paulo')::date;
begin
  if not public.eh_admin() then raise exception 'Sem permissão.' using errcode = '42501'; end if;
  if p_tipo not in ('auto','manual') then raise exception 'Tipo inválido.'; end if;
  if p_tipo = 'auto' then
    select id into v_id from public.backups where tipo = 'auto' and dia = v_hoje order by id desc limit 1;
    if found then return v_id; end if;           -- já existe o backup automático de hoje
  end if;
  return public._backup_core(p_tipo, (select nome from public.usuarios where id = auth.uid()));
end $$;
create or replace function public.backup_sistema() returns bigint language plpgsql security definer set search_path = public as $$
declare v_hoje date := (now() at time zone 'America/Sao_Paulo')::date; v_id bigint;
begin
  select id into v_id from public.backups where tipo = 'auto' and dia = v_hoje limit 1;
  if found then return v_id; end if;
  return public._backup_core('auto', 'Sistema (agendado)');
end $$;
revoke all on function public.backup_fazer(text), public.backup_sistema() from public, anon, authenticated;
grant execute on function public.backup_fazer(text) to authenticated;

-- (OPCIONAL, recomendado) Backup agendado no servidor, às 16:30 de Brasília = 19:30 UTC, mesmo sem ninguém logado.
-- Ative antes em Database > Extensions > pg_cron, depois descomente e rode:
-- select cron.schedule('backup-diario-1630', '30 19 * * *', $$ select public.backup_sistema() $$);

-- ---------- ARQUIVOS (fotos, canhotos, comprovantes) ----------
-- Bucket com links públicos NÃO listáveis (caminhos longos e aleatórios) para o cliente abrir o canhoto pelo WhatsApp.
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('fotos', 'fotos', true, 15728640, array['image/jpeg','image/png','image/webp','application/pdf'])
on conflict (id) do update set public = true, file_size_limit = 15728640, allowed_mime_types = array['image/jpeg','image/png','image/webp','application/pdf'];
drop policy if exists fotos_enviar on storage.objects; drop policy if exists fotos_regravar on storage.objects; drop policy if exists fotos_apagar on storage.objects;
drop policy if exists fotos_anon_teste on storage.objects;
create policy fotos_enviar on storage.objects for insert to authenticated with check (bucket_id = 'fotos' and (select public.meu_perfil()) is not null);
create policy fotos_regravar on storage.objects for update to authenticated using (bucket_id = 'fotos' and (select public.meu_perfil()) is not null) with check (bucket_id = 'fotos');
create policy fotos_apagar on storage.objects for delete to authenticated using (bucket_id = 'fotos' and (select public.eh_admin()));
-- (sem política de SELECT: ninguém consegue listar os arquivos; só abre quem tem o link completo)
