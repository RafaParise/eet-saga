#!/usr/bin/env python3
"""provar_barreiras.py - P336, componente 2290, em partida: a Barreira Elemental e a Menor contra fogo e frio, comuns e magicos, sozinhas, com Resistir ao Fogo/Frio e com a gemea.

Cada bicho leva 100 de dano de um tipo, com 150 de 400 de vida; a perda e lida no save. A magia e a instalada, na forma do nivel 20 (o motor aplica a do nivel 1, que venceria no meio da prova).
A Barreira Elemental tira a Resistir e a barra enquanto dura: as duas ordens, e a Resistir lancada depois que uma Barreira de 6 segundos ("curta") acaba tem de valer 50.
Controles: sem magia nenhuma (perde 100); a Barreira SEM o conserto ("velha": 84, 85 e as travas tirados do arquivo), que deixa o fogo magico passar inteiro e com a Resistir faz o fogo curar; Resistir e curta, que acaba em nada.
"medida" = so mostra o numero, sem julgar: a Barreira com cada Protecao contra o Fogo ou o Frio, nas duas ordens, e com o anel e a pocao mais fortes.
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_barreiras.py COPIA DESTINO [--so-comparar]     ~2 min; COPIA ja com o 2290
Saida 0 = tudo como a regra; 1 = algo diferente; 2 = falta prova.
"""
import argparse
import re
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import conferir_magias_que_valem as c  # noqa: E402
import provar_resistencias as q  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

E, NIVEL, RESISTIR = q.E, 20, c.COBRE[0]
TIPOS = {"fogo": 1, "frio": 1, "fogo magico": 1, "frio magico": 1, "acido": 0, "eletricidade": 0}  # 1 = a Menor tambem protege
VALE = {**c.BARREIRAS, RESISTIR: 50}
VELHA = {"uvbvel1": "sppr223", "uvbvel2": "sppr749"}
CURTA = {"uvbcur1": "sppr749", "uvbcur2": "spwi731"}  # a forma do nivel 1: 6 segundos
PROTECOES, ANEL, POCAO = ("sppr306", "spwi319", "spwi320"), "ring27", "potn02"
JUNTAS = ((), ("sppr223",), ("spwi232",), ("sppr749",), ("spwi731",), (RESISTIR,), (RESISTIR, "sppr223"), ("spwi232", RESISTIR), (RESISTIR, "sppr749"),
          ("sppr223", "spwi232"), ("spwi232", "sppr223"), ("sppr749", "spwi731"), ("spwi731", "sppr749"), ("uvbvel1",), ("uvbvel2",))
SO_FOGO_E_FRIO = ((RESISTIR, "spwi731"), ("sppr749", RESISTIR), ("spwi731", RESISTIR), (RESISTIR, "uvbvel2"),
                  *((x, "", RESISTIR) for x in CURTA), *((RESISTIR, x, "") for x in CURTA))  # "" = espera a curta acabar
MEDIDAS = (*(j for x in PROTECOES for j in ((x, "sppr749"), ("sppr749", x))), ("uvbpoc", "sppr749"), ("sppr749", "uvbpoc"), (ANEL, "sppr749"))


def do_nivel(d, nivel=NIVEL):
    """a magia com a forma desse nivel no lugar da primeira"""
    b, o = bytearray(d), struct.unpack_from("<I", d, 0x64)[0]
    k = [struct.unpack_from("<H", d, o + 40 * h + 0x10)[0] for h in range(struct.unpack_from("<H", d, 0x68)[0])]
    h = max(i for i, n in enumerate(k) if n <= nivel)
    b[o:o + 40] = d[o + 40 * h:o + 40 * h + 40]
    struct.pack_into("<H", b, o + 0x10, 1)
    return bytes(b)


def sem_conserto(d, gemea):
    """84, 85 e as travas da gemea e da Resistir viram o 321 de uma magia que nao existe: nao fazem nada"""
    b, (o, n, f) = bytearray(d), struct.unpack_from("<IHI", d, 0x64)
    for z in range(f, len(b), 48):
        if c.op(b[z:z + 2]) in (84, 85, 206) or c.tiradas([bytes(b[z:z + 48])]) in ([gemea], [RESISTIR]):
            struct.pack_into("<H", b, z, 321)
            b[z + 20:z + 28] = b"uvnada\0\0"
    return bytes(b)


def vivas(juntas):
    """as que ficam no fim: a gemea lancada depois tira a de antes; a Barreira Elemental tira a Resistir e a barra; a curta acaba no "" """
    out = []
    for m in juntas:
        nome = CURTA.get(m, m)
        if not m:
            out = [x for x in out if x not in CURTA]
        elif not (m == RESISTIR and any(CURTA.get(x, x) in c.FORTE for x in out)):
            sai = {nome, c.GEMEA.get(nome), *(c.COBRE if nome in c.FORTE else ())}
            out = [x for x in out if CURTA.get(x, x) not in sai] + [m]
    return out


def espera(tipo, juntas):
    """a resistencia pela regra: soma o que esta vivo; a velha nao cobre o magico"""
    tot = 0
    for m in vivas(juntas):
        nome = VELHA.get(m, m)
        cobre = TIPOS[tipo] or VALE[nome] == 75
        tot += VALE[nome] * (cobre and not (m in VELHA and "magico" in tipo))
    return min(q.TETO, tot)


def da_pocao(d):
    """os efeitos de resistencia de quem bebe"""
    o, f = struct.unpack_from("<I", d, 0x64)[0], struct.unpack_from("<I", d, 0x6A)[0]
    n, i = struct.unpack_from("<HH", d, o + 0x1E)
    es = [d[f + 48 * e:f + 48 * e + 48] for e in range(i, i + n)]
    return [(c.op(e), *struct.unpack_from("<ii", e, 4), e[12], struct.unpack_from("<I", e, 14)[0], 0) for e in es if c.op(e) in (28, 30, 84, 85)]


def montar(l, molde):
    arq = {f"{m}.spl": do_nivel(l.ler(m, "spl")) for m in (*VALE, *PROTECOES)}
    arq |= {f"{x}.spl": l.ler(m, "spl") for x, m in CURTA.items()} | {"uvbpoc.spl": q.magia(da_pocao(l.ler(POCAO, "itm")))}
    arq |= {f"{v}.spl": do_nivel(sem_conserto(l.ler(m, "spl"), c.GEMEA[m])) for v, m in VELHA.items()}
    gente = []
    for i, tipo in enumerate(TIPOS):
        arq[f"uvbdan{i}.spl"] = q.magia([(12, q.GOLPE, q.DANO[tipo][1] << 16, 1, 0, 0)])
        for j in JUNTAS + (SO_FOGO_E_FRIO + MEDIDAS if TIPOS[tipo] else ()):
            nome = f"uvb{len(gente):03}"
            arq[nome + ".cre"] = q.bicho(molde, nome, item=(ANEL, 4) if ANEL in j else None)
            gente.append((nome, tipo, j, f"uvbdan{i}", None if j in MEDIDAS else espera(tipo, j)))
    return arq, gente


def fases(gente):
    junto = lambda xs, ms: [(ms, " ".join(xs[i:i + 12])) for i in range(0, len(xs), 12)]  # noqa: E731
    out = [(800, "uvLog('comeca')")] + junto([E(f'ActionOverride(Player1,CreateCreature("{g[0]}",[{900 + 40 * (i % 14)}.{520 + 40 * (i // 14)}],0))') for i, g in enumerate(gente)], 250)
    out += [(2500, "uvLog('criados')")]
    for k in range(3):
        if k == 2:
            out += [(9000, "uvLog('a curta acabou')")]
        out += junto([E(f'ActionOverride("{g[0]}",ApplySpellRES("{g[2][k]}",Myself))') for g in gente if len(g[2]) > k and g[2][k] not in ("", ANEL)], 250) + [(2500, f"uvLog('volta {k}')")]
    salva = (3000, E("SaveGame(1)"))
    out += [(500, "uvLog('protegidos')"), salva] + junto([E(f'ActionOverride("{g[0]}",ApplySpellRES("{g[3]}",Myself))') for g in gente], 150)
    return out + [(3500, "uvLog('lancado')"), salva, (800, "uvLog('salvo.')"), (400, "uvLog('fim')")]


def julgar(g, antes, depois):
    nome, tipo, juntas, _, conta = g
    diz = f"{tipo} [{' + '.join(juntas) or 'nada'}]"
    if nome not in antes or nome not in depois:
        return None, f"{diz}: nao estava nos dois saves"
    ha = {m for m in juntas if m not in ("", ANEL) and q.protecao(depois[nome], m.upper())}
    perda = struct.unpack_from("<h", antes[nome], 0x24)[0] - struct.unpack_from("<h", depois[nome], 0x24)[0]
    if conta is None:
        return "medida", f"{diz}: perdeu {perda}" + (f" (curou {-perda})" if perda < 0 else "") + f"; ativas: {', '.join(sorted(ha)) or 'nenhuma'}"
    if ha != set(vivas(juntas)):
        return False, f"{diz}: ativas {sorted(ha)}, e nao {sorted(vivas(juntas))}; perdeu {perda}"
    return perda == q.GOLPE - q.GOLPE * conta // 100, f"{diz}: perdeu {perda}; a regra ({conta}%) da {q.GOLPE - q.GOLPE * conta // 100}"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia = a.copia.resolve()
    if not a.copia.name.startswith("_prova") or a.copia.name == "_prova-congelada":
        ap.error("so em copia _prova-*, nunca na congelada")
    l = Leitor(a.copia)
    if fs := c.faltas(a.copia):
        print(f"a copia nao tem o 2290: {fs[0]}")
        return 2
    arq, gente = montar(l, q.mm.alvo(q.mm.gm.Leitor(a.copia), "a"))
    if not a.so_comparar:
        base, over = a.destino / "base", a.copia / "override"
        shutil.rmtree(base, ignore_errors=True)
        shutil.copytree(q.p.BASE, base)
        gam = q.v.gam_de(base)
        gam.write_bytes(q.mm.forte(gam.read_bytes()))
        ha = {x.name.lower(): x.name for x in over.iterdir()}  # SPPR223.SPL: gravar sppr223.spl ao lado deixa o jogo com o velho (29/12)
        arq = {ha.get(n, n): b for n, b in arq.items()}
        era = {n: (over / n).read_bytes() if n in ha.values() else None for n in arq}
        if ruim := [n for n, b in era.items() if b is not None and re.match("uvb", n)]:
            sys.exit(f"outra prova esta usando esta copia: {ruim[:3]}")
        try:
            for n, b in arq.items():
                (over / n).write_bytes(b)
            for y in q.p.rodar(a.copia, a.destino, {"bar": fases(gente)}, {"bar": "log:UVREF.protegidos foto:antes log:UVREF.lancado foto:depois log:UVREF.salvo[.] saves:s0,0 log:UVREF.fim"}, base=base, juntos=1)["bar"]:
                if y.startswith(("ERRO", "nao")):
                    print(y)
        finally:
            for n, b in era.items():
                (over / n).unlink(missing_ok=True) if b is None else (over / n).write_bytes(b)
    ss = q.dos_saves(a.destino / "bar")
    if len(ss) != 2:
        print(f"SEM PROVA: {len(ss)} saves de 2")
        return 2
    fim = [julgar(g, *ss) for g in gente]
    for ok, texto in fim:
        print(f"{'SEM PROVA' if ok is None else 'medida' if ok == 'medida' else 'certo' if ok else 'ERRADO':9} {texto}")
    print(f"{sum(ok is True for ok, _ in fim)} certas, {sum(ok is False for ok, _ in fim)} erradas, {sum(ok is None for ok, _ in fim)} sem prova")
    return 2 if any(ok is None for ok, _ in fim) else int(any(ok is False for ok, _ in fim))


if __name__ == "__main__":
    sys.exit(main())
