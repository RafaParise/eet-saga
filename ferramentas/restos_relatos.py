#!/usr/bin/env python3
"""restos_relatos.py JOGO - P174: diario, Sete Sois, pagina das magias dos companheiros e forca no arremesso (componente 1630). So le; saida 0 = certo (~3 s)"""
import struct
import sys
from pathlib import Path

ARREMESSO = ("t-dagg02", "t-dagg03", "cdrdagg")
SCAR = b'GlobalGT("TalkedToScar","GLOBAL",0)'


def sem_forca(b):
    """arremesso (tipo 2) sem nada que some a forca ao dano: nem as marcas do motor (CGameSprite::Damage testa 1 e 4), nem o vigia do 2280 (efeito 272 UVFLVD ou UVFLVQ ao vestir), que troca a marca pela forca com limite"""
    o, n, e, i, q = struct.unpack_from("<IHIHH", b, 0x64)
    if any(b[p:p + 2] == b"\x10\1" and b[p + 20:p + 28].rstrip(b"\0").lower() in (b"uvflvd", b"uvflvq") for p in range(e + 48 * i, e + 48 * (i + q), 48)):
        return []
    return [i for i in range(n) if b[o + 56 * i] == 2 and not struct.unpack_from("<I", b, o + 56 * i + 0x26)[0] & 5]


def fora_da_pagina(b, circulo):
    """[(magia, circulo, pagina)] das magias conhecidas de mago e sacerdote; circulo(nome) -> 1 a 9 ou None"""
    o, n = struct.unpack_from("<II", b, 0x2a0)
    out = []
    for i in range(n):
        m, nivel, tipo = struct.unpack_from("<8sHH", b, o + 12 * i)
        m = m.split(b"\0")[0].decode("latin1").lower()
        if tipo < 2 and (c := circulo(m)) and c - 1 != nivel:
            out.append((m, c, nivel + 1))
    return out


def condicoes(b, falas):
    """{fala da resposta: condicao} de um .dlg"""
    nt, ot = struct.unpack_from("<II", b, 0x10)
    ott = struct.unpack_from("<I", b, 0x20)[0]
    out = {}
    for i in range(nt):
        fl, fala, _, cond = struct.unpack_from("<IiiI", b, ot + 32 * i)
        if fl & 1 and fala in falas:
            p, t = struct.unpack_from("<II", b, ott + 8 * cond) if fl & 2 else (0, 0)
            out[fala] = b[p:p + t]
    return out


def conferir(jogo):
    tem = {p.name.lower(): p for p in (Path(jogo) / "override").iterdir()}
    ruim, vistos = [], {}

    def circulo(m):
        if m not in vistos:
            p = tem.get(f"{m}.spl")
            vistos[m] = struct.unpack_from("<I", p.read_bytes(), 0x34)[0] if p else None
        return vistos[m]
    if b"uvEstadoDaMissao(quest" not in tem["ui.menu"].read_bytes() or "m_uvdiar.lua" not in tem:
        ruim.append("diario: a missao fecha para sempre na primeira anotacao que conclui")
    cs = condicoes(tem["doppsm.dlg"].read_bytes(), (200988, 200991))
    ruim += [f"Sete Sois: a resposta {f} aparece antes do Scar" for f in (200988, 200991) if SCAR not in cs.get(f, b"")]
    juntam = {x.split()[0].lower() for x in tem["pdialog.2da"].read_text(errors="replace").splitlines()[3:] if x.split()}
    for n, p in sorted(tem.items()):
        if n.endswith(".cre") and (b := p.read_bytes())[:8] == b"CRE V1.0" and b[0x280:0x2a0].split(b"\0")[0].decode("latin1").lower() in juntam:
            ruim += [f"{n}: {m} e do circulo {c} e esta na pagina {q}" for m, c, q in fora_da_pagina(b, circulo)]
    ruim += [f"{n}: arremesso sem a forca" for n in ARREMESSO if f"{n}.itm" in tem and sem_forca(tem[f"{n}.itm"].read_bytes())]
    return ruim


def main(argv=None):
    ruim = conferir((argv or sys.argv[1:])[0])
    print(*ruim, f"{len(ruim)} por consertar", sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
