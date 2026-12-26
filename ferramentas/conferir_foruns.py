#!/usr/bin/env python3
"""conferir_foruns.py - P175: os defeitos que jogadores contaram nos foruns (entrada-duet, 26/12/2026) e que se conferem por arquivo, num JOGO instalado. So le.

Uso: python3 conferir_foruns.py JOGO      0 = nenhum dos defeitos esta neste jogo; 1 = lista os que estao
O que so se ve jogando esta em docs/DUET-FORUNS-CONFERIDOS.md.
"""
import collections
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from boo_volta import acoes
from origem_override import Jogo as Chave

MATAR, INICIO, FIM = 131, 121, 122  # ACTION.IDS: Kill, StartCutSceneMode, EndCutSceneMode
TIPOS = {"spl": 0x3EE, "itm": 0x3ED, "cre": 0x3F1, "are": 0x3F2, "bcs": 0x3EF, "dlg": 0x3F3, "sto": 0x3F6, "2da": 0x3F4, "ids": 0x3F0}


class Jogo:
    def __init__(self, pasta):
        self.pasta = Path(pasta)
        self.solto = {x.name.lower(): x for x in (self.pasta / "override").iterdir()}
        self.chave = Chave(pasta)

    def ler(self, nome):
        nome = nome.lower()
        if nome in self.solto:
            return self.solto[nome].read_bytes()
        n, t = nome.rsplit(".", 1)
        return self.chave.conteudo(n, TIPOS[t]) if (n, TIPOS.get(t)) in self.chave.recursos else None

    def ha(self, nome):
        return self.ler(nome) is not None

    def todos(self, tipo):
        nomes = {n for n in self.solto if n.endswith("." + tipo)} | {f"{n}.{tipo}" for n, t in self.chave.recursos if t == TIPOS[tipo]}
        for n in sorted(nomes):
            b = self.ler(n)
            if b:
                yield n, b


def efeitos_spl(b):
    ef = struct.unpack_from("<I", b, 0x6A)[0]
    return [struct.unpack_from("<H", b, i)[0] for i in range(ef, len(b) - 47, 48)]


def fora_de_ordem(texto, variavel):
    """a acao que grava a variavel vem depois de quem fala sair do mapa"""
    sai, grava = re.search(r'(?<!,)EscapeArea', texto), re.search(rf'"{variavel}"', texto, re.I)
    return bool(sai and grava and sai.start() < grava.start())


def blocos(b):
    """[({numeros das acoes}, texto)] de cada bloco de um roteiro compilado"""
    for x in re.split(r"\nCR\nCR\n", b.decode("latin1")):
        yield {int(m) for m in re.findall(r"AC\n(\d+)OB", x)}, x


def mata(acao, quem):
    """Kill em quem: 21 = Player1 ... 26 = Player6"""
    return acao.startswith(f"{MATAR}OB") and re.search(rf"^(?:-?\d+ ){{7}}{quem} ", acao, re.M) is not None


def cena_presa(ids, texto):
    """comeca uma cena, mata o protagonista (objeto 21) e nao a encerra"""
    return INICIO in ids and MATAR in ids and FIM not in ids and any(mata(x, 21) for x in texto.split("AC\n"))


def recomeca(ids, texto):
    """cena que mata o protagonista e pode recomecar com ele morto: nada nela pergunta se ele morreu (StateCheck, 16439), nem grava variavel (30), nem leva o item que a abre (TakePartyItem, 116)"""
    return INICIO in ids and any(mata(x, 21) for x in texto.split("AC\n")) and not re.search(r"TR\n16439 ", texto) and not ids & {30, 116}


def fecha_licenca(texto):
    """a acao SetGlobal("BribedCowled","GLOBAL",2)"""
    return re.search(r'\b2 0 0 0 0 ?"GLOBALBribedCowled" "" AC', texto) is not None


def repetidos(texto):
    """numeros de um .ids com dois nomes que so diferem de verdade (maiuscula, espaco, apostrofo e _ nao contam)"""
    v = collections.defaultdict(set)
    for linha in texto.splitlines()[1:]:
        p = linha.split(None, 1)
        if len(p) == 2:
            v[p[0]].add(re.sub(r"[\W_]", "", p[1]).lower())
    return {k: x for k, x in v.items() if len(x) > 1}


def conferir(j):
    r = []

    def diz(ok, o_que):
        r.append((ok, o_que))
    log = (j.pasta / "WeiDU.log").read_text("latin1").lower()
    ordem = [m.group(1) for m in re.finditer(r"^~([^/~]+)/", log, re.M)]
    diz("iwd_eet_end" in ordem and ordem.index("iwd_eet_end") < ordem.index("eet_end"), "IWD_EET_End antes do EET_end")
    diz("icewind_eet" not in ordem and "a7-totlm" not in ordem, "sem o Icewind_EET antigo e sem um segundo TotLM")
    diz(j.ha("bg2700.are"), "a floresta da saida de Candlekeep e a do BG1 (BG2700)")
    lua = "".join(p.read_text("latin1") for n, p in j.solto.items() if n == "bgee.lua")
    menu = " ".join(p.read_text("latin1") for n, p in j.solto.items() if n == "ui.menu")
    diz("START_CAMPAIGN_ID1" in menu + lua and "START_CAMPAIGN_ID2" in menu + lua, "o menu abre as duas campanhas do Icewind Dale")
    diz("DW_INSERT" not in lua, "BGEE.LUA sem resto do Stratagems")
    b = j.ler("instant.ids").decode("latin1")
    diz(not re.search(r"^34\s+UseItem", b, re.M), "pocao nao se bebe com o jogo parado")
    rep = repetidos(j.ler("projectl.ids").decode("latin1"))  # o missile.ids so da nomes; quem manda no projetil e este
    diz(not rep, f"projectl.ids sem numero repetido {dict(list(rep.items())[:6]) if rep else ''}")
    diz(b"dw#urbhl" not in (j.ler("watch.cre") or b"").lower() or None, "guarda da prisao pelo duque (watch.cre) com a IA de combate do Stratagems: um relato de queda na cena, a provar em jogo")
    pedra = j.ler("dw#p1ptr.spl")
    diz(pedra is None or 48 in efeitos_spl(pedra), "desempedrado, o protagonista volta a poder falar (dw#p1ptr.spl com o efeito 48)")
    diz(b'"dw#icyu3"' not in (j.ler("spwnmon.bcs") or b"").lower() or j.ha("dw#icyu3.cre"), "o terceiro mago yuan-ti existe")
    bolsa = (j.ler("dw#bags.2da") or b"").decode("latin1").lower().splitlines()[3:]
    bolsa = [x.split()[-1] for x in bolsa if x.split()]
    diz(len(set(bolsa)) == len(bolsa), f"bolsas de Spellhold sem repetir {[k for k, n in collections.Counter(bolsa).items() if n > 1]}")
    trol = sorted(n for n, b in j.todos("cre") if b"idmonhp1" in b.lower() and b"idtrlreg" not in b.lower())
    diz("#8130 " not in log.split("stratagems.tp2", 1)[-1] and not trol, f"trolls do Icewind Dale: sem a regeneracao do Stratagems (8130), que tira so o anel dela e os deixa com 1 de vida; sem o anel que os derruba {trol[:8]}")
    esquecidos, presas, voltam = [], [], []
    for n, b in j.todos("bcs"):
        if n in ("uddrow1.bcs", "uddrwswd.bcs") and any(mata(a, 24) for _, x in blocos(b) for a in x.split("AC\n")):
            esquecidos.append(n)
        presas += [n for ids, x in blocos(b) if cena_presa(ids, x)]
        voltam += [n for ids, x in blocos(b) if recomeca(ids, x)]
    diz(not esquecidos, f"nenhum teste esquecido mata o 4o da equipe {esquecidos}")
    diz(not presas, f"toda cena que mata a equipe termina (com a camera da morte do Tweaks, a tela ficaria presa) {presas}")
    diz(not voltam, f"nenhuma cena que mata a equipe recomeca sozinha (o fim de jogo nunca teria vez) {voltam}")
    solto = [x for _, x in blocos(j.ler("baldur.bcs")) if fecha_licenca(x) and "ENDOFBG1" not in x]
    diz(not solto, "a licenca de magia de Athkatla nao se perde no BG1")
    gorje = [f"{n}: {' '.join(a.split())[:120]}" for n, b in j.todos("dlg") if b"ubgorjecc" in b.lower() for a in acoes(b) if fora_de_ordem(a, "UBGorjeCC")]
    diz(not gorje, f"o Gorje grava que vai ao Copper Coronet antes de sair {gorje}")
    return r


def main(argv):
    r = conferir(Jogo(argv[0]))
    print(*(f"{'ok' if ok else 'OLHAR' if ok is None else 'DEFEITO':8} {t}" for ok, t in r), sep="\n")
    return int(any(ok is False for ok, _ in r))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
