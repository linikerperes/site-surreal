# Site Surreal 5.1 · Revisão Arena

Skill para criar, redesenhar e avaliar sites no Codex. Em um projeto completo, você recebe três propostas visuais para computador e celular antes de escolher o que será desenvolvido.

[Ver na página das skills](https://www.liniker.site/skills#site-surreal) · [Instruções da skill](skills/site-surreal/SKILL.md)

## Como funciona

1. A skill usa a mesma oferta e o mesmo conteúdo nas três propostas. Varia a estrutura, a tipografia, a narrativa ou a interação e verifica a leitura de títulos longos no celular.
2. Você escolhe A, B, C ou pede uma combinação. Se o movimento for decisivo, a proposta inclui uma demonstração ou três quadros identificados como simulação.
3. Depois da escolha, a skill prototipa a primeira tela, compara com a proposta e testa o fluxo principal. Para entregas completas, aplica a prova de identidade, a revisão editorial e os testes da versão 5.1.

Se você pedir só conceitos, a entrega termina nas prévias. Auditorias não alteram o site. Correções pontuais usam os padrões do projeto e testam a área afetada sem reiniciar a escolha visual.

## Referências sob demanda

O catálogo reúne **27 links em cinco guias**. A skill abre o guia correspondente à decisão em aberto.

| Guia | Uso | Links |
|---|---|---:|
| [Design](skills/site-surreal/fontes/design.md) | Marca, tipografia e fluxo | 5 |
| [Estrutura](skills/site-surreal/fontes/estrutura.md) | HTML e frameworks | 4 |
| [Cenas](skills/site-surreal/fontes/cenas.md) | Rolagem e movimento | 8 |
| [Detalhes](skills/site-surreal/fontes/detalhes.md) | Componentes e estados | 6 |
| [Código](skills/site-surreal/fontes/codigo.md) | Técnicas e bibliotecas | 4 |

O limite padrão é de **três leituras de inspiração por pedido**, incluindo revisões e tentativas sem sucesso. Pode ser zero. A skill registra o saldo no contexto do projeto. Documentação, licenças, validações e pesquisas pedidas expressamente ficam fora da cota. É uma orientação de uso, sem garantia de economia em tokens.

Premium, Cinema e Insano são opções de direção visual. A linguagem depende da marca. Sem acesso a imagens ou referências, a skill usa os materiais disponíveis e indica as limitações. A ativação é explícita pelo nome.

## Experimente

Depois de instalar, copie este pedido para uma sessão nova do Codex.

```text
$site-surreal Crie três propostas para o site da minha oficina de impressão 3D. Quero ver as peças de perto no celular. Por enquanto, só os conceitos em imagem.
```

## Instalação no Codex

**O bloco abaixo é para o Terminal do macOS ou do Linux.** Ele não funciona no PowerShell do Windows. Você precisa do Git.

Ele copia a skill para a sua pasta de usuário, e ela passa a valer em todos os seus projetos. Se já houver uma instalação, ele para sem sobrescrever nada.

```sh
(
  set -eu
  destino="$HOME/.agents/skills/site-surreal"
  if [ -e "$destino" ] || [ -L "$destino" ]; then
    printf 'Já existe uma instalação em %s. Nada foi sobrescrito.\n' "$destino" >&2
    exit 1
  fi
  temp="$(mktemp -d)"
  trap 'rm -rf "$temp"' EXIT
  git clone --depth 1 https://github.com/linikerperes/site-surreal.git "$temp/repo"
  mkdir -p "$(dirname "$destino")"
  mkdir "$destino"
  cp -R "$temp/repo/skills/site-surreal/." "$destino/"
  test -f "$destino/SKILL.md"
)
```

Para instalar só em um projeto, rode o mesmo bloco na raiz dele e troque a linha `destino=...` por `destino="$PWD/.agents/skills/site-surreal"`. Para atualizar, mova a versão anterior para fora de `.agents/skills` e repita o bloco. A versão atual está na branch `main` deste repositório.

Abra uma nova sessão do Codex e confira se a skill responde:

```text
$site-surreal Qual é a sua versão e quais são os três modos? Não comece um projeto.
```

Para redesenhar um site que já existe, abra o projeto dele no Codex e peça:

```text
$site-surreal Quero três direções para redesenhar este site. Por enquanto, entregue apenas os conceitos.
```

[Documentação do Codex sobre skills](https://learn.chatgpt.com/docs/build-skills).

Se você só quer usar a skill, a instalação termina aqui. O restante é para quem vai rodar os verificadores.

## Rodar os verificadores

As instruções da skill não têm dependências. Os verificadores têm. Para executá-los, defina `S` com o caminho da instalação:

```sh
S="$HOME/.agents/skills/site-surreal"
python3 "$S/prova-estatica.py"                 # Python 3.9+
node --test "$S/prova-pedido.cjs"              # Node.js 18+
```

A Arena editorial, que dá nota às telas do site, usa Pillow. Instale-o em um ambiente virtual e rode:

```sh
python3 -m venv .venv-surreal
.venv-surreal/bin/python -m pip install Pillow
.venv-surreal/bin/python "$S/prova-arena.py"
```

Para rodar o autoteste de navegador, a partir de um projeto com Node.js 18+ e Playwright que ofereça `browserContext.routeWebSocket` (Playwright 1.48+):

```sh
# Se o projeto ainda não tiver Playwright:
npm install -D playwright
npx playwright install chromium
node "$S/navegador.cjs" --autoteste
```

Se o projeto já tem Playwright compatível, aproveite a dependência existente. Veja [Validação 5.1](skills/site-surreal/validacao.md) para testar um site real e diferenciar navegação, simulação e integração.

## Lighthouse completo para celular e computador

A [prova de identidade](skills/site-surreal/estudio.md#produção-e-auditoria-de-identidade) é obrigatória antes da Arena: em redesign, compare a proposta com a primeira tela do site atual; em projeto novo, registre a referência do setor. Identidade reprovada ou pendente bloqueia a aprovação mesmo com média 10. Use o [protocolo de evidências](skills/site-surreal/protocolo.md) para preencher a ficha atual; fichas antigas sem o registro de identidade ficam pendentes.

**Testar a demonstração no Mac** com Google Chrome, Node 22.19+ ou 24 LTS, npm e Python 3.9+:

```sh
bash medir-demo.command
```

Na primeira execução, o comando instala Lighthouse 13 em uma pasta de cache do usuário. Ele serve apenas a demonstração em uma porta local temporária, faz uma navegação por perfil e encerra o servidor. Abra o relatório em `~/Documents/Site-Surreal-Relatorios`. As imagens da demonstração dependem da internet.

**Testar seu próprio site** na raiz do projeto de teste com a prévia local já aberta e Pillow disponível:

```sh
S="$HOME/.agents/skills/site-surreal"
npm install --save-dev lighthouse@13
python3 "$S/medir.py" http://localhost:4173/ ../evidencias
# Quando a ficha editorial estiver preenchida, repetir a medição e decidir:
python3 "$S/arena.py" ../evidencias/avaliacao.json --medir
```

Cada perfil exige desempenho ≥ 90, acessibilidade ≥ 95, boas práticas ≥ 95 e SEO ≥ 95. O resumo inclui FCP, LCP, TBT, CLS e Speed Index. Uma falha, medição ausente ou relatório incompatível bloqueia a aprovação, independentemente da nota editorial. As duas medições são de laboratório: o perfil de celular é simulado no Chrome e não substitui abrir o site em um aparelho. Consulte o protocolo da skill para montar a ficha.

## Licença

[MIT](LICENSE). Você pode usar, alterar e redistribuir, inclusive em trabalho pago, mantendo o aviso de autoria. As fotos da demonstração vêm do Unsplash e seguem a licença de lá.
