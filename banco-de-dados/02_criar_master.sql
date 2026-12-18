-- =====================================================================================
-- MANUTEC · Cria o usuário MASTER (dono). Rode UMA vez, DEPOIS do 01_schema_seguro.sql.
-- EDITE as 3 linhas abaixo (telefone com DDD, seu nome e uma senha FORTE com 8+ caracteres) e clique em Run.
-- O telefone será o seu "usuário" no login. Depois cadastre os demais usuários dentro do sistema (menu Usuários).
-- =====================================================================================
select public.criar_master(
  '62999999999',            -- << seu telefone com DDD (só números)
  'Seu Nome Completo',      -- << seu nome
  'TROQUE-ESTA-SENHA-123'   -- << sua senha (mínimo 8 caracteres). Depois de rodar, apague esta linha do editor.
);
