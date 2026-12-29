#!/usr/bin/env python3
"""bastarda2m.py - P308: a espada bastarda tambem se segura com as duas maos (Player's Handbook, tabela 44: 2d4 / 2d8 e velocidade 8 em duas maos; 1d8 / 1d12 e velocidade 6 em uma).

O motor nao tem arma de empunhadura dupla. Cada bastarda que se pode largar ganha a habilidade "Segurar com as duas maos", que a troca pela irma de duas maos; a irma tem a habilidade de volta e devolve a ORIGINAL.
E a mesma ideia do componente "Two-Handed Bastard Swords" da Tweaks Anthology; aqui o nome da irma e fixo (bastarda2m.json, so se acrescenta: o save guarda o nome), a velocidade e a do livro e a volta devolve o item verdadeiro, que as missoes procuram.
Fora: bastarda com poder contado por dia (Albruin, Purificadora +5, Legado de Amaunator, Espada de Ouropel): cada troca devolveria o poder gasto.
O motor cria o item trocado SEM identificar (visto em partida, 28/12): a habilidade liga a variavel global com o nome da irma, e o roteiro da campanha (uma vez por espada) identifica a que chegou.
O dado contra criaturas grandes (2d8) vem do dado_grande.py, que se instala depois e enxerga a irma.

Uso: python3 ferramentas/bastarda2m.py montar JOGO PASTA --tph ARQ     itens novos e mexidos, e o .tph dos textos (antes de instalar o componente 2100)
     python3 ferramentas/bastarda2m.py conferir JOGO                   saida 0 = toda bastarda que se larga tem a irma certa, ou esta entre as de fora
"""
import argparse
import json
import re
import struct
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
NOMES = AQUI / "bastarda2m.json"
BASTARDA, ESPADA = 89, 20
GOLPES = (48, 32, 20)  # por cima, corte e estocada: os da espada de duas maos depois do 1060
CAMPANHAS = ("baldur", "baldur25", "bdbaldur")  # os roteiros das tres campanhas, como no componente 300
FALA_1 = "Empunhadura: com esta espada na mão, a habilidade \"Segurar com as duas mãos\" a transforma em arma de duas mãos."
FALA_2 = ("Empunhadura: segurada com as duas mãos, sem escudo nem segunda arma. A habilidade \"Segurar com uma mão\" desfaz a troca; "
          "volte a uma mão antes de mostrar ou entregar a espada a alguém.")


def golpes(b):
    o, n = struct.unpack_from("<IH", b, 0x64)
    return [o + 0x38 * i for i in range(n)]


def serve(b):
    """None se nao e bastarda de uma mao que se larga; senao o motivo de ficar de fora, ou "" """
    if b[:4] != b"ITM " or len(b) < 0x72 or b[0x31] != BASTARDA or struct.unpack_from("<H", b, 0x1C)[0] != ESPADA:
        return None
    if struct.unpack_from("<I", b, 0x18)[0] & 6 != 4:
        return None
    hs = golpes(b)
    if not hs or b[hs[0]] != 1:
        return None
    if any(struct.unpack_from("<H", b, h + 0x22)[0] for h in hs):
        return "poder contado"
    if len(hs) > 2:
        return "sem lugar para a habilidade"
    return ""


def com_troca(b, tira, poe, icone, sinal):
    """o item com mais uma habilidade: poe o outro, tira a si mesmo e liga a variavel global `sinal`, que o roteiro le para identificar o que chegou"""
    b = bytearray(b)
    o, n, oe = struct.unpack_from("<IHI", b, 0x64)
    fim = o + 0x38 * n
    quantos = (len(b) - oe) // 0x30
    h = bytearray(0x38)
    h[0], h[1], h[2], h[0x0C] = 3, 1, 3, 5  # magica, so identificada, no botao de item, em quem usa
    h[4:12] = icone.encode().ljust(8, b"\0")
    struct.pack_into("<HHH", h, 0x1E, 3, quantos, 0)  # 3 efeitos, a partir do fim; sem carga: quantas vezes quiser
    struct.pack_into("<H", h, 0x0E, 1)
    struct.pack_into("<H", h, 0x2A, 1)
    b += b"".join(struct.pack("<HBBiIBBIBB8sIIiII", op, 1, 0, p1, 0, 1, 0, 0, 100, 0, r.upper().encode(), 0, 0, 0, 0, 0) for op, p1, r in ((122, 0, poe), (123, 0, tira), (265, 1, sinal)))
    b[fim:fim] = h
    struct.pack_into("<HI", b, 0x68, n + 1, oe + 0x38 if oe >= fim else oe)
    return bytes(b)


def roteiro(mapa):
    """o .baf dos roteiros de campanha: identifica a espada que a troca acabou de por na mochila, seja de quem for; quem nao a tem ignora a ordem"""
    return "\n".join(f'IF\n  Global("{d.upper()}","GLOBAL",1)\nTHEN\n  RESPONSE #100\n    SetGlobal("{d.upper()}","GLOBAL",0)\n'
                     + "".join(f'    ActionOverride(Player{k},SetItemFlags("{x}",IDENTIFIED,TRUE))\n' for k in range(1, 7) for x in (n, d))
                     + "    Continue()\nEND\n" for n, d in sorted(mapa.items()))


def irma(b):
    """a bastarda nas duas maos: marca, boneco, velocidade +2 e os golpes de cima para baixo"""
    b = bytearray(b)
    struct.pack_into("<I", b, 0x18, struct.unpack_from("<I", b, 0x18)[0] | 2)
    b[0x22:0x24] = b"S2"
    for h in golpes(b):
        if b[h] == 1:
            b[h + 0x12] = min(10, b[h + 0x12] + 2)
            struct.pack_into("<HHH", b, h + 0x2C, *GOLPES)
    return bytes(b)


def texto_1(t):
    t = re.sub(r"(?m)^( *Tipo: *)Duas mãos\b", r"\1Uma mão", t)  # duas do Icewind Dale 2 diziam o contrario do item
    return f"{t.rstrip()}\n\n{FALA_1}"


def texto_2(t):
    t = re.sub(r"(?m)^( *Tipo: *)(?:Uma mão|1[ -]mão|Duas mãos)", r"\1Duas mãos", t)
    t = re.sub(r"(?m)^( *)Fatos de Velocidade:", r"\1Fator de Velocidade:", t)  # erro de digitacao da ubswd1a: a velocidade ficava a de uma mao
    t = re.sub(r"(?m)^( *(?:Fator de )?Velocidade: *)(\d+)", lambda m: f"{m[1]}{min(10, int(m[2]) + 2)}", t)
    return f"{t.rstrip()}\n\n{FALA_2}"


def achar(l):
    """({item: bytes}, {item: motivo de fora})"""
    dentro, fora = {}, {}
    irmas = set(json.loads(NOMES.read_text()).values()) if NOMES.exists() else set()
    for n in l.nomes("itm"):
        if n in irmas:
            continue
        b = l.ler(n, "itm")
        m = serve(b)
        if m is not None:
            (fora if m else dentro)[n] = m or b
    return dentro, fora


def nomear(itens, mapa):
    """acrescenta os que faltam; nunca muda os que ja tem nome"""
    k = max((int(x[4:]) for x in mapa.values()), default=0)
    for n in sorted(itens):
        if n not in mapa:
            k += 1
            mapa[n] = f"uv2m{k:03}"
    return mapa


def montar(jogo, pasta, arq):
    from lojas_itens import Leitor
    l = Leitor(jogo)
    dentro, fora = achar(l)
    mapa = nomear(dentro, json.loads(NOMES.read_text()) if NOMES.exists() else {})
    NOMES.write_text(json.dumps(mapa, indent=1) + "\n")
    pasta.mkdir(parents=True)
    L = ["// bastarda2m.tph - P308, gerado na hora por ferramentas/bastarda2m.py montar; nao editar a mao", "COPY ~univo_eet/bastarda2m~ ~override~",
         "OUTER_SET uv_duas = RESOLVE_STR_REF(~Segurar com as duas mãos~)", "OUTER_SET uv_uma = RESOLVE_STR_REF(~Segurar com uma mão~)"]
    for n, b in dentro.items():
        dois, k = mapa[n], len(golpes(b))
        if l.ler(dois, "itm"):
            sys.exit(f"{dois}.itm ja existe: tire o componente antes de montar")
        (pasta / f"{n}.itm").write_bytes(com_troca(b, n, dois, "ISW2H01", dois))
        (pasta / f"{dois}.itm").write_bytes(com_troca(irma(b), dois, n, "ISW1H01", dois))
        for nome, faz, ref in ((n, texto_1, "uv_duas"), (dois, texto_2, "uv_uma")):
            falas = []
            for campo, onde in ((0x50, "UNIDENTIFIED_DESC"), (0x54, "DESC")):
                t = l.txt(struct.unpack_from("<i", b, campo)[0])
                if t and (campo == 0x54 or faz is texto_2):
                    if "~" in t:
                        sys.exit(f"{n}: til solto na descricao")
                    falas.append(f"  SAY {onde} ~{faz(t)}~")
            if falas:
                L += [f"COPY_EXISTING ~{nome}.itm~ ~override~", *falas]
            colunas = ["-1"] * 4
            colunas[k] = f"%{ref}%"
            L.append(f"ACTION_IF NOT FILE_CONTAINS_EVALUATED (~tooltip.2da~ ~^{nome}[ %TAB%]~) BEGIN APPEND ~tooltip.2da~ ~{nome.upper()} {' '.join(colunas)}~ END")
    baf = arq.with_suffix(".baf")
    baf.write_text(roteiro({n: mapa[n] for n in dentro}), encoding="utf-8")
    L += [f"EXTEND_TOP ~{c}.bcs~ ~univo_eet/lib/{baf.name}~" for c in CAMPANHAS]
    arq.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"{len(dentro)} bastardas com irma de duas maos; de fora: {fora}")
    return 0


def conferir(jogo):
    from lojas_itens import Leitor
    l, mapa, ruins = Leitor(jogo), json.loads(NOMES.read_text()), []
    dica = l.ler("tooltip", "2da").decode("latin1").lower()
    vistas, roteiros = 0, {c: l.ler(c, "bcs").lower() for c in CAMPANHAS}
    for n in l.nomes("itm"):
        b = l.ler(n, "itm")
        if n in mapa.values() or b[:4] != b"ITM " or len(b) < 0x72 or b[0x31] != BASTARDA:
            continue
        hs = golpes(b)
        trocas = [h for h in hs if b[h] == 3 and struct.unpack_from("<H", b, h + 0x1E)[0] in (2, 3) and efeito(b, h)[0] == (122, mapa.get(n, "?"))]
        limpo = b if not trocas else sem_ultima(b)
        m = serve(limpo)
        if m is None or m:
            continue
        vistas += 1
        d = l.ler(mapa.get(n, "?"), "itm")
        if not trocas or not d:
            ruins.append(f"{n}: sem a irma de duas maos")
            continue
        h1, h2 = golpes(b)[0], golpes(d)[0]
        if not struct.unpack_from("<I", d, 0x18)[0] & 2:
            ruins.append(f"{n}: a irma nao e de duas maos")
        if d[h2 + 0x12] != min(10, b[h1 + 0x12] + 2) or d[h2 + 0x16] != b[h1 + 0x16] or d[h2 + 0x18] != b[h1 + 0x18]:
            ruins.append(f"{n}: dado ou velocidade da irma")
        volta = efeito(d, golpes(d)[-1])
        if volta != [(122, n), (123, mapa[n]), (265, mapa[n])] or efeito(b, hs[-1])[1:] != [(123, n), (265, mapa[n])]:
            ruins.append(f"{n}: a troca nao fecha {volta}")
        ruins += [f"{c}.bcs: nao identifica a {n}" for c, r in roteiros.items() if f'"{n}"'.encode() not in r or f'"{mapa[n]}"'.encode() not in r]
        ruins += [f"{x}: sem o nome da habilidade" for x in (n, mapa[n]) if not re.search(rf"(?m)^{re.escape(x)}\s", dica)]
        t = l.txt(struct.unpack_from("<i", d, 0x54)[0]) or l.txt(struct.unpack_from("<i", d, 0x50)[0])  # a comum so tem o texto de nao identificada
        if FALA_2 not in t or re.search(r"(?m)^ *Tipo: *(Uma|1)", t):
            ruins.append(f"{n}: texto da irma")
    print(*ruins, f"{vistas} bastardas, {len(ruins)} erro(s)", sep="\n")
    return 1 if ruins or not vistas else 0


def efeito(b, h):
    """[(op, recurso)] de uma habilidade"""
    oe, = struct.unpack_from("<I", b, 0x6A)
    n, i = struct.unpack_from("<HH", b, h + 0x1E)
    return [(struct.unpack_from("<H", b, oe + 0x30 * k)[0], b[oe + 0x30 * k + 0x14:oe + 0x30 * k + 0x1C].split(b"\0")[0].decode("latin1").lower()) for k in range(i, i + n)]


def sem_ultima(b):
    b = bytearray(b)
    struct.pack_into("<H", b, 0x68, struct.unpack_from("<H", b, 0x68)[0] - 1)
    return bytes(b)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("acao", choices=["montar", "conferir"])
    ap.add_argument("jogo", type=Path)
    ap.add_argument("pasta", type=Path, nargs="?")
    ap.add_argument("--tph", type=Path)
    a = ap.parse_args(argv)
    if a.acao == "conferir":
        return conferir(a.jogo)
    if not a.pasta or not a.tph:
        ap.error("montar pede PASTA e --tph")
    return montar(a.jogo, a.pasta, a.tph)


if __name__ == "__main__":
    sys.exit(main())
