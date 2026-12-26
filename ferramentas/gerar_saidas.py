#!/usr/bin/env python3
"""gerar_saidas.py - P35 (componentes 1450 e 1540): quem ainda ia embora para sempre passa a esperar num lugar do jogo. Nenhuma fala muda, so a acao.

A lista e mods/univo_eet/saidas.json, tirada da leitura do parise-linux (univo-core/entregas-eet/saidas_p35.json). Cada saida e achada pela MARCA da acao mais o TEXTO da fala, nunca pelo numero:
o numero muda com a lista de mods, e o 620, que ia por numero, deixou 15 falas para tras sem avisar (26/12/2026). Falha em achar uma so = saida 2, e a instalacao para.
Cada fala diz a "leva", o componente que a conserta: 1450 = despedida de quem ja andou com a equipe; 1540 = recusa no primeiro encontro.
Uso: python3 gerar_saidas.py lista JOGO LEVA       refaz o saidas.json (grava o texto de cada fala do JOGO onde a leitura foi feita); fala nova entra na LEVA, as de antes ficam na delas
     python3 gerar_saidas.py montar JOGO PASTA LEVA   escreve em PASTA os .dlg consertados dessa leva
     python3 gerar_saidas.py conferir JOGO         0 = todas as saidas da lista tem volta, e o Anomen na Ordem (1510); 1 = diz quais nao
"""
import hashlib
import json
import re
import struct
import sys
from pathlib import Path

LISTA = Path(__file__).resolve().parent.parent / "mods/univo_eet/saidas.json"
ORIGEM = Path.home() / "Projetos/univo-core/entregas-eet/saidas_p35.json"


def limpo(t):
    return re.sub(r"\s+", "", t).lower()


def marca(acoes):
    """a mesma do saidas_p35.py: sem comentario e sem espaco"""
    return hashlib.sha1(limpo(re.sub(r"//[^\n]*", "", acoes)).encode()).hexdigest()[:8]


def troca(acoes, consertos):
    """(acoes novas, quantas trocas). O EscapeArea() de quem fala nunca pega o que esta dentro de um ActionOverride de outra pessoa"""
    n = 0
    for c in consertos:
        acoes, k = re.subn(r"(?<!,)" + re.escape(c["antes"]), lambda _m: c["depois"], acoes, flags=re.I)
        n += bool(k)
    return acoes, n


def larga(quem):
    return re.compile(rf'(?m)^[ \t]*ActionOverride\("{quem}",LeaveParty\(\)\)' if quem else r"(?m)^[ \t]*LeaveParty\(\)", re.I)


def tira_roteiro(quem):
    return f'ActionOverride("{quem}",ChangeAIScript("",DEFAULT))' if quem else 'ChangeAIScript("",DEFAULT)'


def outro_de(c):
    """quem o conserto manda por ActionOverride, ou None se e quem fala"""
    m = re.match(r'ActionOverride\("(\w+)"', c["depois"])
    return m and m[1]


def cedo(acoes, consertos):
    """o roteiro da equipe sai ANTES do LeaveParty(): fora dela, o DPLAYER2 abria a conversa de dispensa no meio da despedida (visto em jogo com o Minsc, 26/12/2026). So acrescenta."""
    for c in consertos:
        quem = outro_de(c)
        m = larga(quem).search(acoes)
        if m and not re.search("(?mi)^[ \t]*" + re.escape(tira_roteiro(quem)), acoes[:m.start()]):
            acoes = acoes[:m.start()] + tira_roteiro(quem) + "\n" + acoes[m.start():]
    return acoes


def juntas(acoes):
    """[linha] com mais de uma acao: o motor so executa a primeira de cada linha de um .dlg (visto em jogo pelo parise-linux, 26/12/2026)"""
    return [x.strip() for x in re.sub(r"//[^\n]*", "", acoes).splitlines() if re.search(r"\)\s*[A-Za-z]\w*\(", re.sub(r'"[^"]*"', '""', x))]


class Dlg:
    def __init__(self, b):
        self.b = bytearray(b)
        self.ns, self.os, self.nt, self.ot, *_z, self.oa, self.na = struct.unpack_from("<10I", b, 8)
        self.novas = []

    def acao(self, t):
        """(indice, texto) da acao da resposta t, ou None"""
        flags, i = struct.unpack_from("<I", self.b, self.ot + 32 * t)[0], struct.unpack_from("<I", self.b, self.ot + 32 * t + 16)[0]
        if not flags & 4:
            return None
        o, n = struct.unpack_from("<II", self.b, self.oa + 8 * i)
        return i, self.b[o:o + n].decode("latin-1")

    def estados(self):
        """[(numero, strref, [resposta])]"""
        for e in range(self.ns):
            ref, t, n = struct.unpack_from("<III", self.b, self.os + 16 * e)
            yield e, ref, range(t, t + n)

    def nova(self, t, texto):
        struct.pack_into("<I", self.b, self.ot + 32 * t + 16, self.na + len(self.novas))
        self.novas.append(texto.encode("latin-1"))

    def bytes(self):
        if not self.novas:
            return bytes(self.b)
        b, tabela = bytearray(self.b), bytearray(self.b[self.oa:self.oa + 8 * self.na])
        for t in self.novas:
            tabela += struct.pack("<II", len(b), len(t))
            b += t
        struct.pack_into("<II", b, 0x28, len(b), self.na + len(self.novas))  # a tabela muda para o fim: cresceu
        return bytes(b + tabela)


def consertar(d, lista, fala_de):
    """conserta o Dlg; devolve [saida que nao foi achada]"""
    falta, feitas = [], []
    for x in lista:
        if (igual := [limpo(x["texto"]), x["marcas"], x["conserta"]]) in feitas:
            continue  # duas falas com o mesmo texto e a mesma acao (HEXXAT 142 e 162): a primeira ja consertou as duas
        achou = 0
        for _e, ref, ts in d.estados():
            if limpo(fala_de(ref)) != limpo(x["texto"]):
                continue
            for t in ts:
                a = d.acao(t)
                if a and marca(a[1]) in x["marcas"]:
                    novo, n = troca(a[1], x["conserta"])
                    novo = cedo(novo, x["conserta"])
                    if n == len(x["conserta"]) and not juntas(novo):
                        d.nova(t, novo)
                        achou += 1
        if achou:
            feitas.append(igual)
        else:
            falta.append(f"{x['fala']}: {x['texto'][:70]}")
    return falta


def sem_volta(d, lista, fala_de):
    """[saida da lista cuja fala ainda tem a acao de antes, ou perdeu o conserto]"""
    ruim = []
    for x in lista:
        acoes = [d.acao(t) for _e, ref, ts in d.estados() if limpo(fala_de(ref)) == limpo(x["texto"]) for t in ts]
        if not any(a and all(limpo(c["depois"]) in limpo(a[1]) for c in x["conserta"]) and not juntas(a[1]) and cedo(a[1], x["conserta"]) == a[1] for a in acoes) or any(a and marca(a[1]) in x["marcas"] for a in acoes):
            ruim.append(f"{x['fala']}: {x['texto'][:70]}")
    return ruim


def anomen_some(roteiro):
    """[defeito] do ar0505.bcs compilado (componente 1510): vencido o prazo do Saerk, o Anomen era apagado (111 = DestroySelf); tem de ir para a Ordem (AR0903)"""
    dele = [a for a in roteiro.split("AC\n") if '"Anomen"' in a.split("TR\n")[0]]
    apaga = [a for a in dele if a.startswith("111OB")]
    return ["ar0505.bcs: o Anomen some quando vence o prazo do Saerk"] * bool(apaga) + ["ar0505.bcs: o Anomen nao vai para a Ordem (AR0903)"] * (not any('"AR0903"' in a for a in dele))


def textos(jogo):
    b = (Path(jogo) / "lang/pt_BR/dialog.tlk").read_bytes()
    n, base = struct.unpack_from("<II", b, 10)

    def fala(ref):
        if ref >= n:
            return ""
        o, t = struct.unpack_from("<II", b, 18 + 26 * ref + 18)
        return b[base + o:base + o + t].decode("utf-8", "replace")
    return fala


def conversas(jogo):
    """ler("nome.dlg") -> bytes ou None: o override e, so se faltar la, os arquivos do jogo (a HEXXA25A nunca saiu do BIF)"""
    solto, resto = {x.name.lower(): x for x in (Path(jogo) / "override").iterdir() if x.suffix.lower() == ".dlg"}, []

    def ler(nome):
        if nome in solto:
            return solto[nome].read_bytes()
        if not resto:
            from conferir_foruns import Jogo  # so aqui: montar roda no meio da instalacao, e quase nunca precisa dele
            resto.append(Jogo(jogo))
        return resto[0].ler(nome)
    return ler


def da_leva(lista, leva):
    """as falas do componente pedido; sem ele, todas"""
    return [x for x in lista if not leva or x["leva"] == int(leva)]


def main(argv):
    como, jogo = argv[0], Path(argv[1])
    fala, ler = textos(jogo), conversas(jogo)
    if como == "lista":
        out, antes = [], {x["fala"]: x["leva"] for x in json.loads(LISTA.read_text(encoding="utf-8"))}
        for k, v in json.loads(ORIGEM.read_text(encoding="utf-8")).items():
            if v.get("conserta") and v["resposta"] in ("conserto", "suspeita"):
                nome, n = k.split(":")
                ref = next(r for e, r, _t in Dlg(ler(nome + ".dlg")).estados() if e == int(n))
                out.append({"fala": k, "leva": antes.get(k) or int(argv[2]), "texto": fala(ref), "marcas": v["marcas"], "por": v["por"], "conserta": [{q: c[q] for q in ("pessoa", "area", "antes", "depois")} for c in v["conserta"]]})
        LISTA.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"{len(out)} falas na lista")
        return 0
    por = {}
    for x in da_leva(json.loads(LISTA.read_text(encoding="utf-8")), argv[3] if como == "montar" else None):
        por.setdefault(x["fala"].split(":")[0], []).append(x)
    ruim, pasta = [], Path(argv[2]) if como == "montar" else None
    if pasta:
        pasta.mkdir(parents=True, exist_ok=True)
    for nome, xs in por.items():
        b = ler(nome + ".dlg")
        if not b:
            ruim += [f"{x['fala']}: nao ha {nome}.dlg neste jogo" for x in xs]
            continue
        d = Dlg(b)
        if pasta:
            ruim += consertar(d, xs, fala)
            (pasta / (nome + ".dlg")).write_bytes(d.bytes())
        else:
            ruim += sem_volta(d, xs, fala)
    if not pasta:
        from conferir_foruns import Jogo  # so aqui: montar roda no meio da instalacao, e nao precisa dele
        ruim += anomen_some(Jogo(jogo).ler("ar0505.bcs").decode("latin1"))
    total = sum(map(len, por.values()))
    print(*ruim or [f"{total} falas de despedida " + ("consertadas" if pasta else "com volta")], sep="\n")
    return (2 if pasta else 1) if ruim else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
