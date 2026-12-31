#!/usr/bin/env python3
"""equilibrio_de_itens.py - P321 e P340, componente 2420: o conferidor (so le).

Tres perguntas: (1) cada item da tabela (docs/ITENS-EM-EQUILIBRIO.md), em toda copia dele, da e diz o numero novo? (2) ha item de vestir dominado por outro, sem motivo escrito? (3) a capa saiu da Cerca Alta?
A lista de dominados e do itens_dominados.py da parise-linux (univo-core/entregas-eet); os motivos, em docs/itens-dominados-motivos.json. Motivo que nao serve mais a ninguem aparece, sem reprovar.
As armas acima da curva sao do armas_fora_da_curva.py.
Uso: python3 ferramentas/equilibrio_de_itens.py JOGO     saida 0 = certo; 1 = ha diferenca; 2 = falta dado
"""
import json
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

from lojas_itens import Leitor

AQUI = Path(__file__).resolve().parent
DOMINADOS = Path.home() / "Projetos/univo-core/entregas-eet/itens_dominados.py"  # programa a parte: a pasta dele tem outro armas_de_longe.py
MOTIVOS = AQUI.parent / "docs/itens-dominados-motivos.json"
ESCUDO = "Classe de Armadura: +{}, com um adicional de +1 contra projéteis"
# item de onde se le o nome -> (efeitos de vestir {(op, p2): valor}, o que o texto diz)
MUDA = {
    "z0ring94": ({(28, 0): 40}, "Resistência: +40% de"), "z0ring90": ({(29, 0): 40}, "Resistência: +40% de"), "z0ring95": ({(27, 0): 40}, "Resistência: +40% de"),
    "z0ring97": ({(98, 3): 6}, "1 ponto de vida por rodada"), "z0ring89": ({(98, 3): 3}, "1 ponto de vida a cada 3 segundos"), "uring2b": ({(0, 2): 4, (89, 0): 10}, "- Classe de Armadura: +4 contra projéteis"),
    "zring09z": ({(206, 175): -1}, ""), "z0shld93": ({(0, 0): 1, (0, 2): 1}, ESCUDO.format(1)), "z0shld92": ({(0, 0): 1, (0, 2): 1}, ESCUDO.format(1)), "z0shld91": ({(0, 0): 2, (0, 2): 1}, ESCUDO.format(2)),
    "z0shldff": ({(0, 0): 2, (0, 2): 1}, ESCUDO.format(2)), "z1shldkd": ({(0, 0): 3, (0, 2): -1, (0, 4): -1}, "+3 (+2 contra projéteis e perfuração)"), "z1shldct": ({(0, 0): 2, (0, 2): -1, (0, 4): -1}, "+2 (+1 contra projéteis e perfuração)"),
    "shld07": ({(0, 0): 2, (0, 2): 4, (89, 0): 10}, "- Resistência a Projétil: +10%"), "plat09": ({(0, 16): 1}, "Peso: 35"), "bootqui": ({(59, 0): 25}, "Mover-se em Silêncio: +25%"),
    "z0boot09": ({}, 'magia "Emaranhar"'), "helm19": ({(0, 0): 1} | {(k, 0): 1 for k in range(33, 38)}, "- Jogadas de Salvamento: +1"), "z5clck17": ({(275, 0): 20, (59, 0): 20}, "Mover-se em Silêncio: +20"),
    "z5boot14": ({(275, 0): 30, (59, 0): 30}, "Mover-se em Silêncio: +30"), "hamm09": ({(44, 1): 21}, "- Força: 21"), "sper12": ({}, "de 1D6 em cada uma das 2 rodadas seguintes"),
    "ulbow5a": ({(1, 1): 2}, "2 ataques por rodada"), "sbowebu": ({(1, 1): 2}, "2 ataques por rodada"), "z0bowc02": ({(1, 1): 2}, "Dano: +1 (projétil)"), "z0ring88": ({(28, 0): 60}, "Resistência: +60% de"),
    "halb11": ({}, "2d6 pontos de dano de veneno"), "plat16": ({(101, 24): 0, (101, 23): 0, (101, 106): 0, (296, 24): 0}, "- Imunidade ao medo e ao pânico"),
    "z1shldsg": ({(0, 0): 4, (0, 2): -1, (0, 4): -1}, "+4 (+3 contra projéteis e perfuração)"), "shld22": ({(0, 0): 5, (190, 0): 2}, "- Fator de Velocidade da Arma: +2"),
    "leat25": ({(k, 0): 5 for k in range(86, 90)}, "- Resistência a corte, esmagamento, perfuração e projétil: +5%"), "helm21": ({(36, 0): 3}, "- Salvamento contra Sopro: +3"),
    "helm04": ({(k, 0): 20 for k in range(28, 31)}, "eletricidade, fogo e frio: +20%"), "uhxbw3b": ({(1, 1): 2}, "PACA0: +2"),
    "z0ring87": ({(275, 0): 10, (59, 0): 10}, "Mover-se em Silêncio: +10"), "z0ring98": ({(275, 0): 20, (59, 0): 20}, "Mover-se em Silêncio: +20"), "z0ring96": ({(275, 0): 30, (59, 0): 30}, "Mover-se em Silêncio: +30"),
}
PANO = ("cone", "icmh01", "rgcirc01", "rgcirc02", "rogue", "helmsun", "z0helm18", "z0helm19", "z0helmsc", "z0helmsm")  # chapeu, coroa, diadema, capuz e lenco: sem protecao de critico
ELMO = ("helm35", "helmpat", "helmsh", "z0helmbh", "z0helmds", "z5helmwm")
MUDA |= {n: ({}, "") for n in PANO} | {n: ({}, "Protege contra golpes críticos") for n in ELMO}
OUTROS = {"bruenpla", "visplat2", "bdwolfd1", "ring31"}  # mesmo nome, outro item: a armadura do Bruenor, a do Visconde, o anel do lobisomem e o de Huhhus, que ja da 1 por rodada


def nome(d):
    return struct.unpack_from("<i", d, 12)[0]


def descricao(l, n):
    return l.txt(struct.unpack_from("<i", l.ler(n, "itm"), 0x54)[0])


def efeitos(d, i, n):
    o, = struct.unpack_from("<I", d, 0x6A)
    return [struct.unpack_from("<H2xiiB1xI", d, o + 48 * k)[:3] + (struct.unpack_from("<I", d, o + 48 * k + 14)[0], d[o + 48 * k + 20:o + 48 * k + 28].split(b"\0")[0].decode("latin1").lower(), struct.unpack_from("<ii", d, o + 48 * k + 28)) for k in range(i, i + n)]


def ao_vestir(d):
    return efeitos(d, *struct.unpack_from("<HH", d, 0x6E))


def golpes(d):
    o, n = struct.unpack_from("<IH", d, 0x64)
    for k in range(o, o + 56 * n, 56):
        q, i = struct.unpack_from("<HH", d, k + 0x1E)
        yield struct.unpack_from("<h", d, k + 0x1A)[0], efeitos(d, i, q)


def decapita(d):
    """[(efeito, chance alta, chance baixa)] do aviso, do brilho e da morte no golpe"""
    a, e = struct.unpack_from("<I", d, 0x64)[0], struct.unpack_from("<I", d, 0x6A)[0]
    q, i = struct.unpack_from("<HH", d, a + 0x1E)
    return sorted((op, d[k + 18], d[k + 19]) for k in range(e + 48 * i, e + 48 * (i + q), 48) if (op := struct.unpack_from("<H", d, k)[0]) in (13, 139, 141))


def copias(l, troca=None):
    """cada item da tabela e as copias dele pelo nome: {arquivo: item da tabela}. troca = {item que o 2770 juntou: o igual que ficou}"""
    de = {nome(l.ler(b, "itm") or l.ler((troca or {}).get(b, b), "itm")): b for b in MUDA}
    out = {}
    for n in l.nomes("itm"):
        d = l.ler(n, "itm")
        if d and len(d) > 0x71 and nome(d) in de and n not in OUTROS and (de[nome(d)] != "plat09" or (0, 1, 16) in [x[:3] for x in ao_vestir(d)]):
            out[n] = de[nome(d)]
    return out


def erros_do_item(d, b, texto):
    quer, diz = MUDA[b]
    v, out = ao_vestir(d), []
    for (op, p2), vale in quer.items():
        tem = [x[1] for x in v if (x[0], x[2]) == (op, p2) and (op != 206 or x[4] == "spcl522")]
        if tem != [vale]:
            out.append(f"efeito {op}, {p2}: da {tem}, devia {vale}")
    if diz not in texto:
        out.append(f"o texto nao diz {diz!r}")
    dano = [x for _, e in golpes(d) for x in e if x[0] == 12]
    if b == "hamm09" and ([x[1] for x in dano] != [0] or dano[0][5] != (1, 6) or "+1d6 de dano elétrico" not in texto):
        out.append(f"o dano eletrico nao e 1d6: {dano}")
    if b == "sper12" and [(x[3], x[1], x[5]) for x in dano] != [(0, 5, (1, 6)), (6, 0, (1, 6)), (12, 0, (1, 6))]:
        out.append(f"o dano por rodada nao e 1d6+5, 1d6, 1d6: {dano}")
    if b == "halb11" and [(x[1], x[5]) for x in dano] != [(0, (2, 6))]:
        out.append(f"o veneno nao e 2d6: {dano}")
    if b == "halb11" and ((c := decapita(d)) != [(13, 4, 0), (139, 4, 0), (141, 4, 0)] or "- 5% de chance de decapitar" not in texto):
        out.append(f"decapitar nao e 5% nos tres efeitos e no texto: {c}")
    if b in PANO and not d[0x1B] & 2:
        out.append("ainda protege de golpe critico")
    if b == "z0bowc02" and [x for x, _ in golpes(d)] != [1]:
        out.append("o dano do arco nao e +1")
    if b == "uhxbw3b" and struct.unpack_from("<h", d, struct.unpack_from("<I", d, 0x64)[0] + 0x14)[0] != 2:
        out.append("o acerto da besta nao e +2")
    if b in ("ulbow5a", "sbowebu") and any(x[0] == 177 and x[4] == "uvarct" for x in v):
        out.append("quem tem a pericia ainda ganha 3 ataques")
    if b == "plat09" and (d[0x26], struct.unpack_from("<I", d, 0x4C)[0]) != (0, 35):
        out.append("a armadura de mithril ainda pede Forca ou pesa mais de 35")
    return out


def critico_calado(l):
    """100% dos itens de cabeca: quem protege de golpe critico o diz (vale para item novo tambem)"""
    for n in l.nomes("itm"):
        d = l.ler(n, "itm")
        if d and len(d) > 0x71 and struct.unpack_from("<H", d, 0x1C)[0] == 7 and not d[0x1B] & 2 and (x := descricao(l, n)) and "rítico" not in x:
            yield n


def dominados(jogo):
    with tempfile.TemporaryDirectory() as t:
        j = Path(t) / "d.json"
        r = subprocess.run([sys.executable, str(DOMINADOS), str(jogo), "--json", str(j)], capture_output=True, text=True)
        if r.returncode not in (0, 1) or not j.exists():
            raise SystemExit(f"SEM PROVA: {r.stderr.strip()[-600:]}") from None
        return json.loads(j.read_text(encoding="utf-8"))["defeito"]


def main(jogo):
    if not DOMINADOS.exists():
        print("SEM PROVA: falta o itens_dominados.py")
        return 2
    l = Leitor(Path(jogo))
    from enxuga import trocados
    c = copias(l, trocados(jogo, "enxuga_itens", 2770))
    ruins = [f"{n} ({b}): {e}" for n, b in sorted(c.items()) for e in erros_do_item(l.ler(n, "itm"), b, descricao(l, n))]
    if b"clck31" in l.ler("highhedg", "sto").lower() or b"clck31" not in l.ler("ribald", "sto").lower():
        ruins.append("a Capa de Protecao Melhorada nao foi da Cerca Alta ao Ribald")
    ruins += [f"{n}: protege de golpe critico e o texto cala" for n in critico_calado(l)]
    motivos = json.loads(MOTIVOS.read_text(encoding="utf-8"))
    dom = dominados(jogo)
    ruins += [f"dominado sem motivo: {x['arq']} {x['nome']} ({x['lugar']}, momento {x['momento']})" for x in dom if x["nome"] not in motivos]
    print(f"{len(c)} arquivos dos {len(MUDA)} itens; {len(dom)} dominados; {len(ruins)} reprovado(s)", *(f"  {x}" for x in ruins), sep="\n")
    if parados := sorted(set(motivos) - {x["nome"] for x in dom}):
        print("motivos sem uso:", ", ".join(parados))
    return int(bool(ruins))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
