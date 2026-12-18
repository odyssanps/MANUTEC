/* MANUTEC · configuração do banco. Cole aqui os 2 valores do Supabase (Settings > API Keys / Data API).
   A "publishable key" (sb_publishable_...) é PÚBLICA por definição: sozinha ela não lê nada — o banco só responde a quem fez login (RLS).
   NUNCA coloque aqui a "secret key" nem a "service_role". */
window.MANUTEC_CFG={
  url:"https://COLE-AQUI-O-ID-DO-PROJETO.supabase.co",
  key:"sb_publishable_COLE_AQUI"
};
