#!/usr/bin/env python3
"""provar_aliados.py - P336, componente 2290, em partida: Invocar Aliado da Natureza VII, VIII e IX, no lugar aberto (BG5600).

  sorteio  tres druidas neutros de nivel 10 lancam as tres magias, oito vezes, com um save depois de cada vez. As especies de uma nao sao as das outras: o que ha a mais em cada save e o que cada magia chamou
           (VII: 2 a 5 animais da mesma especie; VIII: um elemental maior, ou 2 ou 3 comuns; IX: um anciao)
  prazo    um minuto (10 rodadas) depois da ultima, nao sobra nenhuma
  equipe   o protagonista lanca IX, VIII e duas VII, nesta ordem: ficam do lado dele, e sao cinco, o limite do motor (so vale para membro da equipe: uma aliada de fora pos sete, 29/12/2026)
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_aliados.py COPIA DESTINO [--magias PASTA] [--so-comparar]     ~3 min
  --magias PASTA: copia sem a parte 10 do 2290: os tres .spl da PASTA entram no lugar dos dela so durante a prova (guardados em DESTINO/antes e devolvidos)
Saida 0 = tudo como a regra; 1 = algo diferente; 2 = falta prova.
"""
import argparse
import collections
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import conferir_magias_que_valem as c  # noqa: E402
import lugar_aberto as la  # noqa: E402
import provar_invocados as pi  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

q, E = pi.q, pi.E
DRUIDA = 11  # de mago, a magia de sacerdote saia no nivel 1: seis segundos (29/12/2026)
VEZES, NIVEL, ORDEM = 8, 10, ("sppr740", "sppr741", "sppr742")
NEUTROS = {"uvqn1": ("sppr740", 250, 250), "uvqn2": ("sppr741", 585, 800), "uvqn3": ("sppr742", 935, 300)}
EQUIPE = ("sppr742", "sppr741", "sppr740", "sppr740")  # no minimo 1 + 1 + 2 + 2: passa das cinco vagas
SAVES = VEZES + 2
RECOLHE = {2: " saves:s0,3", 5: " saves:s1,4"}  # o jogo so guarda quatro gravacoes rapidas; no fim (s2) restam as vezes 7 e 8, a do prazo e a da equipe


def marcas(l):
    """{(boneco, vida cheia): criatura}: o save nao guarda o nome do arquivo de quem foi chamado"""
    out = {}
    for quer, _ in c.ALIADOS.values():
        for x, _ in quer:
            b = l.ler(x, "cre")
            out[struct.unpack_from("<I", b, 0x28)[0], struct.unpack_from("<H", b, 0x26)[0]] = x
    return out


def fases():
    nasce = lambda quem: " ".join(E(f'ActionOverride(Player1,CreateCreature("{n}",[{x}.{y}],0))') for n, (_, x, y) in quem.items())  # noqa: E731
    lanca = lambda n, m: E(f'ActionOverride("{n}",ReallyForceSpellRES("{m}",Myself))')  # noqa: E731
    s, f = E("SaveGame(1)"), [*la.fases(nasce(NEUTROS))]
    for k in range(VEZES):
        f += [(3700, " ".join(lanca(n, m) for n, (m, *_) in NEUTROS.items())), (2800, s), (500, f"uvLog('vez{k}')")]
    f += [(13000, f"uvLog('espera{k}')") for k in range(5)] + [(2500, s)]
    f += [(400, E(f'ActionOverride(Player1,ApplySpellRES("{m}",Player1))')) for m in EQUIPE] + [(1500, "uvLog('equipe')")]
    return f + [(2500, s), (800, "uvLog('salvo.')"), (400, "uvLog('fim')")]


def ler(pasta, nomes):
    """[Counter {(criatura, da equipe?): quantas}] por save, na ordem do relogio do jogo"""
    out = {struct.unpack_from("<I", q.v.gam_de(s).read_bytes(), 8)[0]: s for s in Path(pasta).glob("s*/000000001-*")}
    tudo = []
    for t in sorted(out):
        k = collections.Counter()
        for f in pi.gente(out[t])[1]:
            x = nomes.get((struct.unpack_from("<I", f, 0x28)[0], struct.unpack_from("<H", f, 0x26)[0]))
            if x and struct.unpack_from("<H", f, 0x24)[0]:
                k[x, f[0x270] < 31] += 1
        tudo.append(k)
    return tudo


def julgar(saves):
    """[(certo?, texto)]"""
    out, antes, quantos = [], collections.Counter(), {m: collections.Counter() for m in ORDEM}
    for k, agora in enumerate(saves[:VEZES]):
        for m in ORDEM:
            quer = c.ALIADOS[m][0]
            bichos = {x for x, _ in quer}
            veio = [(x, n - antes[x, lado]) for (x, lado), n in agora.items() if x in bichos and n != antes[x, lado]]
            quantos[m][sum(n for _, n in veio)] += 1
            out.append((None if not veio else len(veio) == 1 and veio[0] in quer, f"vez {k + 1}, {m}: veio {veio}"))
        antes = agora
    for m in ORDEM[:2]:
        out.append((None if quantos[m][0] else len(quantos[m]) > 1, f"{m}: o numero muda de uma vez para outra: {dict(sorted(quantos[m].items()))}"))
    out.append((not +saves[VEZES], f"prazo: um minuto depois sobram {dict(+saves[VEZES])}"))
    fim = +saves[VEZES + 1]
    n, dela = sum(fim.values()), all(lado for _, lado in fim)
    velho = [x for x, _ in fim if (x, 1) in c.ALIADOS["sppr742"][0]]
    out.append((None if not n else dela and len(velho) == 1 and n == 5, f"equipe: {n} em campo, todas do lado dela? {dela}: {dict(fim)}; a regra e um anciao e cinco ao todo"))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--magias", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia = a.copia.resolve()
    if not a.copia.name.startswith("_prova") or a.copia.name == "_prova-congelada":
        ap.error("so em copia _prova-*, nunca na congelada")
    l = Leitor(a.copia)
    if not a.so_comparar:
        if not a.magias and (fs := c.aliados(l)):
            print(f"a copia nao tem a parte 10 do 2290 (use --magias): {fs[0][:200]}")
            return 2
        if not la.conferir(l):
            sys.exit("o lugar aberto da prova mudou: rode lugar_aberto.py e escolha outro")
        base, over = a.destino / "base", a.copia / "override"
        if (a.destino / "antes").exists():
            sys.exit(f"{a.destino / 'antes'} ficou de uma prova interrompida: devolva os arquivos a copia e apague")
        shutil.rmtree(a.destino, ignore_errors=True)
        shutil.copytree(q.p.BASE, base)
        gam = q.v.gam_de(base)
        gam.write_bytes(q.mm.forte(gam.read_bytes()))
        molde = q.mm.alvo(q.mm.gm.Leitor(a.copia), "a")
        arq = {f"{n}.cre": bytes(q.bicho(molde, n, {0x270: 128, 0x234: NIVEL, 0x273: DRUIDA})) for n in NEUTROS}
        ha = {x.name.lower(): x for x in over.iterdir()}
        if ruim := [n for n in arq if n in ha]:
            sys.exit(f"outra prova esta usando esta copia: {ruim[:3]}")
        are = bytearray(l.ler("bg5600", "are"))
        are[0x14] &= 0xFE  # a area aberta proibe salvar: liberada so durante a prova
        troca = {pi.AREA: bytes(are)} | ({f"{m}.spl": (a.magias / f"{m}.spl").read_bytes() for m in ORDEM} if a.magias else {})
        (a.destino / "antes").mkdir()
        for n in troca:
            if n in ha:
                shutil.copy2(ha[n], a.destino / "antes" / ha[n].name)
        try:
            for n, b in (arq | troca).items():
                ha.get(n, over / n).write_bytes(b)
            vigia = la.VAZIA + "".join(f" log:UVREF.vez{k}" + RECOLHE.get(k, "") for k in range(VEZES)) + " foto:sorteio" + "".join(f" log:UVREF.espera{k}" for k in range(5)) + " log:UVREF.salvo[.] foto:equipe saves:s2,0 log:UVREF.fim"
            for y in q.p.rodar(a.copia, a.destino, {"ali": fases()}, {"ali": vigia}, base=base, juntos=1)["ali"]:
                if y.startswith(("ERRO", "nao")):
                    print(y)
        finally:
            for n in arq:
                (over / n).unlink(missing_ok=True)
            for n in troca:
                if n in ha:
                    shutil.copy2(a.destino / "antes" / ha[n].name, ha[n])
                else:
                    (over / n).unlink(missing_ok=True)
            shutil.rmtree(a.destino / "antes")
    ss = ler(a.destino / "ali", marcas(l))
    if len(ss) != SAVES:
        print(f"SEM PROVA: {len(ss)} saves de {SAVES}")
        return 2
    fim = julgar(ss)
    for ok, texto in fim:
        print(f"{'SEM PROVA' if ok is None else 'certo' if ok else 'ERRADO':9} {texto}")
    print(f"{sum(ok is True for ok, _ in fim)} certas, {sum(ok is False for ok, _ in fim)} erradas, {sum(ok is None for ok, _ in fim)} sem prova")
    return 2 if any(ok is None for ok, _ in fim) else int(any(ok is False for ok, _ in fim))


if __name__ == "__main__":
    sys.exit(main())
