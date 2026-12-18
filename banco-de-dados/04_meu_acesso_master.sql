-- =====================================================================================
-- MANUTEC · Criar (ou promover) o SEU login com acesso MASTER (acesso total ao sistema)
-- Rode no Supabase → SQL Editor, DEPOIS do 01, 02 e 03.
--
-- 1) Troque as 3 linhas marcadas com << (telefone com DDD só números, seu nome, uma senha forte de 8+ caracteres).
-- 2) Clique em Run.
-- 3) APAGUE esta consulta do editor (a senha fica escrita nela).
--
-- O que faz:
--   • Telefone ainda não cadastrado  → cria o usuário com perfil Master.
--   • Telefone já cadastrado (ex.: era Administrador ou estava desativado) → vira Master, é reativado e recebe a senha nova.
-- Master = acesso total ao sistema administrativo, inclusive cadastrar/editar Administradores e Motoristas,
-- aprovar (Revisão ADM), faturar, cancelar faturas, configurações e backup.
-- =====================================================================================
do $$
declare
  v_tel   text := '62999999999';            -- << SEU telefone com DDD (só números). É o seu "usuário" no login.
  v_nome  text := 'Daniel';                 -- << SEU nome (aparece na saudação: "Bom dia, <primeiro nome>")
  v_senha text := 'TROQUE-ESTA-SENHA-123';  -- << SUA senha (mínimo 8 caracteres)
  v_id uuid; v_digitos text := public._tel_digitos(v_tel);
begin
  if v_senha = 'TROQUE-ESTA-SENHA-123' or length(v_senha) < 8 then
    raise exception 'Troque a senha de exemplo por uma senha forte (8+ caracteres) antes de rodar.'; end if;
  if v_digitos = '62999999999' then
    raise exception 'Troque o telefone de exemplo pelo SEU telefone antes de rodar.'; end if;

  select id into v_id from public.usuarios where telefone = v_digitos;
  if v_id is null then
    v_id := public._criar_usuario(v_nome, v_digitos, 'Master', v_senha);
    raise notice 'Login Master CRIADO para % (telefone %).', v_nome, v_digitos;
  else
    update public.usuarios set perfil = 'Master', ativo = true, nome = trim(v_nome) where id = v_id;
    update auth.users set encrypted_password = extensions.crypt(v_senha, extensions.gen_salt('bf')),
           banned_until = null, raw_user_meta_data = jsonb_build_object('nome', trim(v_nome)), updated_at = now()
     where id = v_id;
    raise notice 'Usuário % PROMOVIDO a Master, reativado e com senha nova.', v_digitos;
  end if;
end $$;

-- Confira (deve aparecer você como Master e ativo):
select nome, telefone, perfil, ativo from public.usuarios order by (perfil = 'Master') desc, nome;
