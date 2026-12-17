# Estúdio V4 • marca, fotografia e movimento

## Escolher o modo

Respeitar o modo que o usuário indicar. Sem indicação, considerar a tarefa do visitante, o produto e os materiais reais. Buscar impacto em todos os modos. Registrar em uma frase a escolha e o risco a testar.

| Modo | Onde funciona | Tratamento e interação | Limite |
| --- | --- | --- | --- |
| Premium | arquitetura, serviços, catálogo técnico | Enquadramento escultural em tela cheia, luz rasante, escala ousada, tipografia autoral. Um gesto revela uma camada ou muda a incidência da luz. | Deixar especificações e formulário estáveis. |
| Cinema | lançamento, narrativa de marca, comércio visual | Plano geral, mergulho na matéria, transformação e retorno à escala humana. A rolagem liga capítulos e a escolha do produto altera a cena. | Poder pular a narrativa e voltar sem perder a seleção. |
| Insano | instalação digital, campanha experimental, moda, esporte | 3D interativo, deformação de malha, partículas, sombras e tipo cinético ligados ao mesmo fenômeno. Toque e arraste com equivalente por botões e teclado. | Uma interação dominante por momento. Manter rolagem, navegação e compra disponíveis. |

Não transformar os modos em botões públicos sem pedido. Misturar intensidades por seção. Exagerar na cena e reduzir a competição visual na hora de agir. Se o telefone não sustentar o efeito, preservar o enquadramento e a história com uma versão mais leve.

## Pesquisar e decidir

Para criação ou redesign completo, quando autorizado e disponível, inspecionar dois ou três projetos premiados relevantes e um concorrente real. Procurar projetos no [Awwwards](https://www.awwwards.com/) e no [The FWA](https://thefwa.com/). Verificar a premiação e abrir o trabalho original quando acessível. Registrar internamente link, o que foi observado, o princípio aproveitável e o que evitar. Diferenciar observação de uma capa e experiência navegada. Nunca alegar uma pesquisa que falhou. Sem internet, recorrer ao material da marca e declarar o limite. Em revisão pontual, preservar o sistema existente.

Produzir três pranchas visuais distintas e descrever cada uma em uma frase. Variar ponto de vista, suporte, tipografia, narrativa e ação. Trocar só a cor não cria uma segunda direção. Selecionar a que melhor traduza o produto e funcione com a cena congelada. Evitar aprovações intermediárias desnecessárias. Não copiar composição, código, marca ou imagens da referência.

## Direção fotográfica

Definir uma pequena ficha de cena antes de gerar arte. Indicar produto preservado, material, gesto real, única quebra da física, direção da luz e sombra, textura, lente, posição da câmera, profundidade, referência de escala, contraste, ponto focal, área para texto, proporção horizontal e enquadramento vertical. Usar um mesmo tratamento de cor nos planos. Obter imagens reais para prova de produto e criar imagens de campanha originais quando necessário. Não redesenhar rótulos ou a marca oficial com o gerador. Não apresentar ilustração como foto de obra entregue. Conferir reflexos, bordas, mãos, anatomia, texto acidental, perspectiva e sombras em tamanho real. Sobrepor textos legíveis em HTML e manter uma composição expressiva sem movimento.

Exemplo de raciocínio para tintas. Um risco de desempenadeira visto em macro vira um cânion de mineral. A câmera recua e revela a parede. Ao trocar acabamento, o visitante vê a amostra real e encontra sua escolha no pedido. Na versão vertical, reenquadrar a curva do cânion para orientar a leitura até o botão. Não reutilizar a cena como receita universal.

## Coreografia aplicável

Desenhar o quadro inicial, o clímax e o desfecho. Anotar para cada efeito o gatilho, a resposta, como desfazer, a alternativa leve e o que deve continuar legível. Preferir camadas com transform e opacity para microinterações. Respeitar a tecnologia do projeto e conferir as APIs da versão instalada.

- **GSAP e ScrollTrigger.** Para um travelling entre capítulos, registrar o plugin no cliente e usar gsap.matchMedia(). No modo normal, vincular uma timeline à seção com start e end explícitos, scrub moderado e invalidateOnRefresh. Fazer o primeiro plano deslizar, revelar a máscara da matéria e resolver na amostra. Recalcular após imagens e fontes. Evitar pin longo no celular. Com movimento reduzido ou JS desligado, deixar o conteúdo final visível no HTML. Executar revert ao desmontar. Testar link direto no meio da sequência, resize e retorno.
- **Three.js.** Quando a perspectiva muda de verdade, girar câmera e malha mantendo uma iluminação coerente. Carregar sob demanda depois do pôster. Começar com densidade de pixels limitada e reduzir partículas, reflexos e pós-processamento se houver travadas. Atualizar dimensões por ResizeObserver, pausar fora da tela ou em aba oculta. Ao desmontar, parar o loop, desconectar eventos e liberar geometrias, materiais, texturas e render targets de propriedade da cena.
- **Shader e física.** Em uma superfície elástica, normalizar o ponto de toque nas coordenadas do objeto. Usar uma perturbação local com queda radial, deslocamento limitado e amortecimento em função do tempo. Uma base possível é A · exp(−k·r²) · sin(f·r−ω·t) · exp(−d·t), com r como distância ao toque e t como segundos decorridos. Recalcular normais quando a luz depender do relevo. Suavizar entrada e saída. Usar passo de tempo limitado e atrasos reais de quadro. Testar falha de compilação ou perda de contexto. Garantir um pôster estático e a mesma seleção no DOM. Nunca deformar a foto plana para fingir um giro completo.
- **Orçamento de desempenho.** Medir abertura e interação no dispositivo de teste. Priorizar a imagem inicial responsiva com dimensões reservadas, adiar recursos ocultos e evitar bloquear a oferta por preloader. Como alvos de campo, usar LCP até 2,5 s, INP até 200 ms e CLS até 0,1 no percentil 75 por classe de aparelho. Em laboratório, registrar condições e métricas realmente disponíveis. Não afirmar percentis reais a partir de uma execução. Nunca trocar clareza ou ação por uma nota.

## Conversão ética

Explicitar o que se oferece, a quem serve e o próximo passo. Usar comparação honesta, amostra, foto real ou condição verificável antes de pedir esforço. Manter o contexto do modelo, cor, tamanho ou serviço até o contato. Reduzir campos ao necessário. Conferir os estados de carregamento, erro, retorno, repetição, cancelamento e sucesso com dados fictícios. Proibir prova social inventada, urgência falsa, preços fictícios, promessas de vendas e apelos pseudocientíficos.

## Produção e auditoria de identidade

Consultar também [Godly](https://godly.website/), [Land-book](https://land-book.com/), [Lapa Ninja](https://www.lapa.ninja/) ou [SiteInspire](https://www.siteinspire.com/) conforme o projeto. Variar as três propostas pelo conceito. Explorar, por exemplo, um gesto do ofício, o produto em uso e uma transformação impossível da matéria. Para cada proposta renderizar a abertura em duas proporções, nomear a ação central e explicar por que seria difícil confundir com outra marca. Selecionar pela clareza, autoria e viabilidade.

Para fotorrealismo, partir de uma câmera plausível. Experimentar 35 mm para ambientação, 85 mm para produto ou macro para relevo. Especificar microtextura, variações naturais de acabamento, luz de recorte, sombra de contato e reflexos coerentes. Conferir lado a lado com a referência real e com a versão móvel. Regenerar cenas inconsistentes. Manter marcas e rótulos reais em camada própria.

Escolher efeitos que compartilhem uma causa visual. Usar, conforme o caso, partículas que se agregam à matéria, deformação WebGL, parallax por planos, transições entre vistas, tipografia cinética ou atração magnética apenas em ponteiro preciso. Preservar a área de clique estável. Prever cena estática para perda de contexto gráfico e redução de movimento. Se o gesto falhar, devolver imediatamente o controle à navegação convencional.

**Prova obrigatória de identidade.** Em redesign, capturar a primeira tela do site atual antes de substituí-la. Em projeto novo, escolher uma referência comparável do setor e declarar que não existe versão anterior. Comparar essa base lado a lado com a primeira tela da proposta em celular e desktop, com as mesmas dimensões em cada par, sem animação e com nome e logo cobertos nos dois lados. Se a base exigida não estiver disponível, deixar a identidade pendente; não trocar o site atual por um concorrente em redesign.

O revisor independente deve apontar dois sinais distintos do projeto, localizar onde aparecem nas capturas e explicar por que cada um não serviria, sem adaptação, para outro projeto do setor. Aplicar o mesmo teste à frase principal: nome e slogan genérico não são prova. Paleta, fonte, efeito e aparência premium não bastam. Comparar o que permaneceu, se tornou mais reconhecível ou se perdeu em cada tamanho. Uma foto real pode carregar identidade que um render mais polido não preserva. O julgamento é sobre especificidade do projeto, não sobre autoria humana ou automática.

Se a proposta for intercambiável ou perder identidade em relação ao site atual, registrar **reprovado em identidade** e indicar o que precisa voltar ou mudar. Se faltar evidência, registrar **identidade pendente**. Nenhum dos dois estados permite aprovação, mesmo com média 10. A melhor entre as propostas novas não está automaticamente aprovada nem demonstrou superar o site atual.

## Arena V4 obrigatória antes da entrega

Exigir revisão independente para aprovação. Defender a melhor justificativa para o efeito dominante, apontar seu custo para o visitante e decidir com base nas telas e nos testes. Para cada critério registrar nota de 0 a 10, evidência concreta e defeito prioritário. Usar 5 para execução básica, 8 para solução consistente com lacunas e 10 para execução excepcional demonstrada. Marcar como pendente qualquer item sem evidência.

| Critério | Peso | Evidência |
|---|---:|---|
| direcao | 15 | Hierarquia, composição, tipografia e continuidade entre telas |
| fotografia | 15 | Recortes, fidelidade, iluminação e detalhes da campanha |
| efeitos | 15 | Transição observada, interação e alternativa estática |
| conversao | 10 | Oferta, prova, clareza da ação e preservação da escolha |
| mobile | 10 | Telas estreitas, toque e legibilidade |
| funcionamento | 10 | Fluxos críticos, falha e recuperação |
| desempenho | 5 | Medição, teclado, contraste e movimento reduzido |

Identidade é uma condição separada, não uma nota. Com a identidade aprovada, calcular a média ponderada dividindo a soma dos produtos pela soma dos pesos (80). Comparar com 9,5 antes de arredondar. Sem evidências completas, omitir a nota global. Uma falha crítica ou ação principal sem teste impede aprovação. Abaixo do limite, corrigir o maior problema, testar e reavaliar. Se não houver melhoria viável, entregar como prévia e explicar a lacuna. Respeitar pedidos de auditoria sem editar o projeto.

Usar o esquema em protocolo.md e validar com arena.py.
