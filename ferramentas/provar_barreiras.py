#!/usr/bin/env python3
"""provar_barreiras.py - P336, componente 2290, em partida: as magias que so protegem de fogo e frio, sozinhas, em pares nas duas ordens e em trios, contra fogo e frio, comuns e magicos.

Cada bicho leva 100 de dano de um tipo, com 150 de 400 de vida; a perda e lida no save, e tambem quais subfeiticos ficaram ativos. As magias e os subfeiticos sao os instalados, na forma do nivel 20 (o motor aplica a do nivel 1, que venceria no meio).
O que se espera sai do conferidor, que simula as travas dos arquivos: a partida diz se o MOTOR obedece a elas (321 e 206 valendo para subfeitico lancado pelo 146).
Resistir lancada depois que uma Barreira de 6 segundos ("curta") acaba tem de valer 50.
"real": o protagonista, no nivel 12, lanca a Barreira pela acao de conjurar; os subfeiticos tem de vencer junto com a mae.
Controles: sem magia nenhuma (perde 100); a Barreira de antes do conserto ("velha"), que deixa o fogo magico passar inteiro e com a Resistir faz o fogo curar.
"medida" = so mostra o numero, sem julgar: a Barreira com o anel e a pocao mais fortes, que o componente nao trata.
"elem", a segunda partida: a Protecao contra os Elementos sozinha e com cada uma, nas duas ordens, nos cinco danos (com o raio): a que ja corria fica inteira, e a parte barrada da nova nao comeca quando a antiga acaba (EET, 30/12/2026).
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_barreiras.py COPIA DESTINO [--so bar|elem] [--arquivos PASTA] [--so-comparar]     ~2 min cada partida; COPIA ja com o 2290
  --arquivos PASTA: COPIA sem o 2290 novo: as magias e os subfeiticos vem da PASTA, e entram so durante a prova
Saida 0 = tudo como a regra; 1 = algo diferente; 2 = falta prova.
"""
import argparse
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import conferir_magias_que_valem as c  # noqa: E402
import provar_resistencias as q  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

E, NIVEL, RESISTIR, REAL, X = q.E, 20, c.RESISTIR, 12, c.ELEMENTOS
TIPOS = {"fogo": 30, "frio": 28, "fogo magico": 84, "frio magico": 85, "acido": 27, "eletricidade": 29}
VELHA = {"uvbvel1": (20, (30, 28)), "uvbvel2": (75, (27, 28, 29, 30))}  # como eram: sem o magico e sem trava
CURTA = {"uvbcur1": "sppr749", "uvbcur2": "spwi731"}  # a forma do nivel 1: 6 segundos
ANEL, POCAO = "ring27", "potn02"
FOGO, FRIO, B, M = ("sppr306", "spwi319"), "spwi320", "sppr749", "sppr223"
BARDO = ("uvba05bn", "uvba05dg")  # copias do segredo magico: Resistir e a Protecao do sacerdote
duas = lambda *ps: tuple(o for a, b in ps for o in ((a, b), (b, a)))  # noqa: E731
JUNTAS = ((), (M,), (B,), ("spwi731",), (RESISTIR,), ("sppr749", "spwi731"), ("uvbvel1",), ("uvbvel2",))
SO_FOGO_E_FRIO = (("spwi232",), *((x,) for x in (*FOGO, FRIO)), *duas((RESISTIR, M), (RESISTIR, B), (RESISTIR, "spwi731"), (M, B), ("spwi232", M), ("spwi731", B), FOGO,
                  *((p, x) for p in (*FOGO, FRIO) for x in (B, M, RESISTIR))), (RESISTIR, M, "spwi319"), ("spwi319", B, M), (B, "spwi319", FRIO), ("sppr306", B, "spwi319"),
                  (RESISTIR, "uvbvel2"), *((x, "", RESISTIR) for x in CURTA), *((RESISTIR, x, "") for x in CURTA), ("spwi319", "uvbcur1", ""),
                  *duas(*((x, B) for x in BARDO)), ("uvba05dg", "spwi319"))  # "" = espera a curta acabar
ELEM = ((X,), *duas(*((X, m) for m in (*c.FORTE, RESISTIR, *c.MENOR, *FOGO, FRIO))), (X, B, "sppr306"), (B, X, "spwi319"), (RESISTIR, X, M), ("uvbcur1", X, ""), (X, "uvbcur1", ""), ("uvbcur2", X, ""))
MEDIDAS = (("uvbpoc", B), (B, "uvbpoc"), (ANEL, B), (ANEL, "spwi319"))


def do_nivel(d, nivel=NIVEL):
    """a magia so com a forma desse nivel"""
    b, o = bytearray(d), struct.unpack_from("<I", d, 0x64)[0]
    k = [struct.unpack_from("<H", d, o + 40 * h + 0x10)[0] for h in range(struct.unpack_from("<H", d, 0x68)[0])]
    h = max(i for i, n in enumerate(k) if n <= nivel)
    b[o:o + 40] = d[o + 40 * h:o + 40 * h + 40]
    struct.pack_into("<H", b, o + 0x10, 1)
    struct.pack_into("<H", b, 0x68, 1)
    return bytes(b)


def outro_nome(d, letra):
    """a magia que lanca as copias dos subfeiticos: uvref30 vira uv<letra>ef30 (tambem nas travas)"""
    b, f = bytearray(d), struct.unpack_from("<I", d, 0x6A)[0]
    for z in range(f, len(b), 48):
        if c.parte(b[z:z + 48]):
            b[z + 22] = ord(letra)
    return bytes(b)


def abertas(arq):
    """{magia: o que ela faz}, pelos arquivos da prova"""
    ler = lambda n: arq.get(f"{n}.spl", b"")  # noqa: E731
    return {n[:-4]: c.abrir(ler, n[:-4], NIVEL) for n in arq if n.endswith(".spl") and not n.startswith("uvbdan")}


def no_fim(magias, juntas):
    """as partes de fogo e frio vivas depois de tudo: {(mae, recurso): {opcode: valor}}"""
    e = {}
    for m in juntas:
        if m == "":
            e = {k: v for k, v in e.items() if k[0] not in CURTA}
        elif m != ANEL:
            e = c.lancar(e, m, magias[m])
    return {k: v for k, (v, _) in e.items() if v}


def espera(tipo, juntas, magias):
    """a resistencia pela regra; acido so a Barreira Elemental da, e elas trocam"""
    if TIPOS[tipo] == 27:
        fica = {*juntas} - ({*CURTA} if "" in juntas else set())
        return 75 if fica & {*c.FORTE, "uvbvel2"} else 0
    return min(q.TETO, sum(v.get(TIPOS[tipo], 0) for v in no_fim(magias, juntas).values()))


def da_pocao(d):
    """os efeitos de resistencia de quem bebe"""
    o, f = struct.unpack_from("<I", d, 0x64)[0], struct.unpack_from("<I", d, 0x6A)[0]
    n, i = struct.unpack_from("<HH", d, o + 0x1E)
    es = [d[f + 48 * e:f + 48 * e + 48] for e in range(i, i + n)]
    return [(c.op(e), *struct.unpack_from("<ii", e, 4), e[12], struct.unpack_from("<I", e, 14)[0], 0) for e in es if c.op(e) in (28, 30, 84, 85)]


class Avulsos(Leitor):
    """o jogo com os arquivos de uma pasta por cima"""
    def __init__(self, copia, pasta=None):
        super().__init__(copia)
        self.pasta = {x.name.lower(): x.read_bytes() for x in pasta.iterdir()} if pasta else {}

    def ler(self, n, ext):
        return self.pasta.get(f"{n}.{ext}".lower()) or super().ler(n, ext)


def montar(l, molde):
    ler = lambda n: l.ler(n, "spl")  # noqa: E731
    partes = sorted({c.res(e) for m in c.VALE for es in c.niveis(ler(m)) for e in es if c.parte(e)})
    arq = {f"{m}.spl": do_nivel(ler(m)) for m in (*c.VALE, *BARDO, *partes)}
    arq |= {f"{x}.spl": do_nivel(outro_nome(ler(m), "c"), 1) for x, m in CURTA.items()} | {f"uvc{r[3:]}.spl": do_nivel(ler(r), 1) for r in partes}
    arq |= {f"{x}.spl": q.magia([(o, v, 0, 0, 120, 0) for o in ops]) for x, (v, ops) in VELHA.items()}
    arq["uvbpoc.spl"] = q.magia(da_pocao(l.ler(POCAO, "itm")))
    magias = abertas(arq)
    real = bytearray(outro_nome(ler(B), "z"))  # com todos os niveis, como o jogador lanca
    struct.pack_into("<H", real, 0x1C, 4)
    arq |= {"uvbreal.spl": bytes(real)} | {f"uvz{r[3:]}.spl": ler(r) for r in partes}
    gente = {"bar": [], "elem": []}
    for i, tipo in enumerate(TIPOS):
        arq[f"uvbdan{i}.spl"] = q.magia([(12, q.GOLPE, q.DANO[tipo][1] << 16, 1, 0, 0)])
        for caso, j in [("bar", j) for j in JUNTAS + (SO_FOGO_E_FRIO + MEDIDAS if TIPOS[tipo] in c.KINDS[:4] else ())] + [("elem", j) for j in ((), *ELEM)]:
            nome = f"uv{caso[0]}{len(gente[caso]):03}"
            arq[nome + ".cre"] = q.bicho(molde, nome, item=(ANEL, 4) if ANEL in j else None)
            gente[caso].append((nome, tipo, j, f"uvbdan{i}", None if j in MEDIDAS else espera(tipo, j, magias), {r for _, r in no_fim(magias, j)}))
    arq["uvbreal.cre"] = q.bicho(molde, "uvbreal")
    return arq, gente


def fases(gente):
    junto = lambda xs, ms: [(ms, " ".join(xs[i:i + 12])) for i in range(0, len(xs), 12)]  # noqa: E731
    out = [(800, "uvLog('comeca')")] + junto([E(f'ActionOverride(Player1,CreateCreature("{g[0]}",[{900 + 40 * (i % 14)}.{520 + 40 * (i // 14)}],0))') for i, g in enumerate(gente)], 250)
    out += [(300, E('ActionOverride(Player1,CreateCreature("uvbreal",[900.460],0))')), (2500, "uvLog('criados')"), (200, E('ActionOverride(Player1,ForceSpellRES("uvbreal","uvbreal"))'))]
    for k in range(3):
        if k == 2:
            out += [(9000, "uvLog('a curta acabou')")]
        out += junto([E(f'ActionOverride("{g[0]}",ApplySpellRES("{g[2][k]}",Myself))') for g in gente if len(g[2]) > k and g[2][k] not in ("", ANEL)], 250) + [(2500, f"uvLog('volta {k}')")]
    salva = (3000, E("SaveGame(1)"))
    out += [(500, "uvLog('protegidos')"), salva] + junto([E(f'ActionOverride("{g[0]}",ApplySpellRES("{g[3]}",Myself))') for g in gente], 150)
    return out + [(3500, "uvLog('lancado')"), salva, (800, "uvLog('salvo.')"), (400, "uvLog('fim')")]


def ativas(f):
    """os recursos de quem ha efeito de resistencia a fogo ou frio na ficha"""
    o, n = struct.unpack_from("<II", f, 0x2C4)
    return {q.v.c.txt(f[z + 0x8C:z + 0x94]).lower() for z in range(o, o + 264 * n, 264) if struct.unpack_from("<I", f, z + 8)[0] in c.KINDS}


def julgar(g, antes, depois):
    nome, tipo, juntas, _, conta, quer = g
    diz = f"{tipo} [{' + '.join(x or 'acaba' for x in juntas) or 'nada'}]"
    if nome not in antes or nome not in depois:
        return None, f"{diz}: nao estava nos dois saves"
    ha = ativas(depois[nome])
    perda = struct.unpack_from("<h", antes[nome], 0x24)[0] - struct.unpack_from("<h", depois[nome], 0x24)[0]
    if conta is None:
        return "medida", f"{diz}: perdeu {perda}" + (f" (curou {-perda})" if perda < 0 else "") + f"; ativas: {', '.join(sorted(ha)) or 'nenhuma'}"
    if ha != quer:
        return False, f"{diz}: ativas {sorted(ha)}, e nao {sorted(quer)}; perdeu {perda}"
    return perda == q.GOLPE - q.GOLPE * conta // 100, f"{diz}: perdeu {perda}; a regra ({conta}%) da {q.GOLPE - q.GOLPE * conta // 100}"


def julgar_real(antes, agora):
    """a Barreira conjurada: cada subfeitico vence no mesmo instante que o icone da mae, e o que falta passa dos prazos dos niveis de baixo; agora = segundos do save"""
    if "uvbreal" not in antes:
        return None, "conjurada: o alvo nao estava no save"
    f = antes["uvbreal"]
    o, n = struct.unpack_from("<II", f, 0x2C4)
    fim = {}
    for z in range(o, o + 264 * n, 264):
        r, (k,) = q.v.c.txt(f[z + 0x8C:z + 0x94]).lower(), struct.unpack_from("<I", f, z + 8)
        if r == "uvbreal" and k == 142 or r.startswith("uvz") and k in c.KINDS:
            fim[r] = struct.unpack_from("<I", f, z + 0x20)[0]
    if "uvbreal" not in fim:
        return None, f"conjurada: a mae nao entrou {fim}"
    falta = fim["uvbreal"] / 15 - agora
    return len(fim) == 6 and len(set(fim.values())) == 1 and 6 * REAL - 30 < falta <= 6 * REAL, f"conjurada no nivel {REAL} ({6 * REAL} s): faltavam {falta:.0f} s no save; mae e subfeiticos vencem em {fim}"


def nivel_doze(gam):
    """o protagonista no nivel REAL"""
    b = bytearray(gam)
    cre = struct.unpack_from("<I", b, struct.unpack_from("<I", b, 0x20)[0] + 4)[0]
    b[cre + 0x234] = REAL
    return bytes(b)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so", choices=("bar", "elem"))
    ap.add_argument("--arquivos", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia = a.copia.resolve()
    if not a.copia.name.startswith("_prova") or a.copia.name == "_prova-congelada":
        ap.error("so em copia _prova-*, nunca na congelada")
    l = Avulsos(a.copia, a.arquivos)
    if fs := c.numeros(lambda n: l.ler(n, "spl"), {m: m for m in c.VALE}) if a.arquivos else c.faltas(a.copia):
        print(f"a copia nao tem o 2290: {fs[0]}")
        return 2
    arq, gente = montar(l, q.mm.alvo(q.mm.gm.Leitor(a.copia), "a"))
    casos = [a.so] if a.so else list(gente)
    if not a.so_comparar:
        base, over = a.destino / "base", a.copia / "override"
        shutil.rmtree(base, ignore_errors=True)
        shutil.copytree(q.p.BASE, base)
        gam = q.v.gam_de(base)
        gam.write_bytes(nivel_doze(q.mm.forte(gam.read_bytes())))
        passos = "log:UVREF.protegidos foto:antes log:UVREF.lancado foto:depois log:UVREF.salvo[.] saves:s0,0 log:UVREF.fim"
        for ys in q.p.rodar(a.copia, a.destino, {k: fases(gente[k]) for k in casos}, dict.fromkeys(casos, passos), base=base, juntos=1, postos={over / n: b for n, b in arq.items()}).values():
            print(*(y for y in ys if y.startswith(("ERRO", "nao"))), sep="\n", end="")
    fim = []
    for k in casos:
        ss = q.dos_saves(a.destino / k)
        if len(ss) != 2:
            fim.append((None, f"{k}: {len(ss)} saves de 2"))
            continue
        fim += [julgar(g, *ss) for g in gente[k]] + [julgar_real(ss[0], min(struct.unpack_from("<I", q.v.gam_de(s).read_bytes(), 8)[0] for s in (a.destino / k).glob("s0/000000001-*")))]
    for ok, texto in fim:
        print(f"{'SEM PROVA' if ok is None else 'medida' if ok == 'medida' else 'certo' if ok else 'ERRADO':9} {texto}")
    print(f"{sum(ok is True for ok, _ in fim)} certas, {sum(ok is False for ok, _ in fim)} erradas, {sum(ok is None for ok, _ in fim)} sem prova")
    return 2 if any(ok is None for ok, _ in fim) else int(any(ok is False for ok, _ in fim))


if __name__ == "__main__":
    sys.exit(main())
