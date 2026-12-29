#!/usr/bin/env python3
"""decidir_itens.py - P195 do EET: cada item do jogo tem uma decisao, e nenhum quebrado ou repetido que confunda chega a mao do jogador (so le).

Decisao de cada um dos itens, 100%:
  INTERNO     nao chega a mochila de ninguem (arma natural, efeito de magia, ficha de criatura): nao confunde, fica
  FICA        chega ao jogador e nao tem defeito
  CONSERTADO  estava na lista do componente 1270 e hoje esta certo
  MOTIVO      acusado, mas com o porque em docs/itens-decididos-motivos.json
  DEFEITO     acusado sem motivo: a consertar
Acusa: SEM PERICIA (arma que nao conta especializacao), ICONE (do ataque, do chao), SEM TEXTO, REPETIDO (mesmo nome e mesma descricao, mas numeros ou efeitos de jogo
diferentes: o jogador nao tem como saber qual e qual). Cor, som, desenho e nome interno nao contam. Item preso, invisivel ou inexistente: itens_presos.py (P196). Numero que o texto
erra: auditar_itens_texto.py (P138). Terminado ou nao: itens_inacabados.py (P109).
Uso: python3 decidir_itens.py JOGO [--lista ARQ.tsv]    (~20 s)  saida 1 = ha DEFEITO. A lista inteira vai para fora do git: leva o nome dos itens do jogo comprado.
"""
import argparse
import collections
import json
import re
import struct
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import gemeas  # noqa: E402
import itens_presos as ip  # noqa: E402
from lojas_itens import Leitor, res  # noqa: E402

MOTIVOS = AQUI.parent / "docs/itens-decididos-motivos.json"
# tipo de arma -> pericias que servem; municao, magia e mao vazia ficam de fora. Consertado no 1270: o valor certo e o do BG1:EE comprado
ARMAS = {15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 29, 30, 44, 57, 69}
VESTE = {1, 2, 3, 4, 5, 6, 7, 10, 12, *range(14, 32), 41, 44, 47, 49, 53, 57, *range(60, 75)}
CONSERTADOS = {"cdrdagg", "iax1h01", "iblun04", "ibow03", "idart01", "ihamm01", "isw1h07", "ohrgem01", "dw#diarm", "cdsw2h07", "kuobolt2", "kuobolt3"}
# cor, brilho, som, desenho, texto na tela, icone de estado, protecao e retirada de efeito pelo nome: nao mudam a conta do jogo
SO_VISTA = {7, 8, 9, 50, 51, 52, 61, 66, 138, 139, 141, 142, 169, 174, 184, 206, 215, 240, 267, 287, 290, 291, 295, 296, 297, 318, 321, 324, 330, 336, 337, 342}
DO_PROPRIO = {112, 122, 143, 146}  # troca de aparencia, item que se gasta e quebra da crise do ferro citam o nome do proprio arquivo


def efeito(e):
    op, alvo, _, p1, p2, tempo, _, dura, pa, pb, rr, dn, ds, sv, sb = struct.unpack_from("<HBBiiBBIBB8sIIII", e, 0)
    if op in SO_VISTA or op == 146 and pa <= 1:  # 1 por cento: a arma comum que quebra na crise do ferro
        return None
    return op, alvo, p1, p2, tempo, dura if tempo in (0, 3, 4) else 0, pa, pb, "" if op in DO_PROPRIO else res(rr), dn, ds, sv, sb


def de_jogo(d):
    """o que muda a conta: efeitos ao vestir, cada ataque, encantamento, pericia e peso. O bit 2 das marcas do ataque e so 'quebravel'"""
    oa, na, oe, ie, ne = struct.unpack_from("<IHIHH", d, 0x64)
    troca = lambda e: struct.unpack_from("<H", e)[0] in (122, 123, 265) and e[20:28].rstrip(b"\0").upper() in gemeas.EMPUNHA  # noqa: E731 - a habilidade de mudar de empunhadura leva o nome da propria arma
    efs = lambda i, n: tuple(sorted(x for k in range(n) if not troca(d[oe + 48 * (i + k):oe + 48 * (i + k) + 48]) and (x := efeito(d[oe + 48 * (i + k):oe + 48 * (i + k) + 48]))))  # noqa: E731
    ataques = []
    for k in range(na):
        h = d[oa + 56 * k:oa + 56 * k + 56]
        n, i = struct.unpack_from("<HH", h, 0x1E)
        ataques.append((h[0], h[0xE:0x10], h[0x12], h[0x14:0x1E], h[0x22:0x26], struct.unpack_from("<I", h, 0x26)[0] & ~2, efs(i, n)))
    return efs(ie, ne), tuple(ataques), d[0x60:0x64], d[0x31], struct.unpack_from("<I", d, 0x4C)[0]


def limpo(t):
    return re.sub(r"\W+", " ", t.lower()).strip()


def acusar(itens, chega, icones):
    """[(classe, itens, detalhe)]; itens = {arquivo: {d, nome, texto}}, so os que chegam a mao e se movem contam"""
    out, grupos = [], collections.defaultdict(list)
    for i in sorted(chega & itens.keys()):
        d, nome, texto = itens[i]["d"], itens[i]["nome"], itens[i]["texto"]
        marcas, cat = struct.unpack_from("<IH", d, 0x18)
        if not marcas & 4 or not nome:
            continue
        if cat in ARMAS and d[0x31] == 0:
            out.append(("SEM PERICIA", (i,), f"tipo {cat}"))
        o, n = struct.unpack_from("<IH", d, 0x64)
        for ic in {res(d[0x44:0x4C])} | {res(d[o + 56 * k + 4:o + 56 * k + 12]) for k in range(n)} - {""}:
            if ic and ic not in icones:
                out.append(("ICONE", (i,), ic))
        if not texto:
            out.append(("SEM TEXTO", (i,), ""))
        if cat in VESTE and i.lower() not in gemeas.IRMA:
            grupos[limpo(nome), limpo(texto)].append(i)
    for (nome, _), v in sorted(grupos.items()):
        if len({de_jogo(itens[i]["d"]) for i in v}) > 1:
            out.append(("REPETIDO", tuple(v), nome))
    return out


def motivo(classe, arquivos, motivos):
    """repetido: o motivo tem de valer para todos do grupo menos um, que e o de sempre"""
    for m in motivos:
        fora = [i for i in arquivos if not re.fullmatch(m["item"], i)]
        if m["classe"] == classe and len(fora) <= (classe == "REPETIDO") and len(fora) < len(arquivos):
            return m["motivo"]
    return None


def decidir(itens, chega, acusados, motivos):
    """({item: (decisao, porque)}, [acusado sem motivo])"""
    ruins, porque = [], {}
    for classe, arquivos, det in acusados:
        q = motivo(classe, arquivos, motivos)
        if not q:
            ruins.append((classe, arquivos, det))
        for i in arquivos:
            if porque.get(i, ("",))[0] != "DEFEITO":
                porque[i] = ("MOTIVO", q) if q else ("DEFEITO", f"{classe} {det}".strip())
    return {i: porque.get(i) or (("CONSERTADO", "componente 1270") if i in CONSERTADOS else ("FICA", "") if i in chega else ("INTERNO", "ninguem o poe na mochila")) for i in itens}, ruins


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--lista", type=Path)
    a = ap.parse_args(argv)
    l = Leitor(a.jogo)
    base, linhas = ip.ler_itens(l), ip.linhas_de_sorteio(l)
    f, _ = ip.fontes(l, lambda i: i not in base or base[i]["flags"] & 4)
    chega = {x for i in f for x in ip.abrir(i, linhas)}
    itens = {}
    for i in base:
        d = l.ler(i, "itm")
        itens[i] = {"d": d, "nome": base[i]["nome"], "texto": l.txt(struct.unpack_from("<i", d, 0x54)[0]) or l.txt(struct.unpack_from("<i", d, 0x50)[0])}
    motivos = json.loads(MOTIVOS.read_text(encoding="utf-8")) if MOTIVOS.exists() else []
    dec, ruins = decidir(itens, chega, acusar(itens, chega, set(l.nomes("bam"))), motivos)
    for classe, arquivos, det in ruins:
        print(f"{classe:12} {','.join(arquivos)}  {itens[arquivos[0]]['nome'][:40]}  {det}")
    print(f"{len(dec)} itens decididos: {dict(collections.Counter(x for x, _ in dec.values()).most_common())}; {len(ruins)} por consertar")
    if a.lista:
        a.lista.write_text("".join(f"{i}\t{itens[i]['nome']}\t{x}\t{q}\n" for i, (x, q) in sorted(dec.items())), encoding="utf-8")
    return int(bool(ruins))


if __name__ == "__main__":
    sys.exit(main())
