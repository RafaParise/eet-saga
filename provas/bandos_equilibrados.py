#!/usr/bin/env python3
"""bandos_equilibrados.py - P239: nenhum bando passa de 60% do sorteio de um ponto de surgimento, sem inventar morador (componente 2620; parise-linux, 30/12/2026)

O 1660 dá peso pelo que já nascia no ponto: em 72 de 300 pontos um bando sai mais de 60% das vezes, e em 44 deles sai sempre (pesos_dos_bandos.py). Aqui, só nesses pontos:
  vários bandos  o dominante fica com metade do sorteio (60% se são só dois); os outros guardam a proporção entre eles
  um bando só    entram até dois dos que JÁ vivem na própria área (nos pontos, no descanso, ou postos no mapa). Sem nenhum, entra UM dos que vivem ao lado: áreas ligadas por uma saída;
                 na mata, as ligadas no mapa-múndi com o mesmo tipo de terreno. Sem fonte, o ponto fica como está, com o motivo escrito
  grupo do BG2   (RDUNDEAD, RDUNDEA2) entra um grupo do próprio jogo que a área já cita. A verba sobe até caber o mais caro (senão o motor troca o sorteado pelo primeiro da lista) e o
                 máximo garante UM grupo por vez, como hoje; equipe fraca demais para a verba encontra o de sempre
Só mudam bytes de .are: nenhuma ficha, coluna do spawngrp.2da ou estado de feitiço novo. A coluna de cada bando (o preço em experiência, RDUKOBO1 a 7) é escolhida entre as que o jogo já
tem, para a experiência esperada ficar perto da de antes; quem a levaria a mais que o dobro, na média dos níveis em que se chega ali, não entra. Um bando sai por vez: espécies diferentes nunca vêm misturadas.
Uso: python3 bandos_equilibrados.py medir JOGO [--md ARQ]     o que muda em cada ponto, a fonte e a experiência antes e depois
     python3 bandos_equilibrados.py montar JOGO PASTA         escreve em PASTA (vazia) as áreas mudadas; quem instala é o 2620, depois do 2570
     python3 bandos_equilibrados.py conferir JOGO             0 = ninguém acima do teto sem motivo; 1 = falta; 2 = o jogo não tem os bandos
"""
import argparse
import collections
import math
import os
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, os.environ.get("EET_FERRAMENTAS") or str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
import encontros as e  # noqa: E402
import encontros_montar as m  # noqa: E402
from pesos_dos_bandos import parte  # noqa: E402

TETO, ENTRAM, PESO, DOBRO = 60, 2, 10, 2
NOSSO = re.compile(f"({'|'.join(sorted({b[:7].lower() for b in m.BANDOS}))})\\d")  # rdundea2 é do BG2
MORTOS = ("rdundead", "rdundea2")  # os grupos do BG2 que o pesos_dos_bandos.py também conta
SOMA_MENOR = 42  # seis pessoas no começo do BG2: daí para cima os grupos do jogo cabem todos na verba
DECISOES = {"ar5202": "Fica, sem exceção (EET, 30/12/2026). O RDSHAD2 já vem no descanso da própria área, a experiência de 1,96 vez está dentro do teto de 2, e a alternativa era o mesmo bando 100% das vezes."}
PARTIDA = {  # quantas vezes cada bando saiu, dos logs do provar_bandos_equilibrados.py de 30/12/2026
    "bg5201": {"rdukobc4": 9, "rdukobo7": 7}, "bg2100": {"rdutasl3": 6, "rduaran4": 6}, "bg3901": {"rdulobo1": 3, "rdulobo7": 2, "rduaran4": 2, "rduaran3": 1},
    "bg1802": {"rduhobg1": 1, "rdugarr3": 1}, "ar0202": {"rdundea2": 2, "rdundead": 1}, "ar0802": {"rdundea2": 9, "rdundead": 6}, "ar5202": {"rdshad2": 9, "rdundead": 5}}
SO_ELE, PESADO = "ninguém mais mora ali nem ao lado", "os outros que moram ali dariam mais que o dobro da experiência"


def nomes(d, z, campo, quantos):
    return [c for j in range(min(10, quantos)) if (c := e.s8(d[z + campo + 8 * j:]))]


def pontos(d):
    """[(número, posição, lista)] dos pontos de surgimento"""
    o, q = struct.unpack_from("<II", d, 0x60)
    return [(i, z, nomes(d, z, 0x24, struct.unpack_from("<H", d, z + 0x74)[0])) for i, z in enumerate(range(o, o + 200 * q, 200), 1)]


def do_descanso(d):
    z = struct.unpack_from("<I", d, 0xC0)[0] if len(d) >= 0x11C else 0
    return nomes(d, z, 0x48, struct.unpack_from("<H", d, z + 0x98)[0]) if z and z + 0xB8 <= len(d) else []


def saidas(d):
    """áreas para onde se anda daqui (regiões de viagem)"""
    q, o = struct.unpack_from("<HI", d, 0x5A)
    return {e.s8(d[z + 0x38:]) for z in range(o, o + 196 * q, 196) if struct.unpack_from("<H", d, z + 0x20)[0] == 2} - {""}


def no_mapa(w):
    """{área: áreas ligadas a ela no mapa-múndi}"""
    r = collections.defaultdict(set)
    n, o = struct.unpack_from("<II", w, 8)
    for z in range(o, o + 184 * n, 184):
        q, oa, ol, _ = struct.unpack_from("<4I", w, z + 0x20)
        quem = [e.s8(w[oa + 240 * i:]) for i in range(q)]
        for i, a in enumerate(quem):
            for lado in range(4):
                k, t = struct.unpack_from("<II", w, oa + 240 * i + 0x50 + 8 * lado)
                for j in range(k, k + t):
                    para, = struct.unpack_from("<I", w, ol + 216 * j)
                    if para < q:
                        r[a].add(quem[para])
                        r[quem[para]].add(a)
    return r


def baixar(pesos):
    """o maior passa a valer a soma dos outros (metade do sorteio), ou uma vez e meia se só há outro (60%); os outros não mudam"""
    k = max(range(len(pesos)), key=lambda i: pesos[i])
    outros = sum(pesos) - pesos[k]
    return [min(255, outros * 3 // 2 if len(pesos) == 2 else outros) if i == k else p for i, p in enumerate(pesos)]


class Jogo:
    def __init__(self, leitor):
        self.l = leitor
        self.are = {n.lower(): d for n in leitor.nomes("are") if len(d := leitor.ler(n, "are")) >= 0x11C}
        self.f = m.Fonte(leitor)
        self.grupos = self.f.velhos
        self.f.bandos = {g.upper(): cr for g, (_, cr) in self.grupos.items() if NOSSO.fullmatch(g)}
        self.precos = collections.defaultdict(list)
        for g in sorted(self.f.bandos):
            self.precos[g[:7].lower()].append(g.lower())
        self.nome = {}  # nome da criatura no jogo -> bando: a cópia (UVX*, UVY*) tem outro arquivo e o mesmo nome
        for c, b in m.BANDO_DE.items():
            if c in self.f.cre and b in self.f.inteiros:
                self.nome.setdefault(leitor.ler(c, "cre")[8:12], b[:7].lower())
        self.mapa = collections.defaultdict(set)
        for n in leitor.nomes("wmp"):
            for a, para in no_mapa(leitor.ler(n, "wmp")).items():
                self.mapa[a] |= para
        self.vai = {a: saidas(d) & set(self.are) - {a} for a, d in self.are.items()}
        for a, para in list(self.vai.items()):
            for p in para:
                self.vai[p] = self.vai[p] | {a}
        self._b = {}

    def bando(self, c):
        """o bando (sem o preço) ou o grupo do jogo a que este nome pertence"""
        if NOSSO.fullmatch(c):
            return c[:7]
        if c in self.grupos:
            return c
        if c not in self._b:
            d = self.l.ler(c, "cre") if c in self.f.cre else b""
            self._b[c] = self.nome.get(d[8:12]) if len(d) > 0x270 and d[0x270] >= 200 else None  # só inimigo
        return self._b[c]

    def citados(self, a):
        d = self.are[a]
        return collections.Counter(b for cr in [x for _, _, x in pontos(d)] + [do_descanso(d)] for c in cr if (b := self.bando(c)))

    def postos(self, a):
        d = self.are[a]
        o, q = struct.unpack_from("<IH", d, 0x54)
        return collections.Counter(b for z in range(o, o + 272 * q, 272) if (b := self.bando(e.s8(d[z + 0x80:]))))

    def fontes(self, a):
        """[(quantos podem entrar daí, {bando: (vezes, fonte)})], da mais perto à mais longe"""
        tipo = struct.unpack_from("<H", self.are[a], 0x48)[0]
        yield ENTRAM, {b: (n, "nasce ali") for b, n in self.citados(a).items()}
        yield ENTRAM, {b: (n, "mora ali") for b, n in self.postos(a).items()}
        lado = [p for p in self.vai[a] if struct.unpack_from("<H", self.are[p], 0x48)[0] & 0x29 == tipo & 0x29]  # ar livre, cidade, masmorra
        mata = [p for p in self.mapa[a] & set(self.are) if tipo & 1 and struct.unpack_from("<H", self.are[p], 0x48)[0] == tipo]
        for nome, areas in (("ao lado", lado), ("mesma mata", mata)):
            q = collections.defaultdict(dict)
            for p in sorted(areas):
                for b, n in (self.citados(p) + self.postos(p)).items():
                    q[b][p] = n
            yield 1, {b: (sum(x.values()), f"{nome}, {' e '.join(x)}") for b, x in q.items()}

    def mortos(self, g):
        fs = [self.l.ler(c, "cre") for c in self.grupos[g][1] if c in self.f.cre]
        return bool(fs) and all(d[0x271] == 4 for d in fs)

    def tipo(self, b):
        """gente, fera, morto... (general.ids) do primeiro do bando"""
        g = self.grupos.get(b) or self.grupos.get((self.precos.get(b) or [""])[0])
        c = g[1][0] if g and g[1] else ""
        return self.l.ler(c, "cre")[0x271] if c in self.f.cre else None

    def quem_entra(self, a, so, serve):
        """([(bando, fonte)], motivo) para o ponto que só tem `so`; serve(bandos) = a conta do ponto aguenta estes juntos"""
        do_jogo, ja, pesados = so in self.grupos, [], 0
        juntos = {c for _, _, cr in pontos(self.are[a]) if so in cr for c in cr}  # o próprio jogo já os sorteia no mesmo ponto
        for quantos, q in self.fontes(a):
            for b, (_, fonte) in sorted(q.items(), key=lambda x: (-x[1][0], self.tipo(x[0]) != self.tipo(so), x[0])):
                if len(ja) >= (1 if do_jogo else quantos):
                    break
                if b != so and b not in dict(ja) and (b in self.grupos) == do_jogo and (not do_jogo or b in juntos or self.mortos(b)):
                    if serve([x for x, _ in ja] + [b]):
                        ja.append((b, fonte))
                    else:
                        pesados += 1
        return ja, "" if ja else PESADO if pesados else SO_ELE

    def acompanhado(self, um, entra, base, mx, somas, era):
        """(lista, pesos, base, máximo) do ponto de um bando só com os que entram"""
        if um in MORTOS:
            novos = [um] + entra
            verba = -(-100 * max(self.grupos[g][0] for g in novos) // SOMA_MENOR)
            return novos, [1] * len(novos), max(base, verba), min([mx] + [len(self.grupos[g][1]) for g in novos])
        pesos = baixar([255] + [PESO] * len(entra))
        novos = self.precos_perto([um] + [self.precos[b][0] for b in entra], pesos, base, mx, somas, era)
        return novos, pesos, base, min([mx] + [len(self.grupos[g][1]) for g in novos])

    def precos_perto(self, lista, pesos, base, mx, somas, era):
        """a lista com a coluna de cada bando trocada, uma de cada vez, enquanto a experiência chegar mais perto da de antes"""
        def erro(x):
            return round(sum(abs(math.log(max(1, self.conta(x, pesos, base, mx, s)[1]) / max(1, w[1]))) for s, w in zip(somas, era)), 6)
        while True:
            outras = [lista[:i] + [g] + lista[i + 1:] for i, b in enumerate(lista) for g in self.precos[b[:7]] if g != b]
            melhor = min(outras, key=erro, default=lista)
            if erro(melhor) >= erro(lista) - 0.02:
                return lista
            lista = melhor

    def conta(self, lista, pesos, base, mx, soma):
        """(criaturas, experiência) médias do ponto"""
        r = []
        for g in lista:
            cabe = NOSSO.fullmatch(g) or self.grupos[g][0] <= base * soma // 100
            r.append(self.f.sai(g if cabe else lista[0], base, mx, soma))
        return tuple(sum(p * x[k] for p, x in zip(pesos, r)) / sum(pesos) for k in (0, 1))

    def ponto(self, a, d, i, z, lista):
        """None = nada a dizer; senão dict com antes, depois (ou None e o motivo), fonte, conta e os bytes novos da área"""
        if not lista or not any(NOSSO.fullmatch(c) or c in MORTOS for c in lista) or any(c not in self.grupos for c in lista):
            return None
        modo, base, mx = (struct.unpack_from("<H", d, z + x)[0] for x in (0x7A, 0x76, 0x84))
        pesos = list(d[z + 0x98:z + 0x98 + len(lista)]) if modo & 0x20 else [1] * len(lista)
        if parte(modo, pesos, [self.bando(c) for c in lista])[0][1] <= TETO:
            return None
        r = {"area": a, "ponto": i, "antes": lista, "antes_pesos": pesos, "depois": None, "fonte": "", "motivo": "", "z": z}
        somas = m.S_DA.get(a[:2], (6, 18, 30))
        era = [self.conta(lista, pesos, base, mx, s) for s in somas]
        novos, np, nb, nm = list(lista), pesos, base, mx
        if len({self.bando(c) for c in lista}) > 1:
            np, r["fonte"] = baixar(pesos), "já estavam no ponto"
            novos = self.precos_perto(novos, np, base, mx, somas, era)
        else:
            def serve(bandos):
                x = self.acompanhado(lista[0], bandos, base, mx, somas, era)
                return sum(self.conta(*x, s)[1] / max(1, w[1]) for s, w in zip(somas, era)) <= DOBRO * len(somas)
            entra, motivo = self.quem_entra(a, self.bando(lista[0]), serve)
            if not entra:
                return r | {"motivo": motivo}
            r["fonte"] = "; ".join(f"{b}: {f}" for b, f in entra)
            novos, np, nb, nm = self.acompanhado(lista[0], [b for b, _ in entra], base, mx, somas, era)
        b = bytearray(d)
        for j in range(10):
            b[z + 0x24 + 8 * j:z + 0x2C + 8 * j] = (novos[j].upper().encode() if j < len(novos) else b"").ljust(8, b"\0")
        if modo & 0x20:
            b[z + 0x98:z + 0xA2] = bytes(np).ljust(10, b"\0")
        for x, v in ((0x74, len(novos)), (0x76, nb), (0x84, nm)):
            struct.pack_into("<H", b, z + x, v)
        fica = [self.conta(novos, np, nb, nm, s) for s in somas]
        return r | {"depois": novos, "pesos": np, "base": nb, "maximo": nm, "conta": list(zip(somas, era, fica)), "d": bytes(b)}

    def mudar(self):
        """(todos os pontos acima do teto, {área: bytes novos}). Repete até ninguém mais mudar: quem entrou numa área passa a ser vizinho da seguinte (as criptas AR0202, AR0201 e AR0206)"""
        feitos, areas = {}, {}
        while True:
            novas = {}
            for a, d in sorted(self.are.items()):
                for i, z, lista in pontos(d):
                    if r := self.ponto(a, novas.get(a, d), i, z, lista):
                        feitos[a, i] = r
                        if r["depois"]:
                            novas[a] = r["d"]
            if not novas:
                return [feitos[k] for k in sorted(feitos)], areas
            areas |= novas
            self.are |= novas


def documento(jogo, feitos):
    lin = lambda ns, ps: ", ".join(f"{n} {100 * p / sum(ps):.0f}%" for n, p in zip(ns, ps))  # noqa: E731
    razao = lambda r: " ".join(f"{f[1] / max(1, w[1]):.2f}" for _, w, f in r["conta"])  # noqa: E731
    muda = [r for r in feitos if r["depois"]]
    return "\n".join([f"# Pontos em que um bando passava de {TETO}% (P239, componente 2620)", "",
                      f"Gerado por `bandos_equilibrados.py medir` na `{jogo.name}`. Não editar à mão. {len(feitos)} pontos acima do teto: {len(muda)} mudam, {len(feitos) - len(muda)} ficam com o motivo. Conta de papel, não partida.",
                      "Experiência = a esperada depois sobre a de antes, em cada soma de níveis com que a saga chega ali (1.00 = igual).", "",
                      "| Área | Ponto | Antes | Depois | Fonte de quem entra, ou o motivo | Experiência |", "|---|---|---|---|---|---|",
                      *(f"| {r['area']} | {r['ponto']} | {lin(r['antes'], r['antes_pesos'])} | " +
                        (f"{lin(r['depois'], r['pesos'])} | {r['fonte']} | {razao(r)} |" if r["depois"] else f"fica | {r['motivo']} | |") for r in feitos),
                      *(["", "## Pontos decididos", "", *linhas] if (linhas := [f"- **{a}**: {t}" for a, t in DECISOES.items() if any(r["area"] == a for r in feitos)]) else []),
                      *partida({r["area"] for r in feitos})]) + "\n"


def partida(areas):
    vistas = {a: n for a, n in PARTIDA.items() if a in areas}
    if not vistas:
        return []
    return ["", "## Visto em partida (30/12/2026)", "",
            f"{len(vistas)} das {len(areas)} áreas, {sum(sum(n.values()) for n in vistas.values())} sorteios: em todas saiu mais de um bando, um por vez, sempre com o número de criaturas da conta.",
            "Mede quem nasce, não se a luta fica pesada, e são poucos sorteios para conferir a porcentagem. A área da prova é uma cópia só com os pontos, ligados a toda hora; na ar0802 e na ar5202, com criaturas neutras.", "",
            "| Área | Quantas vezes cada bando saiu |", "|---|---|",
            *(f"| {a} | {', '.join(f'{b} {q}' for b, q in n.items())} |" for a, n in vistas.items())]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("acao", choices=("medir", "montar", "conferir"))
    ap.add_argument("jogo", type=Path)
    ap.add_argument("pasta", type=Path, nargs="?")
    ap.add_argument("--md", type=Path)
    a = ap.parse_args(argv)
    if not (a.jogo / "chitin.key").is_file():
        print(f"{a.jogo}: não é pasta de jogo")
        return 2
    from lojas_itens import Leitor
    j = Jogo(Leitor(a.jogo))
    if not j.f.bandos:
        print("sem os bandos do 1660 no spawngrp.2da: nada a medir")
        return 2
    feitos, areas = j.mudar()
    muda = [r for r in feitos if r["depois"]]
    if a.acao == "montar":
        if not a.pasta:
            ap.error("montar pede a PASTA")
        if a.pasta.exists() and any(a.pasta.iterdir()):
            print(f"{a.pasta}: não está vazia")
            return 2
        if not muda:
            print("nada a mudar: o 2620 já está neste jogo?")
            return 2
        a.pasta.mkdir(parents=True, exist_ok=True)
        for n, d in areas.items():
            (a.pasta / f"{n}.are").write_bytes(d)
        print(f"{len(muda)} pontos em {len(areas)} áreas, em {a.pasta}")
        return 0
    print(f"{len(feitos)} pontos com um bando acima de {TETO}%: {len(muda)} a mudar, {len(feitos) - len(muda)} com o motivo escrito")
    for r in feitos:
        if not r["depois"]:
            print(f"  fica {r['area']} p{r['ponto']} {r['antes'][0]}: {r['motivo']}")
    if muda:
        cs = [(f[1] / max(1, w[1]), r["area"], r["ponto"], s) for r in muda for s, w, f in r["conta"]]
        cs.sort()
        q = [sum(c[k][x] for r in muda for c in r["conta"]) / len(cs) for k in (1, 2) for x in (0, 1)]
        print(f"  em média {q[0]:.1f} -> {q[2]:.1f} criaturas, {q[1]:.0f} -> {q[3]:.0f} de experiência; metade entre {cs[len(cs) // 4][0]:.2f} e {cs[3 * len(cs) // 4][0]:.2f}; pontas {[(round(x, 2), *y) for x, *y in cs[:3] + cs[-3:]]}")
    if a.md:
        a.md.write_text(documento(a.jogo, feitos), encoding="utf-8")
    return int(bool(muda)) if a.acao == "conferir" else 0


if __name__ == "__main__":
    sys.exit(main())
