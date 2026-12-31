#!/usr/bin/env python3
"""poderes_racas.py - P374: os nove poderes novos das racas (aprovados pelo Rafael em 31/12/2026). Quem os poe no jogo e gerar_racas.py; a regra e a fonte de cada um estao em docs/fichas-racas.json.

Cada botao e um feitico nato UVRP<sigla>, uma vez por dia; mais usos por dia sao mais copias dele (efeito 171), no nivel 1 pela magia-mae da raca e nos niveis 3, 9 e 17 pelo roteiro da equipe.
Do motor (IESDP, e medido em partida por provar_poderes_racas.py):
- o 248 e o 249 chamam um .eff, que aplica um segundo feitico no alvo (326); o golpe que acerta tira o poder de quem bateu (321, alvo 9);
- o 318 so protege quem ele acerta: a prova de tamanho do goblin fica um feitico antes do dano, senao o golpe em criatura pequena gastaria o poder;
- Forca da tropa: projetil que acerta so aliados, menos quem lanca, no maximo 3 (campos 0x244 e 0x246); cada um devolve +1 a quem lancou (alvo 9),
  mas so por um segundo feitico (326): direto do projetil, o alvo 9 vale uma vez, nao importa quantos ele acerte (medido com quatro formas, 31/12);
- o 208 (vida minima) da de brinde imunidade a morte instantanea direta (13), medido em partida em 31/12; a ficha so promete o golpe. Por isso, ao lado de todo efeito 13 do jogo entra um 326 que so vale em orc com o vigor
  guardado e o mata pelo 55, o caminho do Dedo da Morte, que o 208 nao segura; a salvaguarda e a chance sao as do efeito original, e a Protecao Contra a Morte barra os dois;
- o 235 perde a forca contra quem tem resistencia a magia se o feitico comeca com SP: os nossos comecam com UV.
"""
import json
import struct
import sys
from collections import namedtuple
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

TAMANHOS = Path(__file__).resolve().parent.parent / "docs/tamanho-dos-monstros.json"
RODADA, HORA = 6, 300
EU, ALVO, LANCOU = 1, 2, 9
DA_RACA, DO_ESTADO, DE_OUTRA_RACA = 104, 110, 114  # linhas do splprot.2da: RACE=n, SPLSTATE=n e RACE!=n
CORTE, PERFURA, ESMAGA = 0x1000000, 0x100000, 0
CONTRA_MORTE = 4
MAIORIA = {"GIANT", "WYVERN"}  # tamanho misturado na tabela, mas a maior parte das criaturas do jogo e enorme
FORCA_DO_EMPURRAO = 14  # efeito 235, pontos por quadro. O motor o corta entre 5 e 14 quadros: em cinco alvos, 112 a 196 pontos com esta forca (media 148); 3 metros sao 170

# nome do botao, usos no nivel 1, usos novos em cada nivel, texto do botao, desenho da cabeca no icone
Botao = namedtuple("Botao", "arq nome usos niveis texto cabeca")
FICHA = "{nome}\n\nTipo: poder da raça\nAlcance: {alcance}\nDuração: {dura}\nTempo de Lançamento: {tempo}\nÁrea de Efeito: {area}\nJogada de Salvamento: Nenhuma\n\n{diz}"


def _ficha(nome, diz, alcance="Pessoal", dura="1 rodada", area="O próprio personagem", tempo="0"):
    return FICHA.format(nome=nome, diz=diz, alcance=alcance, dura=dura, area=area, tempo=tempo)


CRESCE = " Uma vez por dia no nível 1, duas no 9 e três no 17."
BOTOES = {
    "gnoll": Botao("UVRPGNO", "Frenesi", 1, (9, 17), _ficha("Frenesi", "O gnoll se atira à luta: um ataque a mais por uma rodada." + CRESCE), "gnoll"),
    "kobold": Botao("UVRPKOB", "Grito dracônico", 1, (9, 17), _ficha("Grito dracônico", "O kobold solta um grito de dragão. Os inimigos a até 3 metros ficam com a guarda aberta por uma rodada: 5 pontos piores na classe de armadura. Dois gritos não se somam." + CRESCE,
                    area="Inimigos a até 3 metros"), "kobold"),
    "hobgoblin": Botao("UVRPHOB", "Força da tropa", 1, (9, 17), _ficha("Força da tropa", "Por uma rodada, o hobgoblin ganha +1 no ataque e nas jogadas de salvamento por companheiro à vista, até +3." + CRESCE), "hobgoblin"),
    "bugbear": Botao("UVRPBUG", "Ataque surpresa", 3, (), _ficha("Ataque surpresa", "O próximo golpe do bugbear que acertar, de perto ou de longe, causa 2d6 a mais. O poder se gasta nesse golpe, ou no fim da rodada. Três vezes por dia.", dura="1 rodada ou o próximo golpe que acertar"), "bugbear"),
    "goblin": Botao("UVRPGOB", "Fúria dos pequenos", 3, (), _ficha("Fúria dos pequenos", "O próximo golpe do goblin que acertar uma criatura maior que ele, de perto ou de longe, causa 1d6 a mais. O poder se gasta nesse golpe, ou no fim da rodada; golpe em criatura pequena não o gasta. Três vezes por dia.",
                    dura="1 rodada ou o próximo golpe que acertar criatura maior"), "goblin"),
    "homem-lagarto": Botao("UVRPLAG", "Mandíbula faminta", 1, (9, 17), _ficha("Mandíbula faminta", "O homem-lagarto morde um inimigo encostado: 1d6 de dano, e ele ganha 2 pontos de vida temporários, mais 1 a cada 4 níveis, até 6. Os pontos de vida duram uma hora." + CRESCE,
                    "Toque", "1 hora (os pontos de vida)", "Uma criatura"), "homem-lagarto figura"),
    "pixie": Botao("UVRPPIX", None, 0, (3,), None, None),  # copia da magia do jogo: nome, texto e icone sao os dela
}
FADA = "SPPR116"
ORC, FIM_DO_ORC, MATA_ORC, EMPURRA = "UVRPORC", "UVRPORF", "UVRPORM", "UVRPMIN"
RACA_ORC = 143
VIGOR = "Vigor incansável"
# estado do motor e contado (a leva 17 tinha exatamente os 14 que o componente 3 pede): estes sao os do ogro mago, porque todo bloco do roteiro pergunta a raca antes. {degrau: estado}
ESTADO = {"vigor": "UV_OGRO2", 3: "UV_OGRO2", 9: "UV_OGRO2", 17: "UV_OGRO3"}
ESTADOS = tuple(sorted(set(ESTADO.values())))
PROJETEIS = {"UVRPGRI": {0x200: 0x40, 0x204: 170, 0x206: 170, 0x21A: 0},  # 10 pes, so inimigos
             "UVRPTRO": {0x0C: 0x10, 0x200: 0x80C0, 0x204: 448, 0x206: 448, 0x21A: 0, 0x244: 3, 0x246: 1}}  # ate onde a vista alcanca, so aliados, nunca quem lanca, no maximo 3
COM_PROJETIL = {"UVRPKOB": "UVRPGRI", "UVRPHOB": "UVRPTRO"}


def ef(op, p1=0, p2=0, dur=None, res="", alvo=ALVO, dado=(0, 0), salva=0, esp=0):
    """48 bytes; dur None = para sempre (tempo 9), 0 = na hora (tempo 1)"""
    tempo = 9 if dur is None else 0 if dur else 1
    return struct.pack("<HBBiiBBIBB8sIIIiI", op, alvo, 0, p1, p2, tempo, 2, dur or 0, 100, 0, res.encode(), *dado, salva, 0, esp)


def racas_por_tamanho():
    """(as que nao sao maiores que um goblin, as maiores que um minotauro), pelo numero em RACE.IDS. Tamanho misturado ou sem fonte fica fora das duas"""
    d = json.loads(TAMANHOS.read_text(encoding="utf-8"))
    das_classes = {}
    for x in d["classe"].values():
        das_classes.setdefault(x["raca"], set()).add(x["tamanho"])
    pequenas = sorted(x["id"] for x in d["raca"].values() if x["tamanho"] in ("S", "T"))
    enormes = sorted(x["id"] for n, x in d["raca"].items() if n in MAIORIA or (das_classes.get(x["id"], set()) if x["tamanho"] == "misturada" else {x["tamanho"]}) <= {"H", "G"} != set() and x["tamanho"] != "sem fonte" and (x["tamanho"] != "misturada" or das_classes.get(x["id"])))
    return pequenas, enormes


def protege(racas, res):
    """na frente do feitico: quem e de uma destas racas nao recebe o resto dele"""
    return [ef(318, r, DA_RACA, 1, res) for r in racas]


def eff(feitico):
    """o .eff que o 248 e o 249 pedem: aplica `feitico` em quem levou o golpe"""
    b = bytearray(272)
    b[:8] = b[8:16] = b"EFF V2.0"
    struct.pack_into("<II", b, 0x10, 326, 2)
    struct.pack_into("<iiIIHH", b, 0x1C, 0, 0, 1, 0, 100, 0)
    b[0x30:0x38] = feitico.encode().ljust(8, b"\0")
    return bytes(b)


def proximo_golpe(eu, alvo_leva, antes=()):
    """{arquivo: bytes} do poder que soma `alvo_leva` ao proximo golpe que acertar e entao acaba; antes = racas em que ele nao vale (nem se gasta)"""
    dano, porta = eu + "D", eu + "P"
    out = {f"{eu}.spl": [ef(321, res=eu, dur=0), ef(248, dur=RODADA, res=eu), ef(249, dur=RODADA, res=eu)], f"{eu}.eff": eff(porta if antes else dano), f"{dano}.spl": [*alvo_leva, ef(321, res=eu, dur=0, alvo=LANCOU)]}
    if antes:
        out[f"{porta}.spl"] = [*protege(antes, porta), ef(326, dur=0, res=dano)]
    return out


def feiticos(estado):
    """{arquivo: bytes de .eff, lista de efeitos, ou lista de (nivel minimo, efeitos)}"""
    pequenas, enormes = racas_por_tamanho()
    out = {"UVRPGNO.spl": [ef(321, res="UVRPGNO", dur=0), ef(1, 1, 0, RODADA)],
           "UVRPKOB.spl": [ef(321, res="UVRPKOB", dur=0), ef(0, -5, 0, RODADA)],
           "UVRPHOB.spl": [ef(321, res="UVRPHOBC", dur=0, alvo=EU), ef(326, dur=0, res="UVRPHOBC")],
           "UVRPHOBC.spl": [ef(278, 1, 0, RODADA, alvo=LANCOU), ef(325, 1, 0, RODADA, alvo=LANCOU)],
           "UVRPLAG.spl": [(n, [ef(321, res="UVRPLAG", dur=0, alvo=EU), ef(12, 0, CORTE, 0, dado=(1, 6)), ef(18, 2 + n // 4, 0, HORA, alvo=EU)]) for n in (1, 4, 8, 12, 16)],
           # o orc: vida minima 1 enquanto o estado durar. Na rodada em que ele esta com 1 ponto (HPLT 2, visto uma vez por rodada), o proprio poder se tira; descansar o devolve
           f"{ORC}.spl": [ef(321, res=ORC, dur=0), ef(328, 0, estado[ESTADO["vigor"]], esp=1), ef(208, 1), ef(232, 0, 19, res=FIM_DO_ORC, esp=2)],
           f"{FIM_DO_ORC}.spl": [ef(139, dur=0), ef(321, res=ORC, dur=0)],
           f"{MATA_ORC}.spl": [ef(318, RACA_ORC, DE_OUTRA_RACA, 1, MATA_ORC), ef(55, 0, 2, 0)],
           # a Cabecada chama este: uma vez por rodada em cada alvo (206), e nunca em quem e maior
           f"{EMPURRA}.spl": [*protege(enormes, EMPURRA), ef(235, FORCA_DO_EMPURRAO, 2, 1, salva=CONTRA_MORTE), ef(206, dur=RODADA, res=EMPURRA)]}
    out |= proximo_golpe("UVRPBUG", [ef(12, 0, ESMAGA, 0, dado=(2, 6))])
    out |= proximo_golpe("UVRPGOB", [ef(12, 0, PERFURA, 0, dado=(1, 6))], pequenas)
    return out


def feitico(efeitos, icone="", alvo=5, hostil=False):
    """o .spl nato; efeitos = lista, ou [(nivel minimo, lista)]"""
    import classes_do_livro as cl
    degraus = efeitos if efeitos and isinstance(efeitos[0], tuple) else [(1, efeitos)]
    i = icone.encode().ljust(8, b"\0")
    return cl.cabeca([(n, b"".join(e)) for n, e in degraus], alvo=alvo, marcas=0x2004000 | (0x400 if hostil else 0), livro=i, icone=i)


def arquivos(estado):
    """{arquivo: bytes} prontos, menos a copia do Fogo das Fadas e os projeteis"""
    icone = {b.arq: b.arq + "B" for b in BOTOES.values() if b.nome}
    out = {}
    for n, x in feiticos(estado).items():
        eu = n[:-4]
        out[n] = x if n.endswith("eff") else feitico(x, icone.get(eu, ""), 1 if eu == "UVRPLAG" else 5, eu in ("UVRPLAG", "UVRPKOB"))
    return out


def ao_nascer(raca):
    """os botoes que a raca ja tem no nivel 1, um por uso"""
    b = BOTOES.get(raca)
    return [b.arq] * b.usos if b else []


def no_nivel(nivel):
    """{raca: botao} de quem ganha um uso ao chegar a este nivel"""
    return {r: b.arq for r, b in BOTOES.items() if nivel in b.niveis}


def ate(raca, nivel):
    """todos os botoes prontos num personagem deste nivel"""
    b = BOTOES.get(raca)
    return ao_nascer(raca) + ([b.arq] * sum(n <= nivel for n in b.niveis) if b else [])


NIVEIS = sorted({n for b in BOTOES.values() for n in b.niveis})


def dos_niveis(racas, estado, magia):
    """as magias mudas que o roteiro lanca: UVRPN<nivel> marca o estado e chama, por raca, a que entrega o botao"""
    out = {}
    for n in NIVEIS:
        out[f"UVRPN{n}"] = magia([ef(328, 0, estado[ESTADO[n]], esp=1), *(ef(326, racas[r][1], DA_RACA, 0, f"UVRPG{racas[r][0]}") for r in no_nivel(n))])
        for r, arq in no_nivel(n).items():
            out[f"UVRPG{racas[r][0]}"] = magia([ef(171, dur=0, res=arq)])
    return out


def roteiro(racas, quem):
    """os blocos de uma pessoa da equipe: o uso novo do nivel e, para o orc, o vigor de volta depois do descanso"""
    out = ""
    for n in NIVEIS:
        nomes = [racas[r][2] for r in no_nivel(n)]
        ou = f"  OR({len(nomes)})\n" + "".join(f"    Race({quem},{x})\n" for x in nomes) if len(nomes) > 1 else f"  Race({quem},{nomes[0]})\n"
        out += (f"IF\n  InParty({quem})\n{ou}  LevelGT({quem},{n - 1})\n  !CheckSpellState({quem},{ESTADO[n]})\nTHEN\n  RESPONSE #100\n"
                f"    ActionOverride({quem},ApplySpellRES(\"UVRPN{n}\",Myself))\n    Continue()\nEND\n\n")
    return out + (f"IF\n  PartyRested()\n  InParty({quem})\n  Race({quem},{racas['orc'][2]})\n  !CheckSpellState({quem},{ESTADO['vigor']})\nTHEN\n  RESPONSE #100\n"
                  f"    ActionOverride({quem},ApplySpellRES(\"{ORC}\",Myself))\n    Continue()\nEND\n\n")


def com_morte_direta(b):
    """o feitico ou a arma tem efeito 13 numa das habilidades? (os que a arma da a quem a veste nao contam)"""
    if len(b) < 0x72 or b[:4] not in (b"SPL ", b"ITM "):
        return False
    h, n, e = struct.unpack_from("<IHI", b, 0x64)
    passo = 0x28 if b[:4] == b"SPL " else 0x38
    if h + passo * n > len(b):  # arquivo de mod mal formado
        return False
    faixas = (struct.unpack_from("<HH", b, h + passo * i + 0x1E) for i in range(n))
    return any(b[e + 48 * k:e + 48 * k + 2] == b"\x0d\0" for q, i in faixas for k in range(i, i + q))


def morte_direta(estado, nomes):
    """WeiDU: todo efeito 13 destes arquivos ganha ao lado o que mata o orc com o vigor guardado. A lista vem pronta de quem monta: o WeiDU varrendo o jogo inteiro levava mais de 4 minutos (31/12)"""
    return (f"ACTION_FOR_EACH uv_a IN {' '.join(f'~{n.lower()}~' for n in sorted(nomes))} BEGIN\n  COPY_EXISTING ~%uv_a%~ ~override~\n"
            f"    LPF CLONE_EFFECT INT_VAR silent = 1 multi_match = 99 check_globals = 0 match_opcode = 13 opcode = 326 parameter1 = {estado[ESTADO['vigor']]} parameter2 = {DO_ESTADO} STR_VAR insert = ~below~ resource = ~{MATA_ORC}~ END\n"
            "  BUT_ONLY\nEND\n") if nomes else ""


def tpa(pasta, estado, matam=()):
    """a parte do racas.tpa: projeteis, icones, feiticos com nome e texto"""
    t = ""
    for n in PROJETEIS:
        t += f"ADD_PROJECTILE ~{pasta}/{n}.pro~\n"
    textos = {b.arq: b for b in BOTOES.values() if b.nome}
    for n in textos:
        t += f"COPY ~{pasta}/{n}B.bam~ ~override~\n"
    t += f"OUTER_SET uv_vigor = RESOLVE_STR_REF(~{VIGOR}~)\n"
    for n in arquivos(dict.fromkeys(ESTADOS, 0)):
        eu = n[:-4]
        b = textos.get(eu) if n.endswith("spl") else None
        if b:
            t += f"OUTER_SET uv_s = RESOLVE_STR_REF(~{b.nome}~)\nOUTER_SET uv_t = RESOLVE_STR_REF(~{b.texto}~)\n"
        t += f"COPY ~{pasta}/{n}~ ~override~\n"
        if b:
            t += "  WRITE_LONG 0x08 uv_s\n  WRITE_LONG 0x0C uv_s\n  WRITE_LONG 0x50 uv_t\n  WRITE_LONG 0x54 uv_t\n"
        if b and eu in COM_PROJETIL:
            t += f"  WRITE_SHORT 0x98 {COM_PROJETIL[eu]}\n"
        if n == f"{FIM_DO_ORC}.spl":
            t += "  WRITE_LONG 0x9e uv_vigor\n"  # 0x72 + 40 + 4: o texto que o 139 mostra
    return t + morte_direta(estado, matam)


def projetil(molde, campos):
    b = bytearray(molde)
    for o, x in campos.items():
        struct.pack_into("<I" if o in (0x0C, 0x200) else "<H", b, o, x)
    return bytes(b)
