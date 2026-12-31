# V5.1 — avaliação reproduzível

Para criação integral sem direção previamente aprovada ou delegação explícita, antes de programar a solução final, materializar três pranchas visuais A, B e C em PNG. Variar enquadramento, hierarquia, ponto de vista e gesto. Mostrar as três, recomendar e aguardar escolha explícita conforme SKILL.md. Guardar também as capturas. Em auditoria, usar as pranchas fornecidas e registrar o que faltar.

Reutilizar as evidências da seleção em SKILL.md. Só citar prêmio verificado. Se houver apenas uma referência, não duplicar links para obter nota. Inspecionar fotografia a 100% e no celular, incluindo sombras, reflexos, recorte, textura, anatomia, rótulos e fidelidade. Cobrir logo e confrontar com outra marca. Revisar manualmente clichês e autoria. O índice de diferença mede pixels, sem julgar originalidade.

Somente se a proposta escolhida justificar, usar efeitos.css como ponto de partida. Aplicar surreal-cena no contêiner, surreal-lente na imagem, surreal-luz ou surreal-corte na camada decorativa. Respeitar redução de movimento. Testar navegação durante o efeito. Inspecionar início, clímax, desfecho e fluxo completo.

Na criação do zero, reservar uma referência comparável do setor. Para a aprovação editorial completa, arena.py requer as pranchas A/B/C e duas URLs HTTPS distintas já examinadas. Aproveitar evidências existentes. Se faltarem, registrar a pendência sem ultrapassar a cota, repetir pesquisas ou inventar dados. O bloqueio é da aprovação editorial e não impede entregar uma prévia ou testar uma correção pontual.

Executar validacao.md com nomes únicos por fluxo e guardar relatório e telas. Verificar a matriz com as seis configurações, incluindo 390 × 844 com e sem redução de movimento.

## Lighthouse obrigatório em celular e computador

Usar Chrome, Node compatível com Lighthouse, Python 3.9+ e Pillow. Instalar a dependência no projeto de teste com `npm install --save-dev lighthouse` e preservar o arquivo de lock. Executar da raiz do projeto, com S apontando para a pasta da skill. Iniciar a prévia isolada local em modo de produção. Usar a URL final sem parâmetros, fragmentos, credenciais ou redirecionamentos. Usar somente páginas confiáveis com dados fictícios. Chrome pode carregar recursos externos. Guardar as evidências fora da pasta pública.

Para medir sem a avaliação editorial, executar:

    python3 "$S/medir.py" http://localhost:4173/ ../evidencias

Para medir e decidir no mesmo comando, executar:

    python3 "$S/arena.py" ../evidencias/avaliacao.json --medir

Cada coleta cria uma pasta privada nova com mobile.json, desktop.json e resumo.json. O modo --medir só inicia a coleta após a prova de identidade passar; ignora relatórios anteriores e usa a coleta atual sem editar o arquivo de entrada. Para rever essa execução sem repetir a coleta, copiar os campos url e lighthouse de resumo.json para avaliacao.json e rodar sem --medir. Relatórios únicos antigos precisam de nova medição.

Usar uma navegação por perfil. Exigir desempenho ≥ 90, acessibilidade ≥ 95, boas práticas ≥ 95 e SEO ≥ 95 em cada um. Não compensar falhas com a média editorial ou com o outro dispositivo. Mostrar os oito resultados, os critérios reprovados e a data de coleta. Ausência, erro ou divergência de perfil, URL ou métrica impede aprovação. Saída 2 indica prévia ou erro. Consultar as auditorias no JSON de cada dispositivo para orientar reparos. Repetir em todas as páginas críticas e após cada correção.

Registrar FCP, LCP, TBT e Speed Index em milissegundos e CLS sem unidade. Testar teclado e interação em separado. Os resultados são de laboratório. O modo snapshot não mede o carregamento. INP de campo exige dados de uso real.

## Parecer de identidade e decisão editorial

Solicitar a um revisor distinto, quando disponível e autorizado, que examine as telas e evidências sem conhecer as notas anteriores. Registrar autoria verdadeira, objeção principal, teste e decisão. Um revisor simulado pelo próprio autor conta como autor. Identificadores diferentes são declarações, sem autenticação.

Aplicar o [teste do Estúdio](estudio.md#produção-e-auditoria-de-identidade) à primeira tela. Identificar em `referencia.origem` a URL ou a versão exata da base comparada. Usar `redesign` com `site_atual`; só usar `novo_sem_versao_anterior` com `referencia_setor` se não existir versão anterior. Guardar quatro PNGs separados: base e proposta em cada perfil, no mesmo tamanho dentro do par. Registrar se as capturas são da primeira tela, com nome e logo cobertos e sem animação.

No `parecer`, comparar a identidade nos dois perfis, indicando o que se manteve, se destacou ou se perdeu. Registrar na `frasePrincipal` o texto (ou sua ausência) e por que é ou não específico. Para `resultado: "aprovado"`, a frase deve ser específica e a comparação deve sustentar pelo menos dois sinais distintos, com localização na tela e justificativa de por que não serviriam a outro projeto sem adaptação. Se a proposta for genérica ou perder identidade, usar `"reprovado"`, mesmo que não haja dois sinais para listar. Se não puder concluir, usar `"pendente"`.

Criar avaliacao.json dentro da pasta privada de evidências. Preencher as sete notas de estudio.md e usar caminhos relativos que existam.

    {
      "autor":"identificação do autor", "revisor":"identificação do revisor",
      "fluxoTestado":true, "falhasCriticas":[],
      "referencias":["https://exemplo.invalid/a","https://exemplo.invalid/b"],
      "telas":{"A":"a.png","B":"b.png","C":"c.png","desktop":"inicio.png","mobile":"celular.png","acao":"depois.png"},
      "relatorio":"teste/relatorio.json","url":"http://localhost:4173/","lighthouse":{"mobile":"lh-exemplo/mobile.json","desktop":"lh-exemplo/desktop.json"},
      "identidade":{
        "contexto":"redesign","referencia":{"tipo":"site_atual","origem":"https://exemplo.invalid/atual"},
        "primeiraTela":true,"nomeLogoCobertos":true,"semAnimacao":true,
        "capturas":{
          "desktop":{"referencia":"identidade/atual-desktop.png","proposta":"identidade/proposta-desktop.png"},
          "mobile":{"referencia":"identidade/atual-mobile.png","proposta":"identidade/proposta-mobile.png"}
        },
        "parecer":"Em ambas as larguras, a abertura mantém o retrato dos fundadores e torna legível a marca de restauro antes escondida pela dobra.",
        "frasePrincipal":{"texto":"Restauramos o relógio da Estação Norte, peça por peça.","especifica":true,"justificativa":"Nomeia a encomenda documentada e o trabalho executado, não uma promessa aplicável a qualquer oficina."},
        "sinais":[
          {"observacao":"Retrato dos fundadores na bancada da primeira tela.","justificativa":"Mostra as pessoas reais desta oficina no local onde trabalham."},
          {"observacao":"Inscrição de restauro ao lado do mostrador no detalhe da abertura.","justificativa":"Identifica a intervenção documentada no relógio daquela estação."}
        ],
        "resultado":"aprovado"
      },
      "notas":{"mobile":{"nota":8,"fonte":"mobile","evidencia":"O botão de orçamento permanece visível após trocar a cor."}}
    }

Substituir todos os exemplos. Capturar desktop e acao na mesma resolução. Usar como fonte da nota uma chave de telas, relatorio ou lighthouse. Executar python3 arena.py avaliacao.json com Pillow. Saída 0 indica aprovação; saída 2 indica ausência de aprovação. Registro de identidade incompleto ou inválido retorna `identidade pendente`; rejeição fundamentada retorna `reprovado em identidade`. Só depois de passar essa etapa valem os demais critérios, incluindo média mínima de 9,5.

O código confere se o registro, o parecer e as capturas existem e se a decisão permite prosseguir. Não confirma a procedência da base, o mascaramento ou a qualidade do julgamento por conta própria. Diferença de pixels, Lighthouse e campos preenchidos não demonstram identidade. Corrigir defeitos e repetir, sem ajustar notas para alcançar o corte.
