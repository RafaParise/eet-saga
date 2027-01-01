#!/usr/bin/env python3
"""conferir_some_da_arena.py - antes de gastar horas de luta: o inimigo da prova tem roteiro que o tira da luta sozinho? So le a copia (01/01/2027)

Tres defeitos da prova vieram daqui: o Angelo se apagava ao nascer, a Sherincal esperava conversa, o Malavon se desligava. Cada um custou uma fila inteira em TEMPO.
Mostra, por luta, cada bloco de roteiro em que o inimigo se desliga, se esconde, se apaga, vai embora ou depende de conversa, com a condicao. Quem decide se ela acontece na arena e quem le;
o que ja foi lido mora em LIDO, com o motivo. Luta nova entra sem motivo, e a saida 1 manda ler antes de por na fila.
Uso: python3 conferir_some_da_arena.py COPIA [--lutas iwd2-fim,gemeos] [--tudo]     (~20 s)
Saida 0 = todo bloco ja lido, com motivo; 1 = ha bloco novo para ler; 2 = nao consegui ler algum roteiro
"""
import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SOME = re.compile(r"^\s*(?:ActionOverride\((?:Myself|\"[^\"]+\"),)?(Deactivate|HideCreature|DestroySelf|EscapeArea\w*|MakeUnselectable|LeaveArea\w*|MoveBetweenAreas\w*|ChangeEnemyAlly|Enemy2?Ally|TeleportParty)\b[^\n]*|^\s*(?:JumpToPoint\(\[|SpellPoint\(\[[^\]]*\],WIZARD_DIMENSION_DOOR)[^\n]*", re.M)
CONVERSA = re.compile(r"!?(NumTimesTalkedTo\w*|NumberOfTimesTalkedTo)\b")

NEUTRO = re.compile(r"(?<!!)Allegiance\(Myself,NEUTRAL\)|!Allegiance\(Myself,ENEMY\)")  # a ficha da prova ja nasce hostil
MORTO = re.compile(r"(?<!!)Die\(\)")
LIDO = {  # (criatura, roteiro): por que nao para a luta na arena
    ("mulahe", "DW#MUDEP"): "so adianta a magia de protecao; a conversa foi tirada da ficha",
    ("davaeo", "DAVAEORN"): "so abre conversa, tirada da ficha",
    ("sarevo", "SAREVOK_"): "so com DMWWSarevokReset, que a prova nao liga",
    ("galdor", "DW#ANGEL"): "a prova poe DMWWMoveAngelo em 1",
    ("semaj", "SEMAJ"): "so foge com o Sarevok morto, e ai a luta acabou",
    ("bdkorlas", "BDKORLAS"): "so na area BD0116",
    ("bdkorlas", "BDSHKORL"): "so nas areas BD0120 e BD0130",
    ("bdashati", "BDSHOUT"): "so se recua com bd_retreat e fora de combate",
    ("bdashati", "BDASHATI"): "so no duelo marcado (bd_asha_duel 1), que a prova nao liga",
    **{(q, "LWVAARTM"): "so com o Kieran ja morto, e ele nao esta nesta luta" for q in ("vaarglan", "alpheus", "mercwar1", "mercwar2", "mercthf")},
    ("duecla01", "ILYICH"): "so abre conversa, tirada da ficha",
    ("c6bodhi", "SHOUTINV"): "so abre conversa, tirada da ficha",
    ("c6bodhi", "C6BODHI"): "foge abaixo de 10% de vida: a prova conta isso como vitoria (QUASE)",
    ("illasera", "INP1IVSG"): "so abre conversa, tirada da ficha",
    ("yaga01", "YAGA01"): "so abre conversa, tirada da ficha",
    ("malavon", "IWHIDEML"): "a prova poe a marca FirstIwIHidden (JA_FALOU)",
    ("20orcchf", "IWHIDE1"): "so com IwIHidden ligada; nos saves ele esta la, ferido",
    ("41sheri", "41SHERIN"): "a prova a da por ja conversada (JA_FALOU)",
}


def blocos(baf):
    """[(condicao, resposta)] de um roteiro em texto"""
    return [(c.strip(), r.strip()) for c, r in re.findall(r"^IF\b(.*?)^THEN\b(.*?)^END\b", baf, re.M | re.S)]


def suspeitos(baf):
    """[(acoes que tiram da luta, condicao numa linha)]"""
    out = []
    for cond, resp in blocos(baf):
        if NEUTRO.search(cond) or MORTO.search(cond):
            continue
        acoes = [m.group(0).strip() for m in SOME.finditer(resp)]
        if acoes or CONVERSA.search(cond):
            out.append((acoes or ["espera conversa"], " & ".join(x.strip() for x in cond.splitlines() if x.strip())))
    return out


def textos(copia, bcs):
    """{nome: roteiro em texto}, pelo WeiDU num jogo de rascunho; o que nao saiu fica fora"""
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        for p in ("override", "lang/en_US", "out"):
            (t / p).mkdir(parents=True)
        shutil.copy(copia / "chitin.key", t)
        shutil.copy(copia / "lang/en_US/dialog.tlk", t / "lang/en_US")
        (t / "data").symlink_to((copia / "data").resolve())
        for p in (copia / "override").iterdir():
            if p.suffix.lower() == ".ids":
                shutil.copy(p, t / "override" / p.name.lower())
        for n, b in bcs.items():
            (t / "override" / f"{n.lower()}.bcs").write_bytes(b)
        subprocess.run(["weidu", "--game", ".", "--use-lang", "en_US", "--no-exit-pause", "--noautoupdate", "--out", "out", *[f"{n.lower()}.bcs" for n in bcs]], cwd=t, capture_output=True, stdin=subprocess.DEVNULL, timeout=100)
        sai = {p.stem.lower(): p.read_text(encoding="utf-8", errors="replace") for p in (t / "out").iterdir()}
    return {n: sai[n.lower()] for n in bcs if sai.get(n.lower(), "").strip()}


def main(argv=None):
    import provar_chefes_armas as pca
    import provar_sozinho as ps
    from armas_de_longe import SemLuth
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("--lutas")
    ap.add_argument("--tudo", action="store_true", help="mostra tambem os ja lidos")
    a = ap.parse_args(argv)
    lutas = {**{x: v[2] for x, v in ps.LUTAS.items()}, **{x: v[3] for x, v in pca.CHEFES.items()}}
    if a.lutas:
        if ruins := [x for x in a.lutas.split(",") if x not in lutas]:
            ap.error(f"nao conheco {ruins}")
        lutas = {x: lutas[x] for x in a.lutas.split(",")}
    l = SemLuth(a.copia.resolve())
    donos, bcs = {}, {}
    for q in dict.fromkeys(q for v in lutas.values() for q in v):
        f = pca.do_chefe(l.ler(q, "cre"), q) if q in pca.DA_AREA else ps.inimigo(l, q, None)  # quem recebe os roteiros da area
        donos[q] = [n for o in range(0x248, 0x270, 8) if (n := ps.res(f[o:o + 8])) not in ("", "NONE")]
        for n in donos[q]:
            if n not in bcs and (b := l.ler(n, "bcs")):
                bcs[n] = b
    tx = textos(a.copia.resolve(), bcs)
    falta = {n for v in donos.values() for n in v if n not in tx and len(bcs.get(n, b"")) > 20}
    achou = lidos = 0
    for x, quem in lutas.items():
        for q in dict.fromkeys(quem):
            for n in donos[q]:
                for acoes, cond in suspeitos(tx.get(n, "")):
                    motivo = LIDO.get((q, n.upper()))
                    lidos, achou = lidos + bool(motivo), achou + (not motivo)
                    if a.tudo or not motivo:
                        print(f"{x} {q} {n}: {', '.join(acoes)}{f'   [{motivo}]' if motivo else ''}\n      se {cond[:400]}")
    print(f"{len(lutas)} lutas, {len(donos)} inimigos, {len(tx)} roteiros lidos; {lidos} blocos ja explicados, {achou} para ler")
    if falta:
        print("NAO LI:", " ".join(sorted(falta)))
        return 2
    return int(achou > 0)


if __name__ == "__main__":
    sys.exit(main())
