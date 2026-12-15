/* Site Surreal V2. Inspeção de uma página própria em um navegador de testes. */
async function analisar(w) {
  const d=w.document, root=d.documentElement;
  const achados=new Set(), ids=new Set();
  const todos=s=>Array.from(d.querySelectorAll(s));
  if(!d.title.trim()) achados.add('titulo_ausente');
  if(!d.querySelector('h1')) achados.add('conferir_h1');
  if(root.scrollWidth > root.clientWidth+1) achados.add('overflow_horizontal');
  for(const el of todos('[id]')){
    if(el.id && ids.has(el.id)) achados.add('id_duplicado');
    ids.add(el.id);
  }
  for(const el of todos('a[href^="#"]')){
    let id=el.getAttribute('href').slice(1).split(':~:')[0];
    try {id=decodeURIComponent(id)} catch {achados.add('fragmento_invalido');continue}
    if(!id) achados.add('destino_a_conferir');
    else if(!ids.has(id)&&id.toLowerCase()!=='top'&&!d.getElementsByName(id).length) achados.add('ancora_sem_destino');
  }
  for(const img of todos('img')){
    if(!img.hasAttribute('alt')) achados.add('imagem_sem_alt');
    if(!img.complete) achados.add('imagem_pendente');
    else if(!img.naturalWidth) achados.add('imagem_quebrada');
  }
  const bg=new Set();
  const nodes=todos('*');
  for(const el of nodes.slice(0,3000)){
    const css=w.getComputedStyle(el);
    if(css.display==='none'||css.visibility==='hidden')continue;
    for(const m of css.backgroundImage.matchAll(/url\("([^"]+)"\)/g)){
      if(m[1].startsWith('data:') || m[1].startsWith('blob:')) bg.add(m[1]);
    }
  }
  if(nodes.length>3000||bg.size>50) achados.add('fundos_amostrados');
  await Promise.all([...bg].slice(0,50).map(src=>new Promise(resolve=>{
    const img=new w.Image();
    const done=code=>{clearTimeout(timer);img.onload=img.onerror=null;if(code)achados.add(code);resolve()};
    const timer=setTimeout(()=>done('fundo_pendente'),3000);
    img.onload=()=>done();img.onerror=()=>done('fundo_quebrado');img.src=src;
  })));
  const controles=todos('a[href],button,input:not([type=hidden]),select,textarea,[role=button]').filter(e=>e.getClientRects().length);
  if(controles.some(e=>!e.innerText?.trim()&&!e.getAttribute('aria-label')&&!e.getAttribute('aria-labelledby')&&!e.getAttribute('title')&&!e.querySelector('img[alt]:not([alt=""])')&&!e.labels?.length&&!(['submit','reset','button','image'].includes(e.type)&&e.tagName==='INPUT')))achados.add('rever_nome_acessivel');
  if(w.matchMedia('(prefers-reduced-motion: reduce)').matches && d.getAnimations?.().some(a=>a.playState==='running'&&a.effect?.getTiming().iterations===Infinity))achados.add('loop_em_movimento_reduzido');
  return {largura:root.clientWidth,altura:w.innerHeight,larguraConteudo:root.scrollWidth,controlesVisiveis:controles.length,achados:[...achados]};
}

// Testar somente amostras controladas em memória. Sem tráfego, credenciais ou dados de clientes.
async function prova(verificar) {
  const casos=[
    ['controle','<a href="#ok">Ir</a><p id="ok">Olá</p>',null],
    ['imagem','<img alt="Amostra" src="data:image/png;base64,AA==">','imagem_quebrada'],
    ['ancora','<a href="#inexistente">Ver amostra</a>','ancora_sem_destino'],
    ['script ausente','<script src="data:application/javascript;base64,%%%"></script>','script_ausente'],
    ['id','<div id="x"></div><div id="x"></div>','id_duplicado'],
    ['botao','<button type="button">Orçar</button><output hidden>OK</output>','sem_resultado'],
    ['largura','<div style="width:1200px">Amostra</div>','overflow_horizontal'],
    ['fundo','<div style="background-image:url(data:image/png;base64,AA==)">Fundo</div>','fundo_quebrado'],
    ['formulario','<form onsubmit="return false"><label>Cor<input name="cor" value="azul"></label><button>Enviar</button></form><output hidden>OK</output>','sem_resultado'],
    ['erro js','<script>throw new Error("ensaio")</script>','erro_js'],
    ['botao ok','<button onclick="document.querySelector(\'output\').hidden=false">Orçar</button><output hidden>OK</output>',null],
    ['formulario ok','<form onsubmit="document.querySelector(\'output\').hidden=false;return false"><button>Enviar</button></form><output hidden>OK</output>',null],
    ['responsivo','<div style="width:min(1200px,100%)">Amostra</div>',null],
    ['delegado ok','<button>Escolher cor</button><output hidden>OK</output><script>document.addEventListener("click",()=>document.querySelector("output").hidden=false)</script>',null]
  ];
  const linhas=[];
  for(const [largura,altura] of [[360,800],[390,844],[768,1024],[1440,900]]){
    const grupo=await Promise.all(casos.map(async ([caso,corpo,falha])=>{
      const f=document.createElement('iframe');
      f.style.cssText='position:absolute;left:0;top:0;border:0;width:'+largura+'px;height:'+altura+'px';
      const carregada=new Promise((resolve,reject)=>{const t=setTimeout(()=>reject(Error('timeout '+caso)),6000);f.onload=()=>{clearTimeout(t);resolve()}});
      f.srcdoc='<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src \'none\'; script-src \'unsafe-inline\' data:; style-src \'unsafe-inline\'; img-src data:; form-action \'none\'"><title>Prova</title><script>window.falhas=[];window.addEventListener("error",e=>{if(e.target===window)falhas.push("erro_js");else if(e.target.tagName==="SCRIPT")falhas.push("script_ausente")},true)</script></head><body><h1>Oficina</h1>'+corpo+'</body></html>';
      document.body.append(f);
      try {
        await carregada;
        const w=f.contentWindow, doc=w.document;
        const rel=await verificar(w);
        const eventos=[...rel.achados,...w.falhas];
        const btn=doc.querySelector('button');
        if(btn){
          btn.click();
          if(!doc.querySelector('output')?.getClientRects().length) eventos.push('sem_resultado');
        }
        const expectativa=caso==='largura'&&largura>=1216?null:falha;
        const ok=rel.largura===largura && (expectativa?eventos.includes(expectativa):eventos.length===0);
        return {caso,largura,medida:rel.largura,expectativa,eventos,ok};
      } finally {f.remove()}
    }));
    linhas.push(...grupo);
  }
  return {total:linhas.length,acertos:linhas.filter(r=>r.ok).length,divergencias:linhas.filter(r=>!r.ok),amostra:linhas.filter(r=>r.largura===360).map(r=>[r.caso,r.eventos])};
}
if(typeof module!=='undefined')module.exports={analisar,prova};
