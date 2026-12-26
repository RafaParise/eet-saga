#!/usr/bin/env python3
"""provar_kuldahar.py - defesa de Kuldahar (IWD2, IW6001), numa COPIA: a luta fecha? (pc-linux, 26/12/2026)

6001_Fight so vai a 2 com os sete grupos COMPLETOS. Cinco sao contados pelo motor (SPRITE_IS_DEAD). Dois, pelo roteiro da propria criatura quando morre
(NODD6001 soma Orogs6001T10_Dead; NOD26001 soma 6001_BGrp2_Dead): quem morre de um jeito que nao deixa o roteiro rodar nao conta, e a luta nao acaba.
Cada caso joga a defesa inteira, onda por onda, com um jeito so de sair de cena: comum, despedacado, desintegrado (o corpo some), pedra, neutro (quem mata e um defensor neutro), aprisionado (todos, com o Aprisionamento do jogo, SPWI910) e misto (UM preso assim em cada um desses dois grupos, os outros mortos).
Com "-consertado" no fim, o mesmo caso com o consertos_preso.tph. Certo: 6001_Fight chega a 2 em todos, menos em aprisionado e misto SEM o conserto, que sao o defeito.
Banir (efeito 68) ficou fora: nenhuma magia do jogador bane quem nao foi invocado.
O golpe pega todo inimigo da area de uma vez: a ordem pelo NOME, em grupo de nome repetido, vai sempre ao mesmo corpo ja morto (visto na 1a versao desta prova).
Uma das duas guardas do acampamento (60YTGRD1, em 659,2053) so vira inimiga depois que o grupo chega perto e ela conversa: sem isso os cortadores param em 34 de 35, e a luta nao acaba (visto em 26/12).
Uso: ~/.cache/eet-vaga.sh python3 provar_kuldahar.py COPIA DESTINO [--casos comum,...] [--original JOGO] [--so-comparar]      9 partidas de ~2,5 min. OLHAR AS FOTOS.
O save tambem diz quantos inimigos seguem de pe: com gente viva a luta aberta e o certo, e o caso sai "sem prova" (o Iselore, longe da luta, nao lancava nada: 26/12).
Saida 0 = tudo como devia; 1 = algum caso nao; 2 = falta prova.
"""
import argparse
import struct
import sys
from pathlib import Path

import provar_escolha
import provar_liia
import provar_resistencias
import provar_saidas as q
import roteiro_consertado

p, E = q.p, q.E
OROGUES = [f"6001Black_Neo_Orog{i}" for i in (1, 2, 3, 4, 7, 8, 9, 10)]
JEITOS = {"comum": (13, 4), "despedacado": (13, 8), "desintegrado": (13, 0x200), "pedra": (134, 0), "neutro": (13, 4), "aprisionado": (146, 1), "misto": (13, 4)}  # efeito e tipo de morte: 13 = matar, 134 = virar pedra, 146 = lancar outra magia na hora
DEFEITO, C = ("aprisionado", "misto"), "-consertado"  # os que o jogo original nao fecha
TROCA = ("iw6001.bcs", "nodd6001.bcs", "nod26001.bcs", "spwi910.spl")  # o que o conserto muda nesta luta
CASOS = [*JEITOS, "comum" + C, *(x + C for x in DEFEITO)]
CONTAS = {"Orogs6001T10_Dead": 8, "SPRITE_IS_DEAD6001Harpy": 5, "SPRITE_IS_DEAD6001_BGrp1": 9, "6001_BGrp2_Dead": 10, "SPRITE_IS_DEAD6001_BGrp3": 6, "SPRITE_IS_DEAD6001_BGrp4": 12, "SPRITE_IS_DEADTreeChoppers": 35}
ONDAS, INIMIGO = 14, 255
SALVA = E("SaveGame(1)")


def golpe(jeito):
    """{arquivo: conteudo}: a magia que faz isso a todo inimigo da area. Alvo 5 = todos menos o grupo; o 177 so passa o .eff a quem e do lado INIMIGO"""
    op, tipo = JEITOS[jeito.removesuffix(C)]
    m = {n: bytearray(provar_resistencias.magia([(177, INIMIGO, 2, 1, 0, 0, n)])) for n in ("uvgolpe", "uvpreso")}
    m["uvgolpe"][0x72 + 40 + 2] = 5
    return {**{f"{n}.spl": bytes(b) for n, b in m.items()}, "uvpoupa.spl": provar_resistencias.magia([(318, 0, 0, 1, 0, 0, "uvgolpe"), (206, 0, 0, 1, 0, 0, "uvgolpe")]), "uvgolpe.eff": provar_escolha.pt.eff(op, 20 * (op == 146), tipo, 1, rec="SPWI910" * (op == 146)), "uvpreso.eff": provar_escolha.pt.eff(146, 20, 1, 1, rec="SPWI910")}


BATE = E('ActionOverride(Player1,ApplySpellRES("uvgolpe",Myself))')
BATE_NEUTRO = E('ActionOverride("uvneutro",ApplySpellRES("uvgolpe",Myself))')  # quem mata e um defensor neutro, copia do Iselore ao lado do heroi
CHAMA_NEUTRO = E('ActionOverride(Player1,CreateCreature("uvneutro",[760.2140],0))')
# o tempo de cada passo conta DEPOIS dele: a prisao leva 2 s para pegar, e o golpe que vinha 0,7 s depois matava o alvo antes (26/12)
PRENDE = " ".join(E(f'ActionOverride("{n}",ApplySpellRES("{m}",Myself))') for n in ("6001Black_Neo_Orog4", "6001_Battle_Group2_01") for m in ("uvpoupa", "uvpreso"))  # so pega quem ja e INIMIGO: o escondido fica como esta; o uvpoupa tira os dois do golpe, para a prisao ter tempo
VIVE = {"uvvive.spl": provar_resistencias.magia([(208, 1, 0, 9, 0, 0)])}


def neutro(iselore):
    """a ficha do Iselore com nome de roteiro proprio e vida de sobra"""
    b = bytearray(iselore)
    struct.pack_into("<HH", b, 0x24, 9999, 9999)
    b[0x270], b[0x280:0x2A0] = 128, b"uvneutro".ljust(32, b"\0")
    return bytes(b)


def comeco():
    """o que a cena de abertura (60CCMI0 a 60CCMI3) faz, sem as conversas"""
    acorda = " ".join(E(x) for n in [*OROGUES, "Cedra"] for x in (f'Activate("{n}")', f'ActionOverride("{n}",SetGlobal("IwIHidden","LOCALS",0))', f'ChangeEnemyAlly("{n}",ENEMY)'))
    return [(1500, "if not uvC then uvC = C or CLUAConsole:new() end"), (12000, "uvC:MoveToArea('IW6001')"),
            (2000, E('ActionOverride(Player1,ApplySpellRES("uvvive",Myself))') + " " + E("ActionOverride(Player1,JumpToPoint([1940.1970]))") + " game:SelectAll() game:CenterOnGroupLeader()"),
            (6000, E('SetGlobal("6001_Fight","GLOBAL",1)') + " " + acorda), (500, "uvLog('comecou')")]


def fases(caso="comum"):
    bate = [(4500, BATE_NEUTRO if caso == "neutro" else BATE)]
    bate = [(2800, PRENDE), (1900, BATE)] if caso.startswith("misto") else bate
    m = ONDAS // 2
    perto = [(3000, E("ActionOverride(Player1,JumpToPoint([700.2090]))") + " game:SelectAll() game:CenterOnGroupLeader()"), (6000, "uvVe('guardas')"), (300, "uvLog('guardas.')")] + [(1500, "uvSegue(true)")] * 12  # seis falas e o encerrar; conversa aberta para o jogo
    perto += [(1500, CHAMA_NEUTRO)] if caso == "neutro" else []
    return comeco() + perto + [(3000, "uvLog('falou')")] + bate * m + [(2500, SALVA), (500, "uvLog('p0.')")] + bate * (ONDAS - m) + [(6000, SALVA), (500, "uvLog('p1.')"), (8000, "uvLog('fim')")]


PASSOS = "log:UVREF.comecou foto:comecou log:UVREF.guardas[.] foto:guardas log:UVREF.falou foto:falou log:UVREF.p0[.] foto:p0 saves:p0,0 log:UVREF.p1[.] foto:p1 saves:p1,0 log:UVREF.fim"


def ler(pasta):
    """{variavel: valor} do ultimo save desta parada; {} = nao ha"""
    g = max((x for x in pasta.rglob("*") if x.name.lower() == "baldur.gam"), key=lambda x: x.stat().st_mtime, default=None)
    if not g:
        return {}
    v = {k.replace(" ", "").upper(): n for k, n in provar_escolha.globais(g.read_bytes()).items()}
    are = provar_liia.areas(next(x for x in g.parent.iterdir() if x.name.lower() == "baldur.sav").read_bytes()).get("iw6001.are", b"")
    return {k: v.get(k.upper(), 0) for k in ("6001_Fight", *CONTAS)} | {"de pe": de_pe(are), "presos": presos(are)}


def presos(are):
    """quantos inimigos estao vivos e aprisionados (efeito 211) na area salva"""
    if not are:
        return 0
    o, n, t = struct.unpack_from("<I", are, 0x54)[0], struct.unpack_from("<H", are, 0x58)[0], 0
    for i in range(n):
        a, k = struct.unpack_from("<II", are, o + 272 * i + 0x88)
        c = are[a:a + k]
        if c[:4] == b"CRE " and c[0x270] == INIMIGO and not struct.unpack_from("<I", c, 0x20)[0] & 0xFC0:
            e, m = struct.unpack_from("<II", c, 0x2C4)
            t += any(struct.unpack_from("<I", c, e + 264 * j + 8)[0] == 211 for j in range(m))
    return t


def de_pe(are):
    """quantos inimigos seguem de pe na area salva: nem mortos ou petrificados (estado 0xFC0), nem marcados pelo golpe da prova (o preso fica no save como vivo); None = area nao salva"""
    if not are:
        return None
    o, n, vivos = struct.unpack_from("<I", are, 0x54)[0], struct.unpack_from("<H", are, 0x58)[0], 0
    for i in range(n):
        a, k = struct.unpack_from("<II", are, o + 272 * i + 0x88)
        c = are[a:a + k]
        if c[:4] == b"CRE " and c[0x270] == INIMIGO and not struct.unpack_from("<I", c, 0x20)[0] & 0xFC0:
            vivos += not any(x in c.lower() for x in (b"uvgolpe", b"uvpreso", b"spwi910"))
    return vivos


def julgar(u, caso="comum"):
    """(certo? ou None, linhas); u = ler() no fim"""
    if not u:
        return None, ["falta o save do fim"]
    if u["6001_Fight"] != 2 and u["de pe"] != 0:
        return None, [f"{u['de pe']} inimigos ainda de pe: o golpe nao pegou todos"]
    quer = {"misto": 1, "misto" + C: 2}.get(caso, 0)  # sem o conserto a 2a onda nem chega, e o alvo dela nao aparece para ser preso
    if u["presos"] < quer:
        return None, [f"{u['presos']} presos em vez de {quer}: a partida nao mostra o que devia"]
    if any(u[k] > n for k, n in CONTAS.items()):
        return False, [f"{k} {u[k]}: contou mais do que os {n} que existem" for k, n in CONTAS.items() if u[k] > n]
    return u["6001_Fight"] == 2, [f"6001_Fight {u['6001_Fight']}", *([f"{k} {u[k]} de {n}" for k, n in CONTAS.items() if u[k] < n] or ["todos os grupos completos"])]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--casos", default=",".join(CASOS))
    ap.add_argument("--original", type=Path, default=Path.home() / "Jogos/_prova-helm", help="jogo sem o conserto, so lido")
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    copia, casos = o.copia.resolve(), o.casos.split(",")
    if not copia.name.startswith("_prova") or set(casos) - set(CASOS):
        ap.error(f"so em copia _prova-*, e os casos sao {CASOS}")
    if not o.so_comparar:
        fixos = {**VIVE, "uvneutro.cre": neutro(provar_resistencias.mm.gm.Leitor(copia).ler("60iselor", "cre"))}
        novos = [copia / "override" / n for n in {**golpe("comum"), **fixos}]
        le = provar_resistencias.mm.gm.Leitor(o.original)
        sem = {n: le.ler(*n.split(".")) for n in TROCA}
        com = {n if "." in n else f"{n}.bcs": b for n, (b, _) in roteiro_consertado.consertar(o.original, Path(__file__).with_name("consertos_preso.tph"), [n[:-4] for n in TROCA if n.endswith(".bcs")], outros=[n for n in TROCA if n.endswith(".spl")], avisos=True).items()}
        lugar = {n: q.achar(copia / "override", n) for n in TROCA}
        antes = {n: f.read_bytes() if f.exists() else None for n, f in lugar.items()}
        try:
            for c in casos:
                for n, f in lugar.items():
                    f.write_bytes((com if c.endswith(C) else sem)[n])
                for n, b in {**golpe(c), **fixos}.items():
                    (copia / "override" / n).write_bytes(b)
                for z in p.rodar(copia, o.destino, {c: fases(c)}, {c: PASSOS}, base={c: p.BASE}, juntos=1, extra=q.TELA).values():
                    print(f"== {c}", *(y[:200] for y in z if y.startswith(("ERRO", "nao", "FALA"))), sep="\n   ")
        finally:
            for n, f in lugar.items():
                f.write_bytes(antes[n]) if antes[n] is not None else f.unlink(missing_ok=True)
            for f in novos:
                f.unlink(missing_ok=True)
    r = []
    for c in casos:
        certo, linhas = julgar(ler(o.destino / c / "p1"), c)
        r.append(certo if certo is None else certo == (c not in DEFEITO))
        print(f"{'SEM PROVA' if certo is None else 'fecha' if certo else 'NAO FECHA'} {c}: {'como devia' if r[-1] else 'conferir'}", *linhas, sep="\n   ")
    return 2 if None in r else int(not all(r))


if __name__ == "__main__":
    sys.exit(main())
