"""Atualizar somente os arquivos conhecidos da V4, preservando alterações locais."""
import hashlib
import shutil
import tempfile
from pathlib import Path
from contextlib import ExitStack

RAIZ = Path(__file__).resolve().parent
FONTE = RAIZ / "skills/site-surreal"
if not FONTE.exists():
    FONTE = RAIZ / ".agents/skills/site-surreal"
ANTERIOR = {
    "SKILL.md": "f0a8c262097b5b98c026c1518cc1dc4016052cf9986f68f0573a8a800f3f80da",
    "arena.py": "783f2f7a13b257afa30e5755de123e38e20cee854658165196bf3708665717f9",
    "protocolo.md": "c1c59ee9a5a753d9dcc9d769fb5ddd452c744c6f1abf7d827d6fda6a9eb25514",
    "prova-arena.py": "ed29c25c1bac2b4f99b2625c2f58db50ca862a2bfa7321b7cda7d71e84c0908c",
}
CLAUDE = b"disable-model-invocation: true\n"


def atualizar(base):
    pendentes = []
    for app in (".agents", ".claude", ".gemini"):
        pasta = base / app / "skills/site-surreal"
        if not pasta.is_dir():
            print("Instalação ausente, ignorada", pasta)
            continue
        for nome in [*ANTERIOR, "medir.py"]:
            destino = pasta / nome
            novo = (FONTE / nome).read_bytes()
            if app == ".claude" and nome == "SKILL.md":
                novo = novo.replace(b"name: site-surreal\n", b"name: site-surreal\n" + CLAUDE, 1)
            if destino.is_symlink():
                raise SystemExit(f"Link preservado: {destino}")
            original = destino.read_bytes() if destino.exists() else None
            if original == novo:
                continue
            if original is not None:
                conferir = original.replace(CLAUDE, b"") if app == ".claude" and nome == "SKILL.md" else original
                if hashlib.sha256(conferir).hexdigest() != ANTERIOR.get(nome):
                    raise SystemExit(f"Alteração local preservada: {destino}")
            pendentes.append((destino, novo, original))
    with ExitStack() as pilha:
        arquivos = []
        for destino, novo, original in pendentes:
            tmp = Path(pilha.enter_context(tempfile.TemporaryDirectory(dir=destino.parent)))
            (tmp/"novo").write_bytes(novo)
            if original is not None:
                shutil.copy2(destino, tmp/"anterior")
            arquivos.append((destino,tmp))
        feitos = []
        try:
            for destino,tmp in arquivos:
                (tmp/"novo").replace(destino)
                feitos.append((destino,tmp))
        except OSError:
            for destino,tmp in reversed(feitos):
                if (tmp/"anterior").exists():
                    (tmp/"anterior").replace(destino)
                else:
                    destino.unlink()
            raise
    print("Arquivos atualizados:", len(pendentes))


if __name__ == "__main__":
    atualizar(Path.home())
