#!/usr/bin/env python3
"""provar_faixas.py - 1290 em jogo, numa COPIA: os efeitos que nunca agiam por terem nivel maximo e minimo trocados agora agem?

  lanca    Lanca de Alicornio (IWPR216): os quatro alvos ficam com -2 de armadura e com o brilho, tanto quem salva quanto quem falha
  nuvem    nuvem do golem de ferro (IWIN991): ate o nivel 4 morre sem salvar; do 5 ao 6 so quem falha (dos 4 que salvam, em cada nivel, alguem tem de viver); do 7 para cima so se fere; o golem nem se fere
Uso: python3 provar_faixas.py COPIA DESTINO [--faixas PASTA] [--so-comparar]   (~2 min). --faixas = os arquivos ja consertados, postos na copia so durante a prova. Saida 0 = certo; 1 = defeito; 2 = sem prova
"""
import argparse
import contextlib
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_gatilhos_iwd as g  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

E, pe, p = g.E, g.pe, g.p
AREA, BASE, VIDA = "BG2700", "ambere", 100
SALVA, FALHA = 0, 25  # quem falha, falha sempre. Quem salva ainda falha as vezes: a nuvem tira 4 do dado. Nunca abaixo de 0: com -20 os 8 que deviam salvar morreram, como se o motor lesse o byte sem sinal (26/12)
UM_PULSO = "uvfnuv"  # a mesma nuvem sem o projetil, que repete o teste a cada pulso: com ele os dois que salvavam morreram (25/12). Um teste so, 4 alvos: os 4 falharem por azar e 1 em 2000
# nome: (feitico, nivel, salvamento, golem, morre?)
ALVOS = {"uvfl1": ("lanca", 1, SALVA, False, False), "uvfl2": ("lanca", 1, FALHA, False, False), "uvfl3": ("lanca", 9, SALVA, False, False), "uvfl4": ("lanca", 9, FALHA, False, False),
         "uvfn3": ("nuvem", 3, SALVA, False, True), "uvfn4": ("nuvem", 4, SALVA, False, True), "uvfn5": ("nuvem", 5, FALHA, False, True), "uvfn6": ("nuvem", 6, FALHA, False, True),
         **{f"uvfs{n}{i}": ("pulso", n, SALVA, False, False) for n in (5, 6) for i in range(4)}, "uvfn7": ("nuvem", 7, FALHA, False, False), "uvfn9": ("nuvem", 9, FALHA, False, False),
         "uvfg5": ("nuvem", 5, FALHA, True, False)}
CONJURADOR, VIZINHO = "uvfc", "uvfd"
LANCEIROS = {n: n.replace("uvfl", "uvfk") for n in ALVOS if ALVOS[n][0] == "lanca"}  # um ao lado de cada alvo, para a lanca ter de onde voar


def ficha(base, nome, nivel, salva, golem):
    """alvo parado, sem script nem conversa, com o nivel e o salvamento pedidos"""
    c = bytearray(base)
    struct.pack_into("<HH", c, 0x24, VIDA, VIDA)
    c[0x54:0x59] = struct.pack("<5b", *[salva] * 5)
    c[0x234:0x237], c[0x273], c[0x270] = bytes([nivel] * 3), 2, 128
    for a in range(0x248, 0x270, 8):
        c[a:a + 8] = bytes(8)
    c[0x2CC:0x2D4] = bytes(8)
    if golem:
        c[0x272] = 144
    c[0x280:0x2A0] = nome.encode().ljust(32, b"\0")
    return bytes(c)


@contextlib.contextmanager
def na_copia(copia, arquivos):
    """{nome: bytes} no override da copia; ao sair, tudo como estava"""
    if not copia.resolve().name.startswith("_prova"):
        sys.exit("so numa copia chamada _prova-*")
    ha = {f.name.lower(): f for f in (copia / "override").iterdir()}
    antes = {}
    try:
        for n, d in arquivos.items():
            arq = ha.get(n.lower(), copia / "override" / n.lower())
            antes[arq] = arq.read_bytes() if arq.exists() else None
            g.troca_arquivo(arq, d)
        yield
    finally:
        for arq, d in antes.items():
            g.troca_arquivo(arq, d) if d is not None else arq.unlink(missing_ok=True)


def um_pulso(d):
    """a nuvem lancada numa pessoa, sem projetil: mesmos efeitos, faixas e salvamento, uma vez so"""
    d = bytearray(d)
    h, n = struct.unpack_from("<IH", d, 0x64)
    for i in range(n):
        d[h + 40 * i + 0x0C] = 1
        struct.pack_into("<H", d, h + 40 * i + 0x26, 1)
    return bytes(d)


def fases(postos):
    cria = lambda n, x, y: (400, E(f'CreateCreature("{n}",[{x}.{y}],0)'))  # noqa: E731
    lanca, nuvem, pulso = ([n for n in ALVOS if ALVOS[n][0] == f] for f in ("lanca", "nuvem", "pulso"))
    (x0, y0), longe = postos[0], postos[1:]
    out = [(12000, f"uvA('SetGlobal(\"UVP169\",\"GLOBAL\",1)') uvC:MoveToArea('{AREA}')"), *g.IMORTAL, (500, E(f"ActionOverride(Player1,JumpToPoint([{longe[-1][0]}.{longe[-1][1]}]))"))]
    out += [cria(n, x0 + 24 * (i % 3 - 1), y0 + 18 * (i // 3 - 1)) for i, n in enumerate(nuvem)] + [cria(CONJURADOR, x0 + 60, y0)]
    out += [cria(n, *longe[i]) for i, n in enumerate(lanca)] + [cria(LANCEIROS[n], longe[i][0] + 70, longe[i][1]) for i, n in enumerate(lanca)]
    out += [cria(n, longe[4][0] + 28 * (i % 4 - 2), longe[4][1] + 24 * (i // 4)) for i, n in enumerate(pulso)] + [cria(VIZINHO, longe[4][0], longe[4][1] - 40)]
    out += [(400, E(f'ActionOverride("{VIZINHO}",ReallyForceSpellRES("{UM_PULSO}","{n}"))')) for n in pulso]
    out += [(1500, E(f'ActionOverride("{CONJURADOR}",ForceSpellRES("IWIN991","uvfn7"))')), (9000, "")]
    out += [(100, E(f'ActionOverride("{LANCEIROS[n]}",ReallyForceSpellRES("IWPR216","{n}"))')) for n in lanca]  # sem os 3 s do conjuro, que com 3 partidas na maquina passavam de 7 s
    out += [(7000, "")]  # o tempo de cada passo corre DEPOIS dele: sem esta espera o save saia 0,1 s depois da lanca, com ela no ar (25/12, duas rodadas perdidas)
    out += [(1500, E(f'SetGlobal("{pe.MARCA}","GLOBAL",1)') + " " + E("SaveGame(1)")), (300, "uvLog('um')")]
    return [(ms, "uvSolta() " + x) for ms, x in out] + [(500, "uvLog('fim')")]


def ler(save):
    """{nome: (vida, vivo, {(efeito, parametro 1)})}"""
    a = next((d for q, d in g.pas.ler_sav(g.pas.arquivo(save, "baldur.sav").read_bytes()).items() if q.upper() == f"{AREA}.ARE"), None)
    out = {}
    if a is None:
        return out
    o, n = struct.unpack_from("<IH", a, 0x54)
    for i in range(n):
        co, ct = struct.unpack_from("<II", a, o + 272 * i + 0x88)
        c = a[co:co + ct]
        nome = c[0x280:0x2A0].split(b"\0")[0].decode("latin-1").lower()
        if nome in ALVOS:
            eo, en = struct.unpack_from("<II", c, 0x2C4)
            out[nome] = (struct.unpack_from("<h", c, 0x24)[0], not struct.unpack_from("<I", c, 0x20)[0] & g.MORTO,
                         {(struct.unpack_from("<I", c, eo + 264 * k + 8)[0], struct.unpack_from("<i", c, eo + 264 * k + 0x14)[0]) for k in range(en)})
    return out


def julgar(z):
    """([defeito], [sem prova])"""
    ruim, mudo = [], []
    for nivel in (5, 6):
        grupo = [z.get(n, (0, False, set())) for n, a in ALVOS.items() if a[:2] == ("pulso", nivel)]
        if not any(vivo for _, vivo, _ in grupo):
            ruim.append(f"nuvem, nivel {nivel}, salva: nenhum dos {len(grupo)} viveu")
        elif not any(vivo and vida < VIDA for vida, vivo, _ in grupo):
            mudo.append(f"nuvem, nivel {nivel}, salva: a nuvem nao chegou")
    for n, (feitico, nivel, salva, golem, morre) in ALVOS.items():
        if feitico == "pulso":
            continue
        quem = f"{feitico}, {'golem ' if golem else ''}nivel {nivel}, {'salva' if salva == SALVA else 'falha'}"
        vida, vivo, efeitos = z.get(n, (0, False, set()))
        if feitico == "lanca":
            if not vivo:
                mudo.append(f"{quem}: o alvo sumiu")
            elif vida >= VIDA:
                mudo.append(f"{quem}: o feitico nao chegou")
            else:
                ruim += [f"{quem}: ficou sem {o}" for o, tem in (("os -2 de armadura", (0, -2) in efeitos), ("o brilho", any(e == 8 for e, _ in efeitos))) if not tem]
        elif vivo == morre:
            ruim.append(f"{quem}: " + (f"devia morrer e tem {vida} de vida" if morre else "morreu e nao devia"))
        elif not morre and golem and vida < VIDA:
            ruim.append(f"{quem}: feriu-se ({vida} de vida), e o golem e imune")
        elif not morre and not golem and vida >= VIDA:
            mudo.append(f"{quem}: a nuvem nao chegou")
    return ruim, mudo


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("copia", type=Path)
    a.add_argument("destino", type=Path)
    a.add_argument("--faixas", type=Path)
    a.add_argument("--base", type=Path, default=g.can.BASE)
    a.add_argument("--so-comparar", action="store_true")
    a = a.parse_args(argv)
    if not a.so_comparar:
        l = Leitor(a.copia)
        base = l.ler(BASE, "cre")
        arqs = {f"{n}.cre": ficha(base, n, *ALVOS[n][1:4]) for n in ALVOS} | {f"{n}.cre": ficha(base, n, 12, SALVA, True) for n in (CONJURADOR, VIZINHO, *LANCEIROS.values())}
        arqs |= {f.name: f.read_bytes() for f in a.faixas.iterdir()} if a.faixas else {}
        arqs[f"{UM_PULSO}.spl"] = um_pulso(next((d for n, d in arqs.items() if n.lower() == "iwin991.spl"), None) or l.ler("iwin991", "spl"))
        with na_copia(a.copia, arqs):
            r = p.rodar(a.copia, a.destino, {"faixas": fases(g.espacados(l, AREA.lower(), 7, 400))}, {"faixas": "log:UVREF.um " * 4 + "saves:s1,1 foto:um log:UVREF.fim"},
                        base=a.base, ganchos={**pe.GANCHOS, **p.CAPITULO}, juntos=1, extra=pe.AJUDA)
        print(*(x for x in r["faixas"] if x.startswith("ERRO")), sep="\n")
    save = pe.do_bloco(a.destino / "faixas/s1", 1)
    if not save:
        print("SEM PROVA, falta o save")
        return 2
    ruim, mudo = julgar(ler(save))
    print(*(f"DEFEITO {x}" for x in ruim), *(f"SEM PROVA {x}" for x in mudo), f"{len(ALVOS)} alvos: {len(ruim)} defeito(s), {len(mudo)} sem prova", sep="\n")
    return 1 if ruim else 2 if mudo else 0


if __name__ == "__main__":
    sys.exit(main())
