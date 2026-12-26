#!/usr/bin/env python3
"""corrente_capitulos.py - tudo o que faz o capitulo avancar na saga, e se da para cumprir (P82; univo-core, 26/12/2026). So leitura.

Acha em todos os roteiros e conversas quem chama IncrementChapter ou SetGlobal("Chapter"...), mostra a condicao do bloco e confere pelo conteudo:
  item pedido (PartyHasItem, HasItem)  tem de existir E estar em alguem, num bau, numa loja, ou ser dado por roteiro ou conversa
  morte pedida (Dead, NumDead)         tem de haver criatura com aquele nome de roteiro
  variavel pedida com valor > 0        alguem, fora este bloco, tem de marca-la
  cena que vira o capitulo             alguem tem de chama-la
Uso: python3 corrente_capitulos.py JOGO [--md ARQUIVO]     ~1 min.  Saida 0 = tudo tem de onde vir; 1 = falta alguma coisa; 2 = nao achou nenhuma virada
Nao prova que a historia anda: prova que nenhuma virada pede o que nao existe.
"""
import argparse
import re
import sys
from pathlib import Path

import consertos_perdidos
import fixpack_vale
import mapas_inteiros

VIRA = re.compile(r'IncrementChapter\("?([^")]*)"?\)|SetGlobal\("((?:IWD2?_)?Chapter)","GLOBAL",(-?\d+)\)|IncrementGlobal\("((?:IWD2?_)?Chapter)","GLOBAL",-?\d+\)', re.I)  # Icewind Dale tem o seu contador


def blocos(baf):
    """[(condicoes, acoes)] de um roteiro desmontado"""
    baf = re.sub(r"//[^\n]*", "", baf)
    return [([x.strip() for x in a.splitlines() if x.strip()], b) for a, b in re.findall(r"^IF\s*\n(.*?)^THEN\s*\n(.*?)^END", baf, re.S | re.M)]


def pede(condicoes):
    """({itens}, {mortos}, {variaveis com valor > 0}); negada nao pede nada, e dentro de OR(n) basta uma: volta em conjuntos de alternativas"""
    grupos, falta, junto = [], 0, []
    for c in condicoes:
        m = re.match(r"(?i)OR\((\d+)\)", c)
        if m:
            falta, junto = int(m[1]), []
            continue
        z = um(c)
        if falta:
            junto.append(z)
            falta -= 1
            if not falta:
                grupos.append(junto)
        elif z:
            grupos.append([z])
    return grupos


def um(c):
    """o que uma condicao pede: ('item', x), ('morto', x), ('variavel', x) ou None"""
    if c.startswith("!"):
        return None
    for tipo, r in (("item", r'(?i)(?:PartyHasItem|PartyHasItemIdentified|HasItem|NumItemsPartyGT|NumItemsParty)\("([^"]+)"'), ("morto", r'(?i)(?:Dead|NumDead|NumDeadGT)\("([^"]+)"')):
        if m := re.match(r, c):
            return tipo, m[1].lower()
    if m := re.match(r'(?i)(?:Global|GlobalGT)\("([^"]+)","([^"]+)",(-?\d+)\)', c):
        if m[1].lower() != "chapter" and int(m[3]) + (c.lower().startswith("globalgt")) > 0:
            return "variavel", m[1].lower()
    return None


def confere(grupos, tem):
    """[texto] do que nao tem de onde vir; tem(tipo, nome) -> bool. Num OR, so falta se nenhuma alternativa serve"""
    return [" ou ".join(f"{z[0]} {z[1]}" for z in g) for g in grupos if not any(z is None or tem(*z) for z in g)]


class Saga:
    def __init__(self, jogo):
        mapas_inteiros.TIPOS.update(consertos_perdidos.TIPOS)
        self.jogo = Path(jogo)
        self.ler, _, _ = mapas_inteiros.leitor(jogo)
        import chave_jogo  # o caminho ja entrou pelo leitor
        k = chave_jogo.K(jogo)
        t = consertos_perdidos.TIPOS
        over = [p.name.lower().rpartition(".") for p in (self.jogo / "override").iterdir()]
        self.d = {e: {n: self.ler(n, e) for n in {n.lower() for n, x in k.r if x == t[e]} | {n for n, _, z in over if z == e}} for e in ("bcs", "dlg", "cre", "are", "sto", "itm")}
        self.nomes = {d[0x280:0x2A0].split(b"\0")[0].decode("latin1").lower() for d in self.d["cre"].values() if d[:4] == b"CRE "}
        self.baixo = {e: {n: x.lower() for n, x in self.d[e].items()} for e in ("cre", "are", "sto", "bcs", "dlg")}
        self.sabe = {}  # cada pergunta varre a saga inteira: uma vez so

    def tem(self, tipo, nome):
        if (tipo, nome) not in self.sabe:
            self.sabe[tipo, nome] = self.procura(tipo, nome)
        return self.sabe[tipo, nome]

    def cita(self, tipos, z, perto=None):
        """alguem cita z nestes arquivos? perto(antes) confere os 90 bytes que vem antes"""
        for e in tipos:
            for d in self.baixo[e].values():
                i = d.find(z)
                while i >= 0:
                    if perto is None or perto(e, d[max(0, i - 90):i]):
                        return True
                    i = d.find(z, i + 1)
        return False

    def procura(self, tipo, nome):
        z = nome.encode("latin1")
        if tipo == "morto":
            return nome.replace(" ", "") in {n.replace(" ", "") for n in self.nomes}
        if tipo == "item":
            da = lambda e, p: re.search(rb"(?:giveitemcreate|createitem\w*|giveitem)\($", p) if e == "dlg" else re.search(rb"ob\s+-?\d+ [^\"]*$", p)  # noqa: E731
            return nome in self.d["itm"] and (self.cita(("cre", "are", "sto"), z.ljust(8, b"\0")[:8]) or self.cita(("dlg", "bcs"), b'"' + z + b'"', da))
        if nome.startswith("sprite_is_dead"):
            return self.procura("morto", nome[14:])
        marca = lambda e, p: re.search(rb'(?:setglobal\w*|incrementglobal\w*|bitset)\("$', p) if e == "dlg" else re.search(rb'ob\s+-?\d+ [^"]*"[a-z0-9_#]{6}$', p)  # noqa: E731
        return self.cita(("dlg",), z + b'"', marca) or self.cita(("bcs",), z.replace(b" ", b"") + b'"', marca)

    def quem_chama(self, cena):
        z = b'"' + cena.encode() + b'"'
        return sorted({n for e in ("bcs", "dlg") for n, d in self.baixo[e].items() if n != cena and z in d})


def viradas(s):
    """[(onde, para onde, condicoes, faltas, quem chama)]"""
    inc = {l.split()[0] for l in s.ler("action", "ids").decode("latin1").splitlines() if "IncrementChapter" in l}
    alvo = re.compile(rb'(?i)AC\s+(?:30|109)OB[^A]*?"GLOBAL(?:IWD2?_)?Chapter"|AC\s+(?:' + "|".join(inc).encode() + rb")OB")
    bafs = fixpack_vale.desmontar(s.jogo, [n for n, d in s.d["bcs"].items() if alvo.search(d)])
    out = []
    for n, baf in sorted(bafs.items()):
        for cond, acoes in blocos(baf):
            for m in VIRA.finditer(acoes):
                para = f"{m[2]} {m[3]}" if m[2] else f"{m[4]} +1" if m[4] else f"+1 ({m[1] or 'sem texto'})"
                cena = "CutSceneId" in acoes
                chama = s.quem_chama(n) if cena or not any("Chapter" in c or "Global" in c for c in cond) else []
                falta = confere(pede(cond), s.tem)
                if cena and not chama:
                    falta.append("ninguem chama esta cena")
                if (n, para, cond) not in [x[:3] for x in out]:
                    out.append((n, para, cond, falta, chama))
    for n, d in sorted(s.d["dlg"].items()):
        out += [(n + ".dlg", z, [], [], []) for z in sorted({m[0] for m in VIRA.finditer(d.decode("latin1"))})]
    return out


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("jogo", type=Path)
    a.add_argument("--md", type=Path)
    o = a.parse_args(argv)
    r = viradas(Saga(o.jogo.resolve()))
    ruins = 0
    linhas = ["| Onde | Capítulo | O que pede | Falta |", "|---|---|---|---|"]
    for n, para, cond, falta, chama in r:
        ruins += bool(falta)
        print(f"{'FALTA' if falta else 'ok':6} {n} -> {para} | {' & '.join(cond)[:230]}" + (f" | chamada por {', '.join(chama[:4])}" if chama else "") + (f" | FALTA: {'; '.join(falta)}" if falta else ""))
        linhas.append(f"| {n} | {para} | {' e '.join(cond)[:400] or '(conversa)'}{' chamada por ' + ', '.join(chama[:4]) if chama else ''} | {'; '.join(falta) or '-'} |".replace("|(", "| ("))
    print(f"{len(r)} viradas, {ruins} com falta")
    if o.md:
        o.md.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    return 2 if not r else 1 if ruins else 0


if __name__ == "__main__":
    sys.exit(main())
