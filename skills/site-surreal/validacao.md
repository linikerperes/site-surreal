# V5.1 • como demonstrar que funciona

Ler também references/testes.md. Usar caminhos absolutos resolvidos a partir da pasta desta skill. Se estiverem disponíveis como recursos remotos, obter os arquivos necessários pelo fluxo suportado pelo ambiente. Respeitar restrições do navegador e nunca contorná-las. Se os scripts não estiverem disponíveis, executar os cenários equivalentes pelos meios permitidos e registrar a cobertura real.

## Preparar a prova

1. Inventariar as rotas e os controles. Para cada fluxo crítico, registrar ação, estado antes, resultado esperado, evidência e status. Incluir o caminho contrário, recarregar, dados inválidos e reação a falhas. Criar um plano JSON específico fora do diretório público. Usar apenas seletores verificados. O plano de exemplo é fictício.
2. Aplicar à pasta de saída HTML estática os dois verificadores com Python 3.9+ sem dependências. Usar `python3 "$S/scripts/inspecionar.py" "$PUBLICA"` e `python3 "$S/complemento.py" "$PUBLICA"`, onde S aponta para a pasta da skill. O segundo procura larguras fixas, recursos CSS ausentes, envios cancelados, exceções explícitas e possíveis botões sem ação. São hipóteses de revisão, sujeitas a falsos positivos e negativos, inclusive em aplicações com JavaScript, media queries e CSS dinâmico. Não inferir que código 0 significa site aprovado. Para testar os próprios verificadores, executar `python3 "$S/prova-estatica.py"`.
3. Usar o Playwright do projeto ou ambiente de teste compatível com Node 18+ e browserContext.routeWebSocket. Rodar primeiro `node "$S/navegador.cjs" --autoteste`. Esse comando avalia o motor em páginas sintéticas, sem visitar o projeto. O arquivo motor.js deve estar junto do executor. O teste verifica nove defeitos e cinco controles em quatro larguras. As ações sintéticas não comprovam toque real, qualidade visual ou o funcionamento de integrações. O ensaio de largura é correto ao passar na tela larga e falhar no celular.
4. Para testar o projeto local, rodar na raiz dele `node "$S/navegador.cjs" "$PUBLICA" "$PLANO" "$SAIDA"`. Usar pasta pública estática com index.html na raiz ou uma URL http de prévia local isolada (localhost ou 127.0.0.1). Usar uma pasta de saída privada nova, fora da área pública. Repetir com `PW_ENGINE=webkit` e nova pasta quando disponível. Para inspecionar somente a página inicial sem declarar aprovação do fluxo, trocar o plano por um hífen. O executor não substitui testes específicos do projeto, medição de desempenho ou inspeção de um endereço já publicado.
5. Usar somente projetos confiáveis, ambiente descartável e dados fictícios. O executor cria contextos novos, bloqueia hosts externos, WebSockets e métodos diferentes de GET e HEAD sem simulação. Não usá-lo contra produção ou backend ligado a dados reais. Um GET também pode causar alterações. Para conteúdo externo necessário, validar separadamente em ambiente permitido. Nunca desativar salvaguardas para obter resultado verde. Não enviar mensagens, leads ou pagamentos. Conferir no link gerado o número correto, a mensagem e a escolha do visitante.
6. Se o navegador não abrir, usar meios de teste autorizados. Se houver apenas revisão de código, declarar a limitação e manter o status de prévia. Não presumir que Playwright, GSAP ou WebGL estejam disponíveis. Não dizer que um motor em Chrome isolado equivale à validação do executor Playwright.

## Exemplo de plano

```json
{
  "pronto":"h1",
  "fluxos":[
    {"nome":"Pedido de amostra","rota":"/","passos":[
      {"acao":"clicar","alvo":"#orcamento","espera":{"seletor":"#pedido"},"captura":true},
      {"acao":"preencher","alvo":"#nome","valor":"Cliente fictício"},
      {"acao":"clicar","alvo":"#enviar","espera":{"seletor":"#retorno","texto":"Orçamento simulado"}}
    ]}
  ]
}
```

Usar clicar, preencher, tecla, escolher, rolar ou ver. Informar valor para preencher, tecla e escolher. Conferir uma mudança observável em clicar, tecla, escolher e no último passo. O resultado é um seletor CSS visível, acrescido opcionalmente de texto, ou de atributo e igual, ou de oculto com valor true para exigir desaparecimento. Identificar um único alvo. Não usar repetivel para mascarar inércia. Em um teste de API local, acrescentar, por exemplo, `"simular":[{"metodo":"POST","rota":"/api/pedido","status":503,"resposta":{"erro":"Indisponível"}}]` e verificar mensagem de falha e nova tentativa em plano separado. Mensagem exibida e recebimento pelo servidor são evidências diferentes. Conferir a requisição esperada em simulados antes de aceitar uma simulação.

## Ler os resultados e corrigir

- Inspecionar relatorio.json e abrir as capturas de início, transição, final e ações. O executor verifica 360×800, 390×844, 768×1024, 1440×900, 390×844 com movimento reduzido e 1366×620. São simulações. Rodar manualmente cada página adicional, inclusive o rodapé, e fluxos que exijam teclado, foco, zoom ou diferentes interações entre tamanhos. Se seletores do menu mudarem, separar cenários por tamanho com testes próprios do projeto.
- Ler falhas, itens para revisar e simulações. Código 1 indica falha, 2 indica teste incompleto, ambiente, alerta ou plano ausente. Código 0 indica apenas que as verificações executadas não detectaram problema. O fluxo pode ter sido simulado. Conferir fundo, pôster, fotos, conteúdo cortado, contraste e interação em movimento com os próprios olhos. Não anexar capturas com dados privados. Referências externas bloqueadas exigem verificação específica.
- Fazer uma contraprova em cópia descartável quando se alterar o executor. Desativar o botão e depois impedir a confirmação. O teste deve falhar pelos motivos previstos. Restaurar o cenário íntegro e repetir. Guardar versão, evidências e limites sem anunciar certificação.
- Repetir cada defeito corrigido e os fluxos relacionados na versão final. Falta de evidência da jornada principal, caminho de orçamento incorreto, ação enganosa, erro impeditivo ou leitura essencial prejudicada tornam o site uma prévia. Reportar em português de forma curta, distinguindo testado, simulado, corrigido e pendente.
