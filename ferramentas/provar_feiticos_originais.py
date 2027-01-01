#!/usr/bin/env python3
"""provar_feiticos_originais.py - P398 a P400, componente 2830, em partida: a nevoa fere 4, 8 e 16 por rodada, o Abi-Dalzim cresce com o nivel e a Furia Animal enlouquece?

Partida n: no lugar aberto (BG5600), a nevoa de antes e a de agora caem cada uma sobre um alvo parado, e no meio o Abi-Dalzim de antes (nivel 14) e o de agora (niveis 14 e 30) caem sobre os mesmos sete alvos, com um save entre um e outro: a vida perdida
diz o dano. Partida f: doze criaturas lancam em si a Furia de agora e quatro a de antes; o filho de prova tira 1000 de vida de quem e sorteado, e o save guarda a conta. Um save a cada 7 s.
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_feiticos_originais.py COPIA DESTINO [--so-comparar]      ~5 min (a nevoa dura 15 rodadas de relogio)
  A copia precisa do 2830: o de antes sai da copia de seguranca do WeiDU (univo_eet/backup/2830). Nada fica na copia.
Saida 0 = tudo certo; 1 = algo fora; 2 = falta prova.
"""
import argparse
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lugar_aberto as la  # noqa: E402
import provar_estados as pe  # noqa: E402
import provar_invocados as pi  # noqa: E402
import provar_risco as risco  # noqa: E402
import saves_rapidos as sr  # noqa: E402
from lojas_itens import Leitor  # noqa: E402
from provar_prazos_originais import falta  # noqa: E402

q, E = pi.q, pi.E
VIDA, LOUCURA = 30000, 1000
NEVOA = {"uvqn0": ("uvznev0", (200, 520)), "uvqn1": ("uvznev1", (900, 300))}  # de antes e de agora; o alvo e uvqa + o numero
SECA = {"uvqs0": ("uvzsec0", 14), "uvqs1": ("uvzsec1", 14), "uvqs2": ("uvzsec1", 30)}
RUINS, BONS, MORTO = ("uvqr0", "uvqr1", "uvqr2", "uvqr3"), ("uvqb0", "uvqb1", "uvqb2"), "uvqm0"
MEIO = (550, 250)
LOUCOS = {f"uvqf{k:x}": "uvzfur1" for k in range(12)} | {f"uvqg{k}": "uvzfur0" for k in range(4)}
SAVES_N, SAVES_F = 20, 16
DEGRAUS = [0, 4, 12] + [12 + 16 * k for k in range(1, 14)]  # 15 pulsos: 220 no fim


def montar(copia):
    l, g = Leitor(copia), copia / "univo_eet/backup/2830"
    velho = {p.stem.lower(): p.read_bytes() for p in g.iterdir() if p.suffix.lower() == ".spl"}
    molde = bytearray(q.mm.alvo(q.mm.gm.Leitor(copia), "a"))
    molde[0x59:0x64] = bytes(11)  # sem resistencia nenhuma

    def gente(nome, lado, nivel=1, salva=10, geral=None):
        f = bytearray(pe.ficha(bytes(molde), nome, lado, vida=(VIDA, VIDA), scripts=()))
        f[0x234:0x237], f[0x273], f[0x54:0x59] = bytes((nivel, 1, 1)), 1, struct.pack("5b", *[salva] * 5)
        if geral:
            f[0x271] = geral
        return bytes(f)
    arq = {f"{c}.cre": gente(c, pe.EQUIPE, 14) for c in NEVOA} | {f"uvqa{k}.cre": gente(f"uvqa{k}", pe.INIMIGO, salva=40) for k in (0, 1)}
    arq |= {f"{c}.cre": gente(c, pe.EQUIPE, n) for c, (_, n) in SECA.items()}
    arq |= {f"{c}.cre": gente(c, pe.INIMIGO, salva=40) for c in RUINS} | {f"{c}.cre": gente(c, pe.INIMIGO, salva=0) for c in BONS}
    arq |= {f"{MORTO}.cre": gente(MORTO, pe.INIMIGO, salva=40, geral=4)} | {f"{c}.cre": gente(c, pe.NEUTRO) for c in LOUCOS}
    filho = bytearray(l.ler("iwpr517b", "spl"))
    fo = struct.unpack_from("<I", filho, 0x6A)[0]
    marca = bytearray(filho[fo:fo + 0x30])  # a mesma chance da loucura
    struct.pack_into("<H", marca, 0, 12)
    struct.pack_into("<iI", marca, 4, LOUCURA, 4194304)
    marca[12] = 1
    struct.pack_into("<I", marca, 14, 0)
    n = struct.unpack_from("<H", filho, 0x72 + 0x1E)[0]
    struct.pack_into("<H", filho, 0x72 + 0x1E, n + 1)
    seca = l.ler("idwi805", "spl").replace(b"IDWI805\0", b"UVZSEC1\0").replace(b"idwi805\0", b"uvzsec1\0")
    arq |= {"uvznev0.spl": velho["idwi019"], "uvznev1.spl": l.ler("idwi019", "spl"), "uvzsec0.spl": velho["idwi805"], "uvzsec1.spl": seca,
            "uvzfur0.spl": velho["iwpr517"], "uvzfur1.spl": l.ler("iwpr517", "spl"), "uvzfur1b.spl": bytes(filho + marca)}
    are = bytearray(l.ler("bg5600", "are"))
    are[0x14] &= 0xFE
    return arq | {pi.AREA: bytes(are)}


def nasce(n, x, y):
    return E(f'ActionOverride(Player1,CreateCreature("{n}",[{x}.{y}],0))')


def lanca(c, spl, ponto):
    return E(f'ActionOverride("{c}",ReallyForceSpellPointRES("{spl}",[{ponto[0]}.{ponto[1]}]))')


def salvas(de, ate, espera):
    return [x for k in range(de, ate) for x in ((espera, pe.SALVA), (900, f"uvLog('salva{k}.')"))]


def fases():
    longe = E("ActionOverride(Player1,JumpToPoint([150.850]))")
    gente = [nasce(c, p[0] + 60, p[1] - 60) for c, (_, p) in NEVOA.items()] + [nasce(f"uvqa{c[-1]}", *p) for c, (_, p) in NEVOA.items()]
    gente += [nasce(c, MEIO[0] - 60 + 60 * k, MEIO[1] + 260) for k, c in enumerate(SECA)] + [nasce(c, MEIO[0] - 120 + 34 * k, MEIO[1]) for k, c in enumerate((*RUINS, *BONS, MORTO))]
    n = [*la.fases(longe), (2500, " ".join(gente)), (6000, pe.SALVA), (900, "uvLog('salva0.')")]
    for k, (c, (spl, _)) in enumerate(SECA.items()):
        n += [(11000, lanca(c, spl, MEIO)), *salvas(k + 1, k + 2, 900)]  # o tempo de cada passo e a espera DEPOIS dele: com 600 aqui o save saia antes de o feitico cair (01/01/2027)
    n += [(600, " ".join(lanca(c, s, p) for c, (s, p) in NEVOA.items())), *salvas(4, SAVES_N, 6500), (2500, "uvLog('salvo.')"), (400, "uvLog('fim')")]
    roda = [nasce(c, 300 + 110 * (k % 6), 250 + 110 * (k // 6)) for k, c in enumerate(LOUCOS)]
    f = [*la.fases(longe), (2500, " ".join(roda)), (6000, pe.SALVA), (900, "uvLog('salva0.')"), (600, " ".join(E(f'ActionOverride("{c}",ReallyForceSpellRES("{s}",Myself))') for c, s in LOUCOS.items())),
         *salvas(1, SAVES_F, 5600), (2500, "uvLog('salvo.')"), (400, "uvLog('fim')")]
    return {"n": n, "f": f}


def ler(pasta):
    """[(relogio, {nome: ficha})] de cada save, na ordem. O jogo so guarda os quatro ultimos saves rapidos: a partida os recolhe de tres em tres, e o repetido conta uma vez"""
    todos = {sr.relogio(s): s for s in pasta.glob("s*/000000001-*")}
    return [(t, {q.v.c.txt(f[0x280:0x2A0]).lower(): f for _, f in risco.vivos(s)}) for t, s in sorted(todos.items())]


def vida(f):
    return struct.unpack_from("<h", f, 0x24)[0]


def media(antes, depois, quem):
    """a vida media que o grupo perdeu entre dois saves; None se falta alguem"""
    return None if any(c not in g for c in quem for g in (antes, depois)) else sum(vida(antes[c]) - vida(depois[c]) for c in quem) / len(quem)


def entre(x, a, b):
    return None if x is None else a <= x <= b


def julgar_n(s):
    if len(s) != SAVES_N:
        return [(None, f"partida n: {len(s)} saves de {SAVES_N}")]
    g, out = [x for _, x in s], []
    for k, (rotulo, ruim, bom, morto) in enumerate((("de antes, nivel 14 (4d8)", (8, 28), (4, 20), None), ("de agora, nivel 14 (16d8)", (52, 92), (24, 48), 0), ("de agora, nivel 30 (30d8)", (110, 160), (52, 83), 0))):
        r, b, m = (media(g[k], g[k + 1], x) for x in (RUINS, BONS, (MORTO,)))
        out += [(entre(r, *ruim), f"Abi-Dalzim {rotulo}: sem salvar perde {r}, devia ficar em {ruim}"), (entre(b, *bom), f"Abi-Dalzim {rotulo}: salvando perde {b}, devia ficar em {bom}")]
        if morto is not None:
            out.append((None if m is None else m == 0, f"Abi-Dalzim {rotulo}: o morto-vivo perde {m}"))
    for a, agora in (("uvqa0", False), ("uvqa1", True)):
        if any(a not in x for x in g):
            out.append((None, f"{a} nao esta em todos os saves"))
            continue
        perdas = [vida(g[3][a]) - vida(x[a]) for x in g[3:]]
        if not agora:
            out.append((not any(perdas), f"nevoa de antes: perdas {perdas}"))
            continue
        out.append((perdas[-1] in DEGRAUS[-2:] and set(perdas) <= set(DEGRAUS) and {4, 12} <= set(perdas), f"nevoa de agora: perdas {perdas}; devia subir 4, 12, 28, e de 16 em 16 ate 220"))
        pena = [sorted(falta(x[a], t, "uvznev1", {15, 44})) for t, x in s[3:]]
        out.append(([15, 44] in pena, f"nevoa de agora: Forca e Destreza a menos em {pena.count([15, 44])} dos saves"))
    return out


def julgar_f(s):
    if len(s) != SAVES_F:
        return [(None, f"partida f: {len(s)} saves de {SAVES_F}")]
    conta, louco, fora = {0: 0, 1: 0}, {0: 0, 1: 0}, 0
    for c, spl in LOUCOS.items():
        k = int(spl[-1])
        fora += any(c not in g for _, g in s)
        conta[k] += sum(round((vida(a[c]) - vida(b[c])) / LOUCURA) for (_, a), (_, b) in zip(s, s[1:]) if c in a and c in b)
        louco[k] += sum(3 in falta(g[c], t, spl + "b", {3}) for t, g in s if c in g)  # o pai tambem traz um efeito 3, que nao e a loucura
    return [(None if fora else 1 <= conta[1] <= 24, f"Furia de agora: {conta[1]} loucuras em 12 criaturas, 15 sorteios de 5% cada (a conta da 9)"), (louco[1] > 0, f"Furia de agora: o estado de loucura aparece {louco[1]} vezes nos saves"),
            (conta[0] == 0 == louco[0], f"Furia de antes: {conta[0]} loucuras em 4 criaturas"), (True, f"criaturas que faltam em algum save: {fora}")]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia = a.copia.resolve()
    if not a.copia.name.startswith("_prova") or a.copia.name == "_prova-congelada":
        ap.error("so em copia _prova-*, nunca na congelada")
    if not a.so_comparar:
        if not (a.copia / "univo_eet/backup/2830").is_dir():
            ap.error("esta copia nao tem o 2830")
        if not la.conferir(Leitor(a.copia)):
            sys.exit("o lugar aberto da prova mudou: rode lugar_aberto.py e escolha outro")
        base = a.destino / "base"
        if not base.exists():
            shutil.copytree(q.p.BASE, base)
            gam = q.v.gam_de(base)
            gam.write_bytes(q.mm.forte(gam.read_bytes()))
        passos = {c: la.VAZIA + "".join(f" log:UVREF.salva{k}[.]" * 2 + (f" foto:cena{k}" if k in (1, 3, 6, 10) else "") + (f" saves:s{k // 3},0" if k % 3 == 2 or k == n - 1 else "") for k in range(n)) + " log:UVREF.salvo[.]" * 2 + " log:UVREF.fim" for c, n in (("n", SAVES_N), ("f", SAVES_F))}
        saiu = q.p.rodar(a.copia, a.destino, fases(), passos, base=base, juntos=1, prazo=480, postos=q.p.quieto(a.copia) | {a.copia / "override" / n: d for n, d in montar(a.copia).items()})
        print("".join(f"{x}\n" for c in saiu for x in saiu[c] if x.startswith(("ERRO", "nao"))), end="")
    fim = julgar_n(ler(a.destino / "n")) + julgar_f(ler(a.destino / "f"))
    for certo, texto in fim:
        print({True: "certo", False: "ERRADO", None: "SEM PROVA"}[certo], texto)
    return 2 if any(x is None for x, _ in fim) else int(any(x is False for x, _ in fim))


if __name__ == "__main__":
    sys.exit(main())
