#!/usr/bin/env python3
"""gerar_magias_resgatadas.py - P392, componente 2745: tres magias que o jogo tinha so no nome, refeitas pelo livro. Gera JOGO/univo_eet/magias_resgatadas/ para UMA instalacao (fora do git: tem arte comprada).

  Tremor de Terra (mago e druida, 1o)   5a edicao, Elemental Evil Player's Companion p. 155: 10 pes em volta, 1d6 de esmagamento e caido por 1 rodada; a salvaguarda (sopro = Reflexos) evita tudo
  Matador Fantasmal (mago, 4o)          2a edicao, Player's Handbook p. 205 (-1 a cada 4 niveis do lancador) e 3.5 (duas salvaguardas: descrer; falhou, 3d6 e a segunda contra morte, ou morre)
  Neblina Mental (mago, 5o)             2a edicao, Tome of Magic p. 35 (3 turnos; na nevoa e por 2d6 rodadas depois) com o pacote da 3.5 (-10, salvaguarda sem penalidade, quem passou nao testa de novo)
Por que -10 na Neblina e nao os -2 da 2a: num alvo que falha metade das vezes, Neblina e depois outra magia acerta 72%; a outra magia duas vezes, 75%. Com -2 ela perderia sempre.
Neblina em pecas, porque a nuvem repete a magia a cada rodada: o TESTE (uvmnebt) protege da PENA (uvmnebp) e, se a criatura falha, tira essa protecao; 1 s depois o RITMO (uvmnebr) barra o teste
ate a rodada seguinte e da a pena a quem nao esta protegido. Quem sai e volta testa de novo. Nao gasta estado de feitico (so resta o 235).
Uso: python3 ferramentas/gerar_magias_resgatadas.py JOGO [--iwd2 PASTA] | JOGO --conferir     com o 2745, 2750 e 2770 ja tirados
"""
import argparse
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gerar_magias_iwd2 as gm  # noqa: E402
import magias_iwd2 as m2  # noqa: E402
import magias_novas as mn  # noqa: E402
from magias_novas import FEITICO, MAGICO, MORTE, SOPRO, dano, e  # noqa: E402

PASTA = "magias_resgatadas"
VIVA = [e(324, 0, linha, res="@", resiste=2) for linha in (1, 27)]  # splprot: 1 = morto-vivo, 27 = golem
CHAMA = lambda r, **k: e(146, 0, 1, res=r, resiste=k.pop("resiste", 2), **k)  # noqa: E731
FAIXAS = [sum(6 - abs(7 - s) for s in range(2, n + 1)) for n in range(1, 13)]  # 2d6: de 36, quantos dao n ou menos (n = 1 a 12)


def dois_d6():
    """[(rodadas, (de %, ate %))]"""
    corte = [round(100 * f / 36) for f in FAIXAS]
    return [(n, (corte[n - 2] + (n > 2), corte[n - 1])) for n in range(2, 13)]


def pena(icone):
    out = [e(321, res="@", resiste=2)]
    for n, p in dois_d6():
        out += [e(346, -10, 0, dur=6 * n, prob=p, esp=escola, resiste=3) for escola in (4, 5)] + [e(142, 0, icone, dur=6 * n, prob=p, resiste=3)]
    return out


PECAS = {"uvmmata": (5, 4, lambda ic: [dano(MAGICO, 3, 6) | {"resiste": 2}, e(13, 0, 4, salva=MORTE, resiste=2)]),
         "uvmnebt": (4, 5, lambda ic: [e(206, res="uvmnebp", dur=180, resiste=2), e(321, res="uvmnebt", salva=FEITICO, resiste=1)]),
         "uvmnebr": (4, 5, lambda ic: [e(206, res="uvmnebt", dur=9, resiste=2), CHAMA("uvmnebp")]),
         "uvmnebp": (4, 5, pena)}  # {arquivo: (escola, nivel, efeitos)}
NUVEM = ("uvmfneb", "spwi614", 341, 90, 30)  # projetil, magia que da o molde (Nevoa da Morte do jogador), raio de 20 pes, uma vez por rodada (90/15 s), 3 turnos

M = []


def magia(arte, pt, onde, alvo, escola, vel, alc, f, texto, **k):
    M.append({"iwd": arte, "pt": pt, "onde": onde, "alvo": alvo, "escola": escola, "vel": vel, "alc": alc, "f": f, "texto": texto, "niveis": [1], "proj": 1, "hostil": True, "clona": None} | k)


magia("sppr523", "Tremor de Terra", [(1, 1), (2, 1)], 5, 6, 1, 1,
      lambda n: [e(269, 20, 1, dur=1, resiste=2), e(324, 0, 43, res="@", resiste=2),  # 43 da splprot = quem lanca: a tela treme e o resto nao o atinge (31/12: ele caia e perdia vida)
                 e(39, 0, 1, dur=6, salva=SOPRO, resiste=1), dano(0, 1, 6, salva=SOPRO, metade=False)],
      "O chão treme em volta do lançador. Toda criatura a até 3 metros dele, aliada ou inimiga, sofre 1d6 pontos de dano de esmagamento e cai por 1 rodada. Quem passar na jogada de salvamento contra sopro não sofre nada. "
      "O tremor não atinge o próprio lançador.", proj="uvmt10", dur="Instantânea", area="3 metros em volta do lançador", salva="Sopro anula", alcance="0")
magia("spwi707", "Matador Fantasmal", [(1, 4)], 1, 5, 4, 35,
      lambda n: [*VIVA, CHAMA("uvmmata", salva=FEITICO, bonus=-(max(n, 4) // 4), resiste=1)],
      "O lançador cria, na mente da vítima, a imagem da coisa mais assustadora que ela consegue imaginar. Só ela a vê. A vítima faz uma jogada de salvamento contra feitiços para perceber que a imagem não é real, "
      "com -1 de penalidade para cada 4 níveis do lançador. Se falhar, o fantasma a toca: ela sofre 3d6 pontos de dano e precisa passar numa jogada de salvamento contra morte, sem penalidade, ou morre de medo. "
      "Só afeta criaturas vivas: mortos-vivos e golens são imunes.", niveis=[1, 8, 12, 16, 20, 24, 28], dur="Instantânea", area="1 criatura viva", salva="Feitiços anula; depois, morte evita a morte", alcance="Visão do lançador")
magia("spwi804", "Neblina Mental", [(1, 5)], 4, 4, 3, 40,
      lambda n: [*VIVA, CHAMA("uvmnebt"), CHAMA("uvmnebr", t=4, dur=1)],
      "Uma névoa fina, que não atrapalha a visão, enfraquece a resistência da mente. Toda criatura dentro dela, aliada ou inimiga, que falhar numa jogada de salvamento contra feitiços fica com -10 nas jogadas de salvamento "
      "contra magias de Encantamento e de Ilusão enquanto estiver na névoa e por 2d6 rodadas depois de sair. Quem passar não precisa testar de novo, a não ser que saia e volte. Mortos-vivos e golens são imunes.",
      proj="uvmfneb", dur="3 turnos", area="Raio de 6 metros", salva="Feitiços anula", alcance="Visão do lançador")


def molde_da_nuvem(magia, nomes, ler):
    """(nome, .pro) do projetil da magia. O numero da serie uvprNNN muda com a montagem: era o 023 na leva e o 020 na do zero, e pelo numero a Neblina sairia com outra figura (01/01/2027)"""
    o, n = struct.unpack_from("<IH", magia, 0x64)
    usa = {nomes.get(struct.unpack_from("<H", magia, o + 40 * i + 0x26)[0] - 1, "") for i in range(n)}
    if len(usa) != 1:
        raise ValueError(f"a Nevoa da Morte usa {len(usa)} projeteis: {sorted(usa)}")
    nome = usa.pop()
    b = ler(nome, "pro") if nome else b""
    if len(b) < 0x300 or b[0x21C:0x224].split(b"\0")[0].upper() != b"DFOGX":
        raise ValueError(f"o projetil da Nevoa da Morte ({nome or 'nenhum'}) nao tem a figura DFOGX: o 2340 entrou antes?")
    return nome, b


class Resgate(gm.Gerador):
    def __init__(self, jogo, iwd2):
        super().__init__(jogo, iwd2)
        self.saida = jogo / "univo_eet" / PASTA

    def montar(self):
        ids, usados = self.l.ler("spell", "ids").decode("latin-1"), set(self.l.nomes("spl"))
        if "UVR_" in ids:
            raise ValueError("o componente 2745 ja esta instalado: tirar antes de gerar")
        gm.ESTADO["spwi804"] = "Neblina Mental"
        self.estados = {}
        numeros = {x.split()[1].lower(): int(x.split()[0], 0) for x in self.l.ler("projectl", "ids").decode("latin-1").splitlines() if re.match(r"(0x)?[0-9a-f]+\s+\S", x, re.I)}
        nome, molde, raio, freq, vezes = NUVEM
        b = bytearray(molde_da_nuvem(self.ler1(molde, "spl"), {v: k for k, v in numeros.items()}, self.ler1)[1])
        struct.pack_into("<H", b, 0x200, struct.unpack_from("<H", b, 0x200)[0] | 0x400)  # o desenho da nuvem se repete ate ela acabar, como na nevoa acida
        struct.pack_into("<HH", b, 0x204, raio, raio)
        struct.pack_into("<H", b, 0x210, freq)
        b[0x216] = vezes
        self.por(nome + ".pro", bytes(b))
        n = max(numeros.values()) + 1
        self.dados += [f"APPEND ~projectl.ids~ ~{n:#x} {nome.upper()}~ UNLESS ~{nome.upper()}~", f"APPEND ~missile.ids~ ~{n + 1} {nome}~ UNLESS ~{nome}~"]
        projetil = {1: 1, nome: n + 1, "uvmt10": numeros["uvmt10"] + 1}  # na magia vale o numero da PROJECTL mais 1
        icones = {m["iwd"]: self.icones(m["iwd"]) for m in M}
        for peca, (escola, nivel, f) in PECAS.items():
            self.por(peca + ".spl", gm.spl(4, escola, nivel, "", [(1, 1, 300, 0, 1, [gm.efeito(x, nivel, peca) for x in f(self.estado("spwi804"))])]))
        for m in M:
            for tipo, nivel in m["onde"]:
                num = gm.livres(usados, ids, tipo, nivel, range(1, 51))[0]
                eu = f"{'spwi' if tipo == 1 else 'sppr'}{nivel}{num:02d}"
                usados.add(eu)
                formas = [(k, m["alvo"], m["alc"], m["vel"], projetil[m["proj"]], [gm.efeito(x, nivel, eu) for x in m["f"](k)]) for k in m["niveis"]]
                gesto = next((d for n in sorted(self.l.nomes("spl")) if re.fullmatch(r"sp(wi|pr)[1-7][0-4]\d", n) and (d := self.l.ler(n, "spl"))[:4] == b"SPL " and d[0x1C] == tipo and d[0x25] == m["escola"]), None)
                if gesto is None:
                    raise ValueError(f"sem magia do jogo para copiar o gesto de {m['pt']}")
                proibe = 1 << 30 if tipo == 2 else struct.unpack_from("<I", gesto, 0x1E)[0]  # divina: so o druida (e quem lanca como ele)
                b = gm.spl(tipo, m["escola"], nivel, icones[m["iwd"]][0], formas, 0x600, struct.unpack_from("<H", gesto, 0x22)[0], proibe, 10 if m["proj"] == "uvmt10" else 11)
                texto = gm.descricao(m, m["escola"], nivel, m["vel"])
                self.por(eu + ".spl", b)
                self.fala(eu + ".spl", [("NAME1", m["pt"]), ("UNIDENTIFIED_DESC", texto)])
                marca = f"UVR_{m['iwd'].upper()}_{'A' if tipo == 1 else 'D'}{nivel}"
                self.dados.append(f"APPEND ~spell.ids~ ~{(2000 if tipo == 1 else 1000) + 100 * nivel + num} {marca}~ UNLESS ~{marca}~")
                self.feitas.append({"iwd": m["iwd"], "pt": m["pt"], "spl": eu, "tipo": tipo, "nivel": nivel, "quem": "D" if tipo == 2 else ""})
                if tipo == 1:
                    self.feitas[-1]["perg"] = self.pergaminho(m, eu, m["escola"], nivel, icones[m["iwd"]][2], b, texto)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    casa = Path.home() / "Projetos-locais/Enhanced Edition Trilogy (EET)/Icewind Dale 2"  # os ramos vivem fora da pasta dos jogos
    ap.add_argument("--iwd2", type=Path, default=p if (p := m2.PROJETO / "Icewind Dale 2").exists() else casa)
    ap.add_argument("--conferir", action="store_true")
    a = ap.parse_args(argv)
    if a.conferir:
        fs, erros = gm.conferir(a.jogo, PASTA)
        print(f"{len(fs)} arquivos de {len({f['iwd'] for f in fs})} magias; erros: {len(erros)}", *erros[:40], sep="\n  ")
        return int(bool(erros))
    try:
        g = Resgate(a.jogo, a.iwd2)
        g.montar()
        lojas = g.lojas()
    except ValueError as x:
        print("nada gravado:", x)
        return 2
    g.gravar()
    print(*(f"{f['spl']} {f['pt']}" for f in g.feitas), f"{lojas} lojas, em {g.saida}", sep="; ")
    return 0


if __name__ == "__main__":
    sys.exit(main())
