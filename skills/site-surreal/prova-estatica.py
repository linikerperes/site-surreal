"""Reproduzir os nove defeitos originais da Arena com exemplos benignos e controles."""
from pathlib import Path
import subprocess, sys, tempfile, json
here=Path(__file__).resolve().parent
def find(name):
    for folder in [here,here/'scripts',here.parent/'scripts',here.parent]:
        p=folder/name
        if p.is_file():return p
    raise FileNotFoundError(name)
scripts=[find(n) for n in ('inspecionar.py','complemento.py')]
testes=[
 ('controle','<a href="#cor">Ver cor</a><div id="cor">Azul</div>',None),
 ('imagem','<img alt="cor" src="/cor.webp">','arquivo_ausente_img'),
 ('ancora','<a href="#orcamento">Pedir orçamento</a><section id="pedido"></section>','ancora_sem_id_no_html'),
 ('recurso JS','<script src="efeitos.js"></script>','arquivo_ausente_script'),
 ('id','<h2 id="cor">A</h2><div id="cor"></div>','id_duplicado'),
 ('botao','<button type="button">Pedir orçamento</button>','botao_sem_acao_aparente'),
 ('largura','<section style="width:1200px">Tintas</section>','largura_fixa_acima_de_360_ver_contexto'),
 ('fundo','<section style="background-image:url(/faltando.webp);height:300px">Tintas</section>','url_css_local_ausente'),
 ('formulario','<form onsubmit="return false"><label>Nome<input name="nome"></label><button>Enviar pedido</button></form>','envio_cancelado_conferir_destino'),
 ('excecao','<script>throw new Error("interrompido")</script>','excecao_explicita_no_inicio_do_script'),
 ('largura limitada','<section style="width:1200px;max-width:100%">Tintas</section>',None),
 ('botao declarativo','<button popovertarget="ajuda">Ajuda</button><div id="ajuda" popover>OK</div>',None),
 ('controle JS','<button id="abrir">Abrir</button><script>document.getElementById("abrir").addEventListener("click",()=>document.title="ok")</script>',None),
 ('CSS externo','<link rel="stylesheet" href="/tema/base.css">','url_css_local_ausente'),
]
head='<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>Tintas</title><meta name="viewport" content="width=device-width,initial-scale=1"></head><body><main><h1>Escolha um acabamento</h1>'
def run(script,p):
    r=subprocess.run([sys.executable,str(script),str(p)],text=True,capture_output=True,timeout=15,check=False)
    if r.returncode not in [0,1]: raise RuntimeError(r.stderr or r.stdout)
    data=json.loads(r.stdout)
    return [a['item'] for a in data.get('achados',[])]+[a['conferir'] for a in data.get('hipoteses',[])]
if __name__=='__main__':
    erros=[]
    for name,fragment,expect in testes:
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/'index.html').write_text(head+fragment+'</main></body></html>',encoding='utf8')
            if name=='CSS externo':
                (root/'tema').mkdir()
                (root/'tema/base.css').write_text('.a{background:url(../foto.webp)}')
            values=[run(s,root) for s in scripts]
            found=sum(values,[])
            ok=found==([expect] if expect else [])
            print('OK' if ok else 'FALHOU',name,values)
            if not ok: erros.append(name)
    print(len(testes)-len(erros),'de',len(testes),'casos de triagem. Hipóteses exigem confirmação no navegador.')
    sys.exit(int(bool(erros)))
