#!/usr/bin/env python3
"""medir_ataques_arco.py - P342 (EET): da para tirar SO do arco o ataque a mais que a pericia da (wspatck.2da)? Numa COPIA _prova-*. (univo-core, 29/12/2026)

Guerreiros com o arco longo do jogo (efeito 1 no modo 1, "fica em 2") e com um igual no modo 3. De cada um se le:
  o numero de ataques que o motor calcula (CheckStat), com o arco, com a espada e com o arco de novo;
  as FLECHAS gastas por rodada, contadas em dois saves pelo relogio do jogo: e o que vale na luta.
  tabela  niveis 1, 7, 13 e 30, com 1, 2 e 5 pontos (os seis pares que mudam a tabela).
  soma    nivel 13, 2 pontos: com pressa, pressa maior, +1 ataque, "fica em 5"; arco de 4 ataques no modo 3; e o arco do modo 1 com um -1 junto.
  meio    o arco com "fica em 1 1/2" no modo 1, niveis 1, 7 e 13, com 1, 2 e 5 pontos, e ladrao e bardo com 1 ponto.
  poupa   o arco que "fica em 2" para todos e em 1 1/2 so para as classes guerreiras (177 por classe).
Uso: python3 medir_ataques_arco.py COPIA DESTINO [tabela|soma|meio|poupa] [--so-comparar]      Saida 0 = tudo medido; 2 = falta medida
"""
import argparse
import struct
import sys
from pathlib import Path

import provar_poderes_lancados as t
from provar_chamados import criaturas, fases as cena_de, salva

ARCO, ESPADA, FLECHA = "BOW01", "SW1H01", "AROW01"
P_ARCO, P_ESPADA, PILHA, ALJAVAS = 104, 89, 80, (13, 14, 15)
ATAQUES = {**{n: n for n in range(6)}, 6: .5, 7: 1.5, 8: 2.5, 9: 3.5, 10: 4.5}  # como o motor escreve o numero de ataques
ARCOS = {"modo 1": ARCO, "modo 3": "UVARC3", "modo 3, 4 ataques": "UVARC4", "modo 1 e -1": "UVARCN", "valor 1 1/2": "UVARC7", "1 1/2 so guerreiros": "UVARCP"}
MAIS = {"": (), "pressa": ((16, 0, 0),), "pressa maior": ((16, 0, 1),), "+1 ataque": ((1, 1, 0),), "fica em 5": ((1, 5, 1),), "ladrao": (), "bardo": (), "mago-ladrao": (), "paladino": (), "patrulheiro": (), "guerreiro-ladrao": (), "clerigo-patrulheiro": ()}
CLASSE = {"ladrao": 4, "bardo": 5, "mago-ladrao": 13, "paladino": 6, "patrulheiro": 12, "guerreiro-ladrao": 9, "clerigo-patrulheiro": 18}  # os outros sao guerreiros
GUERREIROS = (2, 6, 7, 8, 9, 10, 12, 16, 17, 18)  # CLASS.IDS: puros e multiplos com guerreiro, paladino ou patrulheiro
LUGARES = [t.vaga(i) for i, v in enumerate(t.VAGAS) if v % 7 < 4]  # nas tres colunas da direita o jogo atirava a um terco do ritmo, com qualquer arco (29/12/2026)
CASOS = {"tabela": [(n, p, a, "") for a in ("modo 1", "modo 3") for n, p in ((1, 1), (1, 2), (7, 2), (13, 2), (13, 5), (30, 2))],
         "soma": [(13, 2, a, m) for a in ("modo 1", "modo 3") for m in MAIS if m not in CLASSE] + [(13, 2, "modo 3, 4 ataques", ""), (13, 2, "modo 1 e -1", ""), (1, 2, "modo 1 e -1", "")],
         "meio": [(n, p, "valor 1 1/2", "") for n in (1, 7, 13) for p in (1, 2, 5)] + [(n, 1, "valor 1 1/2", c) for c in ("ladrao", "bardo") for n in (1, 13)],
         "poupa": [(n, p, "1 1/2 so guerreiros", c) for n, p, c in ((1, 1, ""), (1, 2, ""), (7, 2, ""), (13, 2, ""), (13, 2, "+1 ataque"), (1, 1, "ladrao"), (13, 1, "ladrao"), (1, 1, "bardo"), (13, 1, "mago-ladrao"),
                                                                    (13, 2, "paladino"), (13, 2, "patrulheiro"), (13, 2, "guerreiro-ladrao"), (13, 2, "clerigo-patrulheiro"))]}
LUTA = 3  # vezes 16 s de tiro entre os dois saves
RODADA = 6  # segundos
PASSOS = "log:UVREF.salvo1[.] saves:s1,0 foto:tiro " + "".join(f"log:UVREF.espera{k}[.] " for k in range(LUTA)) + "log:UVREF.salvo2[.] saves:s2,0 log:UVREF.fim"


def arco(b, p1=2, modo=1, junto=None):
    """o arco com o efeito 1 trocado; junto = (quanto, modo) de um segundo efeito 1"""
    b = bytearray(b)
    fo, fi, n = struct.unpack_from("<IHH", b, 0x6A)
    onde = [z for z in range(fo + 48 * fi, fo + 48 * (fi + n), 48) if struct.unpack_from("<H", b, z)[0] == 1]
    if len(onde) != 1 or struct.unpack_from("<ii", b, onde[0] + 4) != (2, 1):
        raise ValueError("o arco da copia nao tem o efeito 1 (2, modo 1) uma vez so")
    struct.pack_into("<ii", b, onde[0] + 4, p1, modo)
    if junto:  # toma o lugar da primeira cor
        z = fo + 48 * fi
        if struct.unpack_from("<H", b, z)[0] != 7:
            raise ValueError("o primeiro efeito do arco nao e cor")
        b[z:z + 48] = b[onde[0]:onde[0] + 48]
        struct.pack_into("<ii", b, z + 4, *junto)
    return bytes(b)


def so_guerreiros(b, p1):
    """(o arco com um 177 por classe guerreira no fim dos efeitos de vestir, o .eff que ele chama: efeito 1, fica em p1)"""
    b = bytearray(b)
    fo, fi, n = struct.unpack_from("<IHH", b, 0x6A)
    if fi or fo + 48 * n != len(b):
        raise ValueError("os efeitos de vestir do arco nao sao os ultimos do arquivo")
    for c in GUERREIROS:
        b += struct.pack("<HBBiiBBIBB8s", 177, 1, 0, c, 5, 2, 0, 0, 100, 0, b"UVARCP") + bytes(20)
    struct.pack_into("<H", b, 0x70, n + len(GUERREIROS))
    e = bytearray(272)
    e[:16] = b"EFF V2.0" * 2
    struct.pack_into("<IIIiiI", e, 0x10, 1, 1, 0, p1, 1, 2)
    struct.pack_into("<H", e, 0x2C, 100)
    return bytes(b), bytes(e)


def da_tabela(texto, nivel, pontos):
    """quanto a wspatck soma: negativo conta meio ataque (-1 = 1/2, -2 = 3/2)"""
    linha = next(x.split() for x in texto.splitlines()[3:] if x.split()[:1] == [str(pontos)])
    v = int(linha[nivel])
    return v if v >= 0 else -v - .5


def roteiro():
    return "".join(f"""IF
  !Global("UVNAXX","GLOBAL",{x + 50})
  CheckStat(Myself,{x},NUMBEROFATTACKS)
THEN
  RESPONSE #100
    SetGlobal("UVNAXX","GLOBAL",{x + 50})
END
""" for x in range(11))


def flechas(f, qual=FLECHA):
    """quantas flechas (ou `qual`) ha na ficha do save (a primeira letra vira * quando a copia do item vai junto)"""
    o, n = struct.unpack_from("<II", f, 0x2BC)
    return sum(struct.unpack_from("<H", f, z + 10)[0] for z in range(o, o + 20 * n, 20) if f[z + 1:z + 8].split(b"\0")[0].upper() == qual[1:].encode())


def com_flechas(f):
    b = bytearray(f)
    o, n = struct.unpack_from("<II", b, 0x2BC)
    for z in range(o, o + 20 * n, 20):
        if b[z:z + 8].split(b"\0")[0] == FLECHA.encode():
            struct.pack_into("<H", b, z + 10, PILHA)
    return bytes(b)


def fases(E, cria, n):
    junto = lambda xs: [(100, " ".join(E(x) for x in xs[i:i + 12])) for i in range(0, len(xs), 12)]  # noqa: E731
    le = lambda k: [(100, f"uvLog('le{k} '" + "".join(f"..Infinity_GetScriptVarInt('UVNA{i:02}')..' '" for i in range(n)) + ")")]  # noqa: E731
    guarda = lambda k: [(m, x or E("SaveGame(1)")) for m, x in salva(k)]  # noqa: E731
    arma = lambda s: junto([f'ActionOverride("uvza{i:02}",SelectWeaponAbility({s},0))' for i in range(n)])  # noqa: E731
    *antes, fim = cena_de(E, cria, [])
    return [*antes, *arma("SLOT_WEAPON0"), (4000, "uvLog('armados')"), *le(1), *junto([f'ActionOverride("uvza{i:02}",Attack("uvzc{i:02}"))' for i in range(n)]), (7000, "uvLog('atiram')"), *guarda(1),
            *((16000, f"uvLog('espera{k}.')") for k in range(LUTA)), *guarda(2), *junto([f'ActionOverride("uvza{i:02}",ClearActions(Myself))' for i in range(n)]),
            *arma("SLOT_WEAPON1"), (5000, "uvLog('espada')"), *le(2), *arma("SLOT_WEAPON0"), (5000, "uvLog('arco')"), *le(3), fim]


def leituras(linhas, n):
    """[[ataques com o arco, com a espada, com o arco de novo]] por caso; None = nao leu"""
    por = {x.split()[0]: x.split()[1:] for x in linhas if x[:2] == "le" and x[2:3].isdigit()}
    return [[ATAQUES.get(int(float(por[f"le{k}"][i])) - 50) if len(por.get(f"le{k}", ())) == n else None for k in (1, 2, 3)] for i in range(n)]


def por_rodada(antes, depois, segundos, qual=FLECHA):
    if antes is None or depois is None or segundos <= 0:
        return None
    return round((flechas(antes, qual) - flechas(depois, qual)) * RODADA / segundos, 2)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("qual", nargs="?", choices=tuple(CASOS))
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia, a.destino = a.copia.resolve(), a.destino.resolve()
    if not a.copia.name.startswith("_prova"):
        sys.exit("so em copia _prova-*")
    import provar_talentos_dados as d
    l, over, falta = d.mm.gm.Leitor(a.copia), a.copia / "override", 0
    a.destino.mkdir(parents=True, exist_ok=True)
    tabela = l.ler("wspatck", "2da").decode("latin1")
    for nome in [a.qual] if a.qual else list(CASOS):
        casos, aqui = CASOS[nome], a.destino / nome
        if not a.so_comparar:
            b, molde, cria = l.ler(ARCO.lower(), "itm"), d.mm.alvo(l, "a"), []
            arq = {"uvarc3.itm": arco(b, 2, 3), "uvarc4.itm": arco(b, 4, 3), "uvarcn.itm": arco(b, 2, 1, (-1, 0)), "uvarc7.itm": arco(b, 7, 1)}
            arq["uvarcp.itm"], arq["uvarcp.eff"] = so_guerreiros(b, 7)
            bcs = d.compilar(a.copia, roteiro)
            for i, (nivel, pontos, qual, mais) in enumerate(casos):
                x, y = LUGARES[i]
                ficha = {**d.FICHA, 0x234: nivel, 0x235: nivel if CLASSE.get(mais) in (9, 13, 18) else 0, 0x236: 0, 0x238: 18, 0x271: 1, 0x272: 1, 0x273: CLASSE.get(mais, 2), 0x275: 1}
                itens = [(d.pt.ARMA1, ARCOS[qual]), (d.pt.ARMA2, ESPADA), *((z, FLECHA) for z in ALJAVAS)]
                f = bytearray(com_flechas(d.pt.bicho(molde, f"uvza{i:02}", [(233, pontos, P_ARCO), (233, pontos, P_ESPADA), *MAIS[mais]], ficha=ficha, itens=itens)))
                f[0x248:0x250] = f"UVNA{i:02}".encode().ljust(8, b"\0")
                arq |= {f"uvza{i:02}.cre": bytes(f), f"uvzc{i:02}.cre": d.pt.bicho(molde, f"uvzc{i:02}", d.pt.IMORTAL), f"uvna{i:02}.bcs": bcs.replace(b"UVNAXX", f"UVNA{i:02}".encode())}
                cria += [(f"uvza{i:02}", (x, y)), (f"uvzc{i:02}", (x, y + 45))]
            base = a.destino / f"base-{nome}"
            t.por_base(d, base)
            d.r.shutil.rmtree(aqui, ignore_errors=True)
            try:
                for n, z in arq.items():
                    (over / n).write_bytes(z)
                linhas = d.p.rodar(a.copia, a.destino, {nome: fases(d.E, cria, len(casos))}, {nome: PASSOS}, base=base, juntos=1)[nome]
            finally:
                for n in arq:
                    (over / n).unlink(missing_ok=True)
            (aqui / "linhas.txt").write_text("\n".join(linhas), encoding="utf-8")
            print(*(f"   {y}" for y in linhas if y.startswith(("ERRO", "nao"))), sep="\n")
        linhas = (aqui / "linhas.txt").read_text(encoding="utf-8").splitlines() if (aqui / "linhas.txt").is_file() else []
        saves = sorted({struct.unpack_from("<I", d.v.gam_de(s).read_bytes(), 8)[0]: s for s in aqui.glob("s*/000000001-*")}.items())  # s2 traz tambem o save de s1
        fichas = [{n: f for _, n, _, _, f in criaturas(d, s)} for _, s in saves]
        tempo = saves[-1][0] - saves[0][0] if len(saves) == 2 else 0
        print(f"== {nome}: {len(saves)} saves, {tempo} s de tiro entre eles")
        for i, ((nivel, pontos, qual, mais), (com, espada, volta)) in enumerate(zip(casos, leituras(linhas, len(casos)))):
            gasta = por_rodada(*(z.get(f"uvza{i:02}") for z in fichas), tempo) if len(fichas) == 2 else None
            falta += None in (com, espada, volta, gasta)
            guerreiro = CLASSE.get(mais, 2) in GUERREIROS
            soma = 0 if not guerreiro else da_tabela(tabela, nivel, pontos)  # a tabela so vale para guerreiro
            base = 1.5 if qual == "valor 1 1/2" or qual == "1 1/2 so guerreiros" and guerreiro else 2
            print(f"{'SEM MEDIDA' if None in (com, espada, volta, gasta) else 'medido    '} nivel {nivel:2}, {pontos} pontos, {qual}{', ' + mais if mais else ''}: motor {com}, flechas por rodada {gasta}; espada {espada}; arco de novo {volta} (tabela: arco {base + soma}, espada {1 + soma})")
    return 2 if falta else 0


if __name__ == "__main__":
    sys.exit(main())
