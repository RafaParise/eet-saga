#!/usr/bin/env python3
"""magias_iwd2.py - P93: cada magia do Icewind Dale 2 tem par que se aprende no jogo, ou falta criar? (so le os jogos; 24/12/2026)

A lista e a LISTSPLL.2DA do IWD2. Par = mesmo nome em ingles, ou uma linha de PARES (nome trocado entre a 3a e a 2a edicao).
EQUIVALE = o par existe mas a regra muda bastante: quem aceita ou cria a do IWD2 e o Rafael. CRIAR = nao ha par.
Uso: python3 ferramentas/magias_iwd2.py JOGO [--iwd2 PASTA] [--tabela docs/MAGIAS-IWD2.md]
Saida 1 = ha magia por criar, par que nao se aprende no JOGO, ou magia sem destino escrito. Magia criada: por o arquivo dela em PARES.
"""
import argparse
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from conferir_magias import ensinadas, levantar, magias  # noqa: E402
from eet_ptbr import ler_tlk  # noqa: E402
from lojas_itens import Leitor  # noqa: E402
from origem_override import TIPOS, Jogo  # noqa: E402

PROJETO = Path(__file__).resolve().parent.parent
GRUPOS = {"arcana": ("BRD", "SOR", "WIZ"), "clérigo": ("CLR",), "druida": ("DRD",)}


def _pares(texto):
    return {"sp" + a: ["sp" + y for y in b.split(",")] for a, b in (x.split(":") for x in texto.split())}


# IWD2:base (virgula = mais de um arquivo da mesma magia), sem o "sp". Conferidos pelo nome e, nos duvidosos, pela descricao dos dois jogos (24/12/2026)
PARES = _pares("""
wi605:wi614 wi708:wi706 wi217:wi217 pr216:pr216 wi601:wi630 pr217:pr217 wi417:wi422 pr610:pr603 pr722:pr715 pr415:pr421 wi223:wi225
pr203:pr203 pr204:pr204 pr319:pr323 pr417:pr422 pr221:pr325 wi622:wi621 wi628:wi622 pr702:pr702 pr605:pr605 wi627:wi620 wi520:wi520
wi515:wi521 wi514:wi516 wi516:wi526 wi629:wi633 pr214:pr215 pr111:pr112 wi618:wi627 wi606:wi605 wi221:wi216 pr212:pr212 pr717:pr735
wi507:wi506 wi420:wi428 wi421:wi427 wi411:wi411 pr609:pr615 pr116:pr116 pr403:pr403 pr410:pr429 wi806:wi806 wi412:wi412 wi512:wi527
pr718:pr736 wi320:wi324 wi805:wi812 wi318:wi323 pr716:pr734 wi802:wi810 pr513:pr524 pr112:pr114 pr218:pr218 pr416:pr428 wi321:wi307
wi807:wi814 wi319:wi327 pr426:pr417 wi610:wi631 wi102:wi102 pr408:pr408 pr519:pr509 pr106:pr106 wi707:wi726 pr521:pr514 wi804:wi801
pr720:pr737 pr322:pr326 pr318:pr322 wi422:wi429 pr326:pr413 wi612:wi626 pr313:pr316 wi311:wi311 pr414:pr420 wi120:wi120 pr314:pr317
wi203:wi203 wi710:wi727 wi613:wi632 wi418:wi432 pr514:pr520 wi423:wi430 wi511:wi524 pr211:pr211 pr522:pr425 wi220:wi204 wi619:wi628
pr320:pr324 pr512:pr519 pr213:pr213 pr612:pr617 pr420:pr424 pr523:pr419 pr323:pr327 wi711:wi709 wi609:wi601 wi513:wi525 pr707:pr707
pr113:pr115 pr726:pr719,wi817 pr727:pr706,wi811 pr715:pr733 pr714:pr716 pr728:pr718,wi816 pr422:pr426 wi620:wi629 pr516:pr521 pr220:pr423 wi424:wi431
pr423:pr427 pr316:pr321 pr613:pr616
""")
EQUIVALE = _pares("""
wi214:wi214 wi107:wi107 wi712:wi702 pr210:pr210 wi623:wi305 wi124:wi309 wi230:wi407 wi309:wi504 wi407:wi610 wi505:wi724 wi611:wi819 wi703:wi901
pr402:pr402 pr501:pr501 pr602:pr602
""")
MOTIVO = {
    "spwi214": "IWD2: +1d4+1 de Força; a daqui põe a Força em 18 e mais", "spwi107": "IWD2: +1d4+1 de Carisma, 2º nível; a daqui dá +6 por pouco tempo, 1º nível",
    "spwi712": "IWD2: 15 pontos a menos de ácido, fogo, frio e eletricidade; a daqui dá 75%", "sppr210": "IWD2: 4 pontos a menos de fogo e frio; a daqui é por porcentagem",
    "spwi623": "a Aceleração daqui já pega o grupo, no 3º nível",
}
CRIAR = {"sp" + x for x in """wi909 pr729 wi525 wi323 wi228 wi524 pr719 pr901 wi419 wi910 wi810 pr117 wi227 pr801 pr428 wi122 wi911 pr802 pr226 pr524
pr723 pr222 wi719 pr427 wi718 wi803 wi902 pr150 pr250 pr350 pr750 pr850 pr950""".split()}


class JogoIwd2(Jogo):
    """O IWD2 grava CHITIN.KEY em maiusculas e poe parte dos .bif em CD2/."""

    def __init__(self, pasta):
        self.pasta = Path(pasta)
        d = next(p for p in self.pasta.iterdir() if p.name.lower() == "chitin.key").read_bytes()
        nbif, nres, obif, ores = struct.unpack_from("<IIII", d, 8)
        arq = {re.sub(r"^cd2/", "", p.relative_to(self.pasta).as_posix().lower()): p for p in self.pasta.rglob("*") if p.suffix.lower() == ".bif"}
        self.bifs, self.recursos, self._tabelas = [], {}, {}
        for i in range(nbif):
            _, o, n, _ = struct.unpack_from("<IIHH", d, obif + 12 * i)
            self.bifs.append(arq.get(d[o:o + n].rstrip(b"\0").decode("latin-1").replace("\\", "/").lstrip("/").lower()))
        for i in range(nres):
            nome, tipo, loc = struct.unpack_from("<8sHI", d, ores + 14 * i)
            self.recursos[(nome.rstrip(b"\0").decode("latin-1").lower(), tipo)] = loc


def norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def ler_lista(texto):
    """{arquivo: {classe: nivel}} da LISTSPLL.2DA; as linhas com ** estao desligadas no proprio IWD2"""
    linhas = [x.split() for x in texto.splitlines() if x.strip()]
    cab, out = linhas[2][:-1], {}
    for x in linhas[3:]:
        if len(x) == len(cab) + 2 and not x[-1].startswith("*"):
            out[x[-1].lower()] = {c: int(v) for c, v in zip(cab, x[1:]) if v.isdigit() and v != "0"}
    return out


def do_iwd2(pasta):
    pasta = Path(pasta)
    j, tlk = JogoIwd2(pasta), ler_tlk(pasta / "dialog.tlk")
    over = {p.name.lower(): p for d in pasta.iterdir() if d.name.lower() == "override" for p in d.iterdir()}

    def ler(n, ext):
        p = over.get(f"{n}.{ext}")
        return p.read_bytes() if p else j.conteudo(n, TIPOS[ext]) or b""
    lista = ler_lista(ler("listspll", "2da").decode("latin-1"))
    return {n: (tlk[struct.unpack_from("<i", ler(n, "spl"), 8)[0]].strip(), c) for n, c in lista.items()}


def quem_tem(m, arquivos):
    """grupos (arcana, clerigo, druida) que alcancam ao menos um dos arquivos; bits 30 e 31 = proibida ao clerigo, ao druida"""
    out = set()
    for n in arquivos:
        tipo, _nv, _nome, nao = m[n]
        out |= {"arcana"} if tipo == 1 else {g for g, bit in (("clérigo", 30), ("druida", 31)) if not nao >> bit & 1}
    return out


def nossas(ids):
    """{magia do IWD2: [arquivos]} das que o componente 975 criou (e o Ferir, do 977): ele marca cada uma na SPELL.IDS (UVM_SPWI124_A1)"""
    out = {}
    for num, iwd in re.findall(r"^\s*(\d{4})\s+UVM_(SP(?:WI|PR)\d{3})_[AD]\d\s*$", ids, re.M):
        out.setdefault(iwd.lower(), []).append({"1": "sppr", "2": "spwi"}[num[0]] + num[1:])
    return out


def escondidas(l):
    """as que a HIDESPL.2DA tira da tela de escolha e do livro"""
    return {x.split()[0].lower() for x in l.ler("hidespl", "2da").decode("latin-1").splitlines()[3:] if len(x.split()) > 1 and "1" in x.split()[1:]}


def cruzar(iwd2, m, aprende, por_nome, feitas=None):
    """[(arquivo, nome, classes, destino, [pares], grupos que faltam)]; destino: nome | par | equivale | criar | quebrado | sem destino"""
    out = []
    for n, (nome, classes) in sorted(iwd2.items(), key=lambda x: (x[1][0].lower(), x[0])):
        iguais = sorted(set(por_nome.get(norm(nome), ())) & aprende)
        alvo = PARES.get(n) or EQUIVALE.get(n)
        if (feitas or {}).get(n):
            destino, pares = ("nome" if set(feitas[n]) <= set(m) else "quebrado"), feitas[n]
        elif iguais:
            destino, pares = "nome", iguais
        elif alvo:
            destino, pares = ("par" if n in PARES else "equivale") if set(alvo) <= aprende else "quebrado", alvo
        else:
            destino, pares = "criar" if n in CRIAR else "sem destino", []
        quer = {g for g, cs in GRUPOS.items() if set(cs) & set(classes)}
        falta = sorted(quer - quem_tem(m, pares)) if destino in ("nome", "par", "equivale") else []
        out.append((n, nome, classes, destino, pares, falta))
    return out


def tabela(linhas, m, jogo):
    cls = lambda c: " ".join(f"{k}{v}" for k, v in c.items()) or "só domínio"  # noqa: E731
    par = lambda ps: "; ".join(f"{m[p][2]} (`{p}`, {m[p][1]}º)" for p in ps if p in m)  # noqa: E731
    grupo = lambda *d: [x for x in linhas if x[3] in d]  # noqa: E731
    t = ["# As magias do Icewind Dale 2 na saga (P93)", "", f"Gerado por `ferramentas/magias_iwd2.py`; não editar à mão. Base lida: `{jogo}`.",
         f"São {len(linhas)}: {len(grupo('nome'))} com o mesmo nome, {len(grupo('par'))} com o nome trocado, {len(grupo('equivale'))} só parecidas, {len(grupo('criar'))} por criar"
         f", {len(grupo('quebrado', 'sem destino'))} com defeito.",
         "\"Tem par\" quer dizer que a magia se aprende; os números de cada uma são outra conferência (P138).", "",
         "## Por criar", "", "| Magia | Arquivo no IWD2 | Classe e nível no IWD2 |", "|---|---|---|"]
    t += [f"| {x[1]} | `{x[0]}` | {cls(x[2])} |" for x in grupo("criar")]
    t += ["", "## Só parecidas: aceitar ou criar a do IWD2", "", "| Magia | IWD2 | Aqui | Diferença |", "|---|---|---|---|"]
    t += [f"| {x[1]} | {cls(x[2])} | {par(x[4])} | {MOTIVO.get(x[0], 'invocação de mesmo número; nível e criaturas são outros')} |" for x in grupo("equivale")]
    t += ["", "## Tem par, mas falta a quem a lançava no IWD2", "", "Arcana = mago, feiticeiro e bardo. Decidido em 25/12/2026: a lista do IWD2 é da 3ª edição; na saga vale a dos jogos da 2ª (BG1, BG2, IWD1), que classes_divinas.py confere magia por magia.", "",
          "| Magia | IWD2 | Aqui | Falta para |", "|---|---|---|---|"]
    t += [f"| {x[1]} | {cls(x[2])} | {par(x[4])} | {', '.join(x[5])} |" for x in linhas if x[5]]
    t += ["", "## Nome trocado", "", "| IWD2 | Aqui |", "|---|---|"] + [f"| {x[1]} (`{x[0]}`) | {par(x[4])} |" for x in grupo("par")]
    t += ["", "## Mesmo nome", "", "; ".join(x[1] for x in grupo("nome")) + "."]
    ruim = grupo("quebrado", "sem destino")
    if ruim:
        t += ["", "## Com defeito", ""] + [f"- {x[1]} (`{x[0]}`): {x[3]} {x[4]}" for x in ruim]
    return "\n".join(t) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--iwd2", type=Path, default=PROJETO / "Icewind Dale 2")
    ap.add_argument("--tabela", type=Path)
    a = ap.parse_args(argv)
    l = Leitor(a.jogo)
    en, m = ler_tlk(a.jogo / "lang" / "en_US" / "dialog.tlk"), magias(l)
    tem, _ = levantar(m, ensinadas(l))
    por_nome = {}
    for n in m:
        i = struct.unpack_from("<i", l.ler(n, "spl"), 8)[0]
        if 0 <= i < len(en) and en[i].strip():
            por_nome.setdefault(norm(en[i]), []).append(n)
    linhas = cruzar(do_iwd2(a.iwd2), m, (tem[1] | tem[2]) - escondidas(l), por_nome, nossas(l.ler("spell", "ids").decode("latin-1")))
    conta = {d: sum(x[3] == d for x in linhas) for d in ("nome", "par", "equivale", "criar", "quebrado", "sem destino")}
    print(f"{len(linhas)} magias do IWD2: " + ", ".join(f"{k} {v}" for k, v in conta.items()) + f"; falta a alguma classe: {sum(bool(x[5]) for x in linhas)}")
    for x in linhas:
        if x[3] in ("quebrado", "sem destino"):
            print("  ", x[3], x[0], x[1], x[4])
    if a.tabela:
        a.tabela.write_text(tabela(linhas, m, a.jogo.name if a.jogo.name != "eet" else f"{a.jogo.parent.name}/eet"), encoding="utf-8")
    return int(bool(conta["criar"] or conta["quebrado"] or conta["sem destino"]))


if __name__ == "__main__":
    sys.exit(main())
