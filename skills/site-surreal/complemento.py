#!/usr/bin/env python3
"""Triagem adicional de HTML estático. Não executa o site nem faz requisições."""
import argparse
import json
import re
import posixpath
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit, unquote

ORIGIN = 'https://auditoria.invalid/'
def interno(p, root):
    try:
        p.resolve().relative_to(root)
        return True
    except (RuntimeError, ValueError, OSError):
        return False

class Triagem(HTMLParser):
    def __init__(self, file, root, result):
        super().__init__()
        self.page = file.relative_to(root).as_posix()
        self.base = ORIGIN + self.page
        self.root, self.result = root, result
        self.sheet = self.inline = self.forms = self.template = 0
        self.buttons = []
        self.scripts = False

    def alert(self, tag, line=None):
        self.result.append(dict(arquivo=self.page, linha=line or self.getpos()[0], conferir=tag))

    def css(self, text):
        text = re.sub(r'/\*.*?\*/', lambda x:'\n'*x[0].count('\n'), text, flags=re.S)
        for block in re.finditer(r'[^{}]+(?=}|$)',text):
            rule = block[0]
            line = self.getpos()[0]+text[:block.start()].count('\n')
            for prop in re.finditer(r'(?:^|;)\s*(min-width|width|inline-size|min-inline-size)\s*:\s*(\d+(?:\.\d+)?)px\b',rule,re.I):
                if float(prop[2])>360 and (prop[1].lower().startswith('min-') or not re.search(r'max-(?:width|inline-size)\s*:\s*(?:100%|100vw)',rule,re.I)):
                    self.alert('largura_fixa_acima_de_360_ver_contexto',line)
            for m in re.finditer(r'url\(\s*([\x22\x27]?)(.*?)\1\s*\)',rule,re.I):
                try:
                    addr = urlsplit(urljoin(self.base,m[2]))
                    if addr.scheme!='https' or addr.netloc!='auditoria.invalid' or not m[2] or m[2].startswith('#'):
                        continue
                    target = self.root / posixpath.normpath(unquote(addr.path)).lstrip('/')
                    if not interno(target,self.root) or not target.is_file():
                        self.alert('url_css_local_ausente',line)
                except (OSError,ValueError):
                    self.alert('url_css_invalida',line)

    def handle_starttag(self, tag, attrs):
        a = {k:(v or '').strip() for k,v in attrs}
        if tag=='template':
            self.template += 1
        if self.template:
            return
        if tag=='base' and a.get('href'):
            try:
                self.base=urljoin(self.base,a['href'])
            except ValueError:
                self.alert('base_invalida')
        if tag=='form':
            self.forms+=1
            if re.fullmatch(r'\s*(?:return\s+false|event\.preventDefault\(\))\s*;?\s*', a.get('onsubmit',''),re.I):
                self.alert('envio_cancelado_conferir_destino')
        if tag=='button' and not any(k in a for k in ('disabled','onclick','popovertarget','commandfor','form','formaction')) and (a.get('type','').lower()=='button' or not self.forms):
            self.buttons.append(self.getpos()[0])
        if tag=='style':
            self.sheet+=1
        if 'style' in a:
            self.css(a['style'])
        if tag=='script' and a.get('type','').lower() in ('','module','text/javascript','application/javascript'):
            self.scripts=True
            self.inline = int(not a.get('src'))

    def handle_endtag(self, tag):
        if tag=='template':
            self.template=max(0,self.template-1)
        if self.template:
            return
        if tag=='style': self.sheet=max(0,self.sheet-1)
        if tag=='script': self.inline=0
        if tag=='form': self.forms=max(0,self.forms-1)

    def handle_data(self, text):
        if self.template: return
        if self.sheet: self.css(text)
        if self.inline and re.match(r'''^\s*(?:["']use strict["'];\s*)?throw\s+''',text):
            self.alert('excecao_explicita_no_inicio_do_script')

    def finish(self):
        self.close()
        if not self.scripts:
            for line in self.buttons:
                self.alert('botao_sem_acao_aparente',line)

def run(root):
    reports=[]
    count=0
    for p in sorted(root.rglob('*')):
        if p.suffix.lower() not in {'.html','.htm','.css'} or not interno(p,root) or not p.is_file():
            continue
        scan=Triagem(p,root,reports)
        text=p.read_text(encoding='utf-8-sig',errors='replace')
        if p.suffix.lower()=='.css':
            scan.css(text)
        else:
            count+=1
            scan.feed(text)
            scan.finish()
    return {'paginas':count,'hipoteses':reports}

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pasta',type=Path)
    result=run(parser.parse_args().pasta.resolve())
    print(json.dumps(result,ensure_ascii=False,indent=2))
    raise SystemExit(2 if not result['paginas'] else int(bool(result['hipoteses'])))
