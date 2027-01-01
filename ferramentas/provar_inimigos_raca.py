#!/usr/bin/env python3
"""provar_inimigos_raca.py - P191, parte 4 do passivas_racas.tph, numa COPIA: anao do escudo e gnomo das rochas ganham +1 no acerto contra os inimigos da raca
e bonus na CA contra gigantes? Lido na conta que o JOGO escreve na caixa de mensagens a cada golpe (combatLog, com "Extra Combat Info") (pc-linux, 25/12/2026).

Cada caso e uma dupla: quem ataca bate so no alvo dele. "Special Target" e o efeito 178 de quem ataca; "Protections" e o efeito 219 do alvo.
O manual da +4 contra gigantes; o MOTOR da sempre 2 no efeito 219, seja qual for o numero escrito, e dois efeitos nao somam: por isso a regra aqui e 2.
Uso: python3 provar_inimigos_raca.py COPIA DESTINO [--so-comparar]      1 partida, ~1 min. Num jogo SEM o conserto tem de sair 1.
Saida 0 = como a regra; 1 = diferente; 2 = falta prova.
"""
import argparse
import re
import sys
from pathlib import Path

import enxuga_pacotes as ep
import provar_talentos as t

p, v, mm, r, E = t.p, t.v, t.mm, t.r, t.E
HUMANO, ANAO, GNOMO = 1, 4, 6
ORC, GOBLIN, BUGBEAR, KOBOLD, GNOLL, OGRO, TROLL, GIGANTE, OGRO_MAGO, ETTIN, GOLEM = 143, 161, 165, 112, 110, 113, 129, 142, 192, 199, 144  # RACE.IDS
HUMANOIDE, PORTE_GIGANTE = 1, 5  # GENERAL.IDS: ate 31/12/2026 a defesa olhava este, que pega golem, elemental e genio e perde a maioria dos trolls
ESCUDO, ROCHAS, DOURADO, DUERGAR = "UVS_ESCU", "UVS_ROCH", "SR_DWGLD", "SR_DUERG"
MOTOR = 2  # o efeito 219 ignora o valor escrito
MINIMO = 3  # golpes lidos por dupla
NOMES = {ORC: "orc", GOBLIN: "goblin", BUGBEAR: "bugbear", KOBOLD: "kobold", GNOLL: "gnoll", OGRO: "ogro", TROLL: "troll", GIGANTE: "gigante", OGRO_MAGO: "ogro mago", ETTIN: "ettin", GOLEM: "golem", HUMANO: "humano"}
POVO = {ESCUDO: ("anao do escudo", ANAO, ORC, KOBOLD), ROCHAS: ("gnomo das rochas", GNOMO, KOBOLD, ORC), DOURADO: ("anao dourado", ANAO, None, None), DUERGAR: ("duergar", ANAO, None, None)}
# quem ataca: (os que esbarram na defesa, os que nao). Player's Handbook, cap. 2: ao anao, ogros, trolls, ogros magos e gigantes; ao gnomo, tambem gnolls e bugbears
DEFESA = {ESCUDO: ((OGRO, TROLL, GIGANTE, OGRO_MAGO, ETTIN), (GNOLL, GOLEM, HUMANO)), ROCHAS: ((OGRO, TROLL, GIGANTE, GNOLL, BUGBEAR), (GOLEM,)), DOURADO: ((TROLL,), (GOLEM,)), DUERGAR: ((TROLL,), (GOLEM,))}


def casos():
    """[(rotulo, (raca, tipo geral, magias) de quem ataca, o mesmo do alvo, (Special Target, Protections) esperados)]"""
    out = []
    for magia, (povo, raca, inimigo, fora) in POVO.items():
        com = (raca, HUMANOIDE, (magia,))
        out += [(f"{povo} ataca {NOMES[i]}", com, (i, HUMANOIDE, ()), (int(i == inimigo), 0)) for i in (inimigo, fora) if i]
        for certo, quem in zip((-MOTOR, 0), DEFESA[magia], strict=True):
            out += [(f"{NOMES[i]} ataca {povo}", (i, PORTE_GIGANTE if i == GOLEM else HUMANOIDE, ()), com, (0, certo)) for i in quem]
    return out


def nomes(x):
    """uma fala de uma palavra so para cada atacante: e o nome dele na caixa de mensagens"""
    visto = {}
    for i, z in enumerate(x.tlk):
        if re.fullmatch(r"[A-Z][a-z]{4,9}", z) and z not in visto:
            visto[z] = i
            if len(visto) == len(casos()):
                return list(visto.items())
    raise ValueError("faltam nomes")


def gente(x, molde, tracos={}):  # noqa: B006
    """({arquivo: bytes}, [criar], [magias], [ataques])"""
    arq, cria, da, bate = {}, [], [], []
    for i, ((_, quem, alvo, _), (_, fala)) in enumerate(zip(casos(), nomes(x))):
        px, py = 1030 + 110 * (i % 4), 520 + 55 * (i // 4)  # no patio, longe do telhado
        for letra, (raca, geral, magias), dx in (("a", quem, 0), ("b", alvo, 34)):
            n = f"uvi{i:02d}{letra}"
            ficha = {0x46: 0, 0x47: 0, 0x48: 0, 0x49: 0, 0x52: 10, 0x53: 5, 0x271: geral, 0x272: raca, 0x273: 2, 0x234: 1}
            b = bytearray(t.bicho(molde, n, t.IMORTAL, ficha, [(t.ARMA1, t.ESPADA)] if letra == "a" else ()))
            if letra == "a":
                t.struct.pack_into("<II", b, 8, fala, fala)
            arq[n + ".cre"] = bytes(b)
            cria.append(E(f'ActionOverride(Player1,CreateCreature("{n}",[{px + dx}.{py}],0))'))
            for acao in ep.com_tracos([f'ApplySpellRES("{magia}",Myself)' for magia in magias], tracos):  # P390: um pacote por traco
                da.append(E(f'ActionOverride("{n}",{acao})'))
        bate.append(E(f'ActionOverride("uvi{i:02d}a",Attack("uvi{i:02d}b"))'))
    return arq, cria, da, bate


MEDE = r"""
function uvCaixa()
  for i, z in ipairs(combatLog) do uvLog('CAIXA ' .. (tostring(z):gsub('[\r\n]+', '; '))) end
end
"""


def fases(cria, da, bate):
    junto = lambda xs, ms: [(ms, " ".join(xs[i:i + 12])) for i in range(0, len(xs), 12)]  # noqa: E731
    out = [(800, "uvLog('comeca')"), *junto(cria, 250), (2500, "uvLog('criados')"), *junto(da, 300), (1500, "uvLog('dados')"), *junto(bate, 250)]
    for _ in range(3):  # a ordem se perde em uma ou outra dupla: repetir
        out += [(4000, "uvCaixa()"), *junto(bate, 250)]
    return out + [(4000, "uvCaixa()")] * 2 + [(500, "uvLog('fim')")]


def ler(log):
    """{nome de quem ataca: [(Special Target, Protections)]}; a caixa e lida varias vezes, e a mesma linha repetida nao faz mal"""
    out = {}
    for quem, um, dois in re.findall(r"CAIXA \^0x\w{8}(\w+)\^-: \^0x\w{8}Roll:\d+ \+Luck.*?\+Special Target:(-?\d+)\s+\+Protections:(-?\d+)", log):
        out.setdefault(quem, []).append((int(um), int(dois)))
    return out


def julgar(lido, quem):
    """[(certo? ou None, texto)]"""
    out = []
    for (rotulo, _, _, quer), nome in zip(casos(), quem, strict=True):
        z = lido.get(nome, [])
        diz = f"{rotulo}: acerto {quer[0]:+}, contra o alvo {quer[1]:+}"
        out.append((None, f"{rotulo}: {len(z)} golpes lidos") if len(z) < MINIMO else (set(z) == {quer}, f"{diz}; o jogo deu {', '.join(f'{a:+} e {b:+}' for a, b in sorted(set(z)))}"))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    o.copia = o.copia.resolve()
    if not o.copia.name.startswith("_prova"):
        ap.error("so em copia _prova-*")
    x = mm.gm.Leitor(o.copia)
    if not o.so_comparar:
        arq, *passos = gente(x, mm.alvo(x, "a"), ep.partes(o.copia))
        base = o.destino / "base"
        r.shutil.rmtree(base, ignore_errors=True)
        r.shutil.copytree(p.BASE, base)
        gam = v.gam_de(base)
        gam.write_bytes(mm.forte(gam.read_bytes()))
        for z in p.rodar(o.copia, o.destino, {"raca": fases(*passos)}, {"raca": "log:UVREF.dados foto:antes log:UVREF.CAIXA foto:luta log:UVREF.fim"}, postos={o.copia / "override" / n: b for n, b in arq.items()}, base=base, juntos=1, extra=MEDE).values():
            print(*(y for y in z if y.startswith(("ERRO", "nao"))), sep="\n", end="")
    log = o.destino / "raca/jogo.log"
    js = julgar(ler(log.read_text(errors="replace") if log.exists() else ""), [n for n, _ in nomes(x)])
    print(*(f"{'SEM PROVA' if ok is None else 'ok' if ok else 'ERRO':9} {z}" for ok, z in js), sep="\n")
    return 2 if any(ok is None for ok, _ in js) else int(not all(ok for ok, _ in js))


if __name__ == "__main__":
    sys.exit(main())
