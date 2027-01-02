#!/usr/bin/env python3
"""poderes_de_classe.py - P205, parte 2, da EET: cada poder de classe e kit da saga faz o que o do jogo comprado faz? (so le os jogos; 26/12/2026)

A lista sai das tabelas (KITLIST.2DA, CLAB*.2DA e as de alto nivel LU*.2DA), sem nada escrito a mao. Cada poder e aberto efeito por efeito, com as magias, os efeitos
externos, os itens e as criaturas que ele usa, e comparado com o mesmo poder no BG1, no BG2 e no Icewind Dale 1 comprados, em todo nivel de 1 a 40.
Igual a um deles = certo. Diferente, ou sem original = so passa com motivo e fonte em poderes_motivos.json (campo a campo: mudou o numero, o motivo deixa de valer).
Uso: python3 poderes_de_classe.py [--jogo PASTA] [--ver PODER] [--md PODERES-DE-CLASSE.md]       saida 1 = poder diferente ou novo sem motivo, ou motivo que sobrou
"""
import argparse
import hashlib
import json
import re
import struct
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import feiticos_iguais as f  # noqa: E402
import magias_iguais as g  # noqa: E402

MOTIVOS = Path(__file__).with_name("poderes_motivos.json")
NIVEIS = range(1, 41)
# so desenho, som, texto na tela, icone e aviso para os roteiros (187, 265, 282, 309). Marca de estado, imunidade e limpeza NAO entram aqui: mudam o que empilha
DESENHO = {7, 8, 9, 41, 50, 51, 52, 53, 61, 66, 114, 138, 139, 140, 141, 142, 169, 174, 184, 187, 215, 240, 265, 267, 282, 287, 290, 291, 296, 309, 315, 327, 330, 339, 342}
SEGUE = {**g.SEGUE["saga"], 335: "spl", 67: "cre", 135: "cre", 151: "cre", 171: "spl", 251: "spl"}
del SEGUE[122]  # pocao ou pergaminho criado: vale qual e, nao o que ele faz
CURA = {11, 46, 47, 48, 64, 70, 75, 77, 79, 80, 81, 116, 161, 162, 164, 224, 242, 243}  # tirar estado: vale qual tira, nao por qual magia auxiliar
COM_AVISO = {101, 206, 318, 324}  # o parametro 1 e o numero do texto que aparece (no 318 e 324 ele so conta quando a linha da SPLPROT pergunta por ele)
QUEM = {2: "ea", 3: "general", 4: "race", 5: "class", 6: "specific", 7: "gender", 8: "align"}  # efeitos 177 e 283: a quem se aplica, pelo nome do IDS
ESQUIVA = ("0x109",)  # a linha 63 (EVASIONCHECK) e so a marca de esquiva das versoes novas do motor
PODER = re.compile(r"(?i)(?<!\S)(?:AP|GA|FA)_\S+")


def res(b):
    return b.split(b"\0")[0].decode("latin-1").lower()


def efeito(d, p):
    op, alvo, poder, p1, p2, quando, tira, dur, pr1, pr2, r, dados, lados, sv, sb, esp = struct.unpack_from("<HBBiiBBiBB8siiiii", d, p)
    return dict(op=op, alvo=alvo, poder=poder, p1=p1, p2=p2, quando=quando, tira=tira, dur=dur, chance=(pr2, pr1), res=res(r), dados=dados, lados=lados, sv=sv & 0xFFFFFF, sb=sb, esp=esp)


def efeito_eff(d):
    op, alvo, poder, p1, p2 = struct.unpack_from("<IIIii", d, 0x10)
    quando, dur, pr1, pr2 = struct.unpack_from("<IiHH", d, 0x24)
    dados, lados, sv, sb, esp = struct.unpack_from("<iiiii", d, 0x38)
    return dict(op=op, alvo=alvo, poder=poder, p1=p1, p2=p2, quando=quando & 0xFF, tira=struct.unpack_from("<I", d, 0x5C)[0], dur=dur, chance=(pr2, pr1), res=res(d[0x30:0x38]),
                dados=dados, lados=lados, sv=sv & 0xFFFFFF, sb=sb, esp=esp)


class Jogo:
    def __init__(self, l):
        self.l, self.ids, self.guarda, self.nomes = l, f.projeteis(l), {}, {}
        self.linhas = [x.split() for x in self.tabela("splprot").splitlines()[3:] if x.strip()]

    def tabela(self, n):
        return (self.l.ler(n, "2da") or b"").decode("latin-1")

    def nome_de(self, ids, n):
        if ids not in self.nomes:
            t = (self.l.ler(ids, "ids") or b"").decode("latin-1").splitlines()
            self.nomes[ids] = {int(x.split()[0], 0): x.split()[1].upper() for x in t if re.match(r"\s*(0x[0-9a-fA-F]+|\d+)\s+\S", x)}
        return self.nomes[ids].get(n, str(n))

    def barrado(self, n):
        """o do efeito 83: o numero do PROJECTL.IDS, sem o +1 do campo da habilidade (EET, 01/01/2027: flecha comum, 284 no campo e 283 na magia que barra). Posto por mod (o jogo original vai ate 318), o numero muda a cada montagem, o nome nao"""
        return self.ids[n] if n > 400 and n in self.ids else n

    def filtro(self, i, p1, fundo=0):
        """a linha da SPLPROT e o numero do estado mudam entre os jogos: vale o que ela pergunta, pelo nome"""
        if not 0 <= i < len(self.linhas) or fundo > 8:  # so para laco: com teto baixo sobrava o NUMERO da linha, e a marca mudava com qualquer mod que pusesse linha antes (1250, 26/12)
            return (str(i),)
        q, v, r = (*self.linhas[i][1:4], "*", "*", "*")[:3]
        if q in ("0x103", "0x104"):  # junta duas linhas; as duas ordens valem o mesmo
            return (q, *sorted(self.filtro(int(x, 0), p1, fundo + 1) for x in (v, r)))
        if v == "-1":
            v = str(p1)
        return (q, self.nome_de("splstate", int(v, 0)) if q == "0x112" else v, r) if q != "0x109" else ESQUIVA

    def projetil(self, n):
        """(tipo, raio, quem a area poupa); a velocidade e o desenho ficam de fora"""
        d = self.l.ler(self.ids.get(n - 1, ""), "pro") if n > 1 else b""
        return (struct.unpack_from("<H", d, 8)[0], *f.raio(self.l, self.ids, n)) if len(d) >= 0x100 else (0, 0, "")

    def abrir(self, nome, ext, nivel, dono, fundo=0, vira=None):
        """[(caminho, efeito limpo)] do recurso nesse nivel; dono = o proprio poder, que se cita sem nome"""
        k = nome, ext, nivel if ext == "spl" else 0, dono, fundo, vira
        if k not in self.guarda:
            self.guarda[k] = list(self._abrir(nome, ext, nivel, dono, fundo, vira))
        return self.guarda[k]

    def _abrir(self, nome, ext, nivel, dono, fundo, vira):
        d = self.l.ler(nome, ext)
        if not d or fundo > 5:
            return
        if ext == "cre":
            yield (), criatura(d) if vira is None else virou(d)
            return
        fx = struct.unpack_from("<I", d, 0x6A)[0] if ext != "eff" else 0
        if ext == "eff":
            lista = [efeito_eff(d)]
        elif ext == "itm":
            o, n = struct.unpack_from("<IH", d, 0x64)
            i, q = struct.unpack_from("<HH", d, 0x6E)
            lista = [efeito(d, fx + 48 * (i + z)) for z in range(q)]
            for h in range(n):
                b = o + 56 * h
                yield ("golpe",), ("arma", d[b], struct.unpack_from("<H", d, b + 0xE)[0], d[b + 0x12], *struct.unpack_from("<h", d, b + 0x14), d[b + 0x16], d[b + 0x18], *struct.unpack_from("<hH", d, b + 0x1A))
                q, i = struct.unpack_from("<HH", d, b + 0x1E)
                lista += [efeito(d, fx + 48 * (i + z)) for z in range(q)]
        else:
            b = g.habilidade(d, nivel)
            if b is None:
                return
            if fundo:  # a magia de dentro voa pelo projetil dela
                p = self.projetil(struct.unpack_from("<H", d, b + 0x26)[0])
                if p[1]:
                    yield ("area",), p
            q, i = struct.unpack_from("<HH", d, b + 0x1E)
            lista = [efeito(d, fx + 48 * (i + z)) for z in range(q)]
            i, q = struct.unpack_from("<HH", d, 0x6E)  # os que agem em quem lanca, na hora de lancar
            lista += [efeito(d, fx + 48 * (i + z)) for z in range(q)]
        for e in lista:
            if e["op"] in DESENHO:
                continue
            if e["op"] == 172 and e["res"] == "spin160" and dono != "spcl634":
                continue  # a Forma Natural tira os sopros que sobraram: so mexe em quem foi salamandra
            if e["op"] == 146 and e["res"] == "uvcorpo":
                continue  # univo_aparencia: quem volta a vida recupera o corpo escolhido, so aparencia
            if e["res"] == "spinhume" and dono not in ELEMENTAIS:
                continue  # a cura da volta: a trava dela deixa passar so o Elemental do Fogo e o da Terra
            segue = SEGUE.get(e["op"])
            if e["op"] == 233 and 116 <= e["p2"] <= 134:  # pericias sem arma: os jogos novos as usam de aviso para os roteiros
                continue
            r = e["res"] or (nome[:7] + "b" if e["op"] == 333 else "")
            dentro = self.abrir(r, segue, nivel, dono, fundo + 1, 1 if e["op"] == 135 else None) if segue and r and (r, segue) != (nome, ext) else []
            if not dentro and segue in ("spl", "eff") and e["op"] != 171 and r not in ("", nome) and self.l.ler(r, segue):
                continue  # o arquivo de dentro so tem som, desenho ou aparencia
            quem = "" if dentro else "ele mesmo" if r in (dono, nome) else r
            p1, p2 = 0 if e["op"] in COM_AVISO else e["p1"], e["p2"]
            if e["op"] in (318, 324, 326):
                p1, p2 = 0, self.filtro(p2, e["p1"])
                if p2 == ESQUIVA:
                    continue
            elif e["op"] in (177, 283):
                p1, p2 = self.nome_de(QUEM.get(p2, ""), p1) if p1 else 0, p2 if p1 else 0
            elif e["op"] == 83:
                p2 = self.barrado(p2)
            elif e["op"] == 328:
                p2 = self.nome_de("splstate", p2)
                p1 = 0 if e["esp"] == 1 else p1  # no modo 1 so conta o estado
            if e["op"] in (171, 335) and r and r not in VOLTAR:
                yield (), ("poder dado", r)
            if e["op"] in CURA:
                yield (), ("tira o estado", e["op"], e["dur"] if e["quando"] in (3, 4) else 0)
                continue
            if e["op"] == 146 and dentro and all(x[0] == "tira o estado" or x[0] == 321 for _c, x in dentro):  # as magias #cure* do EE Fixpack
                for _c, x in dentro:
                    if x[0] != 321:
                        yield (), (*x[:2], e["dur"] if e["quando"] in (3, 4) else 0)
                continue
            if e["op"] in (318, 324):  # imunidade: o teste, o poder e o modo nao mudam a quem o feitico pega, e o 318 e o 324 sem o aviso (2250)
                e = {**e, "op": 324, "sv": 0, "sb": 0, "poder": 0, "tira": 0, "lados": 0}
            yield (), (e["op"], p1, p2, e["quando"], e["dur"], e["dados"], e["lados"], e["chance"], e["sv"], e["sb"] if e["sv"] else 0, e["esp"], e["alvo"], e["poder"], e["tira"], quem)
            for c, x in dentro:
                yield (e["op"], *c), x

    def poder(self, nome):
        """{nivel: Counter} e o cabecalho"""
        d, out = self.l.ler(nome, "spl"), {}
        for nv in NIVEIS if d else ():
            b = g.habilidade(d, nv)
            if b is not None:
                uso = (("uso",), (d[b + 0xC], struct.unpack_from("<H", d, b + 0xE)[0], struct.unpack_from("<H", d, b + 0x12)[0], *self.projetil(struct.unpack_from("<H", d, b + 0x26)[0])))
                out[nv] = Counter([uso, *self.abrir(nome, "spl", nv, nome)])
        return out


def criatura(d):
    """so o que luta: vida, CA, acerto, ataques, testes, resistencias, niveis e atributos. Teste menor que 5 conta como 5, dos dois lados: o 1610 sobe todos a 5 (Legado de Bhaal)"""
    return ("criatura", *struct.unpack_from("<HH", d, 0x24), *struct.unpack_from("<hh", d, 0x46), struct.unpack_from("<b", d, 0x52)[0], d[0x53], *(max(5, x) for x in d[0x54:0x59]), *d[0x59:0x64], *d[0x234:0x237], *d[0x238:0x23F])


def virou(d):
    """o que a transformacao (efeito 135, tipo 0) copia da criatura, pelo IESDP: CA, ataques, resistencias, Forca e Destreza. Vida, acerto e testes continuam os da pessoa"""
    return ("forma", *struct.unpack_from("<hhhhhh", d, 0x46), d[0x53], *d[0x59:0x64], d[0x238], d[0x239], d[0x23C])


# as magias "Forma Natural": cada jogo tem as suas
VOLTAR = {"spinhum", "spin122", "spin123", "spin124", "spin150", "spin151", "spin529", "spin667", "spin718", "spwi489", "spwi490", "spwi491", "spmdslay", "spcl110"}
ELEMENTAIS = ("sppr731", "sppr732")
# o encanamento da troca de forma: por na mao, voltar, trancar botao, tirar a outra forma. Os jogos montam de jeitos diferentes
ENCANAMENTO = {111, 112, 135, 144, 145, 146, 171, 172, 177, 232, 233, 272, 279, 321, 326, 335}


def forma(c):
    """a transformacao sem o encanamento: a ficha que ela da, os golpes e o que a arma da forma faz; None = nao transforma ninguem"""
    if not any(x[0] == "forma" for _k, x in c):
        return None
    volta = {("arma", 1, 1, 0, 0, 6, 1, 0, 2)}  # o soco de quem volta a ser gente
    out = frozenset(x if len(x) < 15 or isinstance(x[0], str) else (x[0], x[1], x[2], x[5], x[6], x[7], x[8], x[9], x[14]) for k, x in c
                     if k != ("uso",) and (k[-1:] == ("area",) or x[0] not in ENCANAMENTO) and x not in volta and x[0] != "poder dado")
    return out | {(*x, f"{q} vez(es)") for x, q in Counter(x for _k, x in c.elements() if x[0] == "poder dado").items()}


def marca(dif):
    return hashlib.sha1(repr(dif).encode()).hexdigest()[:10]


def cita_o_que_nao_ha(x, jogo):
    """tirar, barrar ou perguntar por feitico ou item que este jogo nao tem"""
    return len(x) > 14 and x[0] in (172, 206, 318, 321, 324) and x[14] not in ("", "ele mesmo") and not (jogo.l.ler(x[14], "spl") or jogo.l.ler(x[14], "itm"))


def so_daqui(e, la):
    """tirar, barrar ou perguntar por coisa que o jogo de la nem tem nao muda o que o poder faz la"""
    x = e[1]
    if len(x) < 15:
        return False
    op, p2 = x[0], x[2]
    if cita_o_que_nao_ha(x, la):
        return True
    la.nome_de("splstate", 0)
    tem = set(la.nomes["splstate"].values())
    return op == 328 and p2 not in tem or op in (318, 324) and p2[0] == "0x112" and p2[1] not in tem


def sem_repetir(c):
    """imunidade ou estado escrito duas vezes no arquivo vale uma vez so; HOLD_IMMUNITY e a imunidade ao efeito 185 dizem o mesmo"""
    tem = {x[2] for _k, x in c if x[0] == 328}
    return Counter({k: 1 if k[1][0] in (101, 206, 328) else v for k, v in c.items() if not (k[1][0] == 101 and k[1][2] == 185 and "HOLD_IMMUNITY" in tem)})


def sem_limpeza(c):
    """o poder que cura tambem apaga o icone das magias que curou (efeito 321 contra o nome delas): a lista muda com os feiticos que cada jogo tem"""
    if not any(x[0] == "tira o estado" for _c, x in c):
        return c
    return Counter({k: 1 if k[1][0] == "tira o estado" else v for k, v in c.items() if not (k[1][0] == 321 and k[1][14] != "ele mesmo")})


def diferenca(aqui, la, jogo=None, saga=None):
    """{'sobra': [...], 'falta': [...], 'niveis': [...]} somando os niveis; vazio = iguais. jogo = o original, para descontar o que so existe na saga; saga = a saga, para descontar o que o original tira ou barra e ela nem tem (o 2780 tira esses efeitos)"""
    sobra, falta, onde = Counter(), Counter(), []
    for nv in sorted(set(aqui) | set(la)):
        a, b = aqui.get(nv, Counter()), la.get(nv, Counter())
        if jogo:
            a, b = sem_repetir(a), sem_repetir(b)
            if any(x[0] == 328 and x[2] == "HOLD_IMMUNITY" for _k, x in a):
                b = Counter({k: v for k, v in b.items() if not (k[1][0] == 101 and k[1][2] == 185)})
            a = Counter({k: v for k, v in a.items() if k in b or not so_daqui(k, jogo)})
            b = Counter({k: v for k, v in b.items() if k in a or not (saga and cita_o_que_nao_ha(k[1], saga))})
            a, b = sem_limpeza(a), sem_limpeza(b)
            if forma(a) is None or forma(b) is None:
                a, b = (Counter({k: v for k, v in z.items() if k[1][0] != "poder dado"}) for z in (a, b))
            else:
                a, b = (Counter({(("forma",), x): 1 for x in forma(z)}) for z in (a, b))
        if a != b:
            onde.append(nv)
            sobra |= a - b
            falta |= b - a
    return {"sobra": sorted(sobra.elements(), key=repr), "falta": sorted(falta.elements(), key=repr), "niveis": onde} if onde else {}


# classes-fontes.json da EET diz GA_SPCL109 (Detectar o Mal); o Destruir o Mal do Icewind Dale e este
# os outros dois tem o par errado tambem: a saga usa a versao do BG2, e nela o texto e o arquivo dizem o mesmo
IGUAL_CERTO = {"GA_CDIPLSE": ("IWD1", "GA_SPCL122"), "GA_CDIPLCD": ("BG2", "GA_SPPR317"), "AP_CDIDRPS": ("BG2", "AP_SPCL924")}
# poder sem original que outro programa da EET confere, pelo comeco do nome
OUTRO = {"uvk": "poder de deus do Icewind Dale 2, com a conversao em docs/kits-iwd2-conversoes.json: kits_iwd2.py confere numero por numero",
         "uvg": "so abre a escolha entre as duas magias de dominio do deus; as magias sao as da lista comum (kits_iwd2.py e MAGIAS-IGUAIS.md)",
         "uvmmon7": "as invocacoes de 7o nivel do Icewind Dale 2 na lista de poderes: gerar_magias_iwd2.py da EET"}


def tabelas(j):
    """{poder: {tabela}} das classes e kits, e {poder: {tabela}} do alto nivel"""
    kits = {x[5].lower() for x in (l.split() for l in j.tabela("kitlist").splitlines()[3:]) if len(x) > 8 and "*" not in x[5]}
    classe, alto = defaultdict(set), defaultdict(set)
    for n in sorted(kits | {n for n in j.l.nomes("2da") if n.startswith("clab")}):
        for v in PODER.findall(j.tabela(n)):
            classe[v.lower()].add(n)
    for ab in {x.split()[1].lower() for x in j.tabela("luabbr").splitlines()[3:] if len(x.split()) > 1}:
        for v in PODER.findall(j.tabela("lu" + ab)):
            alto[v.lower()].add("lu" + ab)
    return classe, alto


def levantar(pasta, so=None):
    """{poder: {nome, tabelas, veredito, jogo, dif}}; veredito: igual | diferente | novo"""
    sys.path.insert(0, str(g.EET / "ferramentas"))
    from kits_saga import ORIGINAIS
    from lojas_itens import Leitor
    from usos_uma_vez import sem_guarda
    saga = Jogo(sem_guarda(Leitor(pasta)))  # o 2970 poe uma marca entre a tabela e o poder
    jogos = {}
    for j, p in ORIGINAIS.items():
        if j != "IWD2":
            l = Leitor(g.EET / p)
            l.over = {}  # so os .bif: o override da pasta do BG1 tem 138 mods, nao e original
            jogos[j] = Jogo(l)
    fontes = json.loads((g.EET / "docs/classes-fontes.json").read_text(encoding="utf-8"))  # so as linhas "igual", que o 2190 nao tem
    deles = {j: tabelas(x) for j, x in jogos.items()}
    from enxuga import nomes_velhos
    velhos = nomes_velhos(pasta)
    out = {}
    for parte, ps in zip(("classe", "alto nível"), tabelas(saga)):
        i = 0 if parte == "classe" else 1
        for p, ts in sorted(ps.items()):
            n = p[3:]
            if so and so.lower() not in (p, n) or p in out:
                continue
            aqui = saga.poder(n)
            cand = [(j, q) for q in (n, *velhos.get(n, ())) for j in ("BG2", "BG1", "IWD1") if p[:3] + q in deles[j][i] and jogos[j].l.ler(q, "spl")]
            igual = IGUAL_CERTO.get(p.upper()) or fontes.get(p.upper(), {}).get("igual")
            if igual and igual[0] in jogos:
                cand.append((igual[0], igual[1][3:].lower()))
            difs = [(j, q, diferenca(aqui, jogos[j].poder(q), jogos[j])) for j, q in cand]
            difs = [(j, q, dif and diferenca(aqui, jogos[j].poder(q), jogos[j], saga) and dif) for j, q, dif in difs]  # a segunda conta so perdoa a diferenca inteira: a marca dos motivos escritos e a da primeira
            certo = next((x for x in difs if not x[2]), None)
            perto = certo or min(difs, key=lambda x: len(x[2]["sobra"]) + len(x[2]["falta"]), default=None)
            d = saga.l.ler(n, "spl")
            out[p] = {"nome": saga.l.txt(struct.unpack_from("<i", d, 8)[0]) if len(d) > 0x72 else "", "tabelas": sorted(ts), "parte": parte, "arquivo": bool(d),
                      "veredito": "igual" if certo else "diferente" if perto else "novo", "jogo": f"{perto[0]} {perto[1]}" if perto else "", "dif": perto[2] if perto and not certo else {},
                      "aqui": aqui if so else None}
    return out


def com_destino(r, motivos, instalados, fontes, velhos=None):
    """{poder: (ok, por que)}; o motivo de diferenca so vale para a mesma diferenca (marca), e o de poder que sai so enquanto o componente que o tira nao esta instalado"""
    out = {}
    for p, x in r.items():
        n = p[3:]
        m = motivos.get(p) or next((motivos[q] for v in (velhos or {}).get(n, ()) if (q := p[:3] + v) in motivos), {})
        if not x["arquivo"]:
            out[p] = False, "a tabela da um poder sem arquivo"
        elif x["veredito"] == "igual":
            out[p] = True, f"igual ao {x['jogo']}"
        elif x["veredito"] == "diferente":
            out[p] = (True, m["por"]) if marca(x["dif"]) in m.get("marcas", []) else (False, "a diferenca mudou: rever o motivo" if m.get("marcas") else "diferente sem motivo")
        elif p.upper() in fontes:
            f = fontes[p.upper()]
            out[p] = True, "; ".join(str(f[k]) for k in ("livro", "original", "interno", "url", "conta") if f.get(k)) or f["o_que"]
        elif m.get("sai"):
            out[p] = (False, f"o componente {m['sai']} ja entrou e o poder continua") if m["sai"] in instalados else (True, f"sai no componente {m['sai']}: {m['por']}")
        else:
            q = next((v for k, v in OUTRO.items() if n.startswith(k)), None)
            out[p] = bool(q), q or "sem original e sem fonte"
    return out


def relatorio(r, d, jogo):
    n = Counter(x["veredito"] for x in r.values())
    t = ["# Os poderes próprios de classe e kit contra os jogos comprados (P205, parte 2)", "", f"Gerado por `poderes_de_classe.py` em cima de `{jogo}`. Não editar à mão. Só leitura.", "",
         f"São {len(r)} poderes, tirados das tabelas de classe, kit e alto nível: {n['igual']} iguais ao original, {n['diferente']} diferentes e {n['novo']} que nenhum original tem.",
         f"Sem motivo escrito: {sum(not ok for ok, _ in d.values())}.", ""]
    for v, titulo in (("diferente", "Diferentes do original"), ("novo", "Sem original")):
        t += [f"## {titulo}", "", "| Poder | Arquivo | Original | Resposta |", "|---|---|---|---|"]
        t += [f"| {x['nome'] or '(sem nome)'} | `{p[3:]}` | {x['jogo'] or '-'} | {'' if d[p][0] else '**ERRO:** '}{d[p][1].replace('|', '/')} |" for p, x in sorted(r.items(), key=lambda z: z[1]["nome"]) if x["veredito"] == v] + [""]
    return "\n".join(t)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--jogo", type=Path, default=Path.home() / "Jogos/_prova-racas")
    ap.add_argument("--ver")
    ap.add_argument("--md", type=Path)
    a = ap.parse_args(argv)
    r = levantar(a.jogo, a.ver)
    from enxuga import nomes_velhos
    from fontes_classes import todas
    from lojas_itens import Leitor
    motivos = json.loads(MOTIVOS.read_text(encoding="utf-8"))
    log = (a.jogo / "WeiDU.log").read_text(encoding="utf-8", errors="replace")
    instalados = {int(x) for x in re.findall(r"(?mi)^~UNIVO_EET/[^~]*~ #\d+ #(\d+)", log)}
    d = com_destino(r, motivos, instalados, todas(Leitor(a.jogo), a.jogo), nomes_velhos(a.jogo))
    ruins = [p for p, (ok, _) in d.items() if not ok]
    print(len(r), "poderes:", dict(Counter(x["veredito"] for x in r.values())), "| sem motivo:", len(ruins))
    for p, x in r.items():
        if p in ruins or a.ver:
            print(f"{p} [{x['nome']}] {x['veredito']} {x['jogo']} {marca(x['dif'])} {' '.join(x['tabelas'][:4])}: {d[p][1]}")
            for k in ("sobra", "falta"):
                for e in x["dif"].get(k, [])[:40 if a.ver else 6]:
                    print("    ", "+" if k == "sobra" else "-", *e)
    if a.md and not a.ver:
        a.md.write_text(relatorio(r, d, a.jogo.name) + "\n", encoding="utf-8")
    return int(not r or bool(ruins))


if __name__ == "__main__":
    sys.exit(main())
