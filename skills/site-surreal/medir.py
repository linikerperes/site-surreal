"""Lighthouse de navegação para prévias locais. Python 3.9+, Chrome e Lighthouse CLI."""
import argparse
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import urlsplit

LIMITES = {"performance": 90, "accessibility": 95, "best-practices": 95, "seo": 95}
METRICAS = {"FCP": "first-contentful-paint", "LCP": "largest-contentful-paint",
            "TBT": "total-blocking-time", "CLS": "cumulative-layout-shift", "SI": "speed-index"}
PERFIS = ("mobile", "desktop")


def normalizar(url):
    if not isinstance(url, str) or any(c.isspace() or c in "\\?#" for c in url):
        raise ValueError("Use uma URL local sem parâmetros ou fragmentos")
    u = urlsplit(url)
    if (u.scheme not in ("http", "https") or u.hostname not in ("127.0.0.1", "localhost", "::1")
            or u.username is not None or u.password is not None or u.port == 0):
        raise ValueError("Use somente uma prévia local sem credenciais")
    return u._replace(path=u.path or "/").geturl()


def numero(valor, chave):
    if type(valor) not in (float, int) or not math.isfinite(valor) or valor < 0:
        raise ValueError("Valor ausente ou inválido em " + chave)
    return valor


def conferir(relatorio, perfil, url):
    if relatorio.get("runtimeError") or not relatorio.get("lighthouseVersion") or not relatorio.get("fetchTime"):
        raise ValueError("Relatório Lighthouse incompleto ou com erro de execução")
    if relatorio["configSettings"]["formFactor"] != perfil:
        raise ValueError("Perfil de dispositivo incorreto")
    if normalizar(relatorio["requestedUrl"]) != url or normalizar(relatorio["finalDisplayedUrl"]) != url:
        raise ValueError("URL divergente. Use a URL final da página sem redirecionamento.")
    notas, problemas, metricas = {}, [], {}
    for categoria, minimo in LIMITES.items():
        nota = numero(relatorio["categories"][categoria]["score"], categoria)
        if nota > 1:
            raise ValueError("Escala de nota inválida")
        notas[categoria] = round(nota * 100, 2)
        if nota < minimo / 100:
            problemas.append(f"{perfil} {categoria}: {notas[categoria]} < {minimo}")
    for sigla, chave in METRICAS.items():
        auditoria = relatorio["audits"][chave]
        if auditoria.get("errorMessage") or auditoria.get("scoreDisplayMode") == "error":
            raise ValueError("Erro na medição de " + sigla)
        metricas[sigla] = numero(auditoria["numericValue"], chave)
    return {"notas": notas, "metricas": metricas, "pendencias": problemas,
            "versao": relatorio["lighthouseVersion"], "data": relatorio["fetchTime"]}


def comando_lighthouse():
    # Preferir a dependência do projeto. No Windows usar o JS diretamente, sem cmd.exe.
    raiz = Path.cwd() / "node_modules" / "lighthouse"
    if (raiz / "package.json").is_file():
        pacote = json.loads((raiz / "package.json").read_text(encoding="utf8"))
        binario = pacote["bin"]
        cli = raiz / (binario if isinstance(binario, str) else binario["lighthouse"])
        return ["node", str(cli)]
    cli = shutil.which("lighthouse")
    if cli and os.name != "nt":
        return [cli]
    raise ValueError("Instale Lighthouse no projeto com npm install --save-dev lighthouse")


def medir(url, pasta):
    url = normalizar(url)
    comando = comando_lighthouse()
    pasta.mkdir(mode=0o700, parents=True, exist_ok=True)
    destino = Path(tempfile.mkdtemp(prefix="lh-", dir=pasta))
    print("Pasta da medição:", destino, flush=True)
    resumo = {"url": url, "resultados": {}, "pendencias": []}
    arquivos = {}
    for perfil in PERFIS:
        saida = destino / (perfil + ".json")
        args = comando + [url, "--quiet", "--chrome-flags=--headless",
                          "--only-categories=" + ",".join(LIMITES),
                          "--output=json", "--output-path=" + str(saida)]
        if perfil == "desktop":
            args.append("--preset=desktop")
        try:
            subprocess.run(args, check=True, timeout=180)
            resultado = conferir(json.loads(saida.read_text(encoding="utf8")), perfil, url)
            resumo["resultados"][perfil] = resultado
            resumo["pendencias"].extend(resultado["pendencias"])
            arquivos[perfil] = saida.relative_to(pasta).as_posix()
        except (OSError, ValueError, TypeError, KeyError, AttributeError, subprocess.SubprocessError) as erro:
            resumo["pendencias"].append(f"{perfil}: {erro}")
    resumo["lighthouse"] = arquivos
    (destino / "resumo.json").write_text(json.dumps(resumo, ensure_ascii=False, indent=2), encoding="utf8")
    return resumo


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("pasta", type=Path, help="Pasta privada de evidências fora da prévia")
    args = parser.parse_args()
    try:
        resumo = medir(args.url, args.pasta.resolve())
    except (ValueError, OSError, KeyError) as erro:
        parser.error(str(erro))
    print(json.dumps(resumo, ensure_ascii=False, indent=2))
    sys.exit(2 if resumo["pendencias"] else 0)
