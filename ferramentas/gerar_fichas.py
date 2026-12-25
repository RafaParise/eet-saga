#!/usr/bin/env python3
"""gerar_fichas.py - escreve mods/univo_eet/lib/fichas.tpa e uvmagia.baf (componente 650: fichas coerentes; 660: capacetes variados).

Pedidos P58, P59 e P60 do Rafael (23/12/2026). So LE o jogo (o que o auditar_fichas.py acha); so escreve os dois arquivos do mod.
Regras: nada sai da ficha (o que a pessoa nao pode usar vai para a mochila e continua no saque); entra um equivalente permitido, de encantamento igual ou
o mais perto que a classe aceita; magia so na quantidade das tabelas do jogo e que a classe e a tendencia permitem; quem ganha magia ganha um roteiro que a usa,
num espaco de roteiro VAZIO. Excecoes: auditar_fichas.EXCECOES. Capacete: so o comum sem poder (helm01 e o helm22, sem desenho no corpo) troca de forma.
Uso: python3 ferramentas/gerar_fichas.py JOGO [--aplicar]
"""
import argparse
import collections
import re
import struct
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import auditar_fichas as af  # noqa: E402
from lojas_itens import Leitor, res  # noqa: E402
from molde_personagens import POSICOES, RECRUTAVEIS  # noqa: E402

LIB = Path(__file__).resolve().parent.parent / "mods" / "univo_eet" / "lib"
LUGAR = dict(zip(POSICOES, ["HELMET", "ARMOR", "SHIELD", "GLOVES", "LRING", "RRING", "AMULET", "BELT", "BOOTS", "WEAPON1", "WEAPON2", "WEAPON3", "WEAPON4",
                            "QUIVER1", "QUIVER2", "QUIVER3", "QUIVER4", "CLOAK", "QITEM1", "QITEM2", "QITEM3"]))
# em ordem de preferencia; vale o primeiro que a pessoa pode usar, com o encantamento mais perto do que ela tinha
PERTO = ["sw1h04", "sw1h05", "sw1h07", "sw1h08", "blun04", "blun05", "blun21", "dwblun01", "staf01", "staf02", "dagg01", "dagg02"]
LONGE = ["bow01", "bow05", "bow06", "xbow04", "xbow05", "slng01", "slng02"]
ESCUDO = ["shld08", "shld08a"]
CORPO = ["chan01", "leat05", "leat04", "clck15", "clck16", "clck17"]
# um arquivo por desenho DEPOIS do NostalgiaPack, que troca os desenhos (helm01 vira H0): H0, H2, H4, J0 e J3. H3 (helm09) e H5 (helm13) ja sao os mais usados.
# Nenhum tem efeito alem das cores. Mudou mod de visual? Medir os desenhos de novo.
CAPACETES = ["helm01", "helm12", "helm08", "helm15", "bdhelmj3"]
TROCAR_CAPACETE = {"helm01", "helm22"}  # o helm22 (JC) nao tem desenho no corpo
# vida comum, defesa e luta, nesta ordem dentro de cada nivel
MAGO = {1: "10 14 12 13 20 16", 2: "12 06 08 11 01 15", 3: "26 04 11 05 10 06", 4: "08 05 10 01 06 16", 5: "11 19 03 15 13 16", 6: "09 02 13 11 18 15",
        7: "01 08 10 13 18 05", 8: "08 04 13 18 01 09", 9: "02 07 09 12 11 03"}
BARDO = {1: "07 10 04 12 20 14", 2: "09 12 06 08 01 19", 3: "05 26 16 11 04 07", 4: "26 05 08 01 11 10", 5: "08 15 11 06 13 19", 6: "09 13 07 11 02 18"}
SACERDOTE = {1: "03 01 07 08 11 09 05 16", 2: "15 12 02 03 08 14 07 06", 3: "15 17 03 08 16 02 19 14", 4: "01 04 17 03 06 09 08 10", 5: "02 05 03 08 13 07 06 17",
             6: "07 03 13 02 04 06 16 08", 7: "11 13 01 04 05 06 09 16"}
# posicao do nivel de cada classe na ficha: (tabela, magias, indice)
FONTES = {1: [("mxsplwiz", "w", 0)], 19: [("mxsplwiz", "w", 0)], 5: [("mxsplbrd", "b", 0)], 3: [("mxsplprs", "p", 0)], 11: [("mxspldru", "p", 0)], 21: [("mxspldru", "p", 0)],
          7: [("mxsplwiz", "w", 1)], 8: [("mxsplprs", "p", 1)], 10: [("mxsplwiz", "w", 1)], 13: [("mxsplwiz", "w", 0)], 14: [("mxsplprs", "p", 0), ("mxsplwiz", "w", 1)],
          15: [("mxsplprs", "p", 0)], 16: [("mxspldru", "p", 1)], 17: [("mxsplwiz", "w", 1), ("mxsplprs", "p", 2)], 18: [("mxsplprs", "p", 0)]}
FALHA_CLERIGO, FALHA_DRUIDA = 0x40000000, 0x80000000


def tabela(texto):
    return {int(p[0]): [int(x) for x in p[1:]] for l in texto.splitlines()[3:] if (p := l.split()) and p[0].isdigit()}


def recusa(f, excl):
    """A magia de sacerdote e proibida para a classe ou a tendencia desta pessoa?"""
    druida = f["classe"] in (11, 16, 21)
    if excl & (FALHA_DRUIDA if druida else FALHA_CLERIGO):
        return True
    return bool(af.BIT_MORAL.get(f["tend"] & 15) is not None and excl >> af.BIT_MORAL[f["tend"] & 15] & 1)


def magias(f, tabelas, excl):
    """[(magia, nivel, 'wizard'|'priest', vezes)] conforme as tabelas do jogo."""
    out = []
    for tab, tipo, k in FONTES.get(f["classe"], []):
        t = tabelas[tab]
        nivel = max(1, min(f["niveis"][k], max(t)))
        lista, pre = {"w": (MAGO, "spwi"), "b": (BARDO, "spwi"), "p": (SACERDOTE, "sppr")}[tipo]
        for i, n in enumerate(t.get(nivel, [])):
            if i + 1 not in lista or not n:
                continue
            nomes = [f"{pre}{i + 1}{x}" for x in lista[i + 1].split()]
            nomes = [m for m in nomes if m in excl and (tipo != "p" or not recusa(f, excl[m]))]
            if nomes:
                vezes = collections.Counter(nomes[j % len(nomes)] for j in range(n))
                out += [(m, i + 1, "priest" if tipo == "p" else "wizard", v) for m, v in vezes.items()]
    return out


def escolher(f, itens, enc, lista, velho):
    """O permitido de encantamento mais perto do velho; empate: o primeiro da lista."""
    bons = [i for i in lista if i in itens and i != velho and not af.proibido(f, itens[i])]
    return min(bons, key=lambda i: (abs(enc[i] - enc.get(velho, 0)), lista.index(i)), default=None)


def trocas(nome, f, itens, enc):
    """[(posicao, velho, novo ou '', municao ou '')]"""
    out = []
    for t, d in af.defeitos(f, itens):
        if af.excecao(nome, t, d):
            continue
        if t == "sem municao":
            cat = itens[d]["cat"]
            out.append(("aljava1", "", "", {0x0F: "arow01", 0x1B: "bolt01", 0x12: "bull01"}[cat]))
        elif t == "guerreiro sem arma":
            out.append(("arma1", "", escolher(f, itens, enc, PERTO, ""), ""))
        elif t == "nao pode usar":
            p, velho = re.match(r"(\w+): (\S+)", d).groups()
            novo, mun = "", ""
            if p.startswith("arma") and p != "armadura":
                longe = itens[velho]["cat"] in af.MUNICAO or itens[velho]["cat"] == 0x18
                novo = escolher(f, itens, enc, LONGE if longe else PERTO, velho) or ""
                if novo in LONGE and itens[novo]["cat"] != itens[velho]["cat"]:
                    mun = {0x0F: "arow01", 0x1B: "bolt01", 0x12: "bull01"}[itens[novo]["cat"]]
            elif p == "escudo":
                novo = escolher(f, itens, enc, ESCUDO, velho) or ""
            elif p == "armadura":
                novo = escolher(f, itens, {i: 0 for i in enc}, CORPO if velho[:4] != "clck" else ["clck15", "clck16", "clck17"], velho) or ""
            out.append((p, velho, novo, mun))
    return out


def recrutavel(n):
    return any(re.fullmatch(re.escape(p[:6]) + r"[a-z]?[0-9]*_?", n) for p in RECRUTAVEIS)


def capacete(nome):
    return CAPACETES[zlib.crc32(nome.encode()) % len(CAPACETES)]


def roteiro():
    """Quem ganhou magia: cura-se ferido e, com inimigo a vista, protege-se e ataca. HaveSpellRES gasta o que esta memorizado."""
    def bloco(gatilhos, acao):
        return "IF\n" + "".join(f"  {g}\n" for g in gatilhos) + f"THEN\n  RESPONSE #100\n    {acao}\nEND\n"
    b = []
    base = ["!StateCheck(Myself,STATE_SILENCED)", "ActionListEmpty()", "!GlobalTimerNotExpired(\"uv_magia\",\"LOCALS\")"]

    def usar(m, alvo, antes=()):
        b.append(bloco([*antes, f'HaveSpellRES("{m}")', *base], f'SetGlobalTimer("uv_magia","LOCALS",6)\n    SpellRES("{m}",{alvo})'))
    for m in ("sppr607", "sppr502", "sppr401", "sppr315", "sppr215", "sppr103"):
        usar(m, "Myself", ["HPPercentLT(Myself,60)"])
    v = "See(NearestEnemyOf(Myself))"
    for m in ("spwi408", "spwi212", "spwi114", "spwi511", "spwi120", "sppr603", "sppr406", "sppr202", "sppr111", "sppr101"):
        usar(m, "Myself", [v, f'!GlobalTimerNotExpired("uv_{m}","LOCALS")'])
        b[-1] = b[-1].replace("    SpellRES", f'    SetGlobalTimer("uv_{m}","LOCALS",60)\n    SpellRES')
    # so magia de um alvo: a de area pegaria os vizinhos do proprio conjurador
    for m in ("spwi812", "spwi713", "spwi211", "spwi401", "spwi112", "spwi116", "sppr503", "sppr208", "sppr116"):
        if m not in ("spwi812", "spwi401", "spwi116"):
            usar(m, "NearestEnemyOf(Myself)", [v])
    return "\n".join(b)


def montar(l):
    itens, fichas = af.levantar(l)
    enc = {i: struct.unpack_from("<I", l.ler(i, "itm"), 0x60)[0] for i in {*PERTO, *LONGE, *ESCUDO, *CORPO, *itens} if i in itens}
    excl = {}
    for n in l.nomes("spl"):
        if re.fullmatch(r"sp(wi|pr)\d{3}", n):
            d = l.ler(n, "spl")
            if d[:4] == b"SPL ":
                excl[n] = struct.unpack_from("<I", d, 0x1E)[0]
    tabelas = {t: tabela(l.ler(t, "2da").decode("latin-1")) for t in ("mxsplwiz", "mxsplbrd", "mxsplprs", "mxspldru")}
    tro, mag, cap = {}, {}, {}
    for n, f in fichas.items():
        if not af.gente(f) or recrutavel(n):
            continue
        x = trocas(n, f, itens, enc)
        if x:
            tro[n] = x
        if any(t == "sem magia" and not af.excecao(n, t, d) for t, d in af.defeitos(f, itens)):
            m = magias(f, tabelas, excl)
            if m:
                mag[n] = m
        h = f["pos"].get("elmo")
        if h in TROCAR_CAPACETE and "elmo" not in {p for p, *_ in x} and all(i in itens for i in CAPACETES) and capacete(n) != h:
            cap[n] = (h, capacete(n))
    return tro, mag, cap


def tpa(tro, mag, cap):
    out = ["// GERADO por ferramentas/gerar_fichas.py: mudar la, nao aqui.", "ACTION_IF uv_parte = 650 BEGIN"]
    for n in sorted({*tro, *mag}):
        out.append(f"  COPY_EXISTING ~{n}.cre~ ~override~")
        for p, velho, novo, mun in tro.get(n, []):
            if velho or novo:
                out.append(f"    LPF uv_trocar INT_VAR lugar = {POSICOES.index(p)} STR_VAR velho = ~{velho}~ novo = ~{novo}~ nome = ~{LUGAR[p]}~ END")
            if mun:
                out.append(f"    ADD_CRE_ITEM ~{mun}~ (40) (0) (0) ~IDENTIFIED~ ~QUIVER1 QUIVER2 QUIVER3~")
        if n in mag:
            out.append("    LPF uv_sem_magia RET uv_vazia END\n    PATCH_IF uv_vazia BEGIN")
            for m, nv, tipo, v in mag[n]:
                out.append(f"      ADD_KNOWN_SPELL ~{m}~ #{nv - 1} ~{tipo}~\n      ADD_MEMORIZED_SPELL ~{m}~ #{nv - 1} ~{tipo}~ ({v})")
            out.append("      LPF uv_roteiro END\n    END")
        out.append("  BUT_ONLY")
    out.append("END ELSE BEGIN")
    por = collections.defaultdict(list)
    for n, (h, novo) in cap.items():
        por[h, novo].append(n)
    for (h, novo), ns in sorted(por.items()):
        out.append("  ACTION_FOR_EACH uv_c IN " + " ".join(f"~{n}~" for n in sorted(ns)) + " BEGIN")
        out.append(f"    COPY_EXISTING ~%uv_c%.cre~ ~override~ LPF uv_forma STR_VAR velho = ~{h}~ novo = ~{novo}~ END BUT_ONLY\n  END")
    out.append("END")
    return "\n".join(out) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pasta")
    ap.add_argument("--aplicar", action="store_true")
    a = ap.parse_args(argv)
    tro, mag, cap = montar(Leitor(a.pasta))
    print(f"{len(tro)} fichas com troca, {len(mag)} com magias novas, {len(cap)} capacetes")
    for n, x in sorted(tro.items()):
        print("  ", n, "; ".join(f"{p}: {v or '-'} > {novo or 'mochila'}{' + ' + m if m else ''}" for p, v, novo, m in x))
    print("capacetes:", dict(collections.Counter(v for _, v in cap.values())))
    if a.aplicar:
        (LIB / "fichas.tpa").write_text(tpa(tro, mag, cap), encoding="utf-8")
        (LIB / "uvmagia.baf").write_text(roteiro(), encoding="utf-8")
        print("escrito:", LIB / "fichas.tpa")
    return 0


if __name__ == "__main__":
    sys.exit(main())
