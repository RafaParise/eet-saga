#!/usr/bin/env python3
"""gerar_pericias.py - P90: as pericias do Icewind Dale 2 numa pessoa da saga (univo-core, 26/12/2026).

gerar_pericias.py listar | roteiro
Uma magia por pericia e valor, UVPnnkk (nn = numero na SKILLS.2DA, kk = pontos). Ela tira a do valor de antes, poe o efeito inteiro do valor novo e grava UVPnn = kk na PESSOA, como os talentos (gerar_talentos.py).
Regras das tabelas do Icewind Dale 2 comprado (SKILLS, SKILCOST e SKILLPTS), conferidas pelo teste; pontos, custo e teto sao contados na tela (m_uvpere.lua).
Conversao da casa: 1 ponto de pericia = 5%, a mesma do bonus de Oghma. Sem botao na saga para a classe (o bardo nao se esconde), a pericia nao se oferece: seria ponto jogado fora.
"""
import argparse
import sys

import gerar_talentos as g

TETO = 33  # nivel 30 + 3
COLUNAS = {1: "WIZ", 2: "FTR", 3: "CLR", 4: "ROG", 5: "BRD", 6: "PAL", 11: "DRD", 12: "RGR", 19: "SOR", 20: "MNK", 21: "DRD"}  # numero da classe na saga; o xama conta como druida, o barbaro (kit) como BBN
PONTOS = {"BBN": 2, "BRD": 2, "CLR": 1, "DRD": 2, "FTR": 1, "MNK": 2, "PAL": 1, "RGR": 2, "ROG": 4, "SOR": 1, "WIZ": 1}
POR_PONTO = 5
ENCANTAR = "SPCL311"  # o Encantar Animal que o patrulheiro da saga ja tem


def soma(*ops):
    return lambda k: [g.ef(op, POR_PONTO * k) for op in ops]


def fala(_):
    return []


def animal(k):
    return [g.agora(171, rec=ENCANTAR)] if k % 5 == 1 else []


CONVERSA = "Abre respostas nas conversas do Icewind Dale 2."
SOMBRA, ARMADILHA = ("ROG", "RGR", "MNK"), ("ROG", "MNK")
# numero: (nome, classes de custo 1, so estas podem (None = todas), texto, efeitos do valor k)
PERICIAS = {
    0: ("Alquimia", ("BRD", "SOR", "WIZ"), None, "+5 de Conhecimento por ponto. " + CONVERSA, soma(21)),
    1: ("Empatia com Animais", ("DRD", "RGR"), ("DRD", "RGR"), "Encantar Animal uma vez por dia; mais um uso a cada cinco pontos.", animal),
    2: ("Blefar", ("BRD", "ROG", "SOR"), None, CONVERSA, fala),
    4: ("Diplomacia", ("BRD", "CLR", "DRD", "MNK", "PAL", "ROG", "SOR"), None, CONVERSA, fala),
    5: ("Desarmar Dispositivos", ("ROG",), ARMADILHA, "+5% em Achar Armadilhas por ponto, que também as desarma.", soma(91)),
    6: ("Esconder-se", ("BRD", "MNK", "RGR", "ROG"), SOMBRA, "+5% em Esconder-se nas Sombras por ponto.", soma(275)),
    7: ("Intimidar", ("BBN", "FTR", "ROG"), None, CONVERSA, fala),
    8: ("Conhecimento Arcano", ("BRD", "CLR", "MNK", "SOR", "WIZ"), None, "+5 de Conhecimento por ponto. " + CONVERSA, soma(21)),
    9: ("Mover-se em Silêncio", ("BRD", "MNK", "RGR", "ROG"), SOMBRA, "+5% em Mover-se em Silêncio por ponto.", soma(59)),
    10: ("Abrir Trancas", ("ROG",), ("ROG",), "+5% em Abrir Trancas por ponto.", soma(90)),
    11: ("Bater Carteiras", ("BRD", "ROG"), ("BRD", "ROG"), "+5% em Bater Carteiras por ponto.", soma(92)),
    12: ("Procurar", ("RGR", "ROG"), ARMADILHA, "+5% em Achar Armadilhas por ponto.", soma(91)),
    13: ("Identificar Magia", ("BRD", "CLR", "DRD", "SOR", "WIZ"), None, "+5 de Conhecimento por ponto.", soma(21)),
    15: ("Sobrevivência", ("BBN", "DRD", "RGR"), None, CONVERSA, fala),
}
FORA = {3: "Concentração: a saga não tem o teste de concentração do Icewind Dale 2; toda magia atingida se perde, por regra do motor",
        14: "Usar Instrumento Mágico: o motor só sabe liberar TODO item (efeito 302), arma e armadura inclusive"}


def nome(n, k):
    return f"UVP{n:02d}{k:02d}"


def arquivos():
    out = {}
    for n, (_, _, _, _, faz) in PERICIAS.items():
        for k in range(1, TETO + 1):
            eu = nome(n, k)
            out[f"{eu}A.eff"], out[f"{eu}F.eff"] = g.eff_var(f"UVP{n:02d}", k, False), g.eff_var(f"UVP{n:02d}", k, True)
            out[f"{eu}.spl"] = g.magia([*(g.ef(321, rec=nome(n, z), tempo=1) for z in range(1, TETO + 1)), *faz(k), g.agora(177, 0, 2, rec=f"{eu}A"), g.ef(177, 0, 2, rec=f"{eu}F")])
    return out


BITS = 6  # 33 cabe em 6


def espelho():
    """o valor de cada pericia da pessoa da vez vai, bit a bit, para a global UVPE<vaga><nn> que a tela le. Sem mudanca, nenhuma acao"""
    out = ""
    for i in range(1, 7):
        for n in sorted(PERICIAS):
            for b in range(BITS):
                dela, tela = f'NextTriggerObject(PartySlot{i})\n  {{}}BitCheck("UVP{n:02d}","LOCALS",BIT{b})', f'{{}}BitCheck("UVPE{i}{n:02d}","GLOBAL",BIT{b})'
                for ha, falta, muda in (("", "!", 1 << b), ("!", "", -(1 << b))):
                    out += g.bloco([f'Global("UVQVEZ","GLOBAL",{i})', tela.format(falta), dela.format(ha)], [f'IncrementGlobal("UVPE{i}{n:02d}","GLOBAL",{muda})'])
    return out


def dados_lua():
    linhas = [f"  {{ n = {n}, nome = {g.lua_texto(a)}, custo = {g.lua_texto({c: 1 for c in de})}, so = {g.lua_texto({c: True for c in so}) if so else 'nil'}, passo = {'true' if faz is animal else 'nil'}, texto = {g.lua_texto(t)} }}," for n, (a, de, so, t, faz) in
              sorted(PERICIAS.items(), key=lambda x: x[1][0])]
    return "uvPer = {\n" + "\n".join(linhas) + f"\n}}\nuvPerColuna = {g.lua_texto(COLUNAS)}\nuvPerPontos = {g.lua_texto(PONTOS)}\n"


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("acao", choices=("listar", "roteiro"))
    a = p.parse_args(argv)
    if a.acao == "roteiro":
        print(espelho(), end="")
        return 0
    for n, (rotulo, de, so, texto, _) in sorted(PERICIAS.items()):
        print(f"{n:2} {rotulo}: {texto} Da classe: {', '.join(de)}.{' Só: ' + ', '.join(so) + '.' if so else ''}")
    for n, por_que in FORA.items():
        print(f"{n:2} FORA. {por_que}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
