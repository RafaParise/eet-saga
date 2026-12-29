#!/usr/bin/env python3
"""provar_detectar.py - P336, componente 2290, em partida: a Detectar Invisibilidade (spwi203) que dura 5 rodadas por nivel.

Uma cena so, com seis saves. Quem lanca e do lado da equipe (EA 2); os alvos sao inimigos sem roteiro, ja invisiveis; o que se le e o efeito de invisibilidade (20) na ficha de cada um.
  antes      todos invisiveis; magia de alvo nao pega o que esta sob Nao Deteccao
  lancou     revela o invisivel e o de Invisibilidade Melhorada; nao o de Nao Deteccao nem o aliado; 
  chegou     inimigo invisivel criado depois do lancamento: o pulso revela; e a magia de alvo passa a pegar o de Nao Deteccao (193)
  acabou     nivel 1 = 30 s: o criado depois disso continua invisivel
  velha      controle, a magia de antes: revela na hora e NAO revela o que chega depois
  fim        prazos: nivel 9, pocao e oculos (quem usa e nivel 4), lancada duas vezes (uma so valendo); a do inimigo segue como era: revela o aliado na hora e nao o que chega depois
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_detectar.py COPIA DESTINO [--so-comparar]     ~1,5 min; COPIA ja com o 2290
Saida 0 = tudo como a regra; 1 = algo diferente; 2 = falta prova.
"""
import argparse
import itertools
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import conferir_magias_que_valem as c  # noqa: E402
import posicoes_livres as pl  # noqa: E402
import provar_resistencias as q  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

E, A = q.E, "spwi203"
EQUIPE, ALIADO, INIMIGO = {0x270: 2}, {0x270: 4}, {0x270: 255}
MAGO = lambda n: {0x273: 1, 0x234: n}  # noqa: E731
SOME, MELHOR, NAO_DETECTA = (20, 0, 0), (20, 0, 1), (69, 0, 0)
#       bicho: (ficha, efeitos permanentes, item)
GENTE = {"uvqa": (EQUIPE | MAGO(1), (), None), "uvqf": (ALIADO, (SOME,), None),
         "uvqe1": (INIMIGO, (SOME,), None), "uvqe2": (INIMIGO, (MELHOR,), None), "uvqe3": (INIMIGO, (SOME, NAO_DETECTA), None),
         "uvqe4": (INIMIGO, (SOME,), None), "uvqe5": (INIMIGO, (SOME,), None), "uvqe6": (INIMIGO, (SOME,), None),
         "uvqn": (EQUIPE | MAGO(9), (), None), "uvqp": (EQUIPE, (), "z0potn81"), "uvqo": (EQUIPE, (), "npmisc1"), "uvqh": (INIMIGO | MAGO(9), (), None), "uvqg": (ALIADO, (SOME,), None)}
COMECO = ("uvqa", "uvqf", "uvqe1", "uvqe2", "uvqe3", "uvqn", "uvqp", "uvqo", "uvqh")
SAVES = ("antes", "lancou", "chegou", "acabou", "velha", "fim")
#          save: {bicho: continua invisivel?}
INVISIVEL = {"antes": {"uvqe1": True, "uvqe2": True, "uvqe3": True, "uvqf": True},
             "lancou": {"uvqe1": False, "uvqe2": False, "uvqe3": True, "uvqf": True},
             "chegou": {"uvqe4": False, "uvqe3": True, "uvqf": True},
             "acabou": {"uvqe5": True, "uvqf": True},
             "velha": {"uvqe5": False, "uvqe6": True, "uvqf": True},
             "fim": {"uvqe6": False, "uvqe3": True, "uvqf": False, "uvqg": True}}
ENXERGA = {"antes": (0, False), "chegou": (1, True)}
PRAZO = {"uvqa": 30, "uvqn": 270, "uvqp": 120, "uvqo": 120, "uvqh": 0}  # de item, vale o nivel de quem usa (o 326 nao leva o nivel do item): o molde e nivel 4
MARCA = "uvqm1", "uvqm2"  # poder de alvo, lancado como o jogador lanca (SpellRES: a forcada alcanca o invisivel de qualquer jeito, 29/12/2026), no que esta sob Nao Deteccao: antes e durante


def lugares(nomes):
    """{bicho: (x, y)}: o chao aberto da BG2600. Perto de (1056, 492) ha um patamar com parede em volta: de la a magia de area nao via quase ninguem (29/12/2026)"""
    return {n: (1100 + 32 * (i % 5), 612 + 28 * (i // 5)) for i, n in enumerate(nomes)}


def paredes(l, pontos, area="bg2600"):
    """pares de pontos com parede (piso 0 do mapa de busca) no meio"""
    m, ruins = pl.ler_busca(l.ler(area + "sr", "bmp")), []
    for (na, a), (nb, b) in itertools.combinations(pontos.items(), 2):
        if any(m[int(a[1] + (b[1] - a[1]) * i / 60) // pl.LY][int(a[0] + (b[0] - a[0]) * i / 60) // pl.LX] == 0 for i in range(61)):
            ruins.append((na, nb))
    return ruins


def velha(l):
    """a magia como era: o pulso, com o nome dela nas duas condicoes"""
    return l.ler("uvdinvp", "spl").lower().replace(b"spl v1  ", b"SPL V1  ").replace(b"uvdinvp\0", b"uvqvel\0\0")


def montar(l, molde):
    arq = {"uvqvel.spl": velha(l), "uvqdar.spl": q.magia([(171, 0, 0, 1, 0, 0, m) for m in MARCA])} | {f"{m}.spl": q.magia([(101, 0, 5, 0, 300, 0)]) for m in MARCA}
    for n, (ficha, efs, item) in GENTE.items():
        lugar = q.LUGAR.get(struct.unpack_from("<H", l.ler(item, "itm"), 0x1C)[0], 18) if item else 0
        b = bytearray(q.bicho(molde, n, ficha, efs, (item, lugar) if item else None))
        if item:
            struct.pack_into("<H", b, struct.unpack_from("<I", b, 0x2BC)[0] + 10, 1)
        arq[f"{n}.cre"] = bytes(b)
    return arq


def fases():
    """o que age na hora vai por ReallyForceSpellRES: com o gesto, o instante do lancamento varia ate uma rodada"""
    onde = lugares(GENTE)
    nasce = lambda *ns: " ".join(E(f'ActionOverride(Player1,CreateCreature("{n}",[{onde[n][0]}.{onde[n][1]}],0))') for n in ns)  # noqa: E731
    lanca = lambda n, m=A: E(f'ActionOverride("{n}",ReallyForceSpellRES("{m}",Myself))')  # noqa: E731
    usa = lambda n: E(f'ActionOverride("{n}",UseItem("{GENTE[n][2]}",Myself))')  # noqa: E731
    s = lambda: E("SaveGame(1)")  # noqa: E731
    mira = lambda m: E(f'ActionOverride("uvqa",SpellRES("{m}","uvqe3"))')  # noqa: E731
    # (folga DEPOIS, acao); os segundos contam do lancamento
    return [(800, "uvLog('comeca')"), (3000, nasce(*COMECO)), (300, "uvLog('criados')"), (700, lanca("uvqa", "uvqdar")), (7500, mira(MARCA[0])), (2000, s()),
            (3500, lanca("uvqa")), (2000, s()), (300, nasce("uvqe4")), (10000, mira(MARCA[1])), (1500, s()),  # 16 s
            (17000, "uvLog('meio')"), (7500, nasce("uvqe5")), (2000, s()),  # nasce aos 34 s: venceu aos 30
            (2000, lanca("uvqa", "uvqvel")), (8000, nasce("uvqe6")), (2000, s()),
            (3000, " ".join([lanca("uvqa"), lanca("uvqn"), lanca("uvqh"), usa("uvqp"), usa("uvqo")])), (10000, lanca("uvqa") + " " + nasce("uvqg")),
            (100, "uvLog('lancado')"), (2500, s()), (800, "uvLog('salvo.')"), (400, "uvLog('fim')")]


def efeitos(f, op):
    """[(p2, prazo em ticks)] dos efeitos desse numero na ficha salva"""
    o, n = struct.unpack_from("<II", f, 0x2C4)
    return [(struct.unpack_from("<i", f, z + 0x18)[0], struct.unpack_from("<I", f, z + 0x20)[0]) for z in range(o, o + 264 * n, 264) if struct.unpack_from("<I", f, z + 8)[0] == op]


def marcado(f, m):
    o, n = struct.unpack_from("<II", f, 0x2C4)
    return any(f[z + 0x8C:z + 0x94].split(b"\0")[0].lower() == m.encode() for z in range(o, o + 264 * n, 264))


def ler_saves(pasta):
    """[(segundos de jogo, {nome: ficha})] na ordem"""
    out = {struct.unpack_from("<I", q.v.gam_de(s).read_bytes(), 8)[0]: s for x in ("s1", "s0") for s in Path(pasta).glob(f"{x}/000000001-*")}  # o jogo so guarda 4 saves rapidos: s1 e a copia do meio
    return [(t, q.por_nome(out[t])) for t in sorted(out)]


def julgar(saves):
    """[(certo?, texto)]"""
    out = []
    for (t, vivos), nome in zip(saves, SAVES):
        for n, quer in INVISIVEL[nome].items():
            tem = bool(efeitos(vivos[n], 20)) if n in vivos else None
            out.append((None if tem is None else tem == quer, f"{nome}: {n} {'sumiu' if tem is None else 'invisivel' if tem else 'revelado'}; a regra da {'invisivel' if quer else 'revelado'}"))
        if nome in ENXERGA:
            m, quer = ENXERGA[nome]
            ve = marcado(vivos["uvqe3"], MARCA[m]) if "uvqe3" in vivos else None
            out.append((None if ve is None else ve == quer, f"{nome}: a magia de alvo {'nao ' * (not ve)}pegou o de Nao Deteccao; a regra da {'nao ' * (not quer)}pegou"))
    t, vivos = saves[-1]
    for n, quer in PRAZO.items():
        ps = [round(p / 15 - t) for _, p in efeitos(vivos[n], 272)] if n in vivos else []
        out.append((None if n not in vivos else len(ps) == bool(quer) and all(quer - 22 <= p <= quer for p in ps), f"fim: {n} com {len(ps)} pulso(s), faltando {ps} s de {quer}"))
    return out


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
        l = Leitor(a.copia)
        if fs := c.detectar(l):
            print(f"a copia nao tem a Detectar Invisibilidade do 2290: {fs[0]}")
            return 2
        base, over = a.destino / "base", a.copia / "override"
        shutil.rmtree(a.destino, ignore_errors=True)
        shutil.copytree(q.p.BASE, base)
        gam = q.v.gam_de(base)
        gam.write_bytes(q.mm.forte(gam.read_bytes()))
        arq = montar(l, q.mm.alvo(q.mm.gm.Leitor(a.copia), "a"))
        ha = {x.name.lower() for x in over.iterdir()}
        if ruim := [n for n in arq if n.lower() in ha]:
            sys.exit(f"outra prova esta usando esta copia: {ruim[:3]}")
        try:
            for n, b in arq.items():
                (over / n).write_bytes(b)
            for y in q.p.rodar(a.copia, a.destino, {"det": fases()}, {"det": "log:UVREF.criados foto:antes log:UVREF.meio saves:s1,3 log:UVREF.lancado log:UVREF.lancado foto:depois log:UVREF.salvo[.] saves:s0,0 log:UVREF.fim"}, base=base, juntos=1)["det"]:
                if y.startswith(("ERRO", "nao")):
                    print(y)
        finally:
            for n in arq:
                (over / n).unlink(missing_ok=True)
    ss = ler_saves(a.destino / "det")
    print("saves aos", [t - ss[0][0] for t, _ in ss], "s")
    if len(ss) != len(SAVES):
        print(f"SEM PROVA: {len(ss)} saves de {len(SAVES)}")
        return 2
    fim = julgar(ss)
    for ok, texto in fim:
        print(f"{'SEM PROVA' if ok is None else 'certo' if ok else 'ERRADO':9} {texto}")
    print(f"{sum(ok is True for ok, _ in fim)} certas, {sum(ok is False for ok, _ in fim)} erradas, {sum(ok is None for ok, _ in fim)} sem prova")
    return 2 if any(ok is None for ok, _ in fim) else int(any(ok is False for ok, _ in fim))


if __name__ == "__main__":
    sys.exit(main())
