# V4 — avaliação reproduzível

Para criação integral, antes de programar a solução final, materializar três pranchas visuais A, B e C em PNG. Variar enquadramento, hierarquia, ponto de vista e gesto. Mostrar as três ou guardar as capturas para comparação, justificar a escolha e respeitar direção já aprovada. Em auditoria, usar as pranchas fornecidas e registrar o que faltar.

Abrir duas referências premiadas do setor. Registrar URL da premiação, categoria, data, observação da experiência, diferença para o projeto e uma decisão testável. Conferir o site original se disponível. Se houver só uma capa, declarar o limite. Comparar também com um concorrente. Inspecionar fotografia a 100% e no celular, incluindo sombras, reflexos, recorte, textura, anatomia, rótulos e fidelidade. Cobrir logo e confrontar com outra marca. Revisar manualmente clichês e autoria. O índice de diferença mede pixels, sem julgar originalidade.

Usar efeitos.css como ponto de partida. Aplicar surreal-cena no contêiner, surreal-lente na imagem, surreal-luz ou surreal-corte na camada decorativa. Respeitar redução de movimento. Testar navegação durante o efeito. Inspecionar início, clímax, desfecho e fluxo completo.

Executar validacao.md com nomes únicos por fluxo e guardar relatório e telas. Verificar a matriz com as seis configurações, incluindo 390 × 844 com e sem redução de movimento.

## Lighthouse obrigatório em celular e computador

Usar Chrome, Node compatível com Lighthouse, Python 3.9+ e Pillow. Instalar a dependência no projeto de teste com `npm install --save-dev lighthouse` e preservar o arquivo de lock. Executar da raiz do projeto, com S apontando para a pasta da skill. Iniciar a prévia isolada local em modo de produção. Usar a URL final sem parâmetros, fragmentos, credenciais ou redirecionamentos. Usar somente páginas confiáveis com dados fictícios. Chrome pode carregar recursos externos. Guardar as evidências fora da pasta pública.

Para medir sem a avaliação editorial, executar:

    python3 "$S/medir.py" http://localhost:4173/ ../evidencias

Para medir e decidir no mesmo comando, executar:

    python3 "$S/arena.py" ../evidencias/avaliacao.json --medir

Cada comando cria uma pasta privada nova com mobile.json, desktop.json e resumo.json. O modo --medir ignora relatórios anteriores e usa a coleta atual sem editar o arquivo de entrada. Para rever essa execução sem repetir a coleta, copiar os campos url e lighthouse de resumo.json para avaliacao.json e rodar sem --medir. Relatórios únicos antigos precisam de nova medição.

Usar uma navegação por perfil. Exigir desempenho ≥ 90, acessibilidade ≥ 95, boas práticas ≥ 95 e SEO ≥ 95 em cada um. Não compensar falhas com a média editorial ou com o outro dispositivo. Mostrar os oito resultados, os critérios reprovados e a data de coleta. Ausência, erro ou divergência de perfil, URL ou métrica impede aprovação. Saída 2 indica prévia ou erro. Consultar as auditorias no JSON de cada dispositivo para orientar reparos. Repetir em todas as páginas críticas e após cada correção.

Registrar FCP, LCP, TBT e Speed Index em milissegundos e CLS sem unidade. Testar teclado e interação em separado. Os resultados são de laboratório. O modo snapshot não mede o carregamento. INP de campo exige dados de uso real.

Solicitar a um revisor distinto, quando disponível e autorizado, que examine a entrega e evidências sem conhecer as notas anteriores. Registrar autoria verdadeira, objeção principal, teste e decisão. Um revisor simulado pelo próprio autor conta como autor. Identificadores diferentes são declarações, sem autenticação.

Criar avaliacao.json dentro da pasta privada de evidências. Usar este esquema, preenchendo notas para as oito chaves de estudio.md e caminhos relativos que existam.

    {
      "autor":"identificação do autor", "revisor":"identificação do revisor",
      "fluxoTestado":true, "falhasCriticas":[],
      "referencias":["https://exemplo.invalid/a","https://exemplo.invalid/b"],
      "telas":{"A":"a.png","B":"b.png","C":"c.png","desktop":"inicio.png","mobile":"celular.png","acao":"depois.png"},
      "relatorio":"teste/relatorio.json","url":"http://localhost:4173/","lighthouse":{"mobile":"lh-exemplo/mobile.json","desktop":"lh-exemplo/desktop.json"},
      "notas":{"mobile":{"nota":8,"fonte":"mobile","evidencia":"O botão de orçamento permanece visível após trocar a cor."}}
    }

Substituir todos os exemplos. Capturar desktop e acao na mesma resolução. Usar como fonte uma chave de telas, relatorio ou lighthouse. Executar python3 arena.py avaliacao.json com Pillow. Saída 2 indica prévia. A média mínima é 9,5. Se faltar uma ferramenta ou evidência, apresentar o trabalho e as lacunas sem aprovação automática. A verificação de arquivos e texto não comprova veracidade. Corrigir defeitos e repetir, sem ajustar notas para alcançar o corte.
