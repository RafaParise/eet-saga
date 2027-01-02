#!/usr/bin/env python3
"""provar_plano_de_bolso.py - P176, numa COPIA: no Trono, o poder Plano de Bolso (SPIN649) volta quando some ao carregar o save, e ainda leva ao Plano? (01/01/2027)

Relatos de 2016 a 2026 (EET 71, G3 37116): depois do primeiro desafio o poder some ao recarregar. O EET diz, no fonte dele, que o EXECUTAVEL tira o poder na carga; quem devolve e o BALDUR25
(GavePocketPlane diferente de 0 e sem o poder = K#IN649). Quatro partidas, cada uma a partir do save da anterior:
  dar        sem a variavel nao vem (controle); com ela vem; tirado, volta; usado, leva a AR4500
  recarga    carrega o save com o poder: continua la, um so, e leva a AR4500; saindo do Plano, continua
  no-plano   carrega um save feito DENTRO do Plano, sai e usa de novo: o bloqueio de la dentro nao fica preso. Grava la duas vezes, com 19 s no meio: na 1a partida (01/01) o jogo recusou
             gravar logo na chegada, com o Cespenar surgindo; 123 sem save e 124 com save = era so o momento
  sem-dono   controle: o mesmo save com a variavel em 0. Sem o poder depois da carga = e mesmo o executavel que tira; com ele = o relato nao nasce na carga
Uso: python3 ferramentas/provar_plano_de_bolso.py COPIA DESTINO --base SAVE_DO_TRONO [--so CASO ...] [--so-ler]      (~1,5 min por partida, uma por vez; pela eet-vaga.sh)
Saida 0 = tudo certo; 1 = o poder faltou, dobrou ou nao levou; 2 = faltou save ou o controle falhou: nao prova nada.
"""
import argparse
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prova_rapida as p  # noqa: E402
import provar_gatilhos_iwd as i  # noqa: E402

E, PODER, VAR, PLANO = i.E, b"SPIN649", "GavePocketPlane", "AR4500"
USA = E('ActionOverride(Player1,SpellRES("SPIN649",Myself))')  # SpellRES so lanca o que esta na ficha: e o botao do jogador, e nao o feitico dado de graca
SAI = E("ActionOverride(Player1,ExitPocketPlane())")
# o primeiro desafio ja feito: sem isto a chegada ao Plano abre a conversa dele
FEITO = " ".join(E(f'SetGlobal("{a}","GLOBAL",{b})') for a, b in {"BeginChallenge1": 12, "PPRoom1": 1}.items())
# bloco: (o que se espera, quantos do poder, no Plano?)   None = nao se julga
ESPERA = {101: ("sem a variavel", 0, False), 102: ("com a variavel", 1, False), 103: ("tirado a forca", 1, False), 104: ("usado", None, True),
          111: ("carregado", 1, False), 112: ("usado depois da carga", None, True), 113: ("fora do Plano", 1, False),
          121: ("carregado no Plano", None, True), 122: ("saiu do Plano", 1, False), 123: ("usado de novo", None, True), 124: ("19 s depois, no Plano", None, True),
          131: ("carregado com a variavel em 0", None, False)}
# dentro do Plano o jogo recusa gravar quando quer (o Cespenar fala na hora): em 02/01/2027 faltou a 104, com a foto ja la dentro, e noutra rodada a 124 com a 123 gravada. Fora do Plano nunca recusou:
# se o poder nao levasse, a gravacao sairia e diria a area errada. Por isso uma cobre a outra
OUTRA = {104: 112, 123: 124, 124: 123}
CASOS = {"dar": (101, 104), "recarga": (111, 113), "no-plano": (121, 124), "sem-dono": (131, 131)}


def grava(n):
    return (4000, E(f'SetGlobal("{i.pe.MARCA}","GLOBAL",{n})') + " " + E("SaveGame(1)") + f" uvLog('bloco {n}')")


def var(n):
    return E(f'SetGlobal("{VAR}","GLOBAL",{n})')


def fases(caso):
    usa, sai = (25000, USA), (15000, SAI)
    out = {"dar": [(6000, FEITO + " " + var(0)), grava(101), (6000, var(1)), grava(102), (6000, E('ActionOverride(Player1,RemoveSpellRES("SPIN649"))')), grava(103), usa, grava(104)],
           "recarga": [(8000, "uvLog('carregou')"), grava(111), usa, grava(112), sai, grava(113)],
           "no-plano": [(8000, "uvLog('carregou')"), grava(121), sai, grava(122), usa, grava(123), (15000, ""), grava(124)],
           "sem-dono": [(8000, "uvLog('carregou')"), grava(131)]}[caso]
    return [(ms, "uvSolta() " + x) for ms, x in out] + [(500, "uvLog('fim')")]


def poderes(gam):
    """(quantas vezes o poder esta na ficha do protagonista, quantas ele ainda pode usar)"""
    co = struct.unpack_from("<I", gam, struct.unpack_from("<I", gam, 0x20)[0] + 4)[0]
    c = gam[co:co + struct.unpack_from("<I", gam, struct.unpack_from("<I", gam, 0x20)[0] + 8)[0]]
    sabe, n, _, _, pronta, m = struct.unpack_from("<6I", c, 0x2A0)
    if c[:8] != b"CRE V1.0" or sabe + 12 * n > len(c) or pronta + 12 * m > len(c):
        raise ValueError("a ficha do protagonista nao esta onde se esperava")
    nome = lambda o: c[o:o + 8].rstrip(b"\0").upper()  # noqa: E731
    return sum(nome(sabe + 12 * k) == PODER for k in range(n)), sum(nome(pronta + 12 * k) == PODER and c[pronta + 12 * k + 8] & 1 for k in range(m))


def sem_variavel(gam):
    """o .gam com a variavel em 0, sem mudar de tamanho"""
    b = bytearray(gam)
    o, n = struct.unpack_from("<II", b, 0x38)
    for k in range(n):
        if b[o + 84 * k:o + 84 * k + 32].split(b"\0")[0].upper() == VAR.upper().encode():
            struct.pack_into("<i", b, o + 84 * k + 0x28, 0)
            return bytes(b)
    raise ValueError(f"{VAR} nao esta no save")


def julgar(vistos):
    """(saida, [linha]); vistos = {bloco: (na ficha, prontos, area) ou None}"""
    linhas, ruim, falta = [], 0, 0
    for n, (quando, quer, no_plano) in ESPERA.items():
        v = vistos.get(n)
        if v is None and (outra := OUTRA.get(n)) and vistos.get(outra):
            linhas.append(f"{n} {quando}: o jogo recusou gravar no Plano; vale a {outra}, da mesma visita ou do mesmo uso")
            continue
        if v is None:
            falta += 1
            linhas.append(f"{n} {quando}: SEM SAVE")
            continue
        tem, pronto, area = v
        certo = (quer is None or tem == quer and pronto >= min(1, quer)) and (area == PLANO) == no_plano
        if n == 101 and not certo:
            falta += 1  # o controle: se o poder vem sem a variavel, o resto nao mede o roteiro
        ruim += not certo
        linhas.append(f"{n} {quando}: {tem} na ficha, {pronto} pronto(s), {area}{'' if certo else '  <-- ERRADO'}")
    v = vistos.get(131)
    if v:
        linhas.append("a carga " + ("TIRA o poder: so o BALDUR25 o devolve" if not v[0] else "NAO tira o poder nesta versao do jogo"))
    return (2 if falta else int(bool(ruim))), linhas


def ver(destino):
    out = {}
    for c, (de, ate) in CASOS.items():
        for n in range(de, ate + 1):
            s = i.pe.do_bloco(destino / c / "s", n)
            out[n] = s and (*poderes(i.v.gam_de(s).read_bytes()), i.ler(s, "")["onde"])
    return out


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("copia", type=Path)
    a.add_argument("destino", type=Path)
    a.add_argument("--base", type=Path)
    a.add_argument("--so", nargs="+", choices=list(CASOS), default=list(CASOS))
    a.add_argument("--so-ler", action="store_true")
    o = a.parse_args(argv)
    if not o.so_ler:
        if not o.base and "dar" in o.so:
            a.error("falta --base SAVE_DO_TRONO")
        for c, de in (("dar", None), ("recarga", 103), ("no-plano", 104), ("sem-dono", 103)):
            if c not in o.so:
                continue
            shutil.rmtree(o.destino / c / "s", ignore_errors=True)  # save de uma tentativa anterior nao e resultado desta (02/01/2027: o caso que nem comecou mostrou 121 a 123)
            base = o.base if de is None else i.pe.do_bloco(o.destino / "dar" / "s", de) or (i.pe.do_bloco(o.destino / "recarga" / "s", OUTRA[de]) if de in OUTRA else None)
            if base is None:
                print(f"{c}: sem o save {de} para comecar")
                continue
            if c == "sem-dono":
                nova = o.destino / "base-sem-dono" / base.name
                shutil.rmtree(nova.parent, ignore_errors=True)
                shutil.copytree(base, nova)
                g = i.v.gam_de(nova)
                g.write_bytes(sem_variavel(g.read_bytes()))
                base = nova
            quantos = CASOS[c][1] - CASOS[c][0] + 1
            saiu = p.rodar(o.copia, o.destino, {c: fases(c)}, {c: f"log:UVREF.bloco.1 foto:um {p.FIM} {p.FIM} saves:s,{quantos} foto:fim"}, base=base, juntos=1,
                           ganchos={**i.pe.GANCHOS, **p.CAPITULO}, extra=i.pe.AJUDA + i.ULTIMA)
            print(*(f"{c}: {x}" for x in saiu[c] if x.startswith(("ERRO", "fala"))), sep="\n")
    saida, linhas = julgar(ver(o.destino))
    print(*linhas, sep="\n")
    return saida


if __name__ == "__main__":
    sys.exit(main())
