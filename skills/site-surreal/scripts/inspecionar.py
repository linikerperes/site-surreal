#!/usr/bin/env python3
"""Inspecionar um diretório HTML estático sem rede, alterações nem execução do site."""
import argparse
import json
import posixpath
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

ORIGIN = 'https://auditoria.invalid/'
ASSETS = {'img': 'src', 'script': 'src', 'source': 'src', 'audio': 'src',
          'video': 'src', 'track': 'src', 'iframe': 'src'}


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.refs, self.notes = set(), [], []
        self.lang = self.viewport = self.title = self.in_title = False
        self.h1 = self.hidden_template = 0
        self.base = None

    def note(self, code, level='revisar'):
        self.notes.append((self.getpos()[0], level, code))

    def handle_starttag(self, tag, pairs):
        if tag == 'template':
            self.hidden_template += 1
        if self.hidden_template:
            return
        attrs = {k: (v or '').strip() for k, v in pairs}
        if tag == 'base' and self.base is None and 'href' in attrs:
            self.base = attrs['href']
        if tag == 'html':
            self.lang = bool(attrs.get('lang'))
        if tag == 'meta' and attrs.get('name', '').lower() == 'viewport':
            self.viewport = bool(attrs.get('content'))
        if tag == 'title':
            self.in_title = True
        if tag == 'h1':
            self.h1 += 1
        if attrs.get('id'):
            if attrs['id'] in self.ids:
                self.note('id_duplicado', 'erro')
            self.ids.add(attrs['id'])
        if tag == 'img':
            if 'alt' not in attrs:
                self.note('imagem_sem_alt')
            if not (attrs.get('src') or attrs.get('srcset')):
                self.note('imagem_sem_fonte')
        if tag == 'a' and 'href' in attrs and attrs['href'].lower() in ('', '#', 'javascript:void(0)'):
            self.note('destino_a_conferir')
        if tag == 'img' and 'srcset' in attrs or tag == 'source' and 'srcset' in attrs:
            self.note('validar_srcset_no_navegador', 'info')
        attr = ASSETS.get(tag)
        if tag in ('a', 'area') or (tag == 'link' and
              set(attrs.get('rel', '').lower().split()) & {'icon', 'stylesheet', 'preload', 'modulepreload'}):
            attr = 'href'
        if attr and attrs.get(attr):
            self.refs.append((self.getpos()[0], tag, attrs[attr]))
        if tag == 'video' and attrs.get('poster'):
            self.refs.append((self.getpos()[0], 'poster', attrs['poster']))

    def handle_endtag(self, tag):
        if tag == 'template':
            self.hidden_template = max(0, self.hidden_template - 1)
        if tag == 'title':
            self.in_title = False

    def handle_data(self, data):
        if self.in_title and data.strip():
            self.title = True


def inside(root, path):
    try:
        path.resolve().relative_to(root)
        return True
    except (ValueError, RuntimeError, OSError):
        return False


def inspect(root):
    pages, issues = {}, []
    checked = external = 0
    for file in sorted(root.rglob('*')):
        if file.suffix.lower() not in ('.html', '.htm') or not inside(root, file) or not file.is_file():
            continue
        name = file.relative_to(root).as_posix()
        page = Page()
        page.feed(file.read_text(encoding='utf-8-sig', errors='replace'))
        page.close()
        pages[name] = page
    for name, page in pages.items():
        def report(line, level, code):
            issues.append(dict(pagina=name, linha=line, nivel=level, item=code))
        for note in page.notes:
            report(*note)
        for field in ('lang', 'viewport', 'title', 'h1'):
            if not getattr(page, field):
                report(1, 'revisar', 'conferir_' + field)
        if page.h1 > 1:
            report(1, 'revisar', 'varios_h1')
        try:
            base = urljoin(ORIGIN + name, page.base or '')
        except ValueError:
            report(1, 'erro', 'base_invalida')
            continue
        for line, tag, ref in page.refs:
            try:
                url = urlsplit(urljoin(base, ref))
                if url.scheme == 'file':
                    report(line, 'erro', 'caminho_file_local')
                    continue
                if url.scheme != 'https' or url.netloc != 'auditoria.invalid':
                    external += 1
                    continue
                path = posixpath.normpath(unquote(url.path)).lstrip('/')
                if '\x00' in path:
                    raise ValueError()
            except ValueError:
                report(line, 'erro', 'endereco_invalido')
                continue
            checked += 1
            target = root / path
            if not inside(root, target):
                report(line, 'erro', 'fora_da_pasta')
                continue
            if target.is_dir():
                target = target / 'index.html'
            elif not target.is_file() and not target.suffix:
                target = target.with_suffix('.html')
            if not inside(root, target) or not target.is_file():
                route = tag in ('a', 'area', 'iframe') and not Path(path).suffix
                report(line, 'revisar' if route else 'erro', 'rota_dinamica_ou_ausente' if route else 'arquivo_ausente_' + tag)
                continue
            dest = pages.get(target.relative_to(root).as_posix())
            anchor = unquote(url.fragment).split(':~:')[0]
            if dest and anchor and anchor not in dest.ids and anchor.lower() != 'top':
                report(line, 'revisar', 'ancora_sem_id_no_html')
    return dict(paginas=len(pages), referencias_locais=checked, referencias_nao_locais_ignoradas=external,
                erros=sum(i['nivel'] == 'erro' for i in issues), achados=issues)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('diretorio', type=Path, help='Raiz da saída estática, com caminhos relativos a /')
    root = parser.parse_args().diretorio.resolve()
    if not root.is_dir():
        parser.error('Forneça a pasta do site.')
    result = inspect(root)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(2 if not result['paginas'] else int(result['erros'] > 0))
