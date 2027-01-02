#!/usr/bin/env python3
"""provar_surtos.py - P146, numa COPIA: cada linha da magia desvairada (WILDMAG.2DA) em quem ja escolheu modelo e cores na janela.

Cinco pessoas por partida, uma linha em cada: escolhe a aparencia, salva, sofre o surto, salva, o relogio anda mais de um dia, salva.
Confere que passou o prazo e nada ficou: corpo, cores, tintas, sexo, classe, atributos, vida, itens e efeitos do surto. Linha com '*' muda so a area da propria magia.
Com --formas (P145) faz o mesmo com as transformacoes: o corpo tem de mudar durante e voltar inteiro depois.
Uso: python3 ferramentas/provar_surtos.py COPIA DESTINO --base SAVE_DO_EET --equipe SAVE [--grupos 0,1,2] [--so-comparar] [--listar] [--todas-as-diferencas]
"""
import argparse
import collections
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import auditar_feiticos  # noqa: E402
import auditar_progressao as a  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_classes as pc  # noqa: E402
import provar_equipe as q  # noqa: E402
import provar_progressao as g  # noqa: E402
import provar_volta as v  # noqa: E402
from enxuga import trocados  # noqa: E402
from provar_aparencia import tintas  # noqa: E402
from provar_reforma import eval_  # noqa: E402

CORPO = 0x5600  # o guerreiro classico do BG1, escolhido na janela
TINTAS = {"H": 200, "S": 12, "P": 40, "N": 86}
# o que o proprio texto da linha manda ficar para sempre
FICA = {"SPWI604": {"estado"}, "SPWM136": {"itens"}, "SPPR207": {"itens"}, "SPWM141": {"itens"},
        "SPWM183": {"itens", "efeitos"}}  # o esquilo: "permanente ate Dissipar Magia" (texto dela); a volta e provada em --formas
# a linha 98 (mudanca de cor) NAO entra aqui: o componente 1140 a faz passar em um dia, e esta prova e quem confere


# linhas que nao mexem em quem lanca, ou so na vida de agora (que um vizinho tambem fere): dano, cura, bichos e monstros chamados, som, brilho, mapa, ouro, tremor
SEM_MARCA = {"SPWI105", "SPWI304", "SPWI308", "SPWI523", "SPWM168", "SPWM188", "SPWM103", "SPWM109", "SPWM110", "SPWM117", "SPWM125", "SPWM130", "SPWM134", "SPWI407", "SPWM155", "SPWM154", "SPWM157", "SPWM162", "SPWM186", "SPWM199"}


def linhas(x):
    d = collections.OrderedDict()
    for n, w in x.tab("WILDMAG").lin:
        if w[0] != "*":
            d.setdefault(w[0].upper(), []).append(n)
    return list(d.items())


def corpos(x, nome, tipo=None, visto=None):
    """{animacao que a magia (ou o item que ela cria) poe na pessoa}: segue 146, 148, 326 (magia), 111 (item na mao) e 177 (efeito externo)"""
    tipo, visto = tipo or a.SPL, visto if visto is not None else set()
    if (nome, tipo) in visto or not x.existe(nome, ({a.SPL: "SPL", a.ITM: "ITM", 0x3F8: "EFF"}[tipo],)):
        return set()
    visto.add((nome, tipo))
    b, out = x.k.pega(nome, tipo), set()
    if tipo == 0x3F8:
        lista = [(struct.unpack_from("<I", b, 0x10)[0], struct.unpack_from("<I", b, 0x1C)[0], b[0x30:0x38])]
    else:
        oe = struct.unpack_from("<I", b, 0x6A)[0]
        lista = [(struct.unpack_from("<H", b, z)[0], struct.unpack_from("<I", b, z + 4)[0], b[z + 0x14:z + 0x1C]) for z in range(oe, len(b) - 47, 48)]
    for op, p1, rec in lista:
        rec = rec.split(b"\0")[0].decode("latin1").upper()
        if op == 135 and rec and x.tem(rec, a.CRE):
            out.add(struct.unpack_from("<I", x.k.pega(rec, a.CRE), 0x28)[0])
        elif op == 53 and p1:
            out.add(p1)
        elif op in (146, 148, 326) and rec:
            out |= corpos(x, rec, a.SPL, visto)
        elif op == 111 and rec:
            out |= corpos(x, rec, a.ITM, visto)
        elif op == 177 and rec:
            out |= corpos(x, rec, 0x3F8, visto)
    return out


def escolhas(x, nome):
    """as magias que esta poe a disposicao: lista de escolha (214, tabela) e poder dado (171)"""
    if not x.tem(nome, a.SPL):
        return []
    b, out = x.k.pega(nome, a.SPL), []
    for z in range(struct.unpack_from("<I", b, 0x6A)[0], len(b) - 47, 48):
        op, rec = struct.unpack_from("<H", b, z)[0], b[z + 0x14:z + 0x1C].split(b"\0")[0].decode("latin1").upper()
        if op == 171:
            out.append(rec)
        elif op == 214 and struct.unpack_from("<I", b, z + 8)[0] == 0 and x.tem(rec, 0x3F4):
            out += [w.upper() for _, linha in x.tab(rec).lin for w in linha]
    return out


SORTEIO = {"SPWI711"}  # Esfera do Caos: um efeito sorteado (o esquilo e um deles; outro desintegra), nao e transformacao escolhida


def ressuscita(x, nome, visto=None):
    """Levantar os Mortos e parentes tambem poem corpo (op 53), mas so para devolver o do defunto: nao transformam ninguem"""
    visto = visto if visto is not None else set()
    if nome in visto or not x.existe(nome, ("SPL",)):
        return False
    visto.add(nome)
    b = x.k.pega(nome, a.SPL)
    lista = [(struct.unpack_from("<H", b, z)[0], b[z + 0x14:z + 0x1C].split(b"\0")[0].decode("latin1").upper()) for z in range(struct.unpack_from("<I", b, 0x6A)[0], len(b) - 47, 48)]
    return any(op == 32 or op in (146, 148, 326) and rec and ressuscita(x, rec, visto) for op, rec in lista)


def formas(copia):
    """[(magia, [corpos em hexadecimal])] de toda transformacao ao alcance do jogador, tambem as que saem de uma lista de escolha"""
    x = auditar_feiticos.Feiticos(copia)
    fila, visto, out = sorted({*x.do_jogador(), "SPWM183"}), set(), {}
    while fila:
        n = fila.pop()
        if n in visto or n in SORTEIO or ressuscita(x, n):
            continue
        visto.add(n)
        if com := com_escolha(x, n):
            out.update(com)
        elif cs := corpos(x, n):
            out[n] = [hex(c) for c in sorted(cs)]
        fila += escolhas(x, n)
    return sorted(out.items())


def com_escolha(x, n):
    """[(magia+escolha, [corpos])] da forma que so entra em quem ja fez uma escolha para sempre (326 com SPLSTATE=n, linha 110 da SPLPROT): uma por escolha, com a
    magia da lista que poe a marca (328). A Forma do totem sem totem nao faz nada, e a prova a dava por quebrada (02/01/2027)"""
    def efeitos(s):
        if not x.tem(s, a.SPL):
            return []
        b = x.k.pega(s, a.SPL)
        return [(struct.unpack_from("<H", b, z)[0], *struct.unpack_from("<II", b, z + 4), b[z + 0x14:z + 0x1C].split(b"\0")[0].decode("latin1").upper()) for z in range(struct.unpack_from("<I", b, 0x6A)[0], len(b) - 47, 48)]
    pede = [(p1, rec) for op, p1, p2, rec in efeitos(n) if op == 326 and p2 == 110 and rec and corpos(x, rec)]
    if not pede:
        return []
    poe = {p2: w for m in sorted(x.do_jogador()) for w in escolhas(x, m) for op, _, p2, _ in efeitos(w) if op == 328}
    return [(f"{n}+{poe[marca]}", [hex(c) for c in sorted(corpos(x, rec))]) for marca, rec in pede if marca in poe]


def traduz(copia):
    """as listas daqui pelo nome que o 2750 deixou nesta copia: SPWM183 (o esquilo) virou SPWI415, e a prova cobrava a volta do que e permanente"""
    nomes = {n.upper(): q.upper() for n, q in trocados(copia).items()}
    SEM_MARCA.update(nomes[n] for n in list(SEM_MARCA) if n in nomes)
    for n in list(FICA):
        if n in nomes:
            FICA[nomes[n]] = FICA.get(nomes[n], set()) | FICA[n]


def volta(s):
    """como o jogo devolve a pessoa: o poder que o druida ganha, o Dissipar Magia (quem foi virado esquilo por outro) ou o "voltar a forma normal" """
    return "SPIN122" if s.startswith("CDI") else "SPWI302" if s in ("SPWM183", "SPWI415", "SPWI149") else "SPINHUM"


def forma_da_mao(x, itens):
    """os corpos que os itens da pessoa poem nela (a transformacao mora na garra, nao na ficha)"""
    return {hex(c) for i in itens for c in corpos(x, i, a.ITM)}


def ficha(base):
    b = bytearray(pc.nua(base, 2, 0, (10, 1)))
    g.sem_memorizadas(b)
    struct.pack_into("<HH", b, 0x24, 110, 110)
    struct.pack_into("<I", b, 0x18, 500001)
    b[0x54:0x59] = bytes([40] * 5)  # ninguem resiste: com as defesas normais o esquilo (linha 16) nao pegava e a prova passava sem provar nada
    return bytes(b)


def fases(grupo, formas=False, onde=None, fim=0):
    """onde = (x, y) do protagonista: cada um vai para um lugar proprio, com a camera em cima, para a foto mostrar a forma (25/12: a prova passava com foto de telhado).
    fim = segundos do jogo ate o prazo da magia acabar sozinho, no lugar de desfaze-la"""
    cada = lambda acao: [(150, eval_(f'ActionOverride("{v.MARCA}{i}",{acao(s)})')) for i, (s, _) in enumerate(grupo)]  # noqa: E731
    x, y = onde or (0, 0)
    out = [(800, "uvLog('comeca')")] + ([(120, eval_(f'ActionOverride("{v.MARCA}{i}",JumpToPoint([{x + 72 * i - 60}.{y + (i % 2) * 44}]))')) for i in range(len(grupo))]
                                        + [(300, eval_(f"MoveViewPoint([{x + 84}.{y}],INSTANT)"))] if onde else []) + cada(lambda s: f"Polymorph({CORPO})")
    for letra, cor in TINTAS.items():
        out += cada(lambda s: f'ApplySpellRES("UVK{letra}{cor:02X}",Myself)')  # noqa: B023
    out += [(150, eval_(f'ActionOverride("{v.MARCA}{i}",ApplySpellRES("{s.partition("+")[2]}",Myself))')) for i, (s, _) in enumerate(grupo) if "+" in s]  # a escolha vem antes da foto do antes
    return (out + [(1500, "uvLog('pronta')"), (3300, eval_("SaveGame(1)"))] + cada(lambda s: f'ApplySpellRES("{s.partition("+")[0]}",Myself)')
            + [(2500, "uvLog('surto')"), (3500, eval_("SaveGame(1)"))]
            + (cada(lambda s: f'ApplySpellRES("{volta(s)}",Myself)') + [(150, eval_(f'ActionOverride("{v.MARCA}{i}",ApplySpellRES("SPWI302",Myself))')) for _ in range(4) for i, (s, _) in enumerate(grupo) if volta(s) == "SPWI302"]  # o Dissipar tem chance por nivel: cinco vezes
               + [(4000, "uvLog('voltou')")] if formas and not fim else [(2500, eval_(f"AdvanceTime({fim or 9000})"))]) + [(2500, "uvLog('passou')"), (3500, eval_("SaveGame(1)"))]
            + [z for letra, cor in TINTAS.items() for z in cada(lambda s: f'ApplySpellRES("UVK{letra}{cor:02X}",Myself)')]  # noqa: B023
            + [(1500, "uvLog('repintada')"), (3500, eval_("SaveGame(1)")), (500, "uvLog('acabou')")])


def retrato(f):
    c = v.c.ler_cre(f)
    vaga, n = struct.unpack_from("<II", f, 0x2BC)
    return {"corpo": hex(struct.unpack_from("<I", f, 0x28)[0]), "cores": tuple(f[0x2C:0x33]), "tintas": {k: w[-1] for k, w in tintas(f).items()}, "sexo": (f[0x237], f[0x275]),
            "classe": f[0x273], "raca": f[0x272], "tendencia": f[0x27B], "atributos": tuple(f[0x238:0x23F]), "vida maxima": c["vida max"], "THAC0": f[0x52],
            "salvaguardas": tuple(f[0x54:0x59]), "resistencias": tuple(f[0x59:0x64]), "estado": hex(struct.unpack_from("<I", f, 0x20)[0]),
            "itens": sorted(f[vaga + 20 * i:vaga + 20 * i + 8].split(b"\0")[0].decode("latin1").upper() for i in range(n)),
            "efeitos": collections.Counter((o, r) for (o, _, r), k in (c["efeitos"] + c["passageiros"]).items() for _ in range(k))}


def fora(gam):
    """fichas que estao no save sem estar na equipe"""
    o, n = struct.unpack_from("<II", gam, 0x30)
    return [gam[c:c + t] for c, t in (struct.unpack_from("<II", gam, o + 352 * i + 4) for i in range(n)) if t]


def conferir(s, antes, depois, tudo=False):
    out = []
    for k in antes:
        x, y = antes[k], depois[k]
        if k == "efeitos":
            x, y = {}, {e: n for e, n in (y - x).items() if e != (112, "")}  # 112 vazio: o cronometro que tiraria a garra no fim do prazo; ela ja saiu
        if x != y and (tudo or k not in FICA.get(s, ())):
            out.append(f"{k}: {x} -> {y}" if k != "efeitos" else f"efeitos que sobraram: {y}")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--grupos", type=lambda s: [int(n) for n in s.split(",")])
    ap.add_argument("--so-comparar", action="store_true")
    ap.add_argument("--listar", action="store_true")
    ap.add_argument("--md", type=Path)
    ap.add_argument("--formas", action="store_true", help="P145: em vez dos surtos, cada transformacao que classe, kit ou pergaminho da ao jogador")
    ap.add_argument("--fim", metavar="MAGIA:SEGUNDOS", help="com --formas: so esta magia, ate o prazo dela acabar sozinho (um dia do jogo = 7200)")
    ap.add_argument("--todas-as-diferencas", action="store_true")
    o = ap.parse_args(argv)
    todas = formas(o.copia) if o.formas else linhas(a.Auditoria(o.copia))
    prazo = 0
    if o.fim:
        so, _, prazo = o.fim.upper().partition(":")
        prazo, todas = int(prazo), [z for z in todas if z[0] == so]
        if not (o.formas and todas):
            raise SystemExit(f"--fim pede --formas e uma transformacao da lista: {so}")
    grupos = [todas[i:i + 5] for i in range(0, len(todas), 5)]
    if o.listar:
        print(*(f"{i}: " + ", ".join(f"{s} ({'/'.join(n)})" for s, n in gr) for i, gr in enumerate(grupos)), sep="\n")
        return 0
    quais = o.grupos or list(range(len(grupos)))
    if not o.so_comparar:
        reg, base = next(z for z in v.criados(v.gam_de(o.equipe).read_bytes()) if z[1][0x273] == 2)
        gam = v.gam_de(o.base).read_bytes()
        onde = struct.unpack_from("<HH", gam, struct.unpack_from("<I", gam, 0x20)[0] + 0x20)
        bases = {}
        for n in quais:
            shutil.rmtree(o.destino / f"base{n}", ignore_errors=True)
            shutil.copytree(o.base, o.destino / f"base{n}")
            gam = v.gam_de(o.destino / f"base{n}")
            gam.write_bytes(v.montar(gam.read_bytes(), [(reg, ficha(base))] * len(grupos[n])))
            bases[f"s{n}"] = o.destino / f"base{n}"
        p.rodar(o.copia, o.destino, {f"s{n}": fases(grupos[n], o.formas, onde, prazo) for n in quais},
                {f"s{n}": f"log:UVREF.pronta foto:antes log:UVREF.surto espera:{4.8 if prazo else 2.5} foto:durante log:UVREF.acabou foto:depois saves:save,4" for n in quais}, base=bases)
    ruim = falta = 0
    x = auditar_feiticos.Feiticos(o.copia)
    traduz(o.copia)
    notas = {}
    for n in quais:
        saves = q.lidos(o.destino / f"s{n}")[1:]
        if len(saves) != 4:
            print(f"SEM PROVA: grupo {n} com {len(saves)} de 4 saves")
            falta = 1
            continue
        fs = [{v.c.txt(f[0x280:0x2A0]): f for _, f in v.criados(z)} for z in saves]
        for i, (s, ns) in enumerate(grupos[n]):
            nome = f"{v.MARCA}{i}"
            if s == "SPWI604" and nome not in fs[2]:  # regra do motor: petrificado sai da equipe; a ficha fica no save e a magia inversa o devolve
                dela = [f for f in fora(saves[2]) if v.c.txt(f[0x280:0x2A0]) == nome]
                notas[s] = "petrificado sai da equipe (regra do motor); a ficha continua no save" if dela else "a ficha sumiu do save"
                ruim += not dela
                continue
            if nome not in fs[2]:
                print(f"{s} (linha {'/'.join(ns)}): saiu da equipe")  # morta ou petrificada continua na equipe; sair e defeito
                ruim += 1
                continue
            r = [retrato(z[nome]) for z in fs]
            if r[0]["corpo"] != hex(CORPO) or r[0]["tintas"] != {6: 200, 3: 12, 2: 40, 1: 86}:
                print(f"SEM PROVA: {s}: a aparencia nao entrou antes do surto: {r[0]['corpo']} {r[0]['tintas']}")
                falta = 1
            pegou = [k for k in r[0] if r[0][k] != r[1][k]]
            # sem garra na mao (Transformacao Drow), a forma e o proprio efeito externo dela na ficha
            if o.formas and not forma_da_mao(x, r[1]["itens"]) & set(ns) and not r[1]["efeitos"][(177, s.partition("+")[0])]:
                print(f"SEM PROVA: {s} nao pos a forma: itens {r[1]['itens']}, esperado corpo {ns}")
                falta = 1
            if not pegou and s not in SEM_MARCA:
                print(f"SEM PROVA: {s} (linha {'/'.join(ns)}) nao deixou marca nenhuma na ficha durante")
                falta = 1
            if r[3]["tintas"] != r[0]["tintas"]:
                print(f"{s} (linha {'/'.join(ns)}): nem a janela devolve as cores: {r[3]['tintas']}")
                ruim += 1
            achou = conferir(s, r[0], r[2], o.todas_as_diferencas or o.formas)  # em --formas ja se desfez: nada tem licenca para ficar
            fim = f"depois de {prazo} s" if prazo else f"depois de {volta(s)}" if o.formas else "depois de um dia"
            notas[s] = f"durante mudou: {', '.join(pegou) or 'nada na ficha'}; " + (f"{fim}: " + "; ".join(achou) if achou else f"{fim}, tudo de volta")
            if r[3]["tintas"] == r[0]["tintas"] and r[2]["tintas"] != r[0]["tintas"]:
                notas[s] += ". A janela de cores devolve as cores dela"
            for e in achou:
                ruim += 1
                print(f"{s} (linha {'/'.join(ns)}): {e}")
    if o.md:
        texto = {w[0].upper(): x.texto(a.num(w[1]) or 0) or "" for _, w in x.tab("WILDMAG").lin}
        o.md.write_text("# " + ("Transformações do jogador (P145)" if o.formas else "Magia desvairada, linha por linha (P146)") + "\n\nGerado por `ferramentas/provar_surtos.py`, em jogo, numa cópia. "
                        "Cada linha caiu em alguém que já tinha escolhido modelo e cores na janela, sem direito a resistir.\n\n| Linha | Magia | O jogo diz | Resultado |\n|---|---|---|---|\n"
                        + "".join(f"| {'/'.join(ns)} | {s} | {texto.get(s, '').strip()[:60]} | {notas.get(s, 'sem prova')} |\n" for gr in grupos for s, ns in gr), encoding="utf-8")
    print(f"{ruim} sobra(s) em {sum(len(grupos[n]) for n in quais)} surtos")
    return 2 if falta else int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
