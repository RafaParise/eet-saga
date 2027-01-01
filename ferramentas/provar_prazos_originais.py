#!/usr/bin/env python3
"""provar_prazos_originais.py - P154, componente 2820, em partida: Vigor Troll, Perdicao e Invocacao de Monstro III acabam na hora do original?

No lugar aberto (BG5600) sete criaturas lancam o feitico de antes e o de agora, com nomes de prova. O save diz quanto falta a cada efeito; o relogio do jogo anda 200 s e depois mais 1050 s, e os saves
mostram quem ainda tem o efeito. O de antes serve de controle: se ele tambem acabasse, o conserto nao faria falta.
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_prazos_originais.py COPIA DESTINO [--novos PASTA] [--so-comparar]      ~2 min
  COPIA com o 2820: o de antes sai da copia de seguranca do WeiDU (univo_eet/backup/2820). Sem ele: --novos PASTA traz os tres .spl consertados, e o de antes e o da copia. Nada fica na copia.
Saida 0 = tudo no prazo; 1 = algo fora; 2 = falta prova.
"""
import argparse
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lugar_aberto as la  # noqa: E402
import prazos_originais as po  # noqa: E402
import provar_estados as pe  # noqa: E402
import provar_invocados as pi  # noqa: E402
import provar_risco as risco  # noqa: E402
import saves_rapidos as sr  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

q, E = pi.q, pi.E
MAGO, CLERIGO, VIDA = 1, 3, (3000, 3000)
SEM_FIM = None
# quem lanca: (feitico, versao, nivel, classe, x, prazo esperado)
CASOS = {
    "uvqv0": ("iwwi620", "antes", 12, MAGO, 200, SEM_FIM), "uvqv1": ("iwwi620", "agora", 12, MAGO, 320, 120),
    "uvqp0": ("iwpr111", "antes", 12, CLERIGO, 200, 1200), "uvqp1": ("iwpr111", "agora", 5, CLERIGO, 500, 300), "uvqp2": ("iwpr111", "agora", 24, CLERIGO, 800, 1440),
    "uvqm0": ("iwin968", "antes", 12, MAGO, 500, SEM_FIM), "uvqm1": ("iwin968", "agora", 12, MAGO, 900, 90),
}
ALVO = {"uvqp0": "uvqa0", "uvqp1": "uvqa1", "uvqp2": "uvqa2"}
MEDE = {"iwwi620": {177}, "iwpr111": {278, 325}}  # o que o feitico faz; icone e estado vao junto. O Vigor Troll chega por um 177, e o save guarda o 177, nao o 98 que esta no .eff dele (01/01/2027)
CHAMADAS = {"SDOG", "SBEETL", "SGOBLN"}  # 00SDOG...: o save troca a primeira letra; aqui sem os zeros
PASSOU = (0, 200, 1250)  # segundos de jogo, mais ou menos, em cada save
FOLGA = 40  # lancar, o projetil e o save


def spl(nome):
    return "uvz" + nome[3:]


def montar(copia, novos):
    l = Leitor(copia)
    guarda = copia / "univo_eet/backup/2820"
    velho = {p.stem.lower(): p.read_bytes() for p in guarda.iterdir() if p.suffix.lower() == ".spl"} if not novos else {}
    novo = {n: next(p for p in novos.iterdir() if p.name.lower() == f"{n}.spl").read_bytes() if novos else l.ler(n, "spl") for n in po.CERTO}
    antes = {n: velho.get(n) or l.ler(n, "spl") for n in po.CERTO}
    molde = q.mm.alvo(q.mm.gm.Leitor(copia), "a")
    arq = {}
    for c, (n, qual, nivel, classe, _, _) in CASOS.items():
        f = bytearray(pe.ficha(molde, c, pe.NEUTRO if n == "iwin968" else pe.EQUIPE, vida=VIDA, scripts=()))
        f[0x234:0x237], f[0x273] = bytes((nivel, 1, 1)), classe
        arq[f"{c}.cre"] = bytes(f)
        arq[f"{spl(c)}.spl"] = (antes if qual == "antes" else novo)[n]
    arq |= {f"{a}.cre": pe.ficha(molde, a, pe.INIMIGO, vida=VIDA, scripts=()) for a in ALVO.values()}
    are = bytearray(l.ler("bg5600", "are"))
    are[0x14] &= 0xFE
    return arq | {pi.AREA: bytes(are)}


def fases():
    nasce = lambda n, x, y: E(f'ActionOverride(Player1,CreateCreature("{n}",[{x}.{y}],0))')  # noqa: E731
    linha = {"iwwi620": 250, "iwpr111": 360, "iwin968": 520}
    def lanca(c):
        n, x = CASOS[c][0], CASOS[c][4]
        alvo = "Myself" if n == "iwwi620" else None
        return E(f'ActionOverride("{c}",ReallyForceSpellRES("{spl(c)}",{alvo}))') if alvo else E(f'ActionOverride("{c}",ReallyForceSpellPointRES("{spl(c)}",[{x + 90}.{linha[n]}]))')
    return [*la.fases(E("ActionOverride(Player1,JumpToPoint([150.850]))")),
            (2500, " ".join(nasce(c, k[4], linha[k[0]]) for c, k in CASOS.items()) + " " + " ".join(nasce(a, CASOS[c][4] + 90, 360) for c, a in ALVO.items())),
            (7000, " ".join(lanca(c) for c in CASOS)), (900, "uvLog('cena0.')"), (2500, pe.SALVA),
            (2500, E("AdvanceTime(200)")), (900, "uvLog('cena1.')"), (2500, pe.SALVA), (2500, E("AdvanceTime(1050)")), (900, "uvLog('cena2.')"), (2500, pe.SALVA), (2500, "uvLog('salvo.')"), (400, "uvLog('fim')")]


def falta(f, agora, origem=None, ops=None):
    """{efeito: segundos que faltam, ou None se nao acaba} do que veio do feitico `origem`"""
    o, n = struct.unpack_from("<II", f, 0x2C4)
    out = {}
    for z in range(o, o + 264 * n, 264):
        op, = struct.unpack_from("<I", f, z + 8)
        modo, fim = struct.unpack_from("<II", f, z + 0x1C)
        if (ops is None or op in ops) and (origem is None or f[z + 0x8C:z + 0x94].split(b"\0")[0].decode("latin1").lower() == origem):
            out[op] = None if modo & 0xFF in (1, 9) else round(fim / 15 - agora)
    return out


def ler(destino):
    """[(relogio, {nome: ficha}, [fichas das criaturas chamadas])] de cada save, na ordem em que foram gravados"""
    out = []
    for s in sr.em_ordem((destino / "m/s0").glob("000000001-*")):
        todos = risco.vivos(s)
        out.append((sr.relogio(s), {q.v.c.txt(f[0x280:0x2A0]).lower(): f for _, f in todos}, [f for r, f in todos if r.lstrip("*0") in CHAMADAS]))
    return out


def julgar(saves):
    """[(certo? ou None, texto)]"""
    if len(saves) != 3:
        return [(None, f"{len(saves)} saves de 3")]
    inicio = saves[0][0]
    out = []
    for c, (n, qual, nivel, _, _, prazo) in CASOS.items():
        rotulo = f"{po.CERTO[n][0]}, {qual}, nivel {nivel}"
        diz = "sem fim" if prazo is SEM_FIM else f"{prazo} s"
        if n == "iwin968":
            vistos = [[falta(f, t, ops={68}).get(68) for f in chamadas] for t, _, chamadas in saves]
            if prazo is SEM_FIM:
                tem = [sum(x is None for x in v) for v in vistos]
                out.append((None if not tem[0] else tem[0] == tem[1] == tem[2], f"{rotulo}: {diz}; em campo nos tres saves: {tem}"))
            else:
                com = [[x for x in v if x is not None] for v in vistos]
                certo = all(prazo - FOLGA <= x <= prazo + 1 for x in com[0]) and not com[1] and not com[2]
                out.append((None if not com[0] else certo, f"{rotulo}: {diz}; faltavam {sorted(set(com[0]))} s a {len(com[0])}; em campo depois: {len(com[1])} e {len(com[2])}"))
            continue
        quem = ALVO.get(c, c)
        if any(quem not in g for _, g, _ in saves):
            out.append((None, f"{rotulo}: {quem} nao esta nos tres saves"))
            continue
        fx = [falta(g[quem], t, spl(c), MEDE[n]) for t, g, _ in saves]
        if not fx[0]:
            out.append((None, f"{rotulo}: o efeito nao pegou"))
            continue
        tudo = set(fx[0]) == MEDE[n]
        hora = all(x is None for x in fx[0].values()) if prazo is SEM_FIM else all(x is not None and prazo - FOLGA <= x <= prazo + 1 for x in fx[0].values())
        ficou = [bool(x) for x in fx]
        devia = [True] + [prazo is SEM_FIM or prazo > t - inicio + FOLGA for t, _, _ in saves[1:]]
        out.append((tudo and hora and ficou == devia, f"{rotulo}: {diz}; faltava {fx[0]}; tem o efeito nos tres saves: {ficou}, devia {devia}"))
    return [(None if b is None else bool(b), x) for b, x in out] + [(True, f"relogio dos saves: {[t - inicio for t, _, _ in saves]} s")]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--novos", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia = a.copia.resolve()
    if not a.copia.name.startswith("_prova") or a.copia.name == "_prova-congelada":
        ap.error("so em copia _prova-*, nunca na congelada")
    if not a.novos and not (a.copia / "univo_eet/backup/2820").is_dir():
        ap.error("esta copia nao tem o 2820: use --novos PASTA")
    if not a.so_comparar:
        if not la.conferir(Leitor(a.copia)):
            sys.exit("o lugar aberto da prova mudou: rode lugar_aberto.py e escolha outro")
        base = a.destino / "base"
        if not base.exists():
            shutil.copytree(q.p.BASE, base)
            gam = q.v.gam_de(base)
            gam.write_bytes(q.mm.forte(gam.read_bytes()))
        vigia = la.VAZIA + "".join(f"{f' log:UVREF.cena{i}[.]' * 2} foto:cena{i}" for i in range(3)) + " log:UVREF.salvo[.]" * 2 + " saves:s0,0 log:UVREF.fim"
        postos = q.p.quieto(a.copia) | {a.copia / "override" / n: d for n, d in montar(a.copia, a.novos).items()}
        saiu = q.p.rodar(a.copia, a.destino, {"m": fases()}, {"m": vigia}, base=base, postos=postos)
        print("".join(f"{x}\n" for x in saiu["m"] if x.startswith(("ERRO", "nao"))), end="")
    fim = julgar(ler(a.destino))
    for certo, texto in fim:
        print({True: "certo", False: "ERRADO", None: "SEM PROVA"}[certo], texto)
    return 2 if any(x is None for x, _ in fim) else int(any(x is False for x, _ in fim))


if __name__ == "__main__":
    sys.exit(main())
