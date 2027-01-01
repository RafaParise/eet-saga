#!/usr/bin/env python3
"""poderes_dos_seis.py - P370 e P378, componente 2740: o que so cada um dos seis tem esta no jogo, chega a pessoa certa e cobre a regra inteira. So le.

Confere: as 18 pecas e as 3 que entregam o feitico no nivel 3; a marca UVSEIS nas seis fichas; a entrega nos roteiros do mundo; nenhuma outra ficha, item ou tabela de classe da uma delas; o SPECIFIC 236 (a Bodil) livre;
a Vigilancia da Astrid barra TODA magia de sono do jogo (faz dormir e pergunta se o alvo e elfo), e nenhuma sombra UVDnnn que nao seja sono, e o Passo da Mata da Elowen toda magia que prende e se chama Emaranhar ou Crescimento de Plantas.
Uso: python3 ferramentas/poderes_dos_seis.py JOGO      Saida 0 = tudo certo
"""
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import equipe_padrao as q  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

FICHAS = "OBBLADE", "OCTOTEMI", "ODSHADOW", "OEPRIEST", "OFSORCER", "OGBERSER"
PECAS = {f"UVS{i}{x}" for i in range(1, 7) for x in "HFP"} | {"UVS1G", "UVS2G", "UVS4G"}  # G: o feitico de tres deles, so no nivel 3
SONO_SEM_ELFO = {"BDSLEEP"}  # o Sono do cerco: magia, mas o autor nao perguntou pela raca; a sombra que ele lanca entra junto
SOMBRA = re.compile(r"UVD\d{3}")  # as do 1250: o numero muda a cada montagem
PLANTAS = "emaranhar", "crescimento de plantas"


def efeitos(d, passo=0x28):
    h, n, f = struct.unpack_from("<IHI", d, 0x64)
    for i in range(n):
        k, i0 = struct.unpack_from("<HH", d, h + passo * i + 0x1E)
        for p in range(f + 48 * i0, f + 48 * (i0 + k), 48):
            if p + 48 <= len(d):
                yield *struct.unpack_from("<HBBii", d, p), d[p + 20:p + 28].split(b"\0")[0].decode("latin1").upper()


def linhas_de_elfo(splprot):
    """as linhas do splprot que perguntam a raca: elfo ou meio-elfo"""
    return {i for i, x in enumerate(splprot.splitlines()[3:]) if len(x.split()) > 3 and x.split()[1].lower() in ("0x10c", "268") and x.split()[2] in ("2", "3")}


def conferir(jogo):
    l, ruins = Leitor(jogo), []
    falas = q.ler_tlk(next((jogo / "lang").glob("pt_[bB][rR]")) / "dialog.tlk")[1]
    elfo, barra, sono, planta = linhas_de_elfo(l.ler("splprot", "2da").decode("latin1")), {}, set(SONO_SEM_ELFO), set()
    for n in l.nomes("spl"):
        d = l.ler(n, "spl")
        if not d or len(d) < 0x72:
            continue
        N, e = n.upper(), list(efeitos(d))
        if N == "BDSLEEP":
            sono |= {x[5] for x in e if SOMBRA.fullmatch(x[5])}
        if N in PECAS:
            barra[N] = {x[5] for x in e if x[0] == 206}
            continue
        if any(x[0] == 39 for x in e) and any(x[0] in (318, 324) and x[4] in elfo for x in e):
            sono.add(N)
        r = struct.unpack_from("<i", d, 8)[0]
        if any(x[0] == 154 for x in e) and 0 <= r < len(falas) and falas[r][1].decode("utf8", "replace").lower() in PLANTAS:
            planta.add(N)
        ruins += [f"{N} tambem da {x[5]}" for x in e if x[0] in (146, 147, 148, 171, 326) and x[5] in PECAS]
    ruins += [f"falta {x}.spl" for x in sorted(PECAS - set(barra))]
    ha = {n.upper() for n in l.nomes("spl")}
    ruins += [f"a Vigilancia nao barra {x}" for x in sorted((sono & ha) - barra.get("UVS4P", set()))] + [f"o Passo da Mata nao barra {x}" for x in sorted(planta - barra.get("UVS2P", set()))]
    ruins += [f"a Vigilancia barra {x}, que nao e sono" for x in sorted(x for x in barra.get("UVS4P", set()) - sono if SOMBRA.fullmatch(x))]
    for i, f in enumerate(FICHAS, 1):
        c = jogo / "characters" / f"{f}.chr"
        d = c.read_bytes() if c.exists() else b""
        p = d.find(b"UVSEIS\0")
        if p < 0 or struct.unpack_from("<i", d, p - 0xA0 + 0x14)[0] != i:
            ruins.append(f"{f}.chr sem a marca UVSEIS = {i}")
    for m in "baldur", "baldur25", "bdbaldur":
        s = l.ler(m, "bcs")
        ruins += [f"{m}.bcs nao entrega UVS{i}P nos seis lugares" for i in range(1, 7) if s and s.count(b"UVS%dP" % i) < 6]
        ruins += [f"{m}.bcs nao entrega UVS{i}G nos seis lugares" for i in (1, 2, 4) if s and s.count(b"UVS%dG" % i) < 6]
    for n in l.nomes("cre"):
        d = l.ler(n, "cre")
        if d and len(d) > 0x2D4 and d[0x274] == 236:
            ruins.append(f"{n}.cre usa o SPECIFIC 236, que e da Bodil")
    for n in l.nomes("2da"):
        if n[:4].lower() == "clab" and any(x.encode() in l.ler(n, "2da").upper() for x in PECAS):
            ruins.append(f"{n}.2da da um poder dos seis a uma classe")
    return ruins, len(sono & ha), len(planta)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    r, s, p = conferir(Path(sys.argv[1]))
    print(f"{len(PECAS)} pecas; {s} magias de sono e {p} de planta conferidas; {len(r)} defeito(s)", *r, sep="\n  ")
    sys.exit(bool(r))
