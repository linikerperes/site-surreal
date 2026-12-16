"""Contraprovas da decisão. Gerar apenas dados sintéticos temporários."""
import json
from tempfile import TemporaryDirectory
from pathlib import Path
from PIL import Image, ImageDraw
from arena import avaliar, PESOS
from medir import LIMITES, METRICAS, PERFIS
from copy import deepcopy


def ensaio(base):
    dados = dict(autor="criador", revisor="auditor", fluxoTestado=True, falhasCriticas=[],
                 referencias=["https://a.invalid", "https://b.invalid"], telas={},
                 relatorio="relatorio.json", url="http://localhost:4173/", lighthouse={k:k+".json" for k in PERFIS}, notas={})
    for indice, nome in enumerate(["A","B","C","desktop","mobile","acao"]):
        largura = 390 if nome == "mobile" else 1080
        foto = Image.new("RGB", (largura, 350), "black")
        ImageDraw.Draw(foto).rectangle((0,0,100 + indice*50,350), fill="white")
        dados["telas"][nome] = nome + ".png"
        foto.save(base / dados["telas"][nome])
    for chave in PESOS:
        dados["notas"][chave] = dict(nota=9.5, fonte="desktop", evidencia="Observação sintética usada no teste de " + chave)
    formatos = [(360,800),(390,844),(768,1024),(1440,900),(390,844),(1366,620)]
    linhas = [dict(width=w, height=h, reducedMotion="reduce" if i==4 else "no-preference",
                   nome="compra" if p else "inspeção", passosOK=p, falhas=[], revisar=[], telas=["acao.png"])
              for i,(w,h) in enumerate(formatos) for p in [0,1]]
    def gravar(nome, valor):
        (base/nome).write_text(json.dumps(valor), encoding="utf8")
    gravar("relatorio.json", dict(fluxos=1,execucoes=linhas))
    for perfil in PERFIS:
        lh = dict(lighthouseVersion="teste", fetchTime="simulado", requestedUrl=dados["url"],
                  finalDisplayedUrl=dados["url"], configSettings=dict(formFactor=perfil),
                  categories={k:dict(score=v/100) for k,v in LIMITES.items()},
                  audits={k:dict(numericValue=1) for k in METRICAS.values()})
        gravar(perfil+".json",lh)
    assert avaliar(dados,base)["status"] == "aprovado"
    maximo = deepcopy(dados)
    for item in maximo["notas"].values():
        item["nota"] = 10
    for perfil in PERFIS:
        nome = perfil+".json"
        original = json.loads((base/nome).read_text())
        for categoria, corte in LIMITES.items():
            for valor in (0, (corte-1)/100, None, True, 1.01):
                ruim = deepcopy(original)
                ruim["categories"][categoria]["score"] = valor
                gravar(nome, ruim)
                assert avaliar(maximo,base)["status"] == "prévia"
        for alteracao in [dict(audits={}),dict(runtimeError={"code":"erro"}),
                          dict(configSettings={"formFactor":"outro"}),dict(requestedUrl="http://localhost:9999/")]:
            gravar(nome, {**original, **alteracao})
            assert avaliar(maximo,base)["status"] == "prévia"
        gravar(nome, original)
    repetidas = deepcopy(linhas)
    repetidas[8:10] = linhas[2:4]
    gravar("relatorio.json",dict(fluxos=1,execucoes=repetidas))
    assert avaliar(maximo,base)["status"] == "prévia"
    gravar("relatorio.json",dict(fluxos=1,execucoes=linhas))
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
    print("Contraprovas editoriais, 48 casos Lighthouse e duplicação de 390 px passaram")


with TemporaryDirectory() as pasta:
    ensaio(Path(pasta))
