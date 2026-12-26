#!/usr/bin/env python3
"""boo_volta.py - P35: no Sequestro do Boo (Unfinished Business), toda saida do Minsc e da Aerie tem volta, e nenhuma acao de conversa ficou malformada (so le; componente 1440).

Uso: python3 boo_volta.py JOGO      0 = certo; 1 = lista o que falta; 2 = o jogo nao tem a missao
"""
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
FALAS = {"minscj": "Minsc", "minscp": "Minsc", "aeriej": "Aerie", "korganj": "Korgan", "mazzyj": "Mazzy"}
ITEM = {"wwnoboo": "wweboo", "wwfboo": "wwnboo", "wwboo": "misc84"}
SAI = re.compile(r'EscapeArea(?:Destroy)?\(\d*\)')


def acoes(b):
    """[texto] da tabela de acoes de um .dlg"""
    o, n = struct.unpack_from("<II", b, 0x28)
    return [b[a:a + t].decode("latin1") for a, t in (struct.unpack_from("<II", b, o + 8 * i) for i in range(n))]


def malformada(t):
    """parenteses que nao fecham, ou acao que comeca dentro de outra"""
    fora = re.sub(r'"[^"]*"', '""', t)
    return any(x.count("(") != x.count(")") for x in fora.splitlines())


def roteiro_antes(t):
    """fora da equipe, o DPLAYER2.bcs abre a conversa de dispensa sozinho: quem sai por conta propria perde esse roteiro ANTES do LeaveParty (visto em jogo, 26/12/2026)"""
    for quem in [None] + re.findall(r'ActionOverride\("(\w+)",LeaveParty\(\)\)', t):
        sai, tira = (f'ActionOverride("{quem}",LeaveParty())', f'ActionOverride("{quem}",ChangeAIScript("",DEFAULT))') if quem else ("\nLeaveParty()", '\nChangeAIScript("",DEFAULT)')
        t2 = "\n" + t
        if sai in t2 and not -1 < t2.find(tira) < t2.find(sai):
            if quem and '\nChangeAIScript("",DEFAULT)' in t2[:t2.find(sai)]:
                continue  # e ele mesmo quem fala
            return False
    return True


def fila_perdida(t, dono):
    """quem fala e manda em si mesmo por ActionOverride perde o resto da fila; e nada roda depois que ele sai (visto em jogo, 26/12/2026: nem ele nem a Aerie largavam a equipe)"""
    sai = re.search(r"(?m)^(?:EscapeAreaMove|MoveBetweenAreas)\(", t)
    return f'ActionOverride("{dono}",' in t or bool(sai) and 'ActionOverride("Aerie",' in t[sai.start():]


def julgar(falas):
    """falas = {dialogo: [acoes]}; devolve [defeito]"""
    ruim = []
    for dlg, dono in FALAS.items():
        for t in falas.get(dlg, ()):
            missao = re.search(r'"WWBooGone",(?:"GLOBAL",)?[45]\)', t) or dono == "Minsc" and "GivePartyAllEquipment()" in t
            if not missao:
                continue
            resumo = f"{dlg}: {' '.join(t.split())[:140]}"
            if malformada(t):
                ruim.append("acao malformada, " + resumo)
            if SAI.search(t):
                ruim.append("some para sempre, " + resumo)
            if re.search(r'EscapeAreaMove\("AR0(?!406|607)', t):
                ruim.append("vai para o lugar errado, " + resumo)
            if re.search(r"Escape|MoveBetween", t) and '"KickedOut"' not in t:
                ruim.append("sai sem poder ser chamado de volta, " + resumo)
            if f'ActionOverride("{dono}",LeaveParty())' in t and "\nLeaveParty()" in t:
                ruim.append("larga a equipe duas vezes e perde o resto da fila, " + resumo)
            if re.search(r"Escape|MoveBetween", t) and fila_perdida(t, dono):
                ruim.append("perde o resto da fila, " + resumo)
            if re.search(r"Escape|MoveBetween", t) and not roteiro_antes(t):
                ruim.append("larga a equipe ainda com o roteiro que reabre a conversa, " + resumo)
    return ruim


def efeitos(b):
    """[(efeito, recurso)] do primeiro cabecalho de uma .spl, na ordem em que o motor os aplica"""
    cab, _, ef = struct.unpack_from("<IHI", b, 0x64)
    n, i0 = struct.unpack_from("<HH", b, cab + 0x1E)
    return [(struct.unpack_from("<H", b, ef + 48 * i)[0], b[ef + 48 * i + 0x14:ef + 48 * i + 0x1C].split(b"\0")[0].decode("latin1").lower()) for i in range(i0, i0 + n)]


def julgar_magia(nome, efs):
    """a protecao contra a propria magia (206) barra os efeitos que vem depois dela: tem de ser o ultimo. O item tem de ser criado (122), e o retrato nao muda (107)"""
    ruim = []
    if (206, nome) not in efs or efs.index((206, nome)) != len(efs) - 1:
        ruim.append(f"{nome}.spl: a protecao contra a propria magia nao e o ultimo efeito e barra os seguintes")
    if (122, ITEM[nome]) not in efs:
        ruim.append(f"{nome}.spl: nao cria {ITEM[nome]}")
    if any(op == 107 for op, _ in efs):
        ruim.append(f"{nome}.spl: troca o retrato")
    if nome != "wwnoboo" and (321, "wwnoboo") not in efs:
        ruim.append(f"{nome}.spl: nao desfaz a tristeza")
    return ruim


def main(argv):
    pasta = Path(argv[0]) / "override"
    nomes = {x.name.lower(): x for x in pasta.iterdir()}
    if "wweboo.itm" not in nomes:
        print("sem o Sequestro do Boo neste jogo")
        return 2
    falas = {d: acoes(nomes[d + ".dlg"].read_bytes()) for d in FALAS if d + ".dlg" in nomes}
    ruim = julgar(falas)
    for m in ITEM:
        ruim += julgar_magia(m, efeitos(nomes[m + ".spl"].read_bytes()))
    bcs = nomes["minsc.bcs"].read_bytes().decode("latin1").lower()
    if '"wweboo"' not in bcs.split("en\n")[0]:
        ruim.append("minsc.bcs: o bloco que tira o 'Restos de Boo' nao e o primeiro")
    print(*ruim or [f"{len(falas)} conversas: nenhuma saida sem volta no Sequestro do Boo"], sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
