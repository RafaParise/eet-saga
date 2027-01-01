#!/usr/bin/env python3
"""auditar_subracas.py - P154: a descricao de cada sub-raca contra os efeitos da magia que a aplica, nos dois sentidos (so le).

  python3 ferramentas/auditar_subracas.py JOGO        saida 0 = todo efeito esta no texto e toda linha do texto tem efeito
"""
import collections
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

ARQ = {1: "aasim", 2: "tiefl", 3: "drow", 4: "ewild", 5: "dwgld", 6: "duerg", 7: "hlstr", 8: "hlgho", 9: "svirf", 11: "emoon", 12: "sol", 13: "bosq", 14: "avar",
       15: "escu", 16: "leve", 17: "roch", 18: "mlua", 19: "mbos", 20: "mdro", 21: "omon", 22: "ocin"}
ATRIBUTO = {6: "Carisma", 10: "Constituição", 15: "Destreza", 19: "Inteligência", 44: "Força", 49: "Sabedoria"}
INATA = {"SRFFIRE": "Fogo das Fadas", "UVDLUZ": "Luzes Dançantes", "UVPASSO": "Passo Ligeiro", "UVDESC": "Escuridão", "SRBLIND": "Cegueira 1", "SRSNSCOH": "Queimadura Solar", "SRSVINV": "Invisibilidade",
         "SRSVMIM": "Imagem de Espelho", "SRSVBLR": "Desfoque", "SPCL412": "Armar Armadilha"}
# 142 icone, 328 estado interno, 318 condicao do efeito seguinte, 7 cor
CALADO = {142, 328, 318, 7}
SABIDO = [r"Não voa"]  # linha que nao promete efeito


def efeitos(d):
    o, = struct.unpack_from("<I", d, 0x6A)
    for i in range(o, len(d) - 47, 48):
        op, p1, p2 = struct.unpack_from("<Hxxii", d, i)
        yield op, p1, p2, d[i + 0x14:i + 0x1C].split(b"\0")[0].decode("latin1").upper(), struct.unpack_from("<i", d, i + 0x2C)[0]


INIMIGO = {143: "orcs", 161: "goblins", 111: "hobgoblins", 165: "bugbears", 112: "kobolds"}  # RACE.IDS; as outras sao as aberracoes do anao dourado
PARALISIA = {109, 175, 185}  # os tres efeitos que paralisam; bloquear um so (101) nao e imunidade


def esperado(lista, nomes=()):
    """[regex que uma linha do texto tem de casar] para os efeitos da magia"""
    soma, saida, inatas, imunes = {}, [], {}, set()
    for op, p1, p2, res, esp in lista:
        if op in ATRIBUTO:
            soma[op] = soma.get(op, 0) + p1
        elif op == 171:
            inatas[res] = inatas.get(res, 0) + 1
        elif op == 0:
            saida.append(rf"\+{p1} na Classe de Armadura contra projéteis" if p2 == 2 else f"SEM REGRA CA {p1},{p2}")
        elif op in (27, 28, 29, 30):
            saida.append(r"Resistência a .*" + {27: "ácido", 28: "frio", 29: "eletricidade", 30: "fogo"}[op] + rf".*\+{p1}\b")
        elif op == 272:
            saida += [r"5% por nível acima do 3º, até 50%"] if res == "UVSVRM" else [r"Cegueira à Luz.*-1 no PACA0.*salvamento.*-5 nas habilidades de ladrão.*visão"] if res == "SRDBLIND" else [r"\+10 em Achar Armadilhas em áreas escuras", r"melhora para \+20 em áreas escuras"]
        elif op == 101 and p2 in PARALISIA:
            imunes.add(p2)
        elif op == 233:
            saida.append(r"\+1 Habilidade com Machado")
        elif op == 178:
            saida.append(rf"\+{esp} .*ataque contra .*\b{INIMIGO.get(p1, 'aberrações')}\b")
        elif op == 219:
            saida.append(r"\+2 na Classe de Armadura contra gigantes")  # o motor vale sempre 2, seja qual for o numero escrito (visto em jogo: provar_inimigos_raca.py)
        elif op not in CALADO:
            regra = {37: rf"\+{p1}\b.*salvamento contra magias", 59: rf"\+{p1}\b.*Mover-se em Silêncio|Mover-se em Silêncio.*\+{p1}\b", 63: "Visão no Escuro", 69: "Indetectabilidade",
                     91: rf"\+{p1}\b.*(?:Achar Armadilhas|armadilhas em pedra)", 104: rf"apenas {p1}% da experiência", 108: rf"{p1} Reputação", 166: rf"{p1}% Resistência à Magia", 176: rf"Passo mais rápido: \+{p1}\b",
                     275: rf"\+{p1}\b.*Esconder-se nas Sombras|Esconder-se nas Sombras.*\+{p1}\b", 325: rf"\+{p1}\b.*em todas as jogadas de salvamento"}
            saida.append(regra.get(op, f"SEM REGRA opcode {op}"))
    if imunes:
        saida.append(r"Imun\w+ a paralisia" if imunes == PARALISIA else f"SEM REGRA imunidade so a {sorted(imunes)}: paralisia pede {sorted(PARALISIA)}")
    saida += [rf"{v:+d} {ATRIBUTO[o]}|{ATRIBUTO[o]}: {v:+d}".replace("+", r"\+") for o, v in soma.items()]
    # a juncao das magias iguais troca o codigo (SRSVMIM por OHBWI212, leva 21): vale o nome que o jogo mostra
    saida += [rf"{INATA.get(r) or (re.escape(nomes[r]) if r in nomes else 'SEM REGRA ' + r)}.*" + ("" if r == "SRBLIND" else rf"{n}/dia") for r, n in inatas.items()]
    return list(dict.fromkeys(saida))


def comparar(lista, texto, nomes=()):
    """nomes: {codigo da magia: nome na tela}, para o poder inato que nao esta na INATA"""
    linhas = [x.strip() for x in re.split(r"[\n;]", re.split(r"Vantagens:", texto, maxsplit=1)[1])] if "Vantagens:" in texto else []
    linhas = [x for x in linhas if x and not re.match(r"(Desvantagens:|nenhuma$)", x)]
    quer = esperado(lista, nomes)
    falta = [f"o arquivo faz e o texto nao diz: {q}" for q in quer if not any(re.search(q, x, re.I) for x in linhas)]
    return falta + [f"o texto diz e o arquivo nao faz: {x}" for x in linhas if not any(re.search(q, x, re.I) for q in [*quer, *SABIDO])]


def repetidas(texto):
    """linha escrita duas vezes: em 01/01/2027 o acertos_textos.tpa somava a Reputacao ao texto que ja a trazia"""
    return [f"linha repetida: {x}" for x, q in collections.Counter(y.strip() for y in texto.splitlines() if y.strip()).items() if q > 1]


def main(argv=None):
    import enxuga_pacotes  # aqui dentro: o juiz_racas.py le os dois
    jogo = Path((argv or sys.argv[1:])[0])
    tracos = enxuga_pacotes.partes(jogo)
    ov = {p.name.lower(): p for p in (jogo / "override").iterdir()}
    tlk = (jogo / "lang/pt_BR/dialog.tlk").read_bytes()
    base, = struct.unpack_from("<I", tlk, 14)

    def fala(r):
        a, n = struct.unpack_from("<II", tlk, 18 + 26 * r + 18)
        return tlk[base + a:base + a + n].decode("utf-8", "replace")

    def nomes(lista):
        d = {}
        for x in {x[3] for x in lista if x[0] == 171 and x[3].lower() + ".spl" in ov}:
            s = fala(max(0, struct.unpack_from("<i", ov[x.lower() + ".spl"].read_bytes(), 8)[0])).strip()
            d.update({x: s} if s else {})
        return d

    tabela = {int(a): int(b) for a, b in re.findall(r"'\] = \{(\d+), (\d+)\}", ov["m_zzsubr.lua"].read_text("utf-8", "replace"))}
    ruim = [f"sub-raca {n} da tela sem magia conhecida" for n in tabela if n not in ARQ] + [f"sub-raca {n} fora da tela" for n in ARQ if n not in tabela]
    for n in sorted(tabela.keys() & ARQ.keys()):
        nome = ("sr_" if n < 12 else "uvs_") + ARQ[n]
        lista = [e for x in (nome, *tracos.get(nome, ())) for e in efeitos(ov[x + ".spl"].read_bytes())]  # P390: o pacote da sub-raca e um por traco
        ruim += [f"{nome}: {x}" for x in comparar(lista, fala(tabela[n]), nomes(lista)) + repetidas(fala(tabela[n]))]
    print(*ruim, f"{len(tabela)} sub-racas, {len(ruim)} diferencas", sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
