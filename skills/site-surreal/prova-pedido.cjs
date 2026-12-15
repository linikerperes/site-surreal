'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const {contrato} = require('./navegador.cjs');
const {observarPedido, acionar} = require('./pedido.cjs');
const guia = fs.readFileSync(require.resolve('./pedido.md'), 'utf8');
const plano = JSON.parse(guia.split('```json')[1].split('```')[0]);
test('plano do guia e compatibilidade V2', () => {
  contrato(plano);
  contrato({fluxos: []});
});
test('exigir variantes distintas', () => assert.throws(() => contrato({...plano, fluxos: plano.fluxos.slice(0,1)}), /duas escolhas/));
test('exigir simulação', () => assert.throws(() => contrato({...plano, simular: []}), /simulação POST/));
async function verificar({indice=0, escolha, envios, tela, formulario=false} = {}) {
  const p = plano.fluxos[indice].pedido;
  const pedido = observarPedido(p);
  const pagina = {
    locator: () => ({inputValue: async () => escolha ?? p.valor, waitFor: async () => {}}),
    waitForFunction: async (_, dados) => assert.equal(tela ?? p.texto, dados.texto)
  };
  await pedido.iniciar(pagina);
  for (const cor of envios ?? [p.valor]) {
    pedido.receber({
      method: () => 'POST',
      headers: () => ({'content-type': formulario ? 'application/x-www-form-urlencoded' : 'application/json'}),
      postData: () => formulario ? 'cor=' + cor : JSON.stringify({cor})
    }, p.rota);
  }
  await pedido.conferir(pagina);
}
test('verde em JSON', () => verificar());
test('azul em formulário', () => verificar({indice:1, formulario:true}));
test('seleção divergente', () => assert.rejects(verificar({escolha:'azul'}), /Seleção/));
test('pedido errado e tela correta', () => assert.rejects(verificar({envios:['azul']}), /Valor enviado/));
test('pedido correto e tela errada', () => assert.rejects(verificar({tela:'Azul'}), /Confirmação/));
test('duplicação', () => assert.rejects(verificar({envios:['verde','verde']}), /múltiplos/));
test('ausência de envio', () => assert.rejects(verificar({envios:[]}), /não foi enviado/));
test('camada sobre o botão', async () => {
  const alvo = {click: async () => {throw Error('timeout')}, count: async () => 1, evaluate: async () => 'div#efeito'};
  await assert.rejects(acionar(alvo,false), /div#efeito/);
});
