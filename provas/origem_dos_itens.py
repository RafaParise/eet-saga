#!/usr/bin/env python3
"""origem_dos_itens.py - P339: em que jogo da saga ainda se acha cada item que o componente 2430 poe a venda, e que unico esta a venda CEDO demais (so le; univo-core, 30/12/2026)

O vender_o_resto.py da EET anda de area em area por criatura, conversa e roteiro, mas so segue nome de criatura: o que nasce de cena, gatilho, bau, porta, ponto de emboscada, tesouro sorteado, magia ou do roteiro
geral da campanha sai como "?" ou "em lugar nenhum". Aqui o grafo e inteiro:
  area     -> quem esta nela, os roteiros e as conversas de ator, gatilho, bau e porta, o roteiro dela, o que nasce ao descansar e em ponto de emboscada, o que esta em bau
  roteiro  -> o que as acoes dele CRIAM, chamam (cena, conversa, roteiro) ou lancam. Nome so citado (de quem se fala, para onde se viaja) nao liga nada; o roteiro GERAL (baldur, baldur25, bdbaldur) e lido bloco a bloco, e vale o jogo da area que o bloco cita ou a variavel da viagem; sem nenhum dos dois, nao se sabe
  sorteio  -> as linhas das tabelas rnd*.2da (o nome da linha e "item" no bau)
  loja     -> quem a abre numa conversa; o que ela vende, de fabrica ou posto por roteiro (AddStoreItem). Item que ja tem loja na saga sai da lista de venda. As do Black Pits ficam fora: e outra campanha
  item     -> quem ele chama ao ser usado (o mercador da Jarra de Avarine)
  magia    -> o item que ela cria, a criatura que ela chama, a magia que ela lanca
Item largado por criatura que nao deixa cair nao conta. Chegar la nao prova que se consegue em partida: e o caminho que existe nos arquivos.
Uso: python3 origem_dos_itens.py JOGO ITENS-A-VENDA.md [--md ARQ] [--json ARQ] [--completar DOCS]     JOGO sem o 2430; ARQ = a lista para a EET
Saida 0 = nenhum unico a venda antes do ultimo jogo em que se acha e nenhum que ja tenha loja; 1 = ha; 2 = falta dado
"""
import argparse
import json
import re
import struct
import sys
from collections import defaultdict
from pathlib import Path

import armas_de_longe as longe
from armas_de_longe import Leitor

ORDEM = ["BG1", "IWD1", "SoD", "BG2", "IWD2", "ToB"]
AREAS = [(r"bg\d|oh[1-3]", "BG1"), (r"bd\d", "SoD"), (r"id\d", "IWD1"), (r"iw\d", "IWD2"), (r"ar(4|5|6)\d", "ToB"), (r"ar\d|oh[4-7]", "BG2")]  # oh1 a oh7: Neera, Rasaad, Dorn e Hexxat; oh8 e oh9 sao a arena do Black Pits 2
DEPURACAO = {"bddebug"}  # chama qualquer um em qualquer lugar
GERAIS = ("baldur", "baldur25", "bdbaldur")
CRIA_BCS = {82: 0, 140: 0, 256: 1, 278: 0, 356: 1}
POE_NA_LOJA = 363
CRIA_DLG = re.compile(r"\b(createitem|giveitemcreate|createitemglobal|takeitemreplace|transformitem)\s*\(([^)]*)", re.I)
ACAO = re.compile(r'AC\n(\d+)OB\n.*?"([^"]*)" ?"([^"]*)" ?AC\n', re.S)
ACAO_DLG = re.compile(r"(\w+)\s*\(([^()]*(?:\([^()]*\)[^()]*)*)\)")
LIGA = re.compile(r"create(creature|copy)|summon|spawn|startcutscene|startdialog|setdialog|changeaiscript|polymorph|applyspellres|spellres|transform", re.I)
ASPAS = re.compile(r'"([^"]*)"')
PASSAGEM = re.compile(r'"GLOBAL(BD_SOD_IMPORT|OH_IMPORT)', re.I)  # devolve o que ja era da equipe
EF_ITEM, EF_CRE, EF_SPL, EF_EFF = {111, 122, 143, 255}, {67, 135, 151, 331, 410, 411}, {146, 147, 148, 232, 248, 249, 272, 283, 326, 333}, {177, 248, 249, 272, 283, 341}


def res(b):
    return b.split(b"\0")[0].decode("latin-1").lower().strip()


def jogo_da_area(n):
    return next((j for r, j in AREAS if re.match(r, n)), None)


def campos(d, o, n, tam, onde):
    """os nomes de recurso nos campos ONDE de cada estrutura da area (IESDP, are_v1)"""
    for i in range(n):
        for k in onde:
            p = o + tam * i + k
            if p + 8 <= len(d) and (r := res(d[p:p + 8])):
                yield r


class Grafo:
    def __init__(self, l):
        self.l = l
        self.tem = {t: set(l.nomes(t)) for t in ("cre", "dlg", "bcs", "spl", "itm", "eff", "sto")}
        self.tem["bcs"] -= DEPURACAO
        self.liga, self.da, self.inicio = defaultdict(set), defaultdict(set), defaultdict(set)
        self.sorteio, self.vende = {}, defaultdict(set)
        ids = re.findall(r"^\s*(0x[0-9a-f]+|\d+)\s+(\w+)", l.ler("action", "ids").decode("latin-1"), re.M | re.I)
        self.acao = {int(n, 0): a for n, a in ids}
        self.areas = set(l.nomes("are"))

    def nos(self, nomes, *tipos):
        return {(t, n) for n in nomes for t in tipos if n in self.tem[t]}

    def poe(self, no, itens):
        for i in itens:
            if i in self.sorteio:
                self.liga[no].add(("sorteio", i))
            elif i in self.tem["itm"]:
                self.da[no].add(i)
                self.liga[no].add(("itm", i))

    def sorteios(self, tabelas):
        for t, texto in tabelas.items():
            for linha in texto.lower().splitlines()[3:]:
                c = linha.split()
                if len(c) > 1:
                    self.sorteio.setdefault(c[0], set()).update(re.sub(r"\*.*", "", x) for x in c[1:])
        for n, cel in self.sorteio.items():
            self.poe(("sorteio", n), cel - {n})

    def texto(self, no, t, bcs):
        if bcs:
            cita = {s.lower() for n, a, b in ACAO.findall(t) if LIGA.search(self.acao.get(int(n), "")) for s in (a, b)}
        else:
            cita = self.do_texto(t)
        self.liga[no] |= self.nos(cita - self.areas, "cre", "dlg", "bcs", "spl")
        self.liga[no] |= self.nos({s.lower() for s in re.findall(r'(?i)\bstartstore\s*\(\s*"([^"]*)"', t)}, "sto")
        if bcs:
            for n, a, b in ACAO.findall(t):
                if int(n) == POE_NA_LOJA and b:
                    self.vende[a.lower()].add(b.lower())
            self.poe(no, {((a, b)[CRIA_BCS[int(n)]]).lower() for n, a, b in ACAO.findall(t) if int(n) in CRIA_BCS})
        else:
            for a, arg in CRIA_DLG.findall(t):
                asp, k = ASPAS.findall(arg), 1 if a.lower() == "transformitem" else 2 if a.lower() == "createitemglobal" else 0
                self.poe(no, {asp[k].lower()} if len(asp) > k else ())

    def do_texto(self, t):
        """conversa: os nomes entre aspas das acoes que ligam, inclusive dentro de ActionOverride(quem, acao)"""
        out = set()
        for a, arg in ACAO_DLG.findall(t):
            if a.lower() == "actionoverride":
                out |= self.do_texto(arg.split(",", 1)[-1])
            elif LIGA.search(a):
                out |= {s.lower() for s in ASPAS.findall(arg)}
        return out

    def efeitos(self, no, d, o, n):
        for k in range(o, min(o + 0x30 * n, len(d) - 0x2F), 0x30):
            self.efeito(no, struct.unpack_from("<H", d, k)[0], res(d[k + 0x14:k + 0x1C]))

    def efeito(self, no, op, r):
        if op in EF_ITEM:
            self.poe(no, {r})
        for quais, tipo in ((EF_CRE, "cre"), (EF_SPL, "spl"), (EF_EFF, "eff")):
            if op in quais:
                self.liga[no] |= self.nos({r}, tipo)

    def companheiros(self):
        """{nome no roteiro: conversas dele} de quem entra na equipe"""
        r = defaultdict(set)
        for t in ("pdialog", "interdia"):
            for x in self.l.ler(t, "2da").decode("latin-1").lower().splitlines()[3:]:
                c = x.split()
                r[c[0] if c else ""].update(c[1:])
        return r

    def montar(self):
        l, le, amigos = self.l, struct.unpack_from, self.companheiros()
        self.de_companheiro = set().union(*amigos.values()) if amigos else set()
        for n in self.tem["cre"]:
            d = l.ler(n, "cre")
            if d[:8] != b"CRE V1.0":
                continue
            no, (o, q) = ("cre", n), le("<II", d, 0x2BC)
            if res(d[0x280:0x2A0]) in amigos:
                self.de_companheiro.add(res(d[0x2CC:0x2D4]))
            self.poe(no, {res(d[p:p + 8]) for p in range(o, min(o + 20 * q, len(d) - 19), 20) if not le("<I", d, p + 0x10)[0] & 8})
            self.liga[no] |= self.nos({res(d[0x248 + 8 * k:0x250 + 8 * k]) for k in range(5)}, "bcs") | self.nos({res(d[0x2CC:0x2D4])} | amigos.get(res(d[0x280:0x2A0]), set()), "dlg")
        for n in self.tem["bcs"]:
            t = l.ler(n, "bcs").decode("latin-1")
            blocos = [b for b in t.split("CR\nCO\n") if not PASSAGEM.search(b)]
            if n not in GERAIS:
                self.texto(("bcs", n), "\n".join(blocos), True)
                continue
            for i, b in enumerate(blocos):
                no = "bloco", f"{n} {i}"
                self.texto(no, b, True)
                self.inicio[no] = {j for x in ASPAS.findall(b) for y in {x.lower(), x.lower()[:6]} if y in self.areas and (j := jogo_da_area(y))} | ({"IWD2"} if re.search(r"1 0 0 0 .GLOBALPARTY_IN_ICEWIND_DALE", b) else set())
        for n in self.tem["dlg"]:
            d = l.ler(n, "dlg")
            if d[:8] == b"DLG V1.0" and len(d) >= 0x30:
                o, q = le("<II", d, 0x28)
                self.texto(("dlg", n), "\n".join(d[a:a + b].decode("latin-1") for a, b in (le("<II", d, o + 8 * i) for i in range(q))), False)
        for tipo, cab in (("spl", 0x28), ("itm", 0x38)):
            for n in self.tem[tipo]:
                d = l.ler(n, tipo)
                if len(d) < 0x72:
                    continue
                e = le("<I", d, 0x6A)[0]
                self.efeitos((tipo, n), d, e, max(0, (len(d) - e) // 0x30))
        for n in self.tem["eff"]:
            d = l.ler(n, "eff")
            if len(d) >= 0x38:
                self.efeito(("eff", n), le("<I", d, 0x10)[0], res(d[0x30:0x38]))
        for n in l.nomes("are"):
            d, j, no = l.ler(n, "are"), jogo_da_area(n), ("are", n)
            if not j or d[:8] != b"AREAV1.0":
                continue
            self.inicio[no] = {j}
            q, = le("<H", d, 0x76)
            o, = le("<I", d, 0x78)
            self.poe(no, {res(d[o + 20 * k:o + 20 * k + 8]) for k in range(q)})
            nomes = {res(d[0x94:0x9C])}
            dez = range(0, 80, 8)  # dez nomes seguidos
            for off, qt, tam, onde in ((le("<I", d, 0x54)[0], le("<H", d, 0x58)[0], 0x110, range(0x48, 0x88, 8)),               # ator: conversa, seis roteiros, ficha
                                       (le("<I", d, 0x5C)[0], le("<H", d, 0x5A)[0], 0xC4, (0x7C,)),                             # gatilho
                                       (le("<I", d, 0x60)[0], le("<I", d, 0x64)[0], 0xC8, [0x24 + z for z in dez]),             # ponto de emboscada
                                       (le("<I", d, 0x70)[0], le("<H", d, 0x74)[0], 0xC0, (0x48,)),                             # bau
                                       (le("<I", d, 0xA8)[0], le("<I", d, 0xA4)[0], 0xC8, (0x80, 0xB8)),                        # porta
                                       (le("<I", d, 0xC0)[0], 1, 0xE4, [0x48 + z for z in dez])):                               # descanso
                nomes |= set(campos(d, off, qt, tam, onde))
            self.liga[no] |= self.nos(nomes, "cre", "dlg", "bcs")
        self.balcoes()
        return self

    def balcoes(self):
        """{loja: o que ela vende}; quem compra pode usar (a Jarra de Avarine, da Nym, chama o Bashshar, que tem outra loja)"""
        self.balcao = {}
        for n in self.tem["sto"]:
            d = self.l.ler(n, "sto")
            if d[:8] != b"STORV1.0" or struct.unpack_from("<I", d, 8)[0] == 5 or not struct.unpack_from("<I", d, 0x10)[0] & 1:  # 5 = bolsa
                continue
            o, q = struct.unpack_from("<II", d, 0x34)
            self.balcao[n] = ({res(d[o + 28 * k:o + 28 * k + 8]) for k in range(q)} | self.vende[n]) & self.tem["itm"]
            self.liga["sto", n] |= {("itm", i) for i in self.balcao[n]}

    def lojas(self, chega):
        """{item: {jogo: loja}} das lojas da saga a que alguem chega"""
        r = defaultdict(dict)
        for n, itens in self.balcao.items():
            for i in itens:
                for j in chega.get(("sto", n), ()):
                    r[i].setdefault(j, n)
        return r

    def caminho(self, no, j):
        passos = [no]
        while no := self.veio.get((no, j)):
            passos.append(no)
        return passos

    def andar(self):
        """{item: {jogo: caminho}}; '?' = alguem o da, mas nenhuma area chega la"""
        veio, fila = {}, [(no, j, None) for no, js in self.inicio.items() for j in js]
        for no, j, pai in fila:  # a fila cresce enquanto anda
            if (no, j) in veio:
                continue
            veio[no, j] = pai
            fila += [(x, j, no) for x in self.liga.get(no, ()) if (x, j) not in veio]
        chega = defaultdict(set)
        for no, j in veio:
            chega[no].add(j)
        r = defaultdict(dict)
        for no, itens in self.da.items():
            for i in itens:
                for j in chega.get(no) or {"?"}:
                    if j in r[i]:
                        continue
                    passos, x = [no], no
                    while j != "?" and (x := veio[x, j]):
                        passos.append(x)
                    r[i][j] = " < ".join(" ".join(p) for p in passos)
        self.nas_lojas, self.chega, self.veio = self.lojas(chega), chega, veio
        return r


def ler_lista(md):
    """[(jogo da loja, loja, nome, arquivo, classe, onde ela diz)]"""
    out, jogo = [], None
    for x in md.splitlines():
        if m := re.match(r"## (BG1|SoD|BG2|ToB):", x):
            jogo = m[1]
        elif x.startswith("## "):
            jogo = None
        elif jogo and x.startswith("|") and len(c := [z.strip() for z in x.strip("|").split("|")]) == 7 and c[3] != "Arquivo" and "---" not in c[0]:
            out.append((jogo, c[0], c[2], c[3], c[5], c[6]))
    return out


def so_do_tesouro(onde):
    """tesouro sorteado do IWD1 dado em conversa de companheiro: a conversa anda por todos os jogos, e a missao e so de la"""
    if "IWD1" in onde and all(z.startswith("sorteio") for z in onde.values()) and any(" dlg " in f" {z}" for z in onde.values()):
        return {"IWD1": onde["IWD1"]}
    return onde


def cedo(loja, onde):
    """os jogos, depois do da loja, em que ainda se acha: vendido la, seriam dois"""
    return [j for j in ORDEM if j in onde and ORDEM.index(j) >= ORDEM.index(loja)] if loja != "ToB" else []


SEDE = {"00bashs1": "o Bashshar, mercador da Jarra de Avarine, no Icewind Dale 2", "ohnhuegr": "o Hue, no refúgio dos anões (oh6460), no BG2", "ohnsdwm": "o armeiro do refúgio dos anões (oh6460), no BG2",
        "ohnimim": "o Nimim, no refúgio dos anões (oh6460), no BG2"}


def completar(docs, tem, forma, ruim):
    """soma o achado aos dois arquivos de que o vender_o_resto.py --gerar parte; o que ja estava escrito la fica"""
    fora, origem = (json.loads((docs / n).read_text(encoding="utf-8")) for n in ("venda-fora.json", "venda-origem.json"))
    for x in tem:
        fora.setdefault(x[3], "Já tem loja na saga: " + "; ".join(f"{SEDE[s]} ({s}.sto)" if s in SEDE else f"{s}.sto" for s in x[6][5:].split(", ")) + ". Vendido de novo, haveria dois.")
    for x in forma:
        fora.setdefault(x[3], f"Outra forma de um item que já existe (o {x[6].split(' < ')[0][4:]} se transforma nela): vendida, seria metade de um objeto.")
    for x in ruim:
        origem[x[3]] = x[5][-1]
    for n, d in (("venda-fora.json", dict(sorted(fora.items()))), ("venda-origem.json", {i: j for i, j in origem.items() if i not in fora})):
        (docs / n).write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("lista", type=Path)
    ap.add_argument("--md", type=Path)
    ap.add_argument("--completar", type=Path, metavar="DOCS", help="soma o achado ao venda-fora.json e ao venda-origem.json desta pasta docs da EET")
    ap.add_argument("--json", type=Path, help="{item: [jogos em que se acha]} e os que ja tem loja, para o gerador da EET")
    o = ap.parse_args(argv)
    lista = ler_lista(o.lista.read_text(encoding="utf-8"))
    l = Leitor(o.jogo)
    tab = {n: l.ler(n, "2da").decode("latin-1") for n in ("rndtreas", "rndtres", "rndequip", "rndmagic", "rndscrol", "rndwep") if l.ler(n, "2da")}
    if not lista or not tab:
        print("SEM PROVA: a lista ou a tabela de sorteio nao foi lida")
        return 2
    g = Grafo(l)
    g.sorteios(tab)
    onde = g.montar().andar()
    ruim, novo, resta, tem, forma = [], [], [], [], []
    for jogo, loja, nome, arq, classe, dito in lista:
        a = so_do_tesouro(onde.get(arq, {}))
        sei = [j for j in ORDEM if j in a]
        if lj := g.nas_lojas.get(arq):
            js = [j for j in ORDEM if j in lj]
            tem.append((jogo, loja, nome, arq, dito, js, "loja " + ", ".join(sorted(set(lj.values())))))
        elif (c := [z for j, z in a.items() if j != "?"]) and all(re.match(r"itm \S+", z) for z in c):
            forma.append((jogo, loja, nome, arq, dito, sei, c[0]))
        elif classe == "único" and (c := cedo(jogo, a)):
            ruim.append((jogo, loja, nome, arq, dito, c, a[c[-1]]))
        elif sei and ("?" in dito or "nenhum" in dito):
            novo.append((jogo, loja, nome, arq, dito, sei, a[sei[-1]]))
        elif not sei and "?" in dito:
            resta.append((jogo, loja, nome, arq, dito, [], a.get("?", "ninguem o da")))
    print(f"{len(lista)} itens; ja tem loja {len(tem)}; forma de outro {len(forma)}; unico a venda cedo demais {len(ruim)}; origem achada {len(novo)}; segue sem origem {len(resta)}")
    m = ["# Origem dos itens que o 2430 põe à venda (P339)", "", "Gerado por `origem_dos_itens.py JOGO ITENS-A-VENDA.md --md`. Não editar à mão. É o caminho que existe nos arquivos, lido de trás para a frente; não é partida.", ""]
    for titulo, q in (("Já tem loja: não precisa de outra", tem), ("Forma de outro item: só existe porque o outro se transforma nele, não é peça que se venda", forma), ("Único à venda CEDO: ainda se acha no mesmo jogo ou depois", ruim), ("Origem achada, loja certa", novo), ("Segue sem origem: alguém o dá, mas nenhuma área chega lá", resta)):
        m += [f"## {titulo}: {len(q)}", "", "| Loja hoje | Item | Arquivo | A lista dizia | Ainda se acha em | Caminho |", "|---|---|---|---|---|---|"]
        for jogo, loja, nome, arq, dito, js, cam in q:
            m.append(f"| {jogo} {loja} | {nome} | {arq} | {dito} | {', '.join(js) or '?'} | {cam} |")
            print(f"  {titulo[:12]:12} {jogo:4}{loja:9}{arq:9}{nome[:30]:31}{','.join(js):18}{cam[:120]}")
        m.append("")
    if o.md:
        o.md.write_text("\n".join(m), encoding="utf-8")
    if o.completar:
        completar(o.completar, tem, forma, ruim)
    if o.json:
        arqs = {x[3] for x in lista}
        o.json.write_text(json.dumps({"acha": {i: [j for j in ORDEM if j in onde[i]] for i in sorted(arqs & set(onde)) if set(onde[i]) - {"?"}}, "loja": {x[3]: x[6][5:] for x in tem}, "forma": {x[3]: x[6].split(" < ")[0][4:] for x in forma}}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return int(bool(ruim or tem or forma))


if __name__ == "__main__":
    sys.exit(main())
