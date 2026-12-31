#!/usr/bin/env python3
"""algoz_iwd2.py - P19, componente 2630: as armas Algoz e mata-gigantes do Icewind Dale 2 dao o +2 de ataque ao DONO e so contra o tipo da descricao, e a Faca da Chama da 5 (so le).
Nenhum item chama mais a ZZL6MA.eff (o +2 que ia para o inimigo); quem chama a UVALG1 ou a UVALG2 leva o opcode 178 no dono; as duas magias dao 2d6+2 e 1d6+2; nenhuma adaga do icone IDAGGM0 da 10 de resistencia.
Fontes e medidas: ITENS-IWD2-DECISOES.md (univo-core). Uso: python3 ferramentas/algoz_iwd2.py JOGO     saida 0 = certo; 1 = ha diferenca
"""
import struct
import sys

from lojas_itens import Leitor, res

DADOS = {"uvalg1": (2, 2, 6), "uvalg2": (2, 1, 6)}  # soma, dados, faces


def efeitos(d):
    """deslocamento de cada efeito do item, os de vestir e os dos ataques"""
    ph, nh, pf, i, n = struct.unpack_from("<IHIHH", d, 0x64)
    fim = max([i + n] + [sum(struct.unpack_from("<HH", d, ph + 56 * k + 0x1E)) for k in range(nh)])
    return [o for o in range(pf, pf + 48 * fim, 48) if o + 48 <= len(d)]


def julga(n, d):
    """[o que esta errado] num item"""
    ef = [(struct.unpack_from("<H", d, o)[0], d[o + 2], *struct.unpack_from("<ii", d, o + 4), res(d[o + 20:o + 28]).lower(), struct.unpack_from("<i", d, o + 44)[0]) for o in efeitos(d)]
    f = [f"{n}: ainda chama a ZZL6MA"] if any(x[0] == 177 and x[4] == "zzl6ma" for x in ef) else []
    if any(x[0] == 326 and x[4] in DADOS for x in ef):
        dono = [x for x in ef if x[0] == 178 and x[1] == 1 and x[5] == 2 and x[2]]
        f += [] if len(dono) == 1 else [f"{n}: {len(dono)} efeito(s) de +2 no dono, devia ser 1"]
        f += [f"{n}: a magia de mata-gigantes vale contra {x[2]}, e nao contra gigante" for x in ef if x[4] == "uvalg2" and x[2:4] != (142, 104)]
    if struct.unpack_from("<H", d, 0x1C)[0] == 16 and res(d[0x3A:0x42]).upper() == "IDAGGM0" and any(x[0] == 166 and x[2] == 10 for x in ef):
        f.append(f"{n}: resistencia a magia 10, devia ser 5")
    return f


def faltas(l):
    usam = 0
    for n in l.nomes("itm"):
        d = l.ler(n, "itm") or b""
        if len(d) > 0x71:
            usam += b"UVALG" in d.upper()
            yield from julga(n, d)
    if not usam:
        yield "nenhum item chama a UVALG1: o 2630 nao entrou"
    for n, quer in DADOS.items():
        d = l.ler(n, "spl") or b""
        o = struct.unpack_from("<I", d, 0x6A)[0] if len(d) > 0x72 else 0
        da = (struct.unpack_from("<i", d, o + 4)[0], *struct.unpack_from("<II", d, o + 28)) if o and len(d) >= o + 48 else None
        if da != quer:
            yield f"{n}.spl: da {da}, devia {quer}"


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1].startswith("-"):
        raise SystemExit(__doc__)
    f = list(faltas(Leitor(sys.argv[1])))
    print("\n".join(f) or "certo: Algoz, mata-gigantes e Faca da Chama")
    sys.exit(bool(f))
