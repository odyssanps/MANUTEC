import re
mock=open('/home/claude/demo/mock.js',encoding='utf-8').read()
def build(src,out,title,desc,pre=""):
    s=open(src,encoding='utf-8').read()
    assert s.count('<script src="config.js"></script>')==1
    s=s.replace('<script src="config.js"></script>','<script>'+pre+mock+'</script>')
    s=re.sub(r'<title>(.*?)</title>',f'<title>{title}</title><meta name="claude:search" content="{desc}">',s,count=1)
    if not s.lstrip().lower().startswith('<!doctype'): s='<!DOCTYPE html>'+s
    s=s.replace('\ufffd','\\ufffd')
    open(out,'w',encoding='utf-8').write(s);print(out,len(s))
build('/home/claude/site/site/manutec.html','/home/claude/demo/index.html','MANUTEC — demonstração do sistema','Demonstração navegável do sistema administrativo MANUTEC de locação de Munck, plataformas e empilhadeiras. Mostra revisão do administrador, contratos, fatura única por período, recebimento e busca rápida com dados de exemplo. Painel escuro com destaques dourados.')
build('/home/claude/site/site/motorista.html','/home/claude/demo/motorista.html','MANUTEC — app do motorista (demonstração)','Demonstração do aplicativo do motorista MANUTEC: ordens de serviço do dia, OS de Munck com detalhamento e atalhos, horímetro da empilhadeira, fotos e assinaturas. Tela de celular escura com destaques dourados.',pre='window.DEMO_UID="00000000-0000-4000-8000-000000000003";try{localStorage.setItem("manutec-profile",JSON.stringify({id:window.DEMO_UID,nome:"Pedro Gomes",perfil:"Motorista"}));localStorage.setItem("manutec-lastuid",window.DEMO_UID)}catch(e){};')
