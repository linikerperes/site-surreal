"""Contraprovas da decisão. Gerar apenas dados sintéticos temporários."""
import json
import subprocess
import sys
from tempfile import TemporaryDirectory
from pathlib import Path
from PIL import Image, ImageDraw
from arena import avaliar, PESOS
from medir import LIMITES, METRICAS, PERFIS
from copy import deepcopy


def provar_identidade(dados, base, gravar):
    candidata = deepcopy(dados)
    for item in candidata["notas"].values():
        item["nota"] = 10

    def conferir_cli(caso, exemplo, esperado, codigo, *flags):
        gravar("avaliacao.json", exemplo)
        execucao = subprocess.run(
            [sys.executable, "-B", str(Path(__file__).with_name("arena.py").resolve()),
             str(base / "avaliacao.json"), *flags],
            capture_output=True, text=True, cwd=base,
        )
        resultado = json.loads(execucao.stdout)
        assert (resultado["status"], execucao.returncode) == (esperado, codigo), execucao
        print(f"{caso}: {resultado['status']} (saída {execucao.returncode})")
        return resultado

    controle = conferir_cli("Controle: identidade e demais critérios válidos", candidata, "aprovado", 0)
    assert controle["nota"] == 10
    generica = deepcopy(candidata)
    generica["identidade"].update(
        resultado="reprovado", sinais=[],
        parecer="Celular e desktop trocaram o retrato reconhecível por uma imagem intercambiável.",
        frasePrincipal=dict(texto="Nosso refúgio ganha forma", especifica=False,
                            justificativa="A mesma frase serviria para qualquer projeto do setor."),
    )
    conferir_cli("Proposta genérica, demais notas 10", generica, "reprovado em identidade", 2, "--medir")
    incompleta = deepcopy(candidata)
    incompleta["identidade"]["capturas"]["mobile"]["referencia"] = "ausente.png"
    conferir_cli("Referência móvel ausente", incompleta, "identidade pendente", 2, "--medir")
    baixa = deepcopy(candidata)
    for item in baixa["notas"].values():
        item["nota"] = 9.49
    previa = conferir_cli("Identidade aprovada, média 9,49", baixa, "prévia", 2)
    assert previa["nota"] == 9.49
    assert avaliar({**candidata, "fluxoTestado": False}, base)["status"] == "prévia"
    legado = {k: v for k, v in candidata.items() if k != "identidade"}
    assert avaliar(legado, base)["status"] == "identidade pendente"
    identidade = candidata["identidade"]
    for troca in (
        dict(sinais=identidade["sinais"][:1]),
        dict(sinais=identidade["sinais"][:1] * 2),
        dict(parecer=" "),
        dict(referencia=dict(tipo="referencia_setor", origem="https://outra.invalid/")),
        dict(semAnimacao=False),
    ):
        exemplo = {**candidata, "identidade": {**identidade, **troca}}
        assert avaliar(exemplo, base)["status"] == "identidade pendente"
    frase_generica = {**identidade["frasePrincipal"], "especifica": False}
    exemplo = {**candidata, "identidade": {**identidade, "frasePrincipal": frase_generica}}
    assert avaliar(exemplo, base)["status"] == "reprovado em identidade"
    nova = {**identidade, "contexto": "novo_sem_versao_anterior",
            "referencia": dict(tipo="referencia_setor", origem="https://setor.invalid/")}
    assert avaliar({**candidata, "identidade": nova}, base)["status"] == "aprovado"
    print("Controles adicionais: fluxo crítico, avaliação legada, sinais, parecer, base do redesign, movimento, frase e projeto novo passaram")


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
    capturas = {}
    for perfil, tamanho in (("mobile", (390, 844)), ("desktop", (1440, 900))):
        capturas[perfil] = {}
        for lado in ("referencia", "proposta"):
            nome = f"identidade-{perfil}-{lado}.png"
            Image.new("RGB", tamanho, "white").save(base / nome)
            capturas[perfil][lado] = nome
    dados["identidade"] = dict(
        contexto="redesign", referencia=dict(tipo="site_atual", origem="https://atual.invalid/"),
        primeiraTela=True, nomeLogoCobertos=True, semAnimacao=True, capturas=capturas,
        parecer="Parecer simulado: a proposta preserva no celular e desktop os sinais da versão atual.",
        frasePrincipal=dict(texto="Restauramos o relógio da Estação Norte.", especifica=True,
                            justificativa="Nomeia o próprio trabalho documentado."),
        sinais=[dict(observacao="Retrato dos fundadores no topo.", justificativa="Mostra as pessoas da oficina."),
                dict(observacao="Inscrição de restauro no mostrador.", justificativa="Identifica a obra da oficina.")],
        resultado="aprovado",
    )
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
    provar_identidade(dados, base, gravar)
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
    assert avaliar({**dados, "revisor": "CRIADOR"}, base)["status"] == "identidade pendente"
    for alteracao in [dict(falhasCriticas=["erro"]), dict(fluxoTestado=False),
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
