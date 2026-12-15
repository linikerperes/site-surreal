#!/usr/bin/env node
/* Site Surreal V2 | Node 18+ | Prévia própria, sem sessão autenticada. */
'use strict';
const fs=require('node:fs'), path=require('node:path'), {createRequire}=require('node:module');
const {analisar,prova}=require('./motor.js');
const {validarPedidos, observarPedido, acionar}=require('./pedido.cjs');
const check=(ok,msg)=>{if(!ok)throw Error(msg)};
const modos=[[360,800],[390,844],[768,1024],[1440,900],[390,844,'reduce'],[1366,620]];
const orig='https://surreal.invalid';
function preparar(inicio){
  if(/^https?:\/\//.test(inicio)){
    const url=new URL(inicio);
    check(['localhost','127.0.0.1','[::1]'].includes(url.hostname)&&!url.username&&!url.password&&!url.search&&!url.hash,'Aceito apenas uma prévia local sem credenciais ou parâmetros');
    return {origin:url.origin,start:url.href};
  }
  const base=fs.realpathSync(inicio);
  check(fs.statSync(base).isDirectory(),'Use uma pasta pública com index.html');
  function localizar(p){
    if(!p.startsWith('/'))return null;
    try{
      const nome=decodeURIComponent(p);
      if(nome.includes('\\')||nome.split('/').some(s=>s.startsWith('.')))return null;
      let f=fs.realpathSync(path.resolve(base,'.'+nome));
      if(!f.startsWith(base+path.sep)&&f!==base)return null;
      if(fs.statSync(f).isDirectory())f=fs.realpathSync(path.join(f,'index.html'));
      if(!f.startsWith(base+path.sep)||!fs.statSync(f).isFile())return null;
      return f;
    }catch{return null}
  }
  check(localizar('/'),'Pasta sem index.html');
  return {origin:orig,start:orig+'/',localizar};
}
function contrato(plano){
  check(Array.isArray(plano.fluxos),'Falta fluxos[]');
  for(const teste of plano.fluxos){
    check(typeof teste.nome==='string'&&teste.nome.trim()&&Array.isArray(teste.passos)&&teste.passos.length,'Fluxo sem nome ou passos');
    check(/^\/(?!\/)/.test(teste.rota||'/'),'Rota deve começar com /');
    for(const p of teste.passos){
      check(typeof p.alvo==='string'&&p.alvo.trim()&&['clicar','preencher','tecla','escolher','ver','rolar'].includes(p.acao),'Ação ou seletor inválido');
      if(['preencher','tecla','escolher'].includes(p.acao))check(typeof p.valor==='string','Preencha valor');
      if(p.acao==='clicar'||p.acao==='tecla'||p.acao==='escolher')check(p.espera,'Exigir resultado após ação');
      if(p.espera){
        const e=p.espera;check(e&&typeof e.seletor==='string'&&e.seletor.trim(),'Informe espera.seletor');
        check(!e.oculto||(!e.texto&&!e.atributo),'Não combinar oculto com texto ou atributo');
        if(e.atributo)check(typeof e.igual==='string'&&e.igual.length,'Forneça o valor esperado do atributo');
      }
    }
    check(teste.passos.at(-1).espera,'Declarar o estado final');
  }
  for(const m of plano.simular||[])check(/^\/(?!\/)/.test(m.rota)&&typeof m.metodo==='string'&&Number.isInteger(m.status)&&m.status>=200&&m.status<600,'Simulação inválida');
  validarPedidos(plano);
  return plano;
}
async function conferir(page,e){
  const item=page.locator(e.seletor);
  await item.waitFor({state:e.oculto?'hidden':'visible',timeout:3600});
  if(!e.oculto&&(e.texto||e.atributo)){
    await page.waitForFunction(o=>{
      const node=document.querySelector(o.seletor);
      return !!node&&(!o.texto||node.innerText?.includes(o.texto))&&(!o.atributo||node.getAttribute(o.atributo)===o.igual)
    },e,{timeout:3500});
  }
}
async function passo(page,p,toque){
  const l=page.locator(p.alvo);
  if(p.espera&&p.acao!=='ver'&&!p.espera.repetivel){
    const e=p.espera, dest=page.locator(e.seletor);
    const vis=await dest.isVisible();
    if(e.oculto? !vis : vis && (!e.texto||(await dest.innerText()).includes(e.texto)) && (!e.atributo||(await dest.getAttribute(e.atributo))===e.igual))
      throw Error('Resultado já presente antes da ação. Exigir uma mudança observável.');
  }
  if(p.acao==='preencher')await l.fill(p.valor);
  if(p.acao==='escolher')await l.selectOption(p.valor);
  if(p.acao==='tecla')await l.press(p.valor);
  if(p.acao==='clicar')await acionar(l,toque);
  if(p.acao==='rolar')await l.scrollIntoViewIfNeeded();
  if(p.acao==='ver')await l.waitFor({state:'visible'});
  if(p.espera)await conferir(page,p.espera);
}
async function rodada(browser,alvo,plano,teste,formato,dir,chave){
  const [width,height,reducedMotion='no-preference']=formato;
  const mobile=width<=768;
  const ctx=await browser.newContext({viewport:{width,height},deviceScaleFactor:1,isMobile:mobile,hasTouch:mobile,reducedMotion,serviceWorkers:'block',acceptDownloads:false,locale:'pt-BR'});
  const falhas=new Set(),pendencias=new Set(),simulados=new Set();
  const rel={nome:teste?.nome||'inspeção',width,height,reducedMotion,telas:[],inspecoes:[],passosOK:0};
  const pedido=teste?.pedido ? observarPedido(teste.pedido) : null;
  const fail=m=>falhas.add(m);
  const espera=ms=>new Promise(r=>setTimeout(r,ms));
  try{
    ctx.setDefaultTimeout(4500);
    check(typeof ctx.routeWebSocket==='function','Atualize Playwright para permitir bloquear WebSockets');
    await ctx.routeWebSocket('**/*',ws=>{pendencias.add('WebSocket bloqueado');return ws.close()});
    await ctx.route('**/*',async route=>{
      const req=route.request(),url=new URL(req.url()),met=req.method();
      if(url.origin!==alvo.origin){pendencias.add('origem externa bloqueada: '+url.hostname);return route.abort('blockedbyclient')}
      const mock=(plano.simular||[]).find(m=>m.rota===url.pathname&&m.metodo.toUpperCase()===met);
      if(mock){pedido?.receber(req,url.pathname);simulados.add(met+' '+url.pathname);return route.fulfill({status:mock.status,contentType:'application/json',body:mock.status===204?'':JSON.stringify(mock.resposta??{})})}
      if(!['GET','HEAD'].includes(met)){pendencias.add(met+' sem simulação bloqueado');return route.abort('blockedbyclient')}
      if(alvo.localizar){
        const file=alvo.localizar(url.pathname);
        if(!file){fail('arquivo ausente: '+url.pathname);return route.fulfill({status:404,body:''})}
        return route.fulfill({path:file});
      }
      return route.continue();
    });
    const page=await ctx.newPage();
    page.on('pageerror',()=>fail('exceção JavaScript'));
    page.on('console',m=>{if(m.type()==='error')pendencias.add('erro no console')});
    page.on('requestfailed',r=>{if(r.failure()?.errorText?.includes('BLOCKED_BY_CLIENT'))return;pendencias.add('requisição falhou: '+r.resourceType())});
    page.on('response',r=>{const u=new URL(r.url());if(r.status()>=400&&!(plano.simular||[]).some(m=>m.rota===u.pathname&&m.status===r.status()&&m.metodo.toUpperCase()===r.request().method()))fail('HTTP '+r.status()+' '+u.pathname)});
    page.on('dialog',d=>{pendencias.add('diálogo inesperado');return d.dismiss()});
    page.on('popup',p=>{pendencias.add('janela adicional a verificar');return p.close()});
    page.on('download',d=>{pendencias.add('download a verificar');return d.cancel()});
    const url=new URL(teste?.rota||alvo.start,alvo.start);
    check(url.origin===alvo.origin,'Destino fora do projeto');
    await page.goto(url.href,{waitUntil:'load',timeout:18000});
    if(plano.pronto)await page.locator(plano.pronto).waitFor({state:'visible'});
    await page.evaluate(()=>Promise.race([document.fonts.ready.then(()=>true),new Promise(r=>setTimeout(()=>r(false),2200))]));
    async function shot(etapa){
      const arq=chave+'-'+etapa+'.png';
      await page.screenshot({path:path.join(dir,arq),timeout:6500});
      rel.telas.push(arq);
    }
    const scan=async etapa=>{
      const dado=await page.evaluate('('+analisar.toString()+')(window)');
      rel.inspecoes.push({etapa,...dado});
      for(const code of dado.achados){
        if(['overflow_horizontal','id_duplicado','imagem_quebrada','fundo_quebrado','ancora_sem_destino'].includes(code))fail(code);
        else pendencias.add(code);
      }
    };
    if(!teste){
      await shot('inicio');
      let terminou=false;
      for(let i=0;i<38;i++){
        const pos=await page.evaluate(()=>{const e=document.scrollingElement;const fim=e.scrollHeight-e.clientHeight;e.scrollTo({top:Math.min(fim,e.scrollTop+e.clientHeight*.75),behavior:'instant'});return [e.scrollTop,fim]});
        await espera(115);
        if(i===0)await shot('transicao');
        if(pos[0]>=pos[1]-1){terminou=true;break}
      }
      if(!terminou)pendencias.add('rolagem parcial');
      await espera(300);await shot('final');await scan('apos_rolagem');
    }else{
      for(const [idx,p] of teste.passos.entries()){
        const envio=pedido && idx===teste.passos.length-1;
        if(envio)await pedido.iniciar(page);
        await passo(page,p,mobile);
        if(envio){await pedido.conferir(page);rel.pedidoConferido=true}
        rel.passosOK=idx+1;
        if(p.captura||idx===teste.passos.length-1)await shot('passo-'+(idx+1));
        if(await page.evaluate(()=>document.documentElement.scrollWidth>document.documentElement.clientWidth+1))fail('overflow_horizontal');
      }
      await scan('apos_fluxo');
    }
  }catch(e){
    const msg=String(e.message).split('\n')[0].replace(/https?:\/\/\S+/g,'[endereço]').slice(0,165);
    fail('Etapa '+(rel.passosOK+1)+': '+msg);
    try{const name=chave+'-falha.png';await ctx.pages()[0].screenshot({path:path.join(dir,name),timeout:2200});rel.telas.push(name)}catch{}
  }finally{await ctx.close()}
  return {...rel,falhas:[...falhas],revisar:[...pendencias],simulados:[...simulados]};
}
function getPW(){
  const req=createRequire(path.resolve('./package.json'));
  for(const id of ['playwright','@playwright/test','playwright-core']){
    try{return req(id)}catch(e){if(e.code!=='MODULE_NOT_FOUND')throw e}
    try{return require(id)}catch(e){if(e.code!=='MODULE_NOT_FOUND')throw e}
  }
  throw Error('Playwright ausente. Usar a dependência do projeto e navegador compatível.');
}
async function main(){
  const [entrada,arquivo,saida]=process.argv.slice(2);
  if(!entrada||entrada==='--help'){console.log('node navegador.cjs --autoteste | <pasta-publica-ou-url-local> <plano.json ou -> <nova-pasta-de-resultados> [PW_ENGINE=chromium|webkit]');return}
  const self=entrada==='--autoteste';
  const alvo=self?null:preparar(entrada);
  const plano=self?null:contrato(arquivo==='-'?{fluxos:[]}:JSON.parse(fs.readFileSync(arquivo,'utf8')));
  const engine=process.env.PW_ENGINE||'chromium';
  check(['chromium','webkit'].includes(engine),'Use chromium ou webkit');
  if(!self){check(saida&&!fs.existsSync(saida),'Use uma nova pasta de evidências fora do site');if(alvo.localizar){const prefix=fs.realpathSync(entrada)+path.sep;check(!path.resolve(saida).startsWith(prefix),'Guarde evidências fora da pasta pública')}}
  const b=await getPW()[engine].launch({headless:true,timeout:15000,executablePath:process.env.PW_EXECUTABLE_PATH||undefined});
  try{
    if(self){
      const p=await b.newPage();await p.route('**/*',r=>r.abort());
      const t=await p.evaluate('('+prova.toString()+')('+analisar.toString()+')');
      console.log(JSON.stringify(t,null,2));process.exitCode=t.divergencias.length?1:0;return;
    }
    fs.mkdirSync(saida,{recursive:true,mode:0o700});
    const r={engine,versao:b.version(),data:new Date().toISOString(),fluxos:plano.fluxos.length,execucoes:[]};
    for(const formato of modos){
      for(const [i,teste] of [null,...plano.fluxos].entries()){
        const chave=formato.join('x')+'-'+i;
        const row=await rodada(b,alvo,plano,teste,formato,saida,chave);
        r.execucoes.push(row);
        fs.writeFileSync(path.join(saida,'relatorio.json'),JSON.stringify(r,null,2));
        console.log(chave,'falhas',row.falhas.length,'revisar',row.revisar.length,'simulados',row.simulados.length);
      }
    }
    process.exitCode=r.execucoes.some(x=>x.falhas.length)?1:!r.fluxos||r.execucoes.some(x=>x.revisar.length)?2:0;
  }finally{await b.close()}
}
module.exports={preparar,contrato,passo,conferir,rodada};
if(require.main===module)main().catch(e=>{console.error(e.message.slice(0,500));process.exitCode=2});
