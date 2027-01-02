#!/usr/bin/env python3
"""por_cima.py JOGO | montar COPIA PASTA - P89, P289 e P401, componente 2920: o jogo tem o 1760, o 1970 e o 2200 como estao no mod de hoje? (so le; telemetria, 01/01/2027)

Le os roteiros compilados, o ui.menu e as duas luas. Bloco de outro no meio dos nossos, ou numero de blocos que nao e o de antes nem o de agora, e "fora do esperado": montar sai 2 e a instalacao para.
`montar` escreve em PASTA o que o lib/por_cima.tph usa: a lista do que falta, os roteiros do Norte, a parte 5 do virtude.tph e a linha da queda, tirados do mod, nunca da copia.
Saida 0 = certo; 1 = ha o que consertar; 2 = fora do esperado, ou nada lido.
"""
import re
import sys
from pathlib import Path

LIB = Path(__file__).resolve().parent.parent / "mods/univo_eet/lib"
CAMPANHAS = "baldur", "baldur25", "bdbaldur"
# blocos do 1970 em cada roteiro ANTES do conserto (medido na _prova-zero, 01/01/2027); os de agora se contam no itens_do_norte.tph
AREAS = {"ar0322": 133, "ar0702": 195, "ar2001": 179, "ar5003": 530, "ar6400": 233, "bd0121": 48, "bd3000": 93, "bg1001": 49, "bg3202": 21, "bg3301": 52, "oh6460": 114}
CRIATURAS = {"uvnorte": 778, "uvnortc": 766}
VIRTUDE = 23, 27  # blocos da conta antes e agora
LUAS = {"m_uvlivr.lua": "livros.lua", "m_uvtroc.lua": "virtude_troca.lua"}
BLOCO = re.compile(rb"(?ms)^CR\nCO\n.*?^RS\nCR\n")
NORTE = re.compile(rb'"GLOBALUV(?:NORTE\d|J\d{3})"')
CONTA = re.compile(rb'"GLOBALUVVIRT[0VMDFQPWEXRI]?"')
SO_DA_CONTA = re.compile(rb'"GLOBALUVVIRT[0VMDFQPWEXRI]"')
DEPOIS = re.compile(rb'"GLOBALUVP309_\d+"')  # as armas a venda do 2930, que entra depois e poe os blocos dele por cima
MARCA_98 = re.compile(rb'(?m)^\d+ 98 [01] 0 0 "GLOBALUVJ')


class Fora(Exception):
    """o jogo nao e o de antes nem o de agora"""


def blocos(b, nome):
    r = BLOCO.findall(b)
    if b != b"SC\n" + b"".join(r) + b"SC\n":
        raise Fora(f"{nome}: o roteiro tem algo fora dos blocos")
    return r


def norte(texto=None):
    """{roteiro: texto .baf} do itens_do_norte.tph de agora"""
    t = (LIB / "itens_do_norte.tph").read_text("utf-8") if texto is None else texto
    d = {m[1]: m[2] for m in re.finditer(r"(?ms)^<<<<<<<< \.\.\./uvn-(\w+)\.baf\n(.*?)^>>>>>>>>\n", t)}
    if falta := (AREAS.keys() | CRIATURAS.keys()) - d.keys():
        raise Fora(f"itens_do_norte.tph sem {sorted(falta)}")
    return d


def quantos(baf):
    return len(re.findall(r"(?m)^IF\b", baf))


def marcas(baf):
    return len(re.findall(r'(?m)^\s*!?Global(?:[GL]T)?\("UVJ\d{3}","GLOBAL",98\)', baf))


def parte5(texto=None):
    """a parte 5 do virtude.tph: a conta no roteiro das campanhas"""
    t = (LIB / "virtude.tph").read_text("utf-8") if texto is None else texto
    m = re.findall(r"(?ms)^// 5\. .*?(?=^// 5b\. )", t)
    if len(m) != 1 or "EXTEND_TOP" not in m[0] or "UVVIRTE" not in m[0]:
        raise Fora("virtude.tph: nao achei a parte 5 inteira")
    return m[0]


def queda(texto=None):
    t = (LIB / "virtude.tph").read_text("utf-8") if texto is None else texto
    m = re.findall(r"\{'Queda do Paladino e do Mateiro'[^\r\n]*'Queda do Titulo', 1\},", t)
    if len(m) != 1 or "~" in m[0] or "%" in m[0]:
        raise Fora("virtude.tph: a linha da queda do titulo mudou de forma")
    return m[0]


def ver_area(nome, b, velho, baf, tudo=False):
    """True = velha; False = de agora"""
    r = [x for x in blocos(b, nome) if not DEPOIS.search(x)]
    nossos = [i for i, x in enumerate(r) if NORTE.search(x)]
    n = len(r) if tudo else len(nossos)
    if not tudo and nossos != list(range(n)):
        raise Fora(f"{nome}: os blocos do Norte nao estao juntos no alto")
    marcado, novo = sum(len(MARCA_98.findall(x)) for x in r), quantos(baf)
    if marcado not in (0, marcas(baf)):
        raise Fora(f"{nome}: {marcado} perguntas pela marca 98; sao 0 no velho e {marcas(baf)} no de agora")
    if n != (novo if marcado else velho):
        raise Fora(f"{nome}: {n} blocos do Norte; antes eram {velho}, agora sao {novo}")
    return not marcado


def ver_virtude(nome, b):
    r = blocos(b, nome)
    so = [i for i, x in enumerate(r) if SO_DA_CONTA.search(x)]
    if not so:
        raise Fora(f"{nome}: sem a conta de virtude")
    meio, novo = r[so[0]:so[-1] + 1], any(b'"GLOBALUVVIRTE"' in x for x in r)
    if not all(CONTA.search(x) for x in meio) or len(meio) != VIRTUDE[novo]:
        raise Fora(f"{nome}: {len(meio)} blocos da virtude entre o primeiro e o ultimo, esperava {VIRTUDE[novo]} juntos")
    return not novo


def achados(jogo):
    """[(o que esta velho, a linha da lista que conserta)]"""
    ov = {p.name.lower(): p for p in (Path(jogo) / "override").iterdir()}
    log = (Path(jogo) / "WeiDU.log").read_text("latin-1")
    tem = lambda n: re.search(rf"(?mi)^~univo_eet/univo_eet\.tp2~ #\d+ #{n}\b", log)  # noqa: E731
    def ler(n):  # noqa: E306
        if n not in ov:
            raise Fora(f"falta {n}")
        return ov[n].read_bytes()
    r, fonte = [], norte()
    if tem(1970):
        for n, velho in (AREAS | CRIATURAS).items():
            if ver_area(n, ler(n + ".bcs"), velho, fonte[n], n in CRIATURAS):
                r.append((f"{n}.bcs: o comprado do Norte nao sai das lojas (P289)", f"LAF uv_cima_area INT_VAR velho = {velho} tudo = {int(n in CRIATURAS)} STR_VAR area = ~{n}~ END"))
    menu = ler("ui.menu").decode("utf-8", "replace") if tem(1760) or tem(2200) else ""
    if tem(2200):
        v = [n for n in CAMPANHAS if ver_virtude(n, ler(n + ".bcs"))]
        if v:
            r.append((f"{', '.join(v)}: a conta de virtude de antes do P401", "LAM uv_cima_virtude"))
        if "ui2Todas = {" in menu:
            n = re.findall(r"'Queda do Titulo', [01]\},", menu)
            if len(n) != 1:
                raise Fora(f"ui.menu: {len(n)} linhas da queda do titulo")
            if queda() not in menu:
                r.append(("ui.menu: a opcao da queda do titulo diz o que era antes", "LAM uv_cima_queda"))
    if tem(1760) and "UV_LIVRO_ESCURO" not in menu:
        r.append(("ui.menu: sem a janela do livro para a interface classica", "LAM uv_cima_janela"))
    for lua, de in LUAS.items():
        if tem(1760 if de == "livros.lua" else 2200) and ler(lua) != (LIB / de).read_bytes():
            r.append((f"{lua}: nao e a {de} de agora", f"COPY ~univo_eet/lib/{de}~ ~override/{lua}~"))
    return r


def montar(jogo, pasta):
    lista = achados(jogo)
    pasta.mkdir(parents=True, exist_ok=True)
    for n, t in norte().items():
        if n in AREAS or n in CRIATURAS:
            (pasta / f"{n}.baf").write_text(t, "utf-8")
    (pasta / "virtude_parte5.tph").write_text(parte5(), "utf-8")
    (pasta / "queda.tph").write_text(f"OUTER_SPRINT uv_queda ~{queda()}~\n", "utf-8")
    (pasta / "lista.tph").write_text("// gerado por ferramentas/por_cima.py montar: nao editar\n" + "".join(x + "\n" for _, x in lista), "utf-8")
    return lista


def main(argv=None):
    a = sys.argv[1:] if argv is None else argv
    faz = len(a) == 3 and a[0] == "montar"
    if len(a) != 1 and not faz:
        print(__doc__)
        return 2
    try:
        r = montar(Path(a[1]), Path(a[2])) if faz else achados(Path(a[0]))
    except (Fora, OSError) as e:
        print(f"FORA DO ESPERADO: {e}")
        return 2
    print(*(x for x, _ in r), f"{len(r)} coisa(s) de antes do conserto", sep="\n")
    return 0 if faz else int(bool(r))


if __name__ == "__main__":
    sys.exit(main())
