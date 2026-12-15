# Site Surreal V4

Skill para criar, redesenhar ou avaliar sites com direção de arte própria, fotografia surreal fotorrealista e testes de navegação. Tem três modos: Premium, Cinema e Insano. A skill só é ativada quando selecionada ou chamada pelo nome; não instala plugins nem dá acesso a serviços externos.

## Instalação no Codex

É necessário ter o Git e acesso ao repositório privado `linikerperes/site-surreal`. Se usar o GitHub CLI, autentique-se com `gh auth login` e, se necessário, execute `gh auth setup-git` para habilitar a autenticação de clones HTTPS.

No terminal, execute o bloco abaixo para disponibilizar a skill em todos os seus projetos:

```sh
(
  set -eu
  destino="$HOME/.agents/skills/site-surreal"
  if [ -e "$destino" ] || [ -L "$destino" ]; then
    printf 'Já existe uma instalação em %s. Nada foi sobrescrito.\n' "$destino" >&2
    exit 1
  fi
  temp="$(mktemp -d)"
  git clone --depth 1 https://github.com/linikerperes/site-surreal.git "$temp/repo"
  mkdir -p "$(dirname "$destino")"
  mkdir "$destino"
  cp -R "$temp/repo/skills/site-surreal/." "$destino/"
  test -f "$destino/SKILL.md"
)
```

Para instalar só em um projeto, rode o mesmo bloco na raiz dele e troque a linha `destino=...` por `destino="$PWD/.agents/skills/site-surreal"`. Se já houver uma instalação, mova a versão anterior para fora de `.agents/skills` antes de repetir o bloco. Abra uma nova sessão do Codex e invoque com:

> $site-surreal Quero três direções para redesenhar este site. Por enquanto, entregue apenas os conceitos.

[Documentação do Codex sobre o diretório de skills](https://developers.openai.com/api/reference/cli).

## Dependências dos testes

As instruções da skill não têm dependências. Para executar os verificadores incluídos, defina `S` com o caminho da instalação:

```sh
S="$HOME/.agents/skills/site-surreal"
python3 "$S/prova-estatica.py"                 # Python 3.9+
node --test "$S/prova-pedido.cjs"              # Node.js 18+
```

A Arena editorial usa Pillow. Instale-o em um ambiente virtual e rode:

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

Se o projeto já tem Playwright compatível, aproveite a dependência existente. Veja [Validação V4](skills/site-surreal/validacao.md) para testar um site real e diferenciar navegação, simulação e integração.
