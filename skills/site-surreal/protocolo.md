# V4 — avaliação reproduzível

Para criação integral, antes de programar a solução final, materializar três pranchas visuais A, B e C em PNG. Variar enquadramento, hierarquia, ponto de vista e gesto. Mostrar as três ou guardar as capturas para comparação, justificar a escolha e respeitar direção já aprovada. Em auditoria, usar as pranchas fornecidas e registrar o que faltar.

Abrir duas referências premiadas do setor. Registrar URL da premiação, categoria, data, observação da experiência, diferença para o projeto e uma decisão testável. Conferir o site original se disponível. Se houver só uma capa, declarar o limite. Comparar também com um concorrente. Inspecionar fotografia a 100% e no celular, incluindo sombras, reflexos, recorte, textura, anatomia, rótulos e fidelidade. Cobrir logo e confrontar com outra marca. Revisar manualmente clichês e autoria. O índice de diferença mede pixels, sem julgar originalidade.

Usar efeitos.css como ponto de partida. Aplicar surreal-cena no contêiner, surreal-lente na imagem, surreal-luz ou surreal-corte na camada decorativa. Respeitar redução de movimento. Testar navegação durante o efeito. Inspecionar início, clímax, desfecho e fluxo completo.

Executar validacao.md em ambiente de teste. Guardar relatório e telas. Para desempenho, executar Lighthouse instalado no projeto contra prévia local isolada, por exemplo:

    lighthouse http://localhost:4173 --only-categories=performance,accessibility --output=json --output-path=lh.json

Registrar dispositivo e condições. Analisar LCP, CLS e TBT, testar interação e foco à parte. Repetir após correções. Uma medição de laboratório não comprova uso em aparelho físico.

Solicitar a um revisor distinto, quando disponível e autorizado, que examine a entrega e evidências sem conhecer as notas anteriores. Registrar autoria verdadeira, objeção principal, teste e decisão. Um revisor simulado pelo próprio autor conta como autor. Identificadores diferentes são declarações, sem autenticação.

Criar avaliacao.json dentro da pasta privada de evidências. Usar este esquema, preenchendo notas para as oito chaves de estudio.md e caminhos relativos que existam.

    {
      "autor":"identificação do autor", "revisor":"identificação do revisor",
      "fluxoTestado":true, "falhasCriticas":[],
      "referencias":["https://exemplo.invalid/a","https://exemplo.invalid/b"],
      "telas":{"A":"a.png","B":"b.png","C":"c.png","desktop":"inicio.png","mobile":"celular.png","acao":"depois.png"},
      "relatorio":"teste/relatorio.json","lighthouse":"lh.json",
      "notas":{"mobile":{"nota":8,"fonte":"mobile","evidencia":"O botão de orçamento permanece visível após trocar a cor."}}
    }

Substituir todos os exemplos. Capturar desktop e acao na mesma resolução. Usar como fonte uma chave de telas, relatorio ou lighthouse. Executar python3 arena.py avaliacao.json com Pillow. Saída 2 indica prévia. A média mínima é 9,5. Se faltar uma ferramenta ou evidência, apresentar o trabalho e as lacunas sem aprovação automática. A verificação de arquivos e texto não comprova veracidade. Corrigir defeitos e repetir, sem ajustar notas para alcançar o corte.
