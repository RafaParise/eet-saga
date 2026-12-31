#!/usr/bin/env python3
"""toques_na_ficha.py - P385 a P388: o componente 2730 pos o toque aprovado em cada ficha dos dez companheiros, uma vez so, e em mais ninguem? (so le, segundos)

Confere: os efeitos permanentes de cada ficha; o poder da Aerie; o Montaron (kit proprio, a tabela dele so com as linhas do jogo, pericias e tabelas de guerreiro e ladrao, com os 25 pontos por nivel, e o texto sem prometer 15); quem tem toque em docs/titulos/titulos.json.
Uso: python3 ferramentas/toques_na_ficha.py JOGO [--subida SAVES]      0 = tudo certo, 1 = lista o que falta
--subida: tambem os toques dos dez nos saves que o provar_recrutaveis_nivel.py deixou, e o Montaron com 25 pontos de ladrao e o Envenenar arma do nivel em cada um.
"""
import json
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import medir_classes as mc  # noqa: E402
import medir_recrutaveis as m  # noqa: E402
import titulos as t  # noqa: E402

# (efeito, valor, tipo, especial)
TOQUES = {
    "aerie": [],
    "alora": [(90, 10, 0, 0), (284, -1, 0, 0)],
    "coran": [(59, 10, 0, 0), (275, 10, 0, 0), (6, -1, 0, 0)],
    "garrick": [(33, 1, 0, 0), (37, -1, 0, 0)],
    "glint": [(91, 10, 0, 0), (59, -10, 0, 0)],
    "khalid": [(0, 1, 0, 0), (278, -1, 0, 0)],
    "montaron": [(278, 1, 0, 0), (73, 1, 0, 0)],
    "sharteel": [(179, 1, 7, 1), (179, 2, 7, -1)],
    "skie": [(59, 10, 0, 0), (91, -10, 0, 0)],
    "xzar": [(37, 1, 0, 0), (33, -1, 0, 0)],
}
JA_TINHA = {"coran": [(59, 10, 0, 0), (275, 10, 0, 0)]}  # o traco de elfo dele, que o 600 ja punha na ficha (nao nas copias de cena): soma com o toque
PODER = {"aerie": "uvtaer", "montaron": "spcl423"}
KIT = "UVMONT"
COMO_GUERREIRO_E_LADRAO = "abclasrq", "abclsmod", "alignmnt", "clasweap", "clsrcreq", "clswpbon", "dualclas", "hpclass", "luabbr", "numwslot", "thiefskl"


def efeitos(d):
    """[(efeito, valor, tipo, especial)] permanentes de uma ficha com efeitos de 264 bytes"""
    o, n = struct.unpack_from("<II", d, 0x2C4)
    return [(struct.unpack_from("<I", d, p + 8)[0], *struct.unpack_from("<ii", d, p + 20), struct.unpack_from("<i", d, p + 0x40)[0]) for p in range(o, o + 264 * n, 264) if struct.unpack_from("<I", d, p + 0x1C)[0] == 9]


def poderes(d):
    """[magia] decoradas na ficha"""
    o, n = struct.unpack_from("<II", d, 0x2B0)
    return [d[p:p + 8].split(b"\0")[0].decode("latin-1").lower() for p in range(o, o + 12 * n, 12)]


def falta(nome, d, kit, copia=False):
    """[o que esta errado] numa ficha"""
    tem, out = efeitos(d), []
    for e in TOQUES[nome]:
        if tem.count(e) != 1 + (0 if copia else JA_TINHA.get(nome, []).count(e)):
            out.append(f"efeito {e}: {tem.count(e)} vez(es)")
    p = PODER.get(nome)
    if p and poderes(d).count(p) != 1:
        out.append(f"poder {p}: {poderes(d).count(p)} vez(es)")
    if nome == "montaron" and struct.unpack_from("<HH", d, 0x244) != (0, kit):
        out.append(f"kit {struct.unpack_from('<HH', d, 0x244)}, e nao {kit:#x}")
    return out


def montaron_no_nivel(d):
    """[o que esta errado] nos pontos e no Envenenar arma do Montaron, pelo nivel de ladrao da ficha salva"""
    niv, pontos = d[0x235], d[0x45] + sum(d[0x64:0x66]) + sum(d[0x67:0x6B])
    certo, usos = 40 + 25 * (niv - 1), 1 + (niv - 1) // 4
    out = [f"ladrao {niv}: {pontos} pontos, e nao {certo}"] if pontos != certo else []
    return out + ([f"ladrao {niv}: {poderes(d).count('spcl423')} Envenenar arma, e nao {usos}"] if poderes(d).count("spcl423") != usos else [])


def subida(pasta, kit):
    """(fichas vistas, [o que esta errado]) nos saves da subida de nivel"""
    from provar_fossos_da_equipe import equipe
    n, out = 0, []
    for g in sorted(x for x in Path(pasta).rglob("*") if x.name.lower() == "baldur.gam"):
        for _, d in equipe(g.read_bytes()):
            nome = d[0x280:0x2A0].split(b"\0")[0].decode("latin-1").lower()
            if nome not in TOQUES:
                continue
            n += 1
            tem = efeitos(d)
            ruim = [f"sem o efeito {e}" for e in TOQUES[nome] if e not in tem]
            if nome == "aerie" and poderes(d).count("uvtaer") != 1:
                ruim.append("poder uvtaer")
            if nome == "montaron":
                ruim += montaron_no_nivel(d) + ([] if struct.unpack_from("<HH", d, 0x244) == (0, kit) else ["outro kit"])
            out += [f"subida, {nome}, {g.parent.name}: {x}" for x in ruim]
    return n, out + ([] if n else [f"subida: nenhuma das dez pessoas em {pasta}"])


def tabelas(j):
    """([o que esta errado nas tabelas], numero do kit)"""
    out = []
    k = next((r for r in j.tab("kitlist").values() if r["ROWNAME"].upper() == KIT), None)
    if not k:
        return [f"kitlist.2da sem o {KIT}"], 0
    n = int(k["KITIDS"], 16)
    linha = next(int(i) for i, r in j.tab("kitlist").items() if r is k)
    if n != 0x4000 + linha:
        out.append(f"numero do kit {n:#x} na linha {linha}")
    ids = {x.split()[1].upper(): int(x.split()[0], 16) for x in j.l.ler("kit", "ids").decode("latin-1").splitlines() if len(x.split()) == 2 and x.lower().startswith("0x")}
    if ids.get(KIT) != n:
        out.append("kit.ids")
    cab = [c.upper() for c in j.l.ler("weapprof", "2da").decode("latin-1").splitlines()[2].split()]
    if cab[int(k["PROFICIENCY"])] != KIT:
        out.append(f"a coluna de pericia aponta para {cab[int(k['PROFICIENCY'])]}")
    out += [f"pericia {a}" for a, r in j.tab("weapprof").items() if r.get(KIT) != r.get("FIGHTER_THIEF")]
    out += [f"{a}.2da" for a in COMO_GUERREIRO_E_LADRAO if not j.tab(a).get(KIT) or j.tab(a)[KIT] != j.tab(a)["FIGHTER_THIEF"]]
    out += [f"{a}.2da" for a in ("backstab",) if not j.tab(a).get(KIT) or j.tab(a)[KIT] != j.tab(a)["ASSASIN"]]
    clab, dele = j.tab(k["ABILITIES"].lower()), {a: r for a, r in j.tab("clabth02").items() if not a.startswith("UV")}
    if clab != dele:
        out.append("clabuvmo.2da nao e a do Assassino do jogo")
    d = j.l.ler("uvtaer", "spl") or b""
    fx = struct.unpack_from("<I", d, 0x6A)[0] if len(d) > 0x72 else 0
    if not fx or [(struct.unpack_from("<H", d, fx + 48 * i)[0], struct.unpack_from("<i", d, fx + 48 * i + 8)[0], struct.unpack_from("<I", d, fx + 48 * i + 14)[0], struct.unpack_from("<i", d, fx + 48 * i + 44)[0]) for i in (0, 1)] != [(328, 132, 18, 1), (328, 133, 18, 1)]:
        out.append("uvtaer.spl")
    return out, n


def main(argv=None):
    argv = argv or sys.argv[1:]
    jogo = Path(argv[0])
    j = mc.Medidor(jogo)
    ruim, n = tabelas(j)
    vistos = {}
    for nome, arq, _, _ in m.fichas(j.l):
        if nome in TOQUES:
            vistos[nome] = vistos.get(nome, 0) + 1
            ruim += [f"{arq}: {x}" for x in falta(nome, j.l.ler(arq, "cre"), n, bool(t.COPIA.fullmatch(arq)))]
    com_toque = {q for q, x in t_dados()["recrutaveis"].items() if x["toque"]}
    ruim += [f"{q}: toque aprovado sem lugar no componente" for q in com_toque ^ set(TOQUES)] + [f"{q}: nenhuma ficha" for q in set(TOQUES) - set(vistos)]
    if "--subida" in argv:
        vistas, mais = subida(argv[argv.index("--subida") + 1], n)
        ruim += mais
        print(f"{vistas} fichas na subida de nivel")
    if "15 pontos" in (tra := (t.RAIZ / "mods/univo_eet/tra/pt_br/setup.tra").read_text(encoding="utf-8"))[(i := tra.index("@1681")):tra.index("@1682", i)]:
        ruim.append("o texto do kit promete 15 pontos por nivel, e o jogo da 25")
    print(f"{sum(vistos.values())} fichas de {len(vistos)} pessoas, kit {n:#x}, {len(ruim)} erro(s)", *ruim, sep="\n  ")
    return bool(ruim)


def t_dados():
    return json.loads((t.RAIZ / "docs/titulos/titulos.json").read_text(encoding="utf-8"))


if __name__ == "__main__":
    sys.exit(main())
