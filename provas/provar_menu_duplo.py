#!/usr/bin/env python3
"""provar_menu_duplo.py - o menu (214) que abre DENTRO de outro menu, clicado na barra do jogo, numa COPIA _prova-*: a escolha final chega ao feitico certo? (univo-core, 29/12/2026)

Um poder de cada familia: Mystra (feitico que nao afeta), bardo (segredo magico), escultor (esculpir magia). O heroi ganha o poder e os botoes sao apertados como o jogador faz:
habilidades especiais, o poder, a opcao do primeiro menu, a opcao do segundo. A opcao clicada nao e sempre a primeira, para o botao errado nao passar por certo.
O que se espera sai da tabela e dos bytes da copia: o poder sai da ficha (172), e entra o que a opcao diz (206, 328 ou 171). Quem julga e a ficha do heroi no save, nao a foto.
Com mais de 12 opcoes o botao 0 e o 11 sao as setas: a primeira opcao fica no 1, e ha caso na segunda e na ultima pagina.
Uso: python3 provar_menu_duplo.py COPIA DESTINO [--so-comparar]      fotos em DESTINO/menu/f*.png
Saida 0 = certo; 1 = diferenca; 2 = falta prova (o jogo nao chegou ao save).
"""
import argparse
import struct
import sys
from pathlib import Path

import provar_poderes_lancados as t
from eff_que_falta import efeitos as do_feitico
from menus_e_icones import opcoes, txt

CASOS = (("UVPM04", (1, 2)), ("UVPM04", (12, -1)), ("UVMG03", (1, 3)), ("UVBA05", (2, 14)))  # o bardo por ultimo: o que ele ganha fica na lista de habilidades
ESPECIAIS, SETA, CABEM, PAGINA = 11, 11, 12, 10


def apertos(k, n):
    """[botoes] ate a opcao k (de 0) num menu de n opcoes. A seta da direita (11) anda 10 e para nas 10 ultimas"""
    if not 0 <= k < n:
        raise ValueError(f"nao ha opcao {k} de {n}")
    if n <= CABEM:
        return [k]
    inicio = setas = 0
    while k >= inicio + PAGINA:
        inicio, setas = min(inicio + PAGINA, n - PAGINA), setas + 1
    return [SETA] * setas + [k - inicio + 1]


def menu(ler, spl):
    r = next(txt(e[20:28]) for _, e in do_feitico(ler(spl, "spl")) if e[:2] == b"\xd6\0")
    return opcoes(ler(r, "2da"))


def caminho(ler, poder, escolhas):
    """([botoes], feitico em que a ultima escolha da)"""
    botoes, spl = [], poder
    for k in escolhas:
        ops = menu(ler, spl)
        botoes += apertos(k % len(ops), len(ops))
        spl = ops[k]
    return botoes, spl


def julgar(poder, efs, ficha):
    """[erros]. efs = [(op, p2, recurso)] do feitico escolhido; ficha = a do heroi no save"""
    natos, tem, erros = t.natos(ficha), {(e[0], e[5]) for e in t.efeitos(ficha)}, []
    recursos = recursos_da_ficha(ficha)
    for op, _, r in efs:
        if op == 172 and r in natos:
            erros.append(f"{r} continua na ficha")
        elif op == 171 and r not in natos:
            erros.append(f"{r} nao entrou na ficha")
        elif op in (206, 328) and (op, r) not in recursos:
            erros.append(f"falta o {op} de {r}; ha {sorted(x for x in recursos if x[0] == op) or 'nenhum'}")
    if not any(op in (171, 206, 328) for op, _, _ in efs):
        erros.append(f"a escolha de {poder} nao da nada: {sorted(tem)}")
    return erros


def recursos_da_ficha(f):
    """{(op, recurso que o efeito cita)}: no efeito do save (264 bytes, sem o cabecalho EFF) o recurso fica no 0x28"""
    o, n = struct.unpack_from("<II", f, 0x2C4)
    return {(struct.unpack_from("<I", f, z + 8)[0], txt(f[z + 0x28:z + 0x30])) for z in range(o, o + 264 * n, 264)}


def heroi(gam):
    p, = struct.unpack_from("<I", gam, 0x20)
    o, n = struct.unpack_from("<II", gam, p + 4)
    return gam[o:o + n]


def fases(E, cliques):
    """cliques = [(poder, [botoes])]"""
    out, k = [(800, "uvLog('comeca')"), (300, E('ActionOverride("imoen2",DestroySelf())') + " " + E('SetGlobal("TalkedToGorion","GLOBAL",1)'))], 0
    for poder, botoes in cliques:
        out.append((1500, E(f'ActionOverride(Player1,AddSpecialAbility("{poder}"))')))
        for b in [ESPECIAIS, 0, *botoes]:
            out += [(400, f"buttonArray:OnLButtonPressed({b})"), (1800, f"uvLog('foto{k}.')"), (300, "uvLog('x')")]
            k += 1
        out.append((6000, "uvLog('rodada')"))  # uma rodada: o proximo poder nao espera a aura
    return out + [(1200, E("SaveGame(1)")), (900, "uvLog('salvo1.')"), (1500, "uvLog('fim')")], k


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia, a.destino = a.copia.resolve(), a.destino.resolve()
    if not a.copia.name.startswith("_prova"):
        sys.exit("so em copia _prova-*")
    import provar_talentos_dados as d  # poe as ferramentas da EET no caminho
    from lojas_itens import Leitor
    l = Leitor(a.copia)
    ler = lambda n, tipo: l.ler(n.lower(), tipo) or b""  # noqa: E731
    nome = lambda s: l.txt(struct.unpack_from("<i", ler(s, "spl"), 8)[0])  # noqa: E731
    planos = [(poder, *caminho(ler, poder, e)) for poder, e in CASOS]
    if not a.so_comparar:
        a.destino.mkdir(parents=True, exist_ok=True)
        d.r.shutil.rmtree(a.destino / "menu", ignore_errors=True)
        t.por_base(d, a.destino / "base")
        roteiro, n = fases(d.E, [(p, b) for p, b, _ in planos])
        passos = " ".join(f"log:UVREF.foto{k}[.] foto:f{k}" for k in range(n)) + " log:UVREF.salvo1[.] saves:s1,0 log:UVREF.fim"
        for y in d.p.rodar(a.copia, a.destino, {"menu": roteiro}, {"menu": passos}, base=a.destino / "base", juntos=1)["menu"]:
            if y.startswith(("ERRO", "nao")):
                print(y)
    saves = list((a.destino / "menu").glob("s1/000000001-*"))
    if not saves:
        print("SEM PROVA o jogo nao chegou ao save")
        return 2
    ficha, pior = heroi(d.v.gam_de(saves[0]).read_bytes()), 0
    for poder, botoes, final in planos:
        efs = [(struct.unpack_from("<H", e)[0], struct.unpack_from("<i", e, 8)[0], txt(e[20:28])) for _, e in do_feitico(ler(final, "spl"))]
        erros = julgar(poder, efs, ficha)
        print("ERRO " if erros else "ok   ", f"{nome(poder)} ({poder}), botoes {botoes}: {nome(final)} ({final})", *(f"\n        {x}" for x in erros))
        pior |= bool(erros)
    return pior


if __name__ == "__main__":
    sys.exit(main())
