"""Contraprovas da decisão. Gerar apenas dados sintéticos temporários."""
import json
from tempfile import TemporaryDirectory
from pathlib import Path
from PIL import Image, ImageDraw
from arena import avaliar, PESOS


def ensaio(base):
    dados = dict(autor="criador", revisor="auditor", fluxoTestado=True, falhasCriticas=[],
                 referencias=["https://a.invalid", "https://b.invalid"], telas={},
                 relatorio="relatorio.json", lighthouse="lh.json", notas={})
    for indice, nome in enumerate(["A","B","C","desktop","mobile","acao"]):
        largura = 390 if nome == "mobile" else 1080
        foto = Image.new("RGB", (largura, 350), "black")
        ImageDraw.Draw(foto).rectangle((0,0,100 + indice*50,350), fill="white")
        dados["telas"][nome] = nome + ".png"
        foto.save(base / dados["telas"][nome])
    for chave in PESOS:
        dados["notas"][chave] = dict(nota=9.5, fonte="desktop", evidencia="Observação sintética usada no teste de " + chave)
    linhas = [dict(width=w, passosOK=p, falhas=[], revisar=[], telas=["acao.png"]) for w in [360,390,768,1440,390,1366] for p in [0,1]]
    (base/"relatorio.json").write_text(json.dumps(dict(fluxos=1,execucoes=linhas)))
    (base/"lh.json").write_text(json.dumps(dict(categories=dict(performance=dict(score=.86),accessibility=dict(score=.96)))))
    assert avaliar(dados,base)["status"] == "aprovado"
    for alteracao in [dict(revisor="CRIADOR"), dict(falhasCriticas=["erro"]), dict(fluxoTestado=False),
                      dict(telas={**dados["telas"],"A":"B.png"}), dict(lighthouse="ausente"),
                      dict(relatorio="../teste"), dict(referencias=[])]:
        assert avaliar({**dados, **alteracao},base)["status"] == "prévia"
    item = dados["notas"]["direcao"]
    item["nota"] = 9.49
    assert avaliar(dados,base)["status"] == "prévia"
    item["nota"] = 10
    anterior = item["evidencia"]
    for ruim in ["x", "", dados["notas"]["mobile"]["evidencia"]]:
        item["evidencia"] = ruim
        assert "nota" not in avaliar(dados,base)
    item["evidencia"] = anterior
    (base/"relatorio.json").write_text(json.dumps(dict(fluxos=1,execucoes=linhas[:-1])))
    assert avaliar(dados,base)["status"] == "prévia"
    print("13 cenários sintéticos verificados")


with TemporaryDirectory() as pasta:
    ensaio(Path(pasta))
