"""luth_na_copia.py - tira uma copia instantanea do jogo pronto e poe nela o univo_vidente com o WeiDU de verdade (P287; pc-linux, 28/12/2026)

Os testes instalam num jogo minimo (univo_vidente/instalar.py); aqui e o jogo inteiro, com o mesmo tp2, para as provas em partida (nucleo_na_final.py).
A origem so e lida. A copia tem de se chamar _prova-* e nao pode existir. Desfazer: apagar a copia.
Uso: python3 luth_na_copia.py ORIGEM COPIA [--aplicar]      sem --aplicar so diz o que faria
Saida 0 = instalado sem aviso; 1 = o WeiDU avisou ou falhou; 2 = nao comecou
"""
import shutil
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI / "univo_vidente"))
import instalar  # noqa: E402

TP2 = "univo_vidente/univo_vidente.tp2"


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


def main(argv):
    pos = [a for a in argv if not a.startswith("--")]
    if len(pos) != 2:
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
    por_o_mod(copia)
    grafia(copia, "--desfazer")
    r = subprocess.run(["./weidu", TP2, "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view", "--force-install", "0"],
                       cwd=copia, stdin=subprocess.DEVNULL, capture_output=True, text=True, errors="replace")
    saida = r.stdout + r.stderr
    (copia / "univo_vidente/instalacao.log").write_text(saida, encoding="utf-8")
    grafia(copia, "--aplicar")
    certo = deu_certo(saida, (copia / "WeiDU.log").read_text("utf-8", "replace"))
    print("\n".join([l for l in saida.splitlines() if "WARN" in l or "ERROR" in l or "INSTALLED" in l][:12]))
    print("INSTALADO" if certo else f"REPROVADO: ver {copia}/univo_vidente/instalacao.log")
    return 0 if certo else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
