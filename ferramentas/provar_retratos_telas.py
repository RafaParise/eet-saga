#!/usr/bin/env python3
"""provar_retratos_telas.py - P419, numa COPIA: foto de cada tela que mostra o retrato dos seis, com eles na equipe (univo-core, 01/01/2027)

Uma partida com as seis fichas prontas da copia (characters/*.chr): barra, inventario, ficha, conversa, quem sai da equipe, salvar, carregar e importar equipe.
  depois   os retratos e o ui.menu que o retratos_da_equipe.py --ligar poria (so durante a prova; a copia volta como estava)
  antes    a copia como esta
A tela de importar e aberta pela prova com os nomes dos seis: o jogo so a abre ao trazer uma equipe de outra campanha.
Uso: python3 provar_retratos_telas.py COPIA DESTINO [--casos antes,depois]     (~2 min cada; usar o eet-vaga.sh)
Saida 0 = todas as fotos sairam (OLHAR: quem diz se o rosto esta certo e o olho); 2 = faltou foto
"""
import argparse
import struct
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prova_rapida as p  # noqa: E402
import provar_monte_da_equipe as m  # noqa: E402
import retratos_da_equipe as r  # noqa: E402

E = p.r.eval_
FOTOS = ("barra", "inventario", "ficha", "conversa", "quem-sai", "salvar", "carregar", "importar")
MORADOR = "uvretr"  # fala com a equipe, com o retrato de um dos seis
IMPORTA = "partyImport = {character = {" + ", ".join(f"{{name = '{n}', portrait = '{n}S'}}" for n in r.ROSTOS) + "}} Infinity_PushMenu('IMPORTPARTY')"


def conversa(fala=220543):
    """um .dlg de uma fala so, com uma resposta que encerra (a mesma da provar_tamanho_retrato.py do univo-core)"""
    se, texto = b"True()\r\n", 0x34 + 16 + 32 + 8
    b = b"DLG V1.0" + struct.pack("<11I", 1, 0x34, 1, 0x44, 0x64, 1, texto, 0, texto, 0, 0)
    return b + struct.pack("<4I", fala, 0, 1, 0) + struct.pack("<5I8sI", 9, fala, 0xFFFFFFFF, 0, 0, b"", 0) + struct.pack("<2I", texto, len(se)) + se


def morador(molde, retrato):
    b = bytearray(molde)
    b[0x34:0x3C], b[0x248:0x270], b[0x270] = retrato.encode().ljust(8, b"\0"), bytes(40), 128
    b[0x280:0x2A0], b[0x2CC:0x2D4] = MORADOR.encode().ljust(32, b"\0"), MORADOR.encode().ljust(8, b"\0")
    return bytes(b)


def fases():
    """[(ms DEPOIS, Lua)]; o relogio mora na barra do jogo e para nas telas cheias, que se abrem por clique. A de equipe cheia vem por ultimo: ela nao fecha com Escape"""
    return [(2000, "game:SelectAll()"), (4000, E("SaveGame(1)")), (9000, "uvLog('mundo.')"),
            (1500, E(f'ActionOverride(Player1,CreateCreatureObjectOffset("{MORADOR}",Myself,[40.30]))')), (6000, E(f'ActionOverride("{MORADOR}",StartDialogNoSet(Player1))') + " uvLog('conversa.')"),
            (3000, "C:CreateCreature('minsc4')"), (5000, E('ActionOverride("MINSC",ClearActions(Myself))') + " " + E('ActionOverride("MINSC",JoinParty())')), (500, "uvLog('cheia.')")]


PASSOS = ("log:UVREF.mundo[.] foto:barra tecla:i espera:2.5 foto:inventario tecla:i espera:1.5 tecla:r espera:2.5 foto:ficha tecla:r espera:1.5 log:UVREF.conversa[.] espera:3 foto:conversa tecla:1 espera:2 "
          "log:UVREF.cheia[.] espera:3 foto:quem-sai")
MENUS = ("log:UVREF.mundo[.] tecla:Escape espera:2 foto:menu clique:ESC_MENU/SAVE_GAME_BUTTON espera:3 foto:salvar tecla:Escape espera:2 tecla:Escape espera:2 tecla:Escape espera:2 "
         "clique:ESC_MENU/LOAD_GAME_BUTTON espera:2 foto:pergunta clique:642,393 espera:5 foto:carregar-1 aponta:642,393 espera:1 clique:642,393 espera:5 foto:carregar")


def postos(copia, caso):
    """{arquivo: bytes} so durante a prova"""
    nomes = {x.name.lower(): x for x in (copia / "override").iterdir()}
    out = {copia / "override" / f"{MORADOR}.cre": morador(m.Leitor(copia).ler("beornen", "cre"), "BERSES"), copia / "override" / f"{MORADOR}.dlg": conversa()}
    if caso == "depois":
        out[nomes["ui.menu"]] = r.telas(nomes["ui.menu"].read_bytes())
        ims = {n: r.abrir(n, r.ORIGINAIS) for n in r.ROSTOS}
        out.update({nomes[f"{n}{t}.bmp".lower()]: r.bmp(r.desenhar(im, r.ROSTOS[n], t)) for n, im in ims.items() for t in r.TAMANHOS})
    return out


def gente(copia):
    """[(nome na tela, CRE)] com o S no campo pequeno, como o --ligar deixa"""
    out = []
    for n in m.DELES:
        nome, cre = m.ficha(copia, n)
        b = bytearray(cre)
        b[0x34:0x3C] = (bytes(b[0x3C:0x44]).rstrip(b"\0")[:-1] + b"S").ljust(8, b"\0")
        out.append((nome, bytes(b)))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--casos", default="depois")
    a = ap.parse_args(argv)
    falta = []
    with tempfile.TemporaryDirectory(dir=Path.home() / ".cache") as t:
        base = Path(t) / "000000007-Prova"
        base.mkdir()
        for f in p.BASE.iterdir():
            b = f.read_bytes()
            (base / f.name).write_bytes(m.com_equipe(b, gente(a.copia)) if f.name.lower() == "baldur.gam" else b)
        for c in a.casos.split(","):
            partes = {c: (PASSOS, fases()), c + "-menus": (MENUS, fases()[:2] + [(500, "uvLog('mundo.')")]),
                      c + "-importar": ("log:UVREF.mundo[.] espera:3 foto:importar", [(4000, IMPORTA + " uvLog('mundo.')")])}
            x = p.rodar(a.copia, a.destino, {n: f for n, (_, f) in partes.items()}, {n: z for n, (z, _) in partes.items()}, base=base, juntos=1, postos=lambda: postos(a.copia, c))
            for n, linhas in x.items():
                print(n, *linhas, sep="\n   ")
            tem = {f.stem for d in partes for f in (a.destino / d).glob("*.png")}
            falta += [f"{c}/{n}" for n in FOTOS if n not in tem]
    print("SEM PROVA, falta foto: " + ", ".join(falta) if falta else "todas as fotos sairam: olhar cada uma")
    return 2 if falta else 0


if __name__ == "__main__":
    sys.exit(main())
