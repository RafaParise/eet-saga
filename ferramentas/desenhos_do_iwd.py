#!/usr/bin/env python3
"""desenhos_do_iwd.py - P344, componente 2340: em quem recebe a magia e no projetil, o desenho que ela tem no Icewind Dale EE (docs/DESENHO-DAS-MAGIAS.md).

montar JOGO PASTA   grava as magias, as armas de toque e os desenhos prontos, e desenhos.tph, com o que o jogo tem AGORA; nao mexe no jogo
conferir JOGO       refaz a conta no jogo instalado: nenhuma magia ainda por mudar, todo desenho presente e igual ao do Icewind Dale
Regra (folhas olhadas em 29/12): so se troca CLARAO (141, ou 215 que dura ate 6 s); o que dura com a magia fica. Desenho especifico do Icewind Dale toma o lugar do nosso.
O generico dele (um por escola) toma o lugar do brilho por numero (141); a figura propria da saga (olho, asas, pedra) fica, e o generico vai junto.
Alvo, salvaguarda, resistencia, poder e chance sao os do clarao que ja estava la. Fora dos livros so muda a magia de mesmo nome que ja tinha desenho: as outras sao pecas internas.
Projetil: um novo por par (uvprNNN), com raio, alvos, velocidade e repeticoes NOSSOS e a figura dele. Nuvem e teia entram: o motor espalha as pecas dele pelo nosso raio.
Ficam como estao os de tipo diferente, os de figura unica de outro tamanho e os que alguem barra por numero, menos os quatro de NO_LUGAR, que mudam dentro do proprio arquivo.
"""
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import desenho_da_magia as dm  # noqa: E402
from elemento_da_magia import LANCA  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

GENERICO = {"abjurh", "alterh", "invoch", "enchah", "illush", "divinh", "necroh", "conjuh", "#gendivi"}
CLARAO = 6  # segundos
NO_LUGAR = {"cloud", "cloudkil", "lightb", "scorcher"}  # ha imunidade a eles por numero, e so a familia da magia os usa: muda a figura dentro do proprio arquivo
LIVRO = re.compile(r"sp(wi|pr)[1-9]\d\d")


def campo(e, forma, p):
    return struct.unpack_from(forma, e, p)[0]


def recurso(e):
    return e[20:28].split(b"\0")[0].decode("latin-1").lower()


def clarao(e):
    """brilho curto em quem recebe"""
    op, tempo, dura = campo(e, "<H", 0), e[12], campo(e, "<I", 14)
    return op == 141 or op == 215 and (tempo in (1, 4, 7) or tempo == 0 and dura <= CLARAO)


def ler(d, hab):
    """(cabeca, [habilidade], [efeitos do comeco], [[efeitos de cada habilidade]]) de um .spl (hab 40) ou .itm (56)"""
    o, n, f, i0, q0 = struct.unpack_from("<IHIHH", d, 0x64)
    pega = lambda i, q: [d[f + 48 * k:f + 48 * k + 48] for k in range(i, i + q)]  # noqa: E731
    hs = [d[o + hab * k:o + hab * k + hab] for k in range(n)]
    return d[:min(o, f)], hs, pega(i0, q0), [pega(*struct.unpack_from("<HH", h, 0x1E)[::-1]) for h in hs]


def escrever(cabeca, hs, comeco, efs):
    out, soma = bytearray(cabeca), len(comeco)
    o = len(cabeca)
    struct.pack_into("<IHIHH", out, 0x64, o, len(hs), o + sum(map(len, hs)), 0, len(comeco))
    for h, e in zip(hs, efs):
        h = bytearray(h)
        struct.pack_into("<HH", h, 0x1E, len(e), soma)
        soma += len(e)
        out += h
    return bytes(out) + b"".join(comeco) + b"".join(x for e in efs for x in e)


def novo(molde, dele):
    """o desenho dele (modo, tempo, duracao, nome) nas condicoes do molde"""
    e = bytearray(molde)
    struct.pack_into("<H", e, 0, 215)
    e[4:13] = dele[4:13]
    e[14:18] = dele[14:18]
    e[20:28] = dele[20:28]
    e[28:36] = bytes(8)
    e[44:48] = bytes(4)
    return bytes(e)


condicao = lambda e: (e[2], bytes(e[18:20]), bytes(e[36:44]))  # noqa: E731  alvo, chance, salvaguarda


def trocar(nossos, deles, nascer):
    """os efeitos de uma habilidade com o clarao do Icewind Dale; nascer = pode ganhar um onde nao havia nenhum"""
    deles = [e for e in deles if clarao(e) and recurso(e) and e[18:20] == b"\x64\x00"]
    meus = [k for k, e in enumerate(nossos) if clarao(e)]
    nomes = [recurso(e) for e in deles]
    if not deles or set(nomes) <= {recurso(nossos[k]) for k in meus}:
        return nossos
    if not meus:
        return nossos + deles if nascer else nossos
    so_generico = set(nomes) <= GENERICO
    saem = [k for k in meus if campo(nossos[k], "<H", 0) == 141 or not so_generico]
    molde = nossos[(saem or meus)[0]]
    saem = [k for k in saem if condicao(nossos[k]) == condicao(molde)]  # brilho com outra condicao diz outra coisa: fica
    onde = (saem or meus)[0]
    out = []
    for k, e in enumerate(nossos):
        if k == onde:
            out += [novo(molde, x) for x in deles]
        if k not in saem:
            out.append(e)
    return out


def do_nivel(cabecas, efs, nivel):
    """os efeitos da habilidade dele que vale neste nivel"""
    bons = [e for h, e in zip(cabecas, efs) if campo(h, "<H", 0x10) <= nivel]
    return bons[-1] if bons else efs[0] if efs else []


def lanca_desenho(l, efs, fundo=0):
    """um feitico que esta magia lanca ja desenha em quem recebe"""
    for e in efs:
        if len(e) == 48 and campo(e, "<H", 0) in LANCA and (d := l.ler(recurso(e), "spl")) and len(d) >= 0x72:
            sub = [x for y in ler(d, 40)[3] for x in y]
            if any(clarao(x) for x in sub if len(x) == 48) or fundo < 2 and lanca_desenho(l, sub, fundo + 1):
                return True
    return False


def plano(a, i):
    """({(nome, extensao): conteudo novo}, {desenhos}, [magia que fica como esta e o motivo])"""
    la, muda, artes, fica = {}, {}, set(), []
    for n in dm.magias(i):
        if t := dm.titulo(i, n):
            la.setdefault(t.lower(), n)
    for n in sorted(a.nomes("spl")):
        d = a.ler(n, "spl")
        if len(d) < 0x72 or not (t := dm.titulo(a, n)):
            continue
        t, livro = t.lower(), bool(LIVRO.fullmatch(n))
        par = n if livro and i.ler(n, "spl") and dm.titulo(i, n).lower() == t else la.get(t)
        if not par:
            continue
        cab, hs, comeco, efs = ler(d, 40)
        _, hd, _, ed = ler(i.ler(par, "spl"), 40)
        if any(len(x) != 48 for e in [*efs, comeco] for x in e):
            fica.append(f"{n}: arquivo com efeitos cortados")
            continue
        novos = []
        for h, e in zip(hs, efs):
            deles = do_nivel(hd, ed, campo(h, "<H", 0x10))
            meus = [x for x in e if clarao(x)]
            arma = next((recurso(x) for x in e if campo(x, "<H", 0) == 111), "")
            toque = [x for x in deles if clarao(x) and x[2] == 2 and x[18:20] == b"\x64\x00" and recurso(x)]
            if arma and toque and all(x[2] == 1 for x in meus):  # aqui a magia poe uma arma na mao: o desenho de quem recebe vai no golpe dela
                if (w := muda.get((arma, "itm")) or a.ler(arma, "itm")) and (z := no_golpe(w, toque)):
                    if z != w:
                        muda[arma, "itm"] = z
                    artes |= {recurso(x) for x in toque}
                novos.append(e)
                continue
            nascer = livro and not meus
            if nascer and any(clarao(x) for x in deles) and lanca_desenho(a, e):
                fica.append(f"{n}: o feitico que ela lanca ja desenha")
                nascer = False
            f = trocar(e, deles, nascer)
            if meus or nascer:
                artes |= {recurso(x) for x in f if clarao(x) and campo(x, "<H", 0) == 215} & {recurso(x) for x in deles}
            novos.append(f)
        if novos != efs:
            muda[n, "spl"] = escrever(cab, hs, comeco, novos)
    return muda, artes, sorted(set(fica))


def numeros(l):
    """{numero no projectl.ids: nome}"""
    return {int(x, 0): n.lower() for x, n in re.findall(r"(?m)^\s*(0x[0-9A-Fa-f]+|\d+)\s+(\S+)", l.ler("projectl", "ids").decode("latin-1"))}


def citados(l):
    """os projeteis de que alguem e imune (83) ou que alguem reflete (197), por numero: um numero novo furaria a protecao"""
    out = set()
    for x in ("spl", "itm"):
        for n in l.nomes(x):
            d = l.ler(n, x)
            if len(d) >= 0x72:
                out |= {campo(d, "<i", p + 8) for p in range(campo(d, "<I", 0x6A), len(d) - 47, 48) if campo(d, "<H", p) in (83, 197)}
    for n in l.nomes("eff"):
        d = l.ler(n, "eff")
        if len(d) == 272 and campo(d, "<I", 0x10) in (83, 197):
            out.add(campo(d, "<i", 0x20))
    return out


def som(a, i, d):
    """os sons e figuras que um .pro novo cita e a saga nao tem"""
    return {(n, x): v for o, x in ((0x10, "wav"), (0x18, "wav"), (0x208, "wav"), (0x238, "wav"), (0x104, "bam"), (0x10C, "bam")) if len(d) > o + 8 and (n := texto(d, o)) and not a.ler(n, x) and (v := i.ler(n, x))}


def plano_projeteis(a, i, muda):
    """(muda com o projetil novo em cada magia, {nome: (numero, .pro)}, {figuras de area}, [o que fica e o motivo])"""
    na, ni, muda = numeros(a), numeros(i), dict(muda)
    la, pros, artes, fica, feitos = {}, {}, set(), {}, {}
    for n in dm.magias(i):
        if t := dm.titulo(i, n):
            la.setdefault(t.lower(), n)
    presos = citados(a)
    velhos = sum(x.startswith("uvpr") for x in na.values())
    for n in sorted(a.nomes("spl")):
        d = a.ler(n, "spl")
        if len(d) < 0x72 or not (t := dm.titulo(a, n)):
            continue
        par = n if LIVRO.fullmatch(n) and i.ler(n, "spl") and dm.titulo(i, n).lower() == t.lower() else la.get(t.lower())
        if not par:
            continue
        d = muda.get((n, "spl"), d)
        cab, hs, comeco, efs = ler(d, 40)
        hd = ler(i.ler(par, "spl"), 40)[1]
        if not hd:
            continue
        novas = []
        for h in hs:
            dele = do_nivel(hd, hd, campo(h, "<H", 0x10))
            x, y = na.get(campo(h, "<H", 0x26) - 1, ""), ni.get(campo(dele, "<H", 0x26) - 1, "")
            if not x or not y or x.startswith("uvpr") or campo(h, "<H", 0x26) < 2 or campo(dele, "<H", 0x26) < 2:
                novas.append(h)
                continue
            if campo(h, "<H", 0x26) - 1 in presos and x not in NO_LUGAR:
                fica[x, y] = "ha imunidade a este projetil, por numero"
                novas.append(h)
                continue
            if (x, y) not in feitos:
                p, porque = projetil(a.ler(x, "pro"), i.ler(y, "pro"))
                if porque:
                    feitos[x, y] = None
                    if porque != "igual":
                        fica[x, y] = porque
                elif x in NO_LUGAR:
                    feitos[x, y] = None
                    if (x, "pro") not in muda:  # a primeira magia de livro que o usa diz o par
                        muda[x, "pro"] = p
                        artes |= {z for c in (0x21C, 0x228, 0x230) if len(p) >= 0x300 and (z := texto(p, c))}
                        muda |= som(a, i, p)
                else:
                    k = len(pros) + 1
                    nome, num = f"uvpr{velhos + k:03}", max(na) + k
                    pros[nome] = (num, p)
                    feitos[x, y] = num
                    artes |= {z for c in (0x21C, 0x228, 0x230) if len(p) >= 0x300 and (z := texto(p, c))}
                    muda |= som(a, i, p)
            if num := feitos[x, y]:
                h = bytearray(h)
                struct.pack_into("<H", h, 0x26, num + 1)
                h = bytes(h)
            novas.append(h)
        if novas != hs:
            muda[n, "spl"] = escrever(cab, novas, comeco, efs)
    return muda, pros, artes, [f"{x} por {y}: {m}" for (x, y), m in sorted(fica.items())]


def no_golpe(d, deles):
    """a arma com o desenho em quem ela acerta; None se nao golpeia"""
    cab, hs, comeco, efs = ler(d, 56)
    if not any(h[0] == 1 for h in hs):
        return None
    pronto = [e + [x for x in deles if recurso(x) not in {recurso(y) for y in e}] if h[0] == 1 else e for h, e in zip(hs, efs)]
    return d if pronto == efs else escrever(cab, hs, comeco, pronto)


def texto(d, o):
    return d[o:o + 8].split(b"\0")[0].decode("latin-1").lower()


def projetil(o, t):
    """(nosso .pro com a figura dele, motivo de nao dar)"""
    if len(o) < 0x200 or len(t) < 0x200:
        return None, "um dos lados nao tem figura"
    tipo = campo(o, "<H", 8)
    if tipo != campo(t, "<H", 8):
        return None, "tipo diferente"
    n = bytearray(o)
    if texto(t, 0x104) or campo(t, "<H", 0x28):  # o dele aparece voando: faisca, som e figura do voo; senao fica o nosso voo
        n[0x0C:0x10], n[0x28:0x2C], n[0x100:0x200] = t[0x0C:0x10], t[0x28:0x2C], t[0x100:0x200]
        n[0x10:0x18] = t[0x10:0x18] if texto(t, 0x10) else o[0x10:0x18]
        n[0x18:0x28] = t[0x18:0x28] if texto(t, 0x18) or texto(t, 0x20) else o[0x18:0x28]
    if tipo == 3:
        if len(o) < 0x300 or len(t) < 0x300:
            return None, "area cortada"
        ro, rt = campo(o, "<H", 0x206), campo(t, "<H", 0x206)
        pecas = t[0x217] == 254 and (texto(t, 0x228) or texto(t, 0x230))  # o motor espalha pecas pequenas pelo raio, que e o nosso
        if (o[0x216] != 1 or t[0x216] != 1) and not pecas:
            return None, "repete no chao sem pecas que se espalhem"
        if not pecas and abs(ro - rt) * 4 > ro:
            return None, f"a figura dele e de raio {rt} e a area e de {ro}"
        if campo(t, "<H", 0x214) or campo(t, "<H", 0x200) & 0x10 or campo(t, "<H", 0x21A) not in (0, 1, 79, campo(o, "<H", 0x21A)):
            return None, "a explosao dele usa outro projetil"
        if pecas:
            n[0x226:0x300] = t[0x226:0x300]
            n[0x212:0x216], n[0x217:0x224] = t[0x212:0x216], t[0x217:0x224]
            struct.pack_into("<H", n, 0x200, campo(o, "<H", 0x200) & ~0x430 | campo(t, "<H", 0x200) & 0x420)
        elif texto(t, 0x21C):  # figura de area: entra ela, sai o anel de faiscas
            struct.pack_into("<H", n, 0x200, campo(o, "<H", 0x200) & ~0x430 | campo(t, "<H", 0x200) & 0x420)
            n[0x212:0x216], n[0x217:0x224] = t[0x212:0x216], t[0x217:0x224]
        if texto(t, 0x208) and (pecas or texto(t, 0x21C)):
            n[0x208:0x210] = t[0x208:0x210]
    return bytes(n), "" if bytes(n) != o else "igual"


def arquivos(a, i, artes):
    """{(nome, extensao): conteudo} dos desenhos do Icewind Dale. A figura (.bam) e sempre a dele, de contorno suave; o .vvc e o som so quando a saga nao tem: os dela ja tocam o som que outras magias esperam"""
    out = {}
    for n in sorted(artes):
        v = i.ler(n, "vvc")
        bam = texto(v, 8) if v else n
        if v:
            out[n, "vvc"] = a.ler(n, "vvc") or v
        if b := i.ler(bam, "bam"):
            out[bam, "bam"] = b
        for p in (0x78, 0x80, 0x98):
            if v and (s := v[p:p + 8].split(b"\0")[0].decode("latin-1").lower()) and (w := i.ler(s, "wav")):
                out[s, "wav"] = a.ler(s, "wav") or w
    return out


def montar(jogo, pasta):
    a, i, pasta = Leitor(jogo), Leitor(dm.IWD), Path(pasta)
    muda, artes, fica = plano(a, i)
    muda, pros, artes2, fica2 = plano_projeteis(a, i, muda)
    artes, fica = artes | artes2, fica + fica2
    linhas_ids = "".join(f"APPEND ~projectl.ids~ ~{k} {n}~\nAPPEND ~missile.ids~ ~{k + 1} {n}~\n" for n, (k, _) in pros.items())
    muda |= {(n, "pro"): d for n, (_, d) in pros.items()}
    muda |= {k: v for k, v in arquivos(a, i, artes).items() if a.ler(*k) != v}
    if not muda:
        print("nada a mudar")
        return 1
    pasta.mkdir(parents=True, exist_ok=True)
    for (n, x), d in muda.items():
        (pasta / f"{n}.{x}").write_bytes(d)
    linhas = "\n".join(f"  ~univo_eet/desenhos/{n}.{x}~ ~override~" for n, x in sorted(muda))
    (pasta / "desenhos.tph").write_text(f"// gerado por ferramentas/desenhos_do_iwd.py montar: nao editar\nCOPY\n{linhas}\n{linhas_ids}", encoding="utf-8")
    conta = {x: sum(k[1] == x for k in muda) for x in ("spl", "itm", "pro", "vvc", "bam", "wav")}
    print(conta, len(artes), "desenhos;", len(fica), "ficam:", "; ".join(fica))
    return 0


def conferir(jogo):
    a, i = Leitor(jogo), Leitor(dm.IWD)
    muda, artes, fica = plano(a, i)
    muda, pros, artes2, fica2 = plano_projeteis(a, i, muda)
    artes, fica = artes | artes2, fica + fica2
    ruim = [f"{n}.pro: falta" for n in pros] + [f"{n}.{x}: falta o desenho do Icewind Dale" for n, x in sorted(muda)]
    ruim += [f"{n}.{x}: falta ou difere do do Icewind Dale" for (n, x), d in arquivos(a, i, artes).items() if a.ler(n, x) != d]
    if not artes:
        ruim.append("nenhum desenho do Icewind Dale achado: a leitura nao vale")
    print(*ruim[:40], *fica, sep="\n")
    print(f"{len(artes)} desenhos, {len(ruim)} problema(s)")
    return int(bool(ruim))


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "montar":
        sys.exit(montar(Path(sys.argv[2]), sys.argv[3]))
    if len(sys.argv) == 3 and sys.argv[1] == "conferir":
        sys.exit(conferir(Path(sys.argv[2])))
    sys.exit(__doc__)
