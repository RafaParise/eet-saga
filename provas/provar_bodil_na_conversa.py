#!/usr/bin/env python3
"""provar_bodil_na_conversa.py - P286 e P362, numa COPIA com o 2740: por qual condicao uma CONVERSA sabe que a Bodil esta ali, viva e na equipe? (parise-linux, 01/01/2027)

Um morador feito aqui por condicao candidata (CONDICOES), cada um com uma conversa de dois estados: o primeiro so abre se a condicao vale e grava 1 na variavel dele; o outro grava 2. Nenhum texto da cena entra.
Tres partidas com as fichas prontas: 'sexta' (os seis; a Bodil e o Player6, viva e depois morta), 'heroi' (ela e o Player1) e 'sem' (os cinco sem ela).
Uso: ~/.cache/eet-vaga.sh python3 provar_bodil_na_conversa.py COPIA DESTINO [--so-comparar]      ~3 min
Saida 0 = a primeira condicao acerta os quatro momentos (as outras so informam); 1 = errou algum; 2 = sem prova
"""
import argparse
import re
import struct
import sys
import tempfile
from pathlib import Path

EET = Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"
AQUI = Path(__file__).resolve().parent
MOLDE = "beornen.cre"
CONDICOES = {  # a primeira e a que a cena usaria. 236 = o SPECIFIC que o 2740 da so a ela. TriggerOverride e do WeiDU: no motor (trigger.ids) o nome e NextTriggerObject
    "a": "IsValidForPartyDialogue([PC.0.0.0.236])",
    "b": "Exists([PC.0.0.0.236])",
    "c": "OR(6)\r\n" + "\r\n".join(f'NextTriggerObject(Player{i})\r\nGlobal("UVSEIS","LOCALS",6)' for i in range(1, 7)),
}
MOMENTOS = {"sexta": ("viva", "morta"), "heroi": ("viva",), "sem": ("ausente",)}
QUER = {"viva": 1, "morta": 2, "ausente": 2}
FALA = 220543  # um texto que o jogo ja tem


def conversa(condicao, variavel):
    """o .dlg: estado 0 com a condicao, estado 1 com True(); cada um com uma resposta que grava 1 ou 2 e encerra"""
    gatilhos = [condicao + "\r\n", "True()\r\n"]
    acoes = [f'SetGlobal("{variavel}","GLOBAL",{n})\r\n' for n in (1, 2)]
    estados, saidas = 0x34, 0x34 + 2 * 16
    og, oa = saidas + 2 * 32, saidas + 2 * 32 + 2 * 8
    texto = oa + 2 * 8
    b = b"DLG V1.0" + struct.pack("<11I", 2, estados, 2, saidas, og, 2, oa, 0, oa, 2, 0)
    b += b"".join(struct.pack("<4I", FALA, i, 1, i) for i in range(2))
    b += b"".join(struct.pack("<5I8sI", 1 | 4 | 8, FALA, 0xFFFFFFFF, 0, i, b"", 0) for i in range(2))
    frases = [x.encode("latin-1") for x in gatilhos + acoes]
    onde = texto
    for x in frases:
        b += struct.pack("<2I", onde, len(x))
        onde += len(x)
    return b + b"".join(frases)


def morador(molde, nome):
    """a ficha do molde sem roteiro, neutra, com o nome e a conversa dele"""
    b = bytearray(molde)
    b[0x248:0x270], b[0x270] = bytes(40), 128
    b[0x280:0x2A0], b[0x2CC:0x2D4] = nome.encode().ljust(32, b"\0"), nome.encode().ljust(8, b"\0")
    return bytes(b)


def postos(copia):
    pasta = copia / "override"
    molde = next(f for f in pasta.iterdir() if f.name.lower() == MOLDE).read_bytes()
    return {pasta / f"uvbod{k}.{ext}": dado for k, c in CONDICOES.items() for ext, dado in (("cre", morador(molde, f"uvbod{k}")), ("dlg", conversa(c, f"UVBOD{k}".upper())))}


def fases(E, partida):
    """a ordem das coisas numa partida; espera 4 s no comeco porque quem da o SPECIFIC a ela e o roteiro do mundo"""
    out = [(2500, E("EndCutSceneMode()")), (4000, "uvLog('comeca')"),
           (2500, " ".join(E(f'ActionOverride(Player1,CreateCreatureObjectOffset("uvbod{k}",Myself,[{x}.40]))') for k, x in zip(CONDICOES, (-40, 0, 40))))]
    for m in MOMENTOS[partida]:
        if m == "morta":
            out.append((5000, E("ActionOverride(Player6,Kill(Myself))")))
        for k in CONDICOES:
            v = f"UVBOD{k}".upper()
            out += [(500, E(f'SetGlobal("{v}","GLOBAL",0)')), (6000, E(f'ActionOverride("uvbod{k}",StartDialogNoSet(Player1))')), (300, f"uvLog('{m} {k} ' .. uvLe('{v}'))")]
        out.append((1500, f"uvLog('foto {m}.')"))
    return [*out, (400, "uvLog('fim')")]


def julgar(linhas):
    """{partida: linhas UVREF} -> ([texto], saida). 0 na variavel = a conversa nem abriu: nao mediu, e nao e resposta"""
    lido = {(p, *m.groups()[:2]): int(m[3]) for p, x in linhas.items() for z in x if (m := re.fullmatch(r"(\w+) (\w) (\d+)", z))}
    textos, saidas = [], []
    for k, c in CONDICOES.items():
        casos = [(p, m, lido.get((p, m, k), 0), QUER[m]) for p, ms in MOMENTOS.items() for m in ms]
        s = 2 if any(not n for *_, n, _ in casos) else int(any(n != q for *_, n, q in casos))
        textos.append(f"{('CERTA', 'ERRADA', 'SEM PROVA')[s]:9} {' '.join(c.split())[:60]}: " + ", ".join(f"{p}/{m} {('nao abriu', 'achou', 'nao achou')[n]}{'' if n == q else ' (ERRO)'}" for p, m, n, q in casos))
        saidas.append(s)
    return textos, saidas[0]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    o.copia, o.destino = o.copia.resolve(), o.destino.resolve()
    if not o.copia.name.startswith("_prova"):
        ap.error("so em copia _prova-*")
    sys.path[:0] = [str(AQUI), str(EET)]
    import prova_rapida as p
    import provar_monte_da_equipe as pe
    import provar_poderes_dos_seis as s
    from provar_preconceito import FALA as RESPONDE
    if o.so_comparar:
        r = {c: re.findall(r"UVREF (.*)", (o.destino / c / "jogo.log").read_text(errors="replace")) if (o.destino / c / "jogo.log").is_file() else [] for c in MOMENTOS}
    else:
        o.destino.mkdir(parents=True, exist_ok=True)
        seis = [pe.ficha(o.copia, n) for n in s.g.NUM]
        gente = {"sexta": seis, "heroi": [seis[5], *seis[:5]], "sem": seis[:5]}
        with tempfile.TemporaryDirectory(dir=Path.home() / ".cache") as tmp:
            bases = {}
            for c, quem in gente.items():
                bases[c] = Path(tmp) / c / "000000007-Prova"
                bases[c].mkdir(parents=True)
                for f in p.BASE.iterdir():
                    (bases[c] / f.name).write_bytes(s.mm.forte(pe.com_equipe(f.read_bytes(), quem)) if f.name.lower() == "baldur.gam" else f.read_bytes())
            passos = {c: " ".join(f"log:UVREF.foto.{m}[.] foto:{m}" for m in ms) + f" {p.FIM}" for c, ms in MOMENTOS.items()}
            r = p.rodar(o.copia, o.destino, {c: fases(s.E, c) for c in MOMENTOS}, passos, base=bases, juntos=1, extra=RESPONDE, prazo=300,
                        ganchos={"name 'WORLD_DIALOG_CONFIRM'": "uvFala()"}, postos=lambda: postos(o.copia))
        print(*(f"{c}: {z}" for c, x in r.items() for z in x if z.startswith(("ERRO", "nao veio"))), sep="\n")
    textos, saida = julgar(r)
    print(*textos, sep="\n")
    return saida


if __name__ == "__main__":
    sys.exit(main())
