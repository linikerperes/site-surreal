'use strict';

// Contrato opcional para escolhas que devem chegar ao pedido.
function validarPedidos(plano) {
  const grupos = new Map();
  for (const fluxo of plano.fluxos) {
    const p = fluxo.pedido;
    if (!p) continue;
    for (const chave of ['grupo', 'origem', 'valor', 'botao', 'confirmacao', 'texto', 'rota', 'campo']) {
      if (typeof p[chave] !== 'string' || !p[chave].trim()) throw Error('Pedido sem ' + chave);
    }
    const simulacao = (plano.simular || []).find(m => m.metodo.toUpperCase() === 'POST' && m.rota === p.rota);
    if (!simulacao || simulacao.status >= 300) throw Error('Declare uma simulação POST de sucesso para ' + p.rota);
    const passos = fluxo.passos;
    const envio = passos.at(-1);
    if (envio.acao !== 'clicar' || envio.alvo !== p.botao) throw Error('Termine o fluxo clicando no botão do pedido');
    if (!passos.slice(0, -1).some(s => s.acao === 'escolher' && s.alvo === p.origem && s.valor === p.valor)) {
      throw Error('Exercite a seleção declarada antes do envio');
    }
    const grupo = JSON.stringify([p.grupo, fluxo.rota || '/', p.origem, p.botao, p.rota, p.campo, p.confirmacao]);
    if (!grupos.has(grupo)) grupos.set(grupo, new Set());
    grupos.get(grupo).add(p.valor);
  }
  for (const valores of grupos.values()) {
    if (valores.size < 2) throw Error('Teste duas escolhas distintas no mesmo percurso de pedido');
  }
}

function valorEnviado(req, campo) {
  const tipo = (req.headers()['content-type'] || '').split(';')[0].trim().toLowerCase();
  const corpo = req.postData() || '';
  if (tipo === 'application/json' || tipo.endsWith('+json')) return JSON.parse(corpo)?.[campo];
  if (tipo === 'application/x-www-form-urlencoded') {
    const valores = new URLSearchParams(corpo).getAll(campo);
    return valores.length === 1 ? valores[0] : undefined;
  }
  throw Error('Formato do pedido sem verificação');
}

function observarPedido(p) {
  let armado = false;
  const resultados = [];
  return {
    async iniciar(page) {
      if (await page.locator(p.origem).inputValue() !== p.valor) throw Error('Seleção diverge antes de enviar');
      armado = true;
    },
    receber(req, rota) {
      if (!armado || req.method() !== 'POST' || rota !== p.rota) return;
      try { resultados.push(valorEnviado(req, p.campo) === p.valor); }
      catch { resultados.push(false); }
    },
    async conferir(page) {
      const limite = Date.now() + 3500;
      while (!resultados.length && Date.now() < limite) await new Promise(resolve => setTimeout(resolve, 40));
      if (!resultados.length) throw Error('Pedido esperado não foi enviado');
      if (resultados.length !== 1) throw Error('Um clique gerou múltiplos pedidos');
      if (!resultados[0]) throw Error('Valor enviado diverge da escolha ou o formato não foi verificado');
      const destino = page.locator(p.confirmacao);
      await destino.waitFor({ state: 'visible' });
      // Seletores de confirmação devem ser CSS e identificar o valor isoladamente.
      await page.waitForFunction(({seletor, texto}) => {
        const item = document.querySelector(seletor);
        return item?.innerText?.trim() === texto;
      }, {seletor: p.confirmacao, texto: p.texto}, {timeout: 3500}).catch(() => {
        throw Error('Confirmação visível diverge da escolha');
      });
    }
  };
}

// Usado somente depois que o navegador recusou o clique/toque normal.
function interceptador(alvo) {
  const r = alvo.getBoundingClientRect();
  const x = (Math.max(0, r.left) + Math.min(innerWidth, r.right)) / 2;
  const y = (Math.max(0, r.top) + Math.min(innerHeight, r.bottom)) / 2;
  if (!r.width || !r.height || x < r.left || x > r.right || y < r.top || y > r.bottom) return '';
  const topo = alvo.ownerDocument.elementFromPoint(x, y);
  if (!topo || alvo.contains(topo)) return '';
  return topo.localName + (topo.id ? '#' + topo.id : '');
}

async function acionar(alvo, toque) {
  try {
    if (toque) await alvo.tap();
    else await alvo.click();
  } catch (erro) {
    let sobreposto = '';
    if (await alvo.count() === 1) sobreposto = await alvo.evaluate(interceptador).catch(() => '');
    if (sobreposto) throw Error('Clique bloqueado. Elemento sobre o centro do alvo: ' + sobreposto);
    throw erro;
  }
}

module.exports = {validarPedidos, observarPedido, valorEnviado, interceptador, acionar};
