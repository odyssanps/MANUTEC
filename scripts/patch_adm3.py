"""MANUTEC · admin, pacote 3: atalho do Master para o app do motorista (aplicar depois do patch_adm2.py)."""
import sys
P=sys.argv[1];s=open(P,encoding="utf-8").read()
old='<kbd>Ctrl K</kbd></button>${sbPill()}'
assert s.count(old)==1
s=s.replace(old,'<kbd>Ctrl K</kbd></button>${(AUTH.me||{}).perfil==="Master"?`<a class="gsbtn" href="motorista.html" target="_blank" rel="noopener" title="Abrir o app do motorista com o seu acesso Master (mesma sessão)">${ic("os",17)}<span>App do motorista</span></a>`:""}${sbPill()}')
open(P,"w",encoding="utf-8").write(s);print("OK 1 substituição")
