# V5.1 — escolha, envio e confirmação

Teste a ação principal por clique e toque com os efeitos ativos, durante a entrada e após a animação. Se houver falha, confira a captura e o elemento sobre o centro do botão. Teste por teclado e com movimento reduzido também. Não force cliques.

Para um select nativo e POST simulado, adapte este plano aos seletores reais. A confirmação começa oculta. Cada escolha deve alterar a amostra. O seletor de confirmação aponta para o texto exato da variante.

```json
{
  "simular": [{"metodo":"POST","rota":"/api/orcamento","status":200,"resposta":{"ok":true}}],
  "fluxos": [
    {
      "nome":"Orçamento verde",
      "passos":[
        {"acao":"escolher","alvo":"#cor","valor":"verde","espera":{"seletor":"#amostra","texto":"Verde"}},
        {"acao":"clicar","alvo":"#enviar","espera":{"seletor":"#confirmacao"}}
      ],
      "pedido":{"grupo":"cor","origem":"#cor","valor":"verde","botao":"#enviar","confirmacao":"#cor-confirmada","texto":"Verde","rota":"/api/orcamento","campo":"cor"}
    },
    {
      "nome":"Orçamento azul",
      "passos":[
        {"acao":"escolher","alvo":"#cor","valor":"azul","espera":{"seletor":"#amostra","texto":"Azul"}},
        {"acao":"clicar","alvo":"#enviar","espera":{"seletor":"#confirmacao"}}
      ],
      "pedido":{"grupo":"cor","origem":"#cor","valor":"azul","botao":"#enviar","confirmacao":"#cor-confirmada","texto":"Azul","rota":"/api/orcamento","campo":"cor"}
    }
  ]
}
```

Execute navegador.cjs conforme validacao.md com pedido.cjs na mesma pasta. Verifique pedidoConferido em cada fluxo. O executor compara a seleção antes do clique, um campo de primeiro nível do POST em JSON ou formulário URL-encoded e a confirmação visível. Use dados fictícios. A resposta simulada comprova apenas o percurso no cliente.

Para controles personalizados, outros formatos ou WhatsApp, reproduza as duas escolhas com as interações do projeto. Confira a mensagem decodificada e o destino sem enviar. Registre qualquer etapa sem evidência como pendente.

Execute node --test prova-pedido.cjs para validar a lógica isolada. No navegador, em cópia descartável, cubra o botão com uma camada transparente, depois troque somente o valor enviado e por fim somente o texto confirmado. Cada falha deve ser detectada separadamente. Restaure o fluxo e repita.
