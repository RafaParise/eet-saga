"""luth_na_copia.py - tira uma copia instantanea do jogo pronto e poe nela o univo_vidente com o WeiDU de verdade (P287; pc-linux, 28/12/2026)

Os testes instalam num jogo minimo (univo_vidente/instalar.py); aqui e o jogo inteiro, com o mesmo tp2, para as provas em partida (nucleo_na_final.py).
A origem so e lida. A copia tem de se chamar _prova-* e nao pode existir. Desfazer: apagar a copia.
Uso: python3 luth_na_copia.py ORIGEM COPIA [--aplicar]      sem --aplicar so diz o que faria
     python3 luth_na_copia.py --refazer COPIA [--aplicar]   troca o univo_vidente que a copia ja tem pelo de agora (desinstala e instala), sem gastar disco com outra; nenhuma prova pode estar correndo nela
Saida 0 = instalado sem aviso; 1 = o WeiDU avisou ou falhou; 2 = nao comecou
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI / "univo_vidente"))
import instalar  # noqa: E402

TP2 = "univo_vidente/univo_vidente.tp2"
LIVROS = Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas/livros_da_saga.py"


def recusa(origem, copia):
    if not (origem / "WeiDU.log").is_file() or not (origem / "override").is_dir():
        return f"{origem} nao e um jogo montado"
    if any(l.lower().startswith("~univo_vidente/") for l in (origem / "WeiDU.log").read_text("utf-8", "replace").splitlines()):
        return "a origem ja tem o univo_vidente"
    if not copia.name.startswith("_prova-"):
        return "a copia tem de se chamar _prova-*"
    if copia.exists():
        return f"{copia} ja existe"
    return ""


def recusa_refazer(copia):
    if not copia.resolve().name.startswith("_prova-"):
        return "so em copia _prova-*"
    log = copia / "WeiDU.log"
    mods = [l for l in log.read_text("utf-8", "replace").splitlines() if l.startswith("~")] if log.is_file() else []
    if not mods or not mods[-1].lower().startswith("~univo_vidente/"):  # com outro mod por cima o WeiDU o tiraria e poria de novo
        return "o ultimo mod da copia nao e o univo_vidente"
    return ""


def deu_certo(saida, log):
    limpo = "SUCCESSFULLY INSTALLED" in saida and not any(x in saida for x in ("WARNING", "ERROR", "Parse_error"))
    return limpo and any(l.lower().startswith(f"~{TP2}~ #0 #0") for l in log.splitlines())


def por_o_mod(copia):
    shutil.copytree(instalar.AQUI, copia / "univo_vidente", ignore=shutil.ignore_patterns("*.py", "__pycache__", ".*"))
    for n in instalar.FORA:
        shutil.copy(AQUI / n, copia / "univo_vidente/lib")
    (copia / TP2).write_text(instalar.TP2.format(n=""), encoding="utf-8")


def grafia(copia, opcao):
    subprocess.run([sys.executable, str(AQUI / "grafia_override.py"), str(copia), opcao], check=True, stdin=subprocess.DEVNULL)


def weidu(copia, *opcoes):
    r = subprocess.run(["./weidu", TP2, "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view", *opcoes],
                       cwd=copia, stdin=subprocess.DEVNULL, capture_output=True, text=True, errors="replace")
    return r.stdout + r.stderr


def livros(copia):
    """as paginas que o mod acaba de por entram no livro do jogo certo: a tabela e do 1760, de antes delas (30/12/2026: 16 paginas no livro errado na _prova-luth7). True = certa"""
    posta = next((x for x in (copia / "override").iterdir() if x.name.lower() == "m_uvlivd.lua"), None)
    if not posta:
        print("AVISO: sem a tabela dos livros (componente 1760 fora): nada a refazer")
        return True

    def roda(*opcoes):
        return subprocess.run([sys.executable, str(LIVROS), str(copia), *opcoes], stdin=subprocess.DEVNULL, capture_output=True, text=True)
    if roda("--conferir").returncode == 0:
        return True
    with tempfile.TemporaryDirectory(dir=Path.home() / ".cache") as tmp:
        if roda("--montar", tmp).returncode == 0:
            shutil.copyfile(Path(tmp) / "m_uvlivd.lua", posta)
    r = roda("--conferir")
    print("livros da saga: tabela refeita" if r.returncode == 0 else "REPROVADO: livros da saga: " + r.stdout[-400:])
    return r.returncode == 0


def instalar_na(copia):
    """com o override na grafia do WeiDU; ao sair, na do motor, e com a tabela dos livros refeita. 0 = sem aviso"""
    por_o_mod(copia)
    saida = weidu(copia, "--force-install", "0")
    (copia / "univo_vidente/instalacao.log").write_text(saida, encoding="utf-8")
    grafia(copia, "--aplicar")
    certo = deu_certo(saida, (copia / "WeiDU.log").read_text("utf-8", "replace"))
    print("\n".join([l for l in saida.splitlines() if "WARN" in l or "ERROR" in l or "INSTALLED" in l][:12]))
    print("INSTALADO" if certo else f"REPROVADO: ver {copia}/univo_vidente/instalacao.log")
    return 0 if certo and livros(copia) else 1


def refazer(copia, aplicar):
    if r := recusa_refazer(copia):
        print("PAROU:", r)
        return 2
    print(f"{'troca' if aplicar else 'trocaria'} o univo_vidente de {copia}", flush=True)
    if not aplicar:
        return 0
    grafia(copia, "--desfazer")
    saida = weidu(copia, "--force-uninstall", "0")
    if not recusa_refazer(copia):  # ainda esta no WeiDU.log
        print("REPROVADO: o WeiDU nao tirou o de antes\n" + saida[-800:])
        grafia(copia, "--aplicar")
        return 1
    shutil.rmtree(copia / "univo_vidente")
    return instalar_na(copia)


def main(argv):
    pos = [a for a in argv if not a.startswith("--")]
    if "--refazer" in argv and len(pos) == 1:
        return refazer(Path(pos[0]).absolute(), "--aplicar" in argv)
    if len(pos) != 2 or "--refazer" in argv:
        print(__doc__)
        return 2
    origem, copia = Path(pos[0]).resolve(), Path(pos[1]).absolute()
    if r := recusa(origem, copia):
        print("PAROU:", r)
        return 2
    print(f"{'copia' if '--aplicar' in argv else 'copiaria'} {origem} para {copia} e instala {TP2}", flush=True)
    if "--aplicar" not in argv:
        return 0
    subprocess.run(["cp", "-a", "--reflink=always", str(origem), str(copia)], check=True)
    grafia(copia, "--desfazer")
    return instalar_na(copia)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
