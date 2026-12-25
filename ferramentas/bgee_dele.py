#!/usr/bin/env python3
"""bgee_dele.py - P43: o BG:EE modificado do Rafael (2.6.6, do Windows) rodando no Linux pelo motor nativo 2.7, sem Proton (24/12/2026).

A pasta dele e SO LIDA. Monta ~/Jogos/BGEE-dele com atalhos para cada arquivo dela e troca o que o motor 2.7 nao aceita da 2.6: a interface
(ui.menu e .lua), os shaders e a fonte, que vem do BG:EE 2.7 nativo. Os mods de interface dele (M_*.lua) ficam de fora; regras, itens, magias e textos valem.
Os saves dele sao COPIADOS para o lugar em que o Linux procura; os originais nao se tocam, e save que ja esta la nunca e trocado.

Uso: python3 ferramentas/bgee_dele.py [--aplicar | --desfazer] [--origem PASTA] [--motor ~/Jogos/EET/bgee]
--desfazer tira a pasta de atalhos e o atalho do menu; os saves copiados ficam. Os atalhos apontam para a pasta do projeto (NVMe desde 24/12/2026).
"""
import argparse
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from origem_override import Jogo  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
NOME = "Baldur's Gate - Enhanced Edition"
ORIGEM = RAIZ / "Baldur's Gate Enhanced Edition"
DESTINO = Path.home() / "Jogos/BGEE-dele"
SAVES_DE, SAVES_PARA = Path.home() / "Jogos/_saves-do-windows" / NOME, Path.home() / ".local/share" / NOME
ATALHO = Path.home() / ".local/share/applications/jogar-bgee-dele.desktop"
INTERFACE = {0x408: "menu", 0x409: "lua", 0x40A: "ttf"}
TROCADOS = {".menu", ".lua", ".glsl", ".ttf"}
MARCA = ".feito-por-bgee_dele"


def ligar(origem, destino, motor):
    """monta `destino` (vazio) com atalhos; devolve quantos arquivos vieram do motor 2.7"""
    (destino / "override").mkdir(parents=True)
    (destino / MARCA).touch()
    for x in origem.iterdir():
        if x.name.lower() in ("override", "baldursgate", "baldursgateii") or x.suffix.lower() in (".exe", ".dll"):
            continue
        (destino / x.name).symlink_to(x)
        if x.is_dir() and x.name.lower() in ("data", "sod-dlc") and x.name != x.name.upper():  # o chitin.key dele pede em maiusculas
            alto = destino / x.name.upper()
            alto.mkdir()
            for b in x.iterdir():
                (alto / b.name.upper()).symlink_to(b)
    for x in (origem / "override").iterdir():
        if x.suffix.lower() not in TROCADOS:
            (destino / "override" / x.name).symlink_to(x)
    jogo, n = Jogo(motor), 0
    for nome, tipo in jogo.recursos:
        if tipo in INTERFACE:
            (destino / "override" / f"{nome}.{INTERFACE[tipo]}").write_bytes(jogo.conteudo(nome, tipo))
            n += 1
    shutil.copy2(motor / "BaldursGate", destino / "BaldursGate")
    (destino / "BaldursGateII").symlink_to("BaldursGate")  # nome que as nossas ferramentas chamam
    return n


def copiar_saves(de, para):
    """copia o que falta; nunca troca o que ja existe. Devolve quantos arquivos copiou."""
    n = 0
    for x in de.rglob("*"):
        alvo = para / ("Baldur.lua" if x.relative_to(de).as_posix().lower() == "baldur.lua" else x.relative_to(de))  # o Linux diferencia maiuscula
        if x.is_file() and not alvo.exists():
            alvo.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(x, alvo)
            n += 1
    return n


def tirar(destino):
    if destino.exists():
        if not (destino / MARCA).exists():
            raise SystemExit(f"NAO da: {destino} nao foi feita por este programa")
        shutil.rmtree(destino)  # os atalhos saem; o que eles apontam fica


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--aplicar", action="store_true")
    ap.add_argument("--desfazer", action="store_true")
    ap.add_argument("--origem", type=Path, default=ORIGEM)
    ap.add_argument("--motor", type=Path, default=Path.home() / "Jogos/EET/bgee")
    a = ap.parse_args(argv)
    if a.desfazer:
        tirar(DESTINO)
        ATALHO.unlink(missing_ok=True)
        print("atalhos tirados; os saves copiados ficaram em", SAVES_PARA)
        return 0
    for x in (a.origem / "chitin.key", a.motor / "BaldursGate"):
        if not x.is_file():
            print(f"NAO da: falta {x}")
            return 2
    if not a.aplicar:
        print(f"SIMULACAO: atalhos de {a.origem} em {DESTINO}, interface de {a.motor}, saves de {SAVES_DE} para {SAVES_PARA} (use --aplicar)")
        return 0
    tirar(DESTINO)
    n = ligar(a.origem, DESTINO, a.motor)
    s = copiar_saves(SAVES_DE, SAVES_PARA) if SAVES_DE.is_dir() else 0
    ATALHO.write_text(f"""[Desktop Entry]
Type=Application
Name=Baldur's Gate EE (a versão modificada do Rafael)
Comment=Motor nativo de Linux; a pasta original só é lida
Exec=/usr/bin/python3 "{RAIZ}/ferramentas/crash_eet.py" jogar "{DESTINO}"
Icon=steam_icon_228280
Terminal=false
Categories=Game;
""", encoding="utf-8")
    print(f"pronto: {DESTINO}, {n} arquivos da interface 2.7, {s} arquivos de save copiados, atalho no menu")
    return 0


if __name__ == "__main__":
    sys.exit(main())
