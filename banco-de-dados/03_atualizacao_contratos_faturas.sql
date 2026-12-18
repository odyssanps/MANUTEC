-- =====================================================================================
-- MANUTEC · Atualização 03 — Revisão do ADM antes da fatura · Munck por OS · Contratos e Fatura única por período
-- Rode UMA vez no SQL Editor, DEPOIS do 01 e do 02, e ANTES de publicar a nova versão do site.
-- É idempotente: rodar de novo não estraga nada.
--
-- Máquina de estados da locação (colunas status / conferido / fatura_status / fatura_id):
--   Pendente ──(OS de entrega concluída  |  Munck: OS de serviço concluída com detalhamento)──► Entregue
--   Entregue ──(ADM revisa e aprova: conferido = true)──► Aprovada
--   Aprovada ──(emissão avulsa  |  fatura única do contrato por período)──► fatura_status = 'Gerada' (+ fatura_id)
--   Gerada ──(recebimento total)──► 'Paga'          Gerada ──(fatura cancelada)──► 'Pendente de Emissão' (fatura_id = null)
-- Regras garantidas AQUI no banco (além da tela):
--   (a) não emite cobrança sem conferido = true          (b) não desfaz a aprovação com cobrança emitida
--   (c) uma locação só pertence a UMA fatura ativa        (d) fatura de contrato: mesmo cliente, dentro da vigência, sem sobrepor outra fatura
--   (e) motorista: valor recalculado no servidor (diárias + KM + horas do horímetro), nada muda depois da aprovação, status só 'Entregue'
--   (f) Munck: OS de serviço só conclui pelo app com detalhamento
-- =====================================================================================

-- ---------- 1) CONTRATOS: vigência, modalidades, ciclo ----------
alter table public.contratos alter column ativo_id drop not null;               -- contrato "guarda-chuva" (sem equipamento dedicado)
alter table public.contratos add column if not exists fim date;
alter table public.contratos add column if not exists ciclo text not null default 'Mensal';
alter table public.contratos add column if not exists modalidades text not null default 'Todas';
alter table public.contratos add column if not exists observacao text;
do $$ begin
  if not exists (select 1 from pg_constraint where conname = 'contratos_ciclo_ck') then
    alter table public.contratos add constraint contratos_ciclo_ck check (ciclo in ('Mensal','Quinzenal','Semanal','Período livre'));
  end if;
  if not exists (select 1 from pg_constraint where conname = 'contratos_vigencia_ck') then
    alter table public.contratos add constraint contratos_vigencia_ck check (fim is null or inicio is null or fim >= inicio);
  end if;
end $$;
update public.contratos set fim = inicio + (coalesce(dias, 1) - 1) where fim is null and inicio is not null;   -- contratos antigos

-- ---------- 2) FATURAS (cabeçalho da fatura única / avulsa) ----------
create table if not exists public.faturas (
  id uuid primary key default gen_random_uuid(), created_at timestamptz not null default now(),
  numero text not null unique,
  cliente_id uuid not null references public.clientes(id) on delete restrict,
  contrato_id uuid references public.contratos(id) on delete restrict,
  periodo_ini date not null, periodo_fim date not null,
  valor numeric(12,2) not null default 0,
  status text not null default 'Emitida' check (status in ('Emitida','Cancelada')),
  emitida_em timestamptz not null default now(), emitida_por text,
  itens text,                -- nºs das locações incluídas (JSON), para conferência humana
  observacao text,
  constraint faturas_periodo_ck check (periodo_fim >= periodo_ini)
);
create index if not exists idx_faturas_contrato on public.faturas(contrato_id, periodo_ini);
create index if not exists idx_faturas_cliente on public.faturas(cliente_id);

alter table public.locacoes add column if not exists contrato_id uuid references public.contratos(id) on delete restrict;
alter table public.locacoes add column if not exists fatura_id uuid references public.faturas(id) on delete restrict;
create index if not exists idx_locacoes_contrato on public.locacoes(contrato_id);
create index if not exists idx_locacoes_fatura on public.locacoes(fatura_id);

-- horímetro (Empilhadeira cobrada por hora de uso)
alter table public.locacoes add column if not exists valor_hora numeric(12,2);
alter table public.locacoes add column if not exists horimetro_ini numeric(10,1);
alter table public.locacoes add column if not exists horimetro_fim numeric(10,1);
-- o motorista passa a poder gravar os horímetros (continua sem acesso a qualquer outra coluna financeira)
drop trigger if exists lim_mot on public.locacoes;
create trigger lim_mot before update on public.locacoes for each row execute function public.trg_limita_motorista('status,historico,canhoto_enviado_em,canhoto_enviado_via,km_rodados,valor,horimetro_ini,horimetro_fim');

-- permissões: só administradores; fatura nunca é apagada (cancela-se), para não perder a numeração
revoke all on public.faturas from anon, public;
grant select, insert, update on public.faturas to authenticated;
alter table public.faturas enable row level security;
drop policy if exists adm_tudo on public.faturas;
create policy adm_tudo on public.faturas for all to authenticated using ((select public.eh_admin())) with check ((select public.eh_admin()));

-- ---------- 3) REGRAS DA FATURA ----------
create or replace function public.trg_fatura_regras() returns trigger language plpgsql security definer set search_path = public as $$
declare c public.contratos; x public.faturas;
begin
  if tg_op = 'UPDATE' then
    if new.numero is distinct from old.numero then raise exception 'O número da fatura não pode ser alterado.' using errcode = 'P0001'; end if;
    if old.status = 'Cancelada' and new.status <> 'Cancelada' then
      raise exception 'A fatura % está cancelada e não pode ser reativada: emita uma nova.', old.numero using errcode = 'P0001'; end if;
    if new.status = 'Cancelada' and old.status <> 'Cancelada'
       and exists (select 1 from public.locacoes where fatura_id = new.id and coalesce(valor_recebido, 0) > 0) then
      raise exception 'A fatura % tem recebimento registrado: desfaça o recebimento antes de cancelar.', new.numero using errcode = 'P0001'; end if;
  end if;
  if new.status <> 'Cancelada' and new.contrato_id is not null then
    perform pg_advisory_xact_lock(hashtext('manutec-fatura-' || new.contrato_id::text));   -- evita duas emissões simultâneas
    select * into c from public.contratos where id = new.contrato_id;
    if c.cliente_id <> new.cliente_id then raise exception 'A fatura e o contrato % são de clientes diferentes.', c.numero using errcode = 'P0001'; end if;
    if new.periodo_ini < c.inicio or new.periodo_fim > coalesce(c.fim, c.inicio + coalesce(c.dias, 1) - 1) then
      raise exception 'O período da fatura está fora da vigência do contrato %.', c.numero using errcode = 'P0001'; end if;
    select * into x from public.faturas f
      where f.contrato_id = new.contrato_id and f.id <> new.id and f.status <> 'Cancelada'
        and daterange(f.periodo_ini, f.periodo_fim, '[]') && daterange(new.periodo_ini, new.periodo_fim, '[]') limit 1;
    if found then raise exception 'O período sobrepõe a fatura % do mesmo contrato (% a %).', x.numero, x.periodo_ini, x.periodo_fim using errcode = 'P0001'; end if;
  end if;
  return new;
end $$;
revoke all on function public.trg_fatura_regras() from public, anon, authenticated;
drop trigger if exists regras on public.faturas;
create trigger regras before insert or update on public.faturas for each row execute function public.trg_fatura_regras();

-- ---------- 4) REGRAS DA LOCAÇÃO (revisão do ADM, duplicidade, contrato, motorista) ----------
-- O nome "regras" roda DEPOIS do gatilho "lim_mot" (ordem alfabética), que já limita as colunas do motorista.
create or replace function public.trg_locacao_regras() returns trigger language plpgsql security definer set search_path = public as $$
declare
  v_old_fs  text    := case when tg_op = 'UPDATE' then old.fatura_status else 'Pendente de Emissão' end;
  v_old_conf boolean := case when tg_op = 'UPDATE' then old.conferido else false end;
  v_old_fid uuid    := case when tg_op = 'UPDATE' then old.fatura_id else null end;
  f public.faturas; c public.contratos; v_calc numeric;
begin
  -- (a) emissão só depois da revisão/aprovação do ADM (só na transição; não bloqueia dados antigos já emitidos)
  if tg_op = 'UPDATE' and v_old_fs = 'Pendente de Emissão' and new.fatura_status <> 'Pendente de Emissão' and not new.conferido then
    raise exception 'Cobrança/fatura só pode ser emitida depois da revisão e aprovação do ADM (locação %).', new.numero using errcode = 'P0001'; end if;
  -- (b) não desfaz a aprovação com cobrança emitida
  if v_old_conf and not new.conferido and new.fatura_status <> 'Pendente de Emissão' then
    raise exception 'A locação % tem cobrança emitida: cancele a fatura antes de desfazer a aprovação do ADM.', new.numero using errcode = 'P0001'; end if;
  -- (c) fatura única: sem duplicidade
  if new.fatura_id is distinct from v_old_fid then
    if v_old_fid is not null and exists (select 1 from public.faturas where id = v_old_fid and status <> 'Cancelada') then
      raise exception 'A locação % já está na fatura %: cancele-a antes de faturar de novo.', new.numero, (select numero from public.faturas where id = v_old_fid) using errcode = 'P0001'; end if;
    if new.fatura_id is not null then
      select * into f from public.faturas where id = new.fatura_id;
      if f.status = 'Cancelada' then raise exception 'A fatura % está cancelada.', f.numero using errcode = 'P0001'; end if;
      if f.cliente_id <> new.cliente_id then raise exception 'A locação % é de outro cliente da fatura %.', new.numero, f.numero using errcode = 'P0001'; end if;
      if not new.conferido then raise exception 'A locação % ainda não foi aprovada pelo ADM.', new.numero using errcode = 'P0001'; end if;
    end if;
  end if;
  -- (d) contrato: mesmo cliente e entrega dentro da vigência
  if new.contrato_id is not null and (tg_op = 'INSERT' or new.contrato_id is distinct from old.contrato_id
       or new.data_entrega is distinct from old.data_entrega or new.cliente_id is distinct from old.cliente_id) then
    select * into c from public.contratos where id = new.contrato_id;
    if c.cliente_id <> new.cliente_id then raise exception 'O contrato % é de outro cliente.', c.numero using errcode = 'P0001'; end if;
    if new.data_entrega is not null and (new.data_entrega < c.inicio or new.data_entrega > coalesce(c.fim, c.inicio + coalesce(c.dias, 1) - 1)) then
      raise exception 'A entrega da locação % está fora da vigência do contrato %.', new.numero, c.numero using errcode = 'P0001'; end if;
  end if;
  -- (e) motorista (app): valor sempre recalculado aqui; nada muda depois da aprovação do ADM
  if tg_op = 'UPDATE' and public.eh_motorista() then
    if new.status is distinct from old.status and new.status <> 'Entregue' then
      raise exception 'O app do motorista só pode marcar a locação como Entregue.' using errcode = '42501'; end if;
    if new.km_rodados is distinct from old.km_rodados or new.valor is distinct from old.valor
       or new.horimetro_ini is distinct from old.horimetro_ini or new.horimetro_fim is distinct from old.horimetro_fim then
      if old.conferido then raise exception 'A locação % já foi aprovada pelo ADM: KM e horímetro não podem mais ser alterados pelo app.', new.numero using errcode = 'P0001'; end if;
      if new.horimetro_ini is not null and new.horimetro_fim is not null and new.horimetro_fim < new.horimetro_ini then
        raise exception 'Horímetro da retirada menor que o da entrega (locação %).', new.numero using errcode = 'P0001'; end if;
      v_calc := round(coalesce(new.qtd_diarias, 0) * coalesce(new.valor_diaria, 0) + coalesce(new.km_rodados, 0) * coalesce(new.valor_km, 0)
                + case when new.horimetro_ini is not null and new.horimetro_fim is not null then greatest(0, new.horimetro_fim - new.horimetro_ini) * coalesce(new.valor_hora, 0) else 0 end, 2);
      new.valor := case when v_calc > 0 then v_calc else old.valor end;
    end if;
  end if;
  return new;
end $$;
revoke all on function public.trg_locacao_regras() from public, anon, authenticated;
drop trigger if exists regras on public.locacoes;
create trigger regras before insert or update on public.locacoes for each row execute function public.trg_locacao_regras();

-- ---------- 5) MUNCK: OS de serviço só conclui (pelo app) com detalhamento ----------
create or replace function public.trg_os_munck() returns trigger language plpgsql security definer set search_path = public as $$
begin
  if new.execucao = 'Realizada' and old.execucao is distinct from 'Realizada' and new.tipo = 'Serviço'
     and public.eh_motorista()
     and (select tipo from public.ativos where id = new.ativo_id) = 'Munck'
     and length(trim(coalesce(new.detalhamento, ''))) < 10 then
    raise exception 'OS % (Munck): o detalhamento do serviço realizado é obrigatório.', new.numero using errcode = 'P0001';
  end if;
  return new;
end $$;
revoke all on function public.trg_os_munck() from public, anon, authenticated;
drop trigger if exists munck_det on public.ordens_servico;
create trigger munck_det before update on public.ordens_servico for each row execute function public.trg_os_munck();

-- ---------- 6) ARQUIVOS: só administradores regravam/sobrescrevem (antes qualquer usuário logado podia) ----------
drop policy if exists fotos_regravar on storage.objects;
create policy fotos_regravar on storage.objects for update to authenticated
  using (bucket_id = 'fotos' and (select public.eh_admin())) with check (bucket_id = 'fotos');

-- ---------- 7) BACKUP no servidor: incluir faturas ----------
create or replace function public._backup_core(p_tipo text, p_quem text) returns bigint language plpgsql security definer set search_path = public as $$
declare v_id bigint; v_dados jsonb;
begin
  v_dados := jsonb_build_object('gerado_em', now(), 'versao', 2,
    'usuarios', coalesce((select jsonb_agg(to_jsonb(t)) from public.usuarios t), '[]'),
    'clientes', coalesce((select jsonb_agg(to_jsonb(t)) from public.clientes t), '[]'),
    'ativos', coalesce((select jsonb_agg(to_jsonb(t)) from public.ativos t), '[]'),
    'contratos', coalesce((select jsonb_agg(to_jsonb(t)) from public.contratos t), '[]'),
    'faturas', coalesce((select jsonb_agg(to_jsonb(t)) from public.faturas t), '[]'),
    'locacoes', coalesce((select jsonb_agg(to_jsonb(t)) from public.locacoes t), '[]'),
    'cotacoes', coalesce((select jsonb_agg(to_jsonb(t)) from public.cotacoes t), '[]'),
    'ordens_servico', coalesce((select jsonb_agg(to_jsonb(t) - 'ass_motorista' - 'ass_cliente' - 'canhoto_url') from public.ordens_servico t), '[]'),
    'gastos_ativos', coalesce((select jsonb_agg(to_jsonb(t)) from public.gastos_ativos t), '[]'),
    'configuracoes', coalesce((select jsonb_agg(to_jsonb(t)) from public.configuracoes t), '[]'),
    'atividades', coalesce((select jsonb_agg(to_jsonb(t)) from (select * from public.atividades order by created_at desc limit 5000) t), '[]'));
  insert into public.backups (tipo, criado_por, dados) values (p_tipo, p_quem, v_dados) returning id into v_id;
  delete from public.backups where criado_em < now() - interval '30 days';
  return v_id;
end $$;
revoke all on function public._backup_core(text,text) from public, anon, authenticated;

-- Pronto. Confira: select count(*) from public.faturas;  (deve responder 0 sem erro)
