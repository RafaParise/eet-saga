#!/usr/bin/env python3
"""combinacoes_de_mods.py - P176: os pares de mods que quebram, contados nos foruns (DUET-COMBINACOES.md), medidos no WeiDU.log e nos arquivos deste jogo (so le; pc-linux, 26/12/2026)

Onde a nossa ordem e a contraria da recomendada (P1, P8, P16), o log nao basta: a regra le o arquivo que quebraria.
Uso: python3 combinacoes_de_mods.py [JOGO]      ~10 s. Saida 0 = nenhum par quebrado; 1 = lista
"""
import re
import struct
import sys
from pathlib import Path

ANTES = [  # (par, quem vem antes, quem vem depois)
    ("P6", "IWD1_EET", "IWD_EET_END"), ("P6", "IWD2_EET", "IWD_EET_END"), ("P6", "IWD_EET_END", "EET_END"), ("P15", "EEFIXPACK", "EET"), ("P15", "EEFIXPACK", "LEUI-BG1EE"),
    ("P15", "EEFIXPACK", "C#ENDLESSBG1"), ("P12", "IWD1_EET", "BP-BGT-WORLDMAP"), ("P12", "IWD2_EET", "BP-BGT-WORLDMAP"), ("P12", "ARESTORATIONP", "BP-BGT-WORLDMAP"),
    ("P12", "UB", "BP-BGT-WORLDMAP"), ("P5", "CDTWEAKS", "EET_END"), ("P3", "IWDIFICATION", "HIDDENGAMEPLAYOPTIONS"), ("P3", "STRATAGEMS", "HIDDENGAMEPLAYOPTIONS"),
    ("P13", "LEUI-BG1EE", "SUBRACE"), ("P20", "ARESTORATIONP", "BGGO"), ("P20", "UB", "BGGO")]
UMA_VEZ, NUNCA = ("IWD_EET_END", "EET_END"), ("ICEWIND_END", "ICEWIND_EET")


def ordem(log):
    """[pasta do mod] na ordem do WeiDU.log, em maiuscula"""
    return [m[1].upper() for m in re.finditer(r"(?m)^~([^/~]+)/", log)]


def pela_ordem(mods):
    pos = {}
    for i, m in enumerate(mods):
        pos.setdefault(m, []).append(i)
    ruim = [f"{p}: {a} tem de vir antes de {b}" for p, a, b in ANTES if a in pos and b in pos and max(pos[a]) > min(pos[b])]
    ruim += [f"P6: {m} aparece {len(pos.get(m, []))} vezes" for m in UMA_VEZ if len(pos.get(m, [])) != 1]
    return ruim + [f"P6 e P11: {m} e o mod antigo" for m in NUNCA if m in pos]


def pelos_arquivos(ler, soltos):
    """ler(nome, tipo) -> bytes; soltos = {nome: bytes} dos .lua"""
    ruim = []
    if b"dw#tg21" in (ler("liia", "cre") or b"").lower():
        ruim.append("P17: a Liia foi sorteada com o gatilho invocador (dw#tg21); jogar provar_liia.py")
    for a in ("ar0042", "ar0043", "ar0044"):
        b = (ler(a, "bcs") or b"").lower()
        if b"ubrandomencounterssunadel" not in b or b"l-spawnedbogre" not in b:
            ruim.append(f"P16: {a}.bcs perdeu os encontros do UB ou do Restored Locations")
    ruim += [f"P3: {n} com DW_INSERT sobrando" for n, b in soltos.items() if b"DW_INSERT" in b]
    menu = (ler("ui", "menu") or b"").upper()
    if b"DW_DIFFICULTY_FINETUNE" not in menu:
        ruim.append("P2: sumiu a tela de dificuldade fina do Stratagems")
    return ruim


def xp(ler, ler_original, fichas):
    """P19: [(ficha, original, agora)] de quem mudou de experiencia"""
    v = [(c, *(struct.unpack_from("<I", f(c, "cre"), 0x14)[0] for f in (ler_original, ler))) for c in fichas]
    return [x for x in v if x[1] != x[2]]


def main(argv=None):
    import provar_saidas  # noqa: F401  poe a pasta de ferramentas da EET no caminho
    import magias_iguais as g
    from kits_saga import ORIGINAIS
    from lojas_itens import Leitor
    a = argv if argv is not None else sys.argv[1:]
    jogo = Path(a[0] if a else Path.home() / "Jogos/_prova-iwd2ui")
    l, o = Leitor(jogo), Leitor(g.EET / ORIGINAIS["IWD1"])
    o.over = {}
    menu = next((p for p in l.over.values() if p.name.lower() == "ui.menu"), None)
    def ler(n, t):  # noqa: E306
        return (menu.read_bytes() if menu else b"") if t == "menu" else l.ler(n, t)
    ruim = pela_ordem(ordem((jogo / "WeiDU.log").read_text("latin-1"))) + pelos_arquivos(ler, {n: p.read_bytes() for n, p in l.over.items() if n.endswith(".lua")})
    postas = set()
    for n in l.nomes("are"):
        d = l.ler(n, "are") or b""
        if n[:2].lower() == "id" and len(d) > 0x5C:
            e, k = struct.unpack_from("<I", d, 0x54)[0], struct.unpack_from("<H", d, 0x58)[0]
            postas |= {d[e + 272 * i + 0x80:e + 272 * i + 0x88].split(b"\0")[0].decode("latin-1").lower() for i in range(k)}
    comuns = sorted(postas & {n.lower() for n in o.nomes("cre")} & {n.lower() for n in l.nomes("cre")})
    mudou = xp(l.ler, o.ler, comuns)
    if len(mudou) > len(comuns) / 20:
        ruim.append(f"P19: {len(mudou)} de {len(comuns)} criaturas do Icewind Dale com outra experiencia")
    print(*ruim, sep="\n")
    print(f"{len(ruim)} par(es) quebrado(s) | experiencia igual a do Icewind Dale original em {len(comuns) - len(mudou)} de {len(comuns)}")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
