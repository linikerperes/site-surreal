"""V4. Validação editorial com artefatos locais. Python 3.9+ e Pillow."""
import argparse
import json
from collections import Counter
from medir import conferir, medir, normalizar, PERFIS
import sys
from pathlib import Path
from decimal import Decimal
from PIL import Image, ImageChops, ImageStat

PESOS = dict(originalidade=20, direcao=15, fotografia=15, efeitos=15,
             conversao=10, mobile=10, funcionamento=10, desempenho=5)


def exigir(condicao, mensagem):
    if not condicao:
        raise ValueError(mensagem)


def arquivo(base, nome):
    exigir(isinstance(nome, str) and nome and not Path(nome).is_absolute(), "Informe caminho relativo")
    caminho = (base / nome).resolve()
    exigir(base in caminho.parents and caminho.is_file(), "Artefato ausente ou fora da pasta")
    return caminho


def imagem(caminho):
    with Image.open(caminho) as foto:
        exigir(foto.format == "PNG" and foto.width >= 320 and foto.height >= 300, "Captura PNG insuficiente")
        mini = foto.convert("RGB").resize((96, 96))
        exigir(max(ImageStat.Stat(mini).stddev) > 5, "Captura quase uniforme")
        return foto.size, mini


def diferenca(a, b):
    return round(sum(ImageStat.Stat(ImageChops.difference(a, b)).mean) / 3, 3)


def validar(d, base):
    exigir(d.get("fluxoTestado") is True and d.get("falhasCriticas") == [], "Fluxo pendente ou falha crítica")
    autor, revisor = (d[k].strip().casefold() for k in ("autor", "revisor"))
    exigir(autor and revisor and autor != revisor, "Solicitar revisão independente")
    telas = {k: imagem(arquivo(base, d["telas"][k])) for k in ("desktop","mobile","acao","A","B","C")}
    exigir(telas["desktop"][0][0] >= 1024 and telas["mobile"][0][0] <= 480, "Conferir larguras")
    exigir(telas["desktop"][0] == telas["acao"][0], "Comparar no mesmo tamanho")
    deltas = {}
    for a, b in (("A","B"),("B","C"),("A","C"),("desktop","acao")):
        delta = diferenca(telas[a][1], telas[b][1])
        exigir(delta > (0 if a == "desktop" else 2), "Revisar semelhança de " + a + " e " + b)
        deltas[a + "-" + b] = delta
    rel = json.loads(arquivo(base, d["relatorio"]).read_text(encoding="utf8"))
    linhas = rel["execucoes"]
    exigir(type(rel["fluxos"]) is int and rel["fluxos"] > 0 and linhas, "Sem fluxos")
    formatos = Counter()
    esperados = {(360,800,"no-preference"), (390,844,"no-preference"),
                 (768,1024,"no-preference"), (1440,900,"no-preference"),
                 (390,844,"reduce"), (1366,620,"no-preference")}
    for linha in linhas:
        exigir(linha["falhas"] == [] and linha["revisar"] == [], "Relatório com falha ou pendência")
        if linha["passosOK"] > 0:
            exigir(linha["telas"], "Falta captura do fluxo")
            for tela in linha["telas"]:
                imagem(arquivo(arquivo(base, d["relatorio"]).parent, tela))
            formatos[(linha["width"], linha["height"], linha["reducedMotion"], linha["nome"])] += 1
    nomes = {chave[-1] for chave in formatos}
    exigir(len(nomes) == rel["fluxos"] and formatos == Counter(
        (*formato, nome) for nome in nomes for formato in esperados
    ), "Fluxos incompletos ou repetidos. Usar nomes únicos e testar movimento reduzido")
    exigir(len(linhas) == 6 * (1 + rel["fluxos"]), "Relatório incompleto")
    url = normalizar(d["url"])
    resultados = {}
    for perfil in PERFIS:
        caminho = arquivo(base, d["lighthouse"][perfil])
        resultados[perfil] = conferir(json.loads(caminho.read_text(encoding="utf8")), perfil, url)
    problemas = [erro for r in resultados.values() for erro in r["pendencias"]]
    if problemas:
        return {"status":"prévia", "pendencias":problemas, "lighthouse":resultados}
    referencias = d["referencias"]
    exigir(isinstance(referencias,list) and len(set(referencias)) >= 2 and all(u.startswith("https://") for u in referencias), "Faltam duas referências")
    total = Decimal(0)
    vistos = set()
    for nome, peso in PESOS.items():
        item = d["notas"][nome]
        nota = item["nota"]
        exigir(type(nota) in (int,float) and 0 <= nota <= 10, "Nota inválida")
        frase = " ".join(item["evidencia"].casefold().split())
        exigir(len(set(frase.split())) >= 6 and frase not in vistos, "Observação insuficiente ou repetida em " + nome)
        vistos.add(frase)
        exigir(item["fonte"] in (set(telas) | {"relatorio","lighthouse"}), "Fonte desconhecida")
        total += Decimal(str(nota)) * peso
    media = total / 100
    return dict(status="aprovado" if media >= Decimal("9.5") else "prévia", nota=float(media), diferencas=deltas, lighthouse=resultados)


def avaliar(dados, base=Path.cwd()):
    try:
        return validar(dados, Path(base).resolve())
    except (KeyError, TypeError, AttributeError, ValueError, OSError, Image.DecompressionBombError) as erro:
        return {"status":"prévia", "pendencia":str(erro)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("arquivo", type=Path)
    parser.add_argument("--medir", action="store_true", help="Executar Lighthouse antes de avaliar")
    args = parser.parse_args()
    entrada = args.arquivo.resolve()
    try:
        dados = json.loads(entrada.read_text(encoding="utf8"))
        if args.medir:
            coleta = medir(dados["url"], entrada.parent)
            if coleta["pendencias"]:
                print(json.dumps(coleta, ensure_ascii=False, indent=2))
                sys.exit(2)
            dados["lighthouse"] = coleta["lighthouse"]
        resultado = avaliar(dados, entrada.parent)
    except (ValueError, KeyError, OSError, TypeError) as erro:
        parser.error(str(erro))
    print(json.dumps(resultado, ensure_ascii=False, indent=2))
    sys.exit(0 if resultado["status"] == "aprovado" else 2)
