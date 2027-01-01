#!/usr/bin/env python3
"""dificuldade_bg1.py - leva ao EET a dificuldade que o Rafael usa no BG:EE modificado (22/12/2026).

  python3 ferramentas/dificuldade_bg1.py [BALDUR_LUA] [--aplicar | --desfazer]      sem opcao: so mostra
Padrao: ~/.local/share/Baldur's Gate - Enhanced Edition Trilogy/Baldur.lua. ATENCAO: TODAS as copias do EET (a principal e a
EET-saga) usam esse mesmo arquivo. Jogo aberto com esse arquivo = recusa, porque ele o regrava ao sair.
Guarda o original em Baldur.lua.antes-dificuldade. Idempotente. Saida 0 = certo; 1 = ha o que mudar (simulacao); 2 = recusado.
"""
import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

PADRAO = Path.home() / ".local/share/Baldur's Gate - Enhanced Edition Trilogy/Baldur.lua"
CHAVES = {"Difficulty Level": "5", "Maximum HP": "1", "Suppress Extra Difficulty Damage": "0",
          "No Difficulty Based XP Bonus": "1", "Nightmare Bonus XP": "1", "Nightmare Bonus Gold": "0"}
LINHA = "SetPrivateProfileString('Game Options','{}','{}')"


def ajustar(texto):
    """(texto novo, [(chave, antes ou None, depois)])."""
    mudou = []
    for chave, valor in CHAVES.items():
        rx = re.compile(r"^SetPrivateProfileString\('Game Options','" + re.escape(chave) + r"','([^']*)'\)", re.M)
        achado = rx.search(texto)
        if achado and achado.group(1) == valor:
            continue
        mudou.append((chave, achado.group(1) if achado else None, valor))
        nova = LINHA.format(chave, valor)
        if achado:
            texto = rx.sub(lambda _m: nova, texto)
        else:
            texto = texto + ("" if not texto or texto.endswith("\n") else "\n") + nova + "\n"
    return texto, mudou


def perfis_abertos(proc=Path("/proc")):
    """o Baldur.lua de cada jogo aberto; None = jogo cujo perfil nao deu para ler"""
    # o nome do processo no Linux tem no maximo 15 letras; BaldursGateII tem 13
    out = []
    for pid in subprocess.run(["pgrep", "-x", "BaldursGateII"], capture_output=True, text=True).stdout.split():
        try:
            amb = dict(x.split("=", 1) for x in (proc / pid / "environ").read_bytes().decode("utf-8", "surrogateescape").split("\0") if "=" in x)
        except FileNotFoundError:  # fechou agora
            continue
        except OSError:
            amb = {}
        dados = amb.get("XDG_DATA_HOME") or (amb["HOME"] + "/.local/share" if amb.get("HOME") else None)
        out.append(Path(dados) / PADRAO.parent.name / PADRAO.name if dados else None)
    return out


def jogo_aberto(arq=PADRAO):
    """ha jogo aberto que regravaria ESTE arquivo? As provas abrem com pasta pessoal propria e nao contam (01/01/2027); na duvida, sim"""
    return any(p is None or p.resolve() == Path(arq).resolve() for p in perfis_abertos())


def main(argv=None, aberto=jogo_aberto):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("arquivo", nargs="?", default=str(PADRAO))
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--aplicar", action="store_true")
    g.add_argument("--desfazer", action="store_true")
    a = ap.parse_args(argv)
    arq = Path(a.arquivo).expanduser()
    copia = arq.with_name(arq.name + ".antes-dificuldade")
    if not arq.is_file():
        print(f"{arq}: nao existe (abra o jogo uma vez)")
        return 2
    if (a.aplicar or a.desfazer) and aberto(arq):
        print("O jogo esta aberto e regravaria o arquivo ao sair. Feche antes.")
        return 2
    if a.desfazer:
        if not copia.is_file():
            print("nada a desfazer")
            return 0
        shutil.move(copia, arq)
        print(f"devolvido: {arq}")
        return 0
    novo, mudou = ajustar(arq.read_text(encoding="utf-8", errors="surrogateescape"))
    for chave, antes, depois in mudou:
        print(f"  {chave}: {antes if antes is not None else '(ausente)'} -> {depois}")
    if not mudou:
        print("nada a fazer")
        return 0
    if not a.aplicar:
        print("simulacao; use --aplicar")
        return 1
    if not copia.exists():
        shutil.copy2(arq, copia)
    arq.write_text(novo, encoding="utf-8", errors="surrogateescape")
    print(f"gravado: {arq}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
