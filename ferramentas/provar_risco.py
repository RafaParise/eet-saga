#!/usr/bin/env python3
"""provar_risco.py - P138, numa COPIA: as magias de risco do jogador lancadas de verdade, com o save conferido (pc-linux, 25/12/2026).

  chamaN   toda magia que chama criatura (efeitos 67, 127 e 331, tambem os de dentro de efeito externo e de magia encadeada): quem veio esta nos dados dela,
           do lado certo, com o prazo dos dados, e some depois dele
  copiaN   Enganar, Projetar Imagem, Simulacro e Gemeo das Sombras (efeito 236): o clone aparece, some, e a ficha de quem lancou volta igual
A lista sai do programa (--listar). Ficam de fora, com o motivo: as que o provar_magias_novas.py ja prova, o familiar e as que abrem conversa.
Lanca um clerigo/mago 20/20. Um caso por vez: sao partidas de ~2 min.
Uso: python3 provar_risco.py COPIA DESTINO --base SAVE --equipe SAVE [--casos chama0,copia0] [--so-comparar] [--listar] [--so UVBG05,UVPH04] [--por-cima PASTA] [--juntos 1]
Saida 0 = tudo certo; 1 = algo diferente; 2 = falta prova.
"""
import argparse
import collections
import shutil
import struct
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
EET = AQUI if (AQUI / "prova_rapida.py").exists() else Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"
sys.path.insert(0, str(EET))
import auditar_feiticos as af  # noqa: E402
import auditar_progressao as a  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_criaturas_iwd as pi  # noqa: E402
import provar_magias_novas as mm  # noqa: E402
import provar_volta as v  # noqa: E402
import saves_rapidos as sr  # noqa: E402

E, NIVEL, LANCA = p.r.eval_, mm.NIVEL, mm.LANCA
EFF, TDA = 0x3F8, 0x3F4
af.K.EXT.setdefault(0x3EF, "bcs")
POR_PARTIDA, POR_LOTE = 7, 4  # o jogo guarda so 4 saves rapidos
FORA = {"SPCL342": "familiar: provar_familiar.py", "SPWI123": "familiar: provar_familiar.py", "SPWI722": "abre conversa: caso proprio", "SPWI919": "abre conversa: caso proprio",
        "IDWI517": "abre conversa: caso proprio"}
BRAVAS = ("SPPR703", "SPWI905", "SPWI707", "SPWI807", "SPWI614", "SPWI502", "SPWI709", "SPWI810", "SPPR705", "SPPR720", "SPPR722", "SPWI911", "SPWI404")
BEM_LONGE = "1600.560"  # 25/12: lancadas perto, as nuvens mataram o protagonista (nivel 1) da prova, e com ele morto o jogo nao salva
SE_MORREU = (3, 103)  # efeito 326 com a linha 103 do SPLPROT (GENERAL = n) e n = 3, DEAD: so age em quem ja morreu
XP = ("MONSUM01", "MONSUM02", "MONSUM03", "ANISUM01", "ANISUM02")  # tabela do efeito 127 quando ele nao diz o nome
FIM_DOS_DADOS = 9000  # AdvanceTime: mais de um dia de jogo
TEXTO = lambda b: b.split(b"\0")[0].decode("latin1").upper()  # noqa: E731


def forma(b, nivel):
    """habilidade da magia naquele nivel: (posicao, alvo, tempo de conjuracao)"""
    o, n = struct.unpack_from("<IH", b, 0x64)
    h = max((o + 40 * i for i in range(n) if struct.unpack_from("<H", b, o + 40 * i + 0x10)[0] <= nivel), key=lambda z: struct.unpack_from("<H", b, z + 0x10)[0], default=o)
    return h, b[h + 0xC], struct.unpack_from("<H", b, h + 0x12)[0]


def efeitos(b, nivel):
    """[(op, p1, p2, modo, prazo, recurso)] da forma daquele nivel, com os globais"""
    h, *_ = forma(b, nivel)
    o, = struct.unpack_from("<I", b, 0x6A)
    n, j = struct.unpack_from("<HH", b, h + 0x1E)
    jg, ng = struct.unpack_from("<HH", b, 0x6E)
    for z in [*range(o + 48 * j, o + 48 * (j + n), 48), *range(o + 48 * jg, o + 48 * (jg + ng), 48)]:
        yield struct.unpack_from("<H", b, z)[0], *struct.unpack_from("<iI", b, z + 4), b[z + 0xC], struct.unpack_from("<I", b, z + 0xE)[0], TEXTO(b[z + 0x14:z + 0x1C])


def coluna(x, tabela):
    """as criaturas de uma tabela de invocacao: a 2a palavra de cada linha numerada"""
    return {w[0].upper() for _, w in x.tab(tabela).lin if w} if x.tem(tabela, TDA) else set()


def chama(x, n, nivel=NIVEL, visto=None, com_morto=True):
    """{criatura: {prazos}} que a magia pode trazer; prazo 0 = para sempre. com_morto=False: sem o que so vem de vitima morta"""
    visto, out = visto if visto is not None else set(), collections.defaultdict(set)
    if n in visto or not x.tem(n, a.SPL):
        return out
    visto.add(n)

    def um(op, p1, p2, modo, prazo, rec):
        fica = prazo if modo in (0, 3, 4, 10) else 0
        if op == 67:
            out[rec].add(fica)
        elif op == 127:
            for c in coluna(x, rec or XP[p2] if p2 < len(XP) or rec else ""):
                out[c].add(fica)
        elif op == 331:
            for c in coluna(x, rec or x.tab("SMTABLES").lin[p2][1][0].upper()):
                out[c].add(fica)
        elif op == 177 and x.tem(rec, EFF):
            b = x.k.pega(rec, EFF)
            um(struct.unpack_from("<I", b, 0x10)[0], *struct.unpack_from("<iI", b, 0x1C), modo, prazo, TEXTO(b[0x30:0x38]))
        elif op in (146, 148, 326) and rec and (com_morto or op != 326 or (p1, p2) != SE_MORREU):
            for c, z in chama(x, rec, nivel, visto, com_morto).items():
                out[c] |= z
    for e in efeitos(x.k.pega(n, a.SPL), nivel):
        um(*e)
    return out


def chance(x, n):
    """de cada 100 lancamentos, em quantos os dados mandam vir alguem (efeitos da propria magia que levam a criatura)"""
    b = x.k.pega(n, a.SPL)
    h, *_ = forma(b, NIVEL)
    o, = struct.unpack_from("<I", b, 0x6A)
    q, j = struct.unpack_from("<HH", b, h + 0x1E)
    vale = set()
    for z in range(o + 48 * j, o + 48 * (j + q), 48):
        op, rec = struct.unpack_from("<H", b, z)[0], TEXTO(b[z + 0x14:z + 0x1C])
        leva = op in (67, 127, 331) or op == 177 and x.tem(rec, EFF) and struct.unpack_from("<I", x.k.pega(rec, EFF), 0x10)[0] in (67, 127, 331) or op in (146, 148, 326) and chama(x, rec)
        if leva:
            vale |= set(range(b[z + 0x13], b[z + 0x12] + 1))
    return min(100, len(vale))


def copia_imagem(x, n):
    return any(e[0] == 236 for e in efeitos(x.k.pega(n, a.SPL), NIVEL))


def das_escolhas(x, ns):
    """as magias que um poder oferece numa janela de escolha (efeito 214): o jogador lanca a da lista, e a prova nao as via (Companheiro animal, 31/12)"""
    tabs = {e[5] for n in ns if x.tem(n, a.SPL) for e in efeitos(x.k.pega(n, a.SPL), NIVEL) if e[0] == 214 and x.tem(e[5], TDA)}
    return {c.upper() for t in tabs for _, w in x.tab(t).lin for c in w if x.tem(c.upper(), a.SPL)}


def casos(x):
    """({caso: [magia]}, {magia: motivo de ficar fora})"""
    fora, bichos, copias = {}, [], []
    dele = x.do_jogador()
    for n in sorted(dele | das_escolhas(x, dele)):
        if not x.tem(n, a.SPL):
            continue
        quem = chama(x, n)
        if copia_imagem(x, n):
            copias.append(n)
        elif quem and n in FORA:
            fora[n] = FORA[n]
        elif quem and not chama(x, n, com_morto=False):  # Devorador de Almas, em cada jogo com o seu nome de arquivo (01/01/2027: a lista so tinha um)
            fora[n] = "so traz alguem se a vitima morrer: univo-core/entregas-eet/provar_sequencia.py --casos almas"
        elif quem and all(c.startswith("UVM") for c in quem) and not n.startswith("UVMA"):  # UVMA e poder do kit de Mask: a Duplicata ficava fora das duas provas
            fora[n] = "provar_magias_novas.py"
        elif quem:
            bichos.append(n)
    # hostis e as que mexem em quem esta perto por ultimo: nao atrapalham a conta das outras
    bichos.sort(key=lambda n: (n in BRAVAS, n))
    out = {f"chama{i}": z for i, z in enumerate(mm.partes(bichos, POR_PARTIDA))} | {f"copia{i}": z for i, z in enumerate(mm.partes(copias, POR_PARTIDA))}
    return out, fora


def lancar(x, n):
    alvo = forma(x.k.pega(n, a.SPL), NIVEL)[1]
    if alvo == 4:
        return E(f'ActionOverride("{LANCA}",ReallyForceSpellPointRES("{n}",[{BEM_LONGE if n in BRAVAS else mm.LONGE}]))')
    return E(f'ActionOverride("{LANCA}",ReallyForceSpellRES("{n}",{"Myself" if alvo in (5, 7) else chr(34) + mm.ALVO + chr(34)}))')


def fases(x, ns):
    """save, (magia, foto, save, passa mais de um dia) para cada uma, e um save no fim, para ver sumir a ultima"""
    out = [(800, "uvLog('comeca')"), (800, "game:SelectAll() game:CenterOnGroupLeader()"), (3500, E("SaveGame(1)"))]
    itens = [*ns, "NADA"]
    for i, n in enumerate(itens):
        if n != "NADA":
            out.append((2000 + 600 * forma(x.k.pega(n, a.SPL), NIVEL)[2], lancar(x, n)))
        out += [(900, f"uvLog('foto {n}.')"), (2500, E("SaveGame(1)"))]
        if i % POR_LOTE == POR_LOTE - 2 or i == len(itens) - 1:
            out.append((1500, f"uvLog('salvo {n}.')"))
        out.append((2500, E(f"AdvanceTime({FIM_DOS_DADOS})")))
    return out + [(500, "uvLog('fim')")]


def passos(ns):
    itens, out = [*ns, "NADA"], ""
    for i, n in enumerate(itens):
        out += f"log:UVREF.foto.{n.replace('#', '.')}[.] foto:{n.replace('#', '_')} "
        if i % POR_LOTE == POR_LOTE - 2 or i == len(itens) - 1:
            out += f"log:UVREF.salvo.{n.replace('#', '.')}[.] saves:s{i},0 "
    return out + "log:UVREF.fim"


def vivos(save):
    """[(recurso sem a 1a letra, que o save troca por *, ficha)] de toda criatura das areas do save"""
    out = []
    for nome, ar in pi.area(next(z for z in Path(save).iterdir() if z.name.lower() == "baldur.sav").read_bytes()).items():
        if nome.endswith(".ARE"):
            o, n = struct.unpack_from("<IH", ar, 0x54)
            for z in range(o, o + 272 * n, 272):
                c, t = struct.unpack_from("<II", ar, z + 0x88)
                out.append((TEXTO(ar[z + 0x80:z + 0x88])[1:], ar[c:c + t]))
    return out


def lidos(pasta):
    """[(relogio, equipe por nome, criaturas)] na ordem do relogio do jogo"""
    out = []
    for s in sr.da_partida(pasta):
        gam = v.gam_de(s).read_bytes()
        out.append((sr.relogio(s), {v.c.txt(f[0x280:0x2A0]): f for _, f in v.criados(gam)}, vivos(s)))
    return out


def some_em(f, agora):
    """segundos ate a criatura ser mandada embora (efeito 68 com prazo na ficha dela); None = nao tem"""
    o, n = struct.unpack_from("<II", f, 0x2C4)
    fim = [struct.unpack_from("<I", f, z + 0x20)[0] / 15 - agora for z in range(o, o + 264 * n, 264) if struct.unpack_from("<I", f, z + 8)[0] == 68]
    return round(min(fim)) if fim else None


def marca(c, f, agora):
    """quem e a criatura: o arquivo e a hora em que ela acaba. So pelo arquivo, o clone de uma magia passava pelo da anterior"""
    s = some_em(f, agora)
    return c, None if s is None else round(agora + s)


def se_apaga(x, c):
    """criatura invisivel do SCS que so avisa os inimigos e se apaga na hora, pelo proprio roteiro (acao 111, DestroySelf, sem esperar relogio)"""
    n = next((n for n in {n for n, t in x.k.r if t == a.CRE} | {n[:-4] for n in x.k.ov if n.endswith(".CRE")} if n[1:] == c and n.startswith("DW#")), None)
    if not n:
        return False
    f = x.k.pega(n, a.CRE)
    b = x.k.pega(TEXTO(f[0x248:0x250]), 0x3EF) if x.tem(TEXTO(f[0x248:0x250]), 0x3EF) else b""
    return b.count(b"\n111OB") == 1 and b.count(b"\nCR") == 4


def novas(antes, depois):
    """criaturas de `depois` (hora, lista) que nao estavam em `antes`, contando repetidas; a hora do fim pode variar 3 s"""
    velhas = [marca(c, f, antes[0]) for c, f in antes[1]]
    out = []
    for c, f in depois[1]:
        m = marca(c, f, depois[0])
        igual = next((z for z in velhas if z[0] == m[0] and (z[1] == m[1] or None not in (z[1], m[1]) and abs(z[1] - m[1]) <= 3)), None)
        if igual:
            velhas.remove(igual)
        else:
            out.append((c, f))
    return out


def conferir(x, destino, caso, ns):
    ss, out = lidos(destino / caso), []
    if len(ss) != len(ns) + 2:
        out.append((caso, "SEM PROVA", f"{len(ss)} saves de {len(ns) + 2}"))
        return out
    for i, n in enumerate(ns):
        (_, eram, _), (agora, _, com), (fim, volta, depois) = ss[0], ss[i + 1], ss[i + 2]
        nome = x.texto(struct.unpack_from("<i", x.k.pega(n, a.SPL), 8)[0])
        veio = novas((ss[i][0], ss[i][2]), (agora, com))
        ficaram = [z for z in veio if z not in novas((fim, depois), (agora, [z]))]  # as que ainda estao no save de mais de um dia depois
        if caso.startswith("copia"):
            mudou = [k for k, (o, t) in {"corpo": (0x28, 4), "vida maxima": (0x26, 2), "estado": (0x20, 4), "niveis": (0x234, 3)}.items() if eram[LANCA][o:o + t] != volta[LANCA][o:o + t]]
            clone = len(veio) == 1 and v.c.txt(veio[0][1][0x280:0x2A0]) == "COPY"
            if i + 1 < len(ns):  # no save seguinte a proxima magia ja mexe em quem lancou; a ficha so se compara no fim
                mudou = []
            out.append((n, "ERRO" if ficaram or mudou else "ok" if clone else "OLHAR",
                        f"{nome}: veio {[(v.c.txt(f[0x280:0x2A0]), f[0x270], some_em(f, agora)) for _, f in veio]}; sobrou {len(ficaram)}; em quem lancou mudou {mudou}"))
            continue
        pode = {c[1:]: z for c, z in chama(x, n).items()}
        delas = [(c, f) for c, f in veio if c in pode]
        if not veio and chance(x, n) < 50:
            out.append((n, "NAO VISTA", f"{nome}: ninguem veio, e os dados so mandam vir em {chance(x, n)} de cada 100"))
            continue
        if not veio and all(se_apaga(x, c) for c in pode):
            out.append((n, "ok", f"{nome}: a criatura invisivel do SCS se apaga sozinha, pelo roteiro dela"))
            continue
        estranhas = [c for c, _ in veio if c not in pode]
        ficou = [c for c, _ in ficaram if c in pode and 0 not in pode[c]]
        prazo = [(c, some_em(f, agora), sorted(pode[c])) for c, f in delas]
        # o save sai alguns segundos depois da magia: aceita ate 20 a menos que o prazo dos dados
        errado = [z for z in prazo if 0 not in z[2] and (z[1] is None or not any(d - 20 <= z[1] <= d + 1 for d in z[2]))]
        lado = sorted({f[0x270] for _, f in delas})
        diz = f"{nome}: veio {dict(collections.Counter(c for c, _ in delas))}, lado {lado}, prazo {sorted({(z[1], *z[2]) for z in prazo}, key=str)}"
        diz += f"; NAO previstas {estranhas}" if estranhas else ""
        diz += f"; NAO SUMIU {ficou}" if ficou else ""
        out.append((n, "ERRO" if ficou else "OLHAR" if not delas or estranhas or errado else "ok", diz if delas else f"{nome}: ninguem veio; podia {sorted(pode)}"))
    return out


def equipe_padrao():
    """a mesma partida que o provar_final.sh usa"""
    return min((Path.home() / "Jogos/_saves-do-windows").rglob("000000007-(Rafael Parise)-Pr*"), key=lambda z: ("Morte De Gorion" not in str(z), str(z)))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, default=p.BASE)
    ap.add_argument("--equipe", type=Path, help="padrao: a mesma do provar_final.sh")
    ap.add_argument("--casos")
    ap.add_argument("--juntos", type=int, default=1)
    ap.add_argument("--so", help="so estas magias, num caso chamado so")
    ap.add_argument("--por-cima", type=Path, help="os .spl desta pasta entram na copia so durante a prova: testar um conserto sem instalar")
    ap.add_argument("--so-comparar", action="store_true")
    ap.add_argument("--listar", action="store_true")
    o = ap.parse_args(argv)
    o.copia = o.copia.resolve()
    x = af.Feiticos(o.copia)
    todos, fora = casos(x)
    if o.so:
        todos = {f"so{i}": z for i, z in enumerate(mm.partes(o.so.upper().split(","), POR_PARTIDA))}
    if o.listar:
        for c, ns in todos.items():
            for n in ns:
                print(c, n, x.texto(struct.unpack_from("<i", x.k.pega(n, a.SPL), 8)[0]), {k: sorted(z) for k, z in chama(x, n).items()})
        print(*(f"fora {n}: {m}" for n, m in fora.items()), sep="\n")
        return 0
    quais = o.casos.split(",") if o.casos else list(todos)
    if not o.so_comparar:
        o.equipe = o.equipe or equipe_padrao()
        reg, molde = next(z for z in v.criados(v.gam_de(o.equipe).read_bytes()) if z[1][0x273] == 2)
        pasta = o.destino / "base"
        shutil.rmtree(pasta, ignore_errors=True)
        shutil.copytree(o.base, pasta)
        gam = v.gam_de(pasta)
        gam.write_bytes(mm.forte(v.montar(gam.read_bytes(), [(reg, mm.ficha(molde, 14, (NIVEL, NIVEL))), (reg, mm.ficha(molde, 2, (NIVEL, 0)))])))
        for n, z in p.rodar(o.copia, o.destino, {c: fases(x, todos[c]) for c in quais}, {c: passos(todos[c]) for c in quais}, base=pasta, juntos=o.juntos, postos=p.quieto(o.copia) | {o.copia / "override" / f.name.lower(): f.read_bytes() for f in (o.por_cima.iterdir() if o.por_cima else ())}).items():
            print(*(f"{n}: {y}" for y in z if y.startswith(("ERRO", "nao"))), sep="\n", end="")
    conta = collections.Counter()
    for c in quais:
        for nome, estado, texto in conferir(x, o.destino, c, todos[c]):
            conta[estado] += 1
            print(f"{estado:9} {c} {nome}: {texto}")
    print(dict(conta))
    return 2 if conta["SEM PROVA"] else int(bool(conta["ERRO"] + conta["OLHAR"]))


if __name__ == "__main__":
    sys.exit(main())
