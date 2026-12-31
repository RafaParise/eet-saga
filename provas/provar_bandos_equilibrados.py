#!/usr/bin/env python3
"""provar_bandos_equilibrados.py - P239, em partida, numa CÓPIA: os pontos do 2620 soltam bandos variados, um por vez e no tamanho da conta? (parise-linux, 30/12/2026)

É o provar_bandos.py da EET, com uma conta a mais: o grupo do próprio BG2 (Difficulty acima de 1, sem o bit 0x80) nasce INTEIRO, não é cortado pela verba (docs/ENCONTROS-FORMULA.md).
Uso: python3 provar_bandos_equilibrados.py COPIA DESTINO --montado PASTA --areas BG5201,BG2100 --casos 6n5      PASTA = saída do bandos_equilibrados.py montar
Poucos sorteios saem iguais por acaso (AR0802, 5 sorteios de 50%: 6%): área de 1 ou 2 pontos pede --entradas 8 --mansos (criaturas neutras: só conta quem nasce; sem ele a equipe morre antes do fim).
Entrada com 0 criaturas logo antes do salto para a noite (a 1ª de 3, a 2ª de 4) é da prova: criatura de encontro vive 1000 s e some no AdvanceTime.
Saída igual à do provar_bandos.py: 0 certo, 1 errado, 2 sem prova. ~9 min por área e caso.
"""
import os
import struct
import sys
from pathlib import Path

sys.path.insert(0, os.environ.get("EET_FERRAMENTAS") or str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))


def inteiro(conta):
    return lambda dif, poderes, verba: len(poderes) if dif > 1 else conta(dif, poderes, verba)


def vazia(clone, mansos=False):
    """a área da prova só com os pontos de encontro: em 30/12 o guarda da BG1802 e a múmia da AR5202 puxaram conversa, o jogo parou nela e o save não saiu"""
    def f(d, m, gs):
        a, fichas, colunas = clone(d, m, gs)
        a = bytearray(a)
        struct.pack_into("<HH", a, 0x58, 0, 0)  # moradores e regiões (gatilho, armadilha, passagem)
        a[0x94:0x9C] = bytes(8)  # o roteiro da área, que cria gente
        o, n = struct.unpack_from("<II", a, 0x60)
        for z in range(o, o + 200 * n, 200):  # toda hora e sempre: a AR5202 só solta à noite, 25% das vezes; aqui se mede QUEM sai, não quando
            struct.pack_into("<IHH", a, z + 0x88, 0xFFFFFFFF, 100, 100)
        if mansos:
            fichas = {n: manso(x) for n, x in fichas.items()}
        return bytes(a), fichas, colunas
    return f


def manso(cre):
    """a mesma ficha, neutra e sem roteiro: em 30/12, com 8 entradas, os mortos-vivos mataram o protagonista (a vida mínima não segura dreno) e o jogo não grava com ele morto"""
    x = bytearray(cre)
    x[0x248:0x270] = bytes(40)  # os cinco roteiros
    x[0x270] = 128  # neutro
    return bytes(x)


if __name__ == "__main__":
    import provar_bandos as b
    b.quantos, b.clone = inteiro(b.quantos), vazia(b.clone, "--mansos" in sys.argv)
    b.e.XP.setdefault(8, 125000)  # guerreiro de nível 8: seis somam 48, o começo do BG2
    b.e.XP.setdefault(12, 1000000)  # nível 12: seis somam 72, a maior soma em que a AR5202 dá 1,96 vez a experiência
    sys.exit(b.main([x for x in sys.argv[1:] if x != "--mansos"]))
