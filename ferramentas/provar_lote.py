#!/usr/bin/env python3
"""provar_lote.py - leva os 20 recrutaveis do componente 4 do univo_continuidade do BG1 ao BG2, numa COPIA, e compara as fichas dentro
dos saves, campo a campo (P56 e P57). As fotos sao so para entender uma falha.

Uso: python3 ferramentas/provar_lote.py COPIA_DO_JOGO DESTINO [--grupo N] [--dispensados] [--so-comparar]
Quatro partidas de 5 recrutaveis em duas de cada vez (~5 min). Em cada uma: Candlekeep, recruta os 5, da XP e uma espada de marca, salva, roda a captura do EET
(K#TELBGT), vai a Coroa de Cobre e salva. --dispensados: saem da equipe antes da captura. Saida 0 = todos chegaram sem diferenca.
"""
import argparse
import concurrent.futures
import shutil
import signal
import struct
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from devolve import devolve, lembra  # noqa: E402
import comparar_personagem as c  # noqa: E402
import foto_jogo as f  # noqa: E402
import saves_rapidos as sr  # noqa: E402

FICHAS = {"Kivan": "kivan6", "Coran": "coran5", "Safana": "safana7", "Ajantis": "ajanti6", "Branwen": "branwe5", "Yeslick": "yeslic5",
          "Alora": "alora6", "Xan": "xan6", "Faldorn": "faldor5", "Kagain": "kagain6", "Sharteel": "sharte6", "Eldoth": "eldoth5",
          "Xzar": "xzar6", "Montaron": "montar6", "Tiax": "tiax6", "Baeloth": "baelot7", "Corwin": "corwin7", "Glint": "glint7",
          "Mkhiin": "bdmkhi7", "Voghiln": "voghil7", "Garrick": "garric6", "Quayle": "quayle6"}
NOMES = list(FICHAS)
GRUPOS = [NOMES[i:i + 5] for i in range(0, len(NOMES), 5)]
LUA = "M_UVLOTE.lua"  # o motor carrega sozinho todo M_*.lua do override


def fases(grupo, dispensados=False):
    """[(ms de folga DEPOIS, Lua)], uma fase por vez do uvTick()"""
    def acao(quem, a):
        return f"C:Eval('ActionOverride(\"{quem}\",{a})')"
    out = [[x for n in grupo for x in (f"C:CreateCreature('{FICHAS[n]}')", acao(n, "JoinParty()"))],  # no mesmo instante: ninguem puxa conversa
           [x for n in grupo for x in (f"C:Eval('AddXPObject(\"{n}\",12345)')", f"C:Eval('GiveItemCreate(\"sw1h01\",\"{n}\",1,0,0)')")]]
    if "Branwen" in grupo:  # nasce petrificada, e pedra conta como morta
        out[1].append("C:Eval('ActionOverride(Player1,ReallyForceSpell(\"Branwen\",WIZARD_STONE_TO_FLESH))')")
    if dispensados:
        out[1] += [acao(n, "LeaveParty()") for n in grupo]
    out += [["C:Eval('SaveGame(1)')"], ["C:CreateCreature('K#TELBGT')"], ["C:MoveToArea('AR0406')"], ["C:Eval('SaveGame(1)')"]]
    # despedida: ~20 s; captura do EET: a fase 5 so pode vir com a equipe ja solta na masmorra
    return list(zip((4000, 25000 if dispensados else 5000, 6000, 60000, 15000, 6000), map(" ".join, out)))


def lua():
    """o arquivo e o mesmo para todas as partidas (a pasta do jogo e uma so): cada uma acha a sua lista pelo que o foto_jogo.py pos no perfil dela"""
    import provar_reforma as r  # aqui dentro: ele importa o provar_volta, que importa este
    t = r.MOTOR.replace("function uvTick()", "function uvTick()\n  uvP = uvP or uvT[Infinity_GetINIString('Lua Edit', 'String0', '')]\n  if not uvP then return '' end") + "uvT = {\n"
    for i, g in enumerate(GRUPOS, 1):
        for modo in (0, 1):
            t += f"['uv{modo}{i}'] = {{\n" + "".join(f"  {{{ms}, function() {x} end}},\n" for ms, x in fases(g, modo)) + "},\n"
    return t + "}\n"


# do provar_volta.py: chama pelo teclado o comando do topo do historico do console
CHAMA = "chama:1 "


def passos(dispensados=False):
    """Cada fase so conta quando o jogo.log mostra que ela aconteceu"""
    def fase(n, vezes=1):
        return f"log:UVREF.fase.{n}[.] " * vezes
    return (f"log:Trilogy.v2 log:Trilogy.v2 log:Trilogy.v2 espera:5 tecla:Escape log:loaded.font.NORMAL espera:4 tecla:Escape espera:5 {f.CRIAR} heroi:4 {f.APARENCIA} {f.JOGAR} "
            "log:BD_CHAPTER_SAVE " + fase(1, 2) + "espera:1 foto:grupo " + fase(2, 2) + "espera:18 foto:despediram " * dispensados + fase(3, 3) + "saves:antes,1 " + fase(4, 2)
            + "log:BD_PLOT espera:5 tecla:Escape log:CUTSCENE_BREAKABLE,m_nValue=1 espera:2 tecla:Escape espera:2 tecla:Escape log:CUTSCENE_BREAKABLE,m_nValue=0 espera:3 foto:masmorra "
            + fase(5, 4) + "log:UVESTALAGENS espera:3 foto:coroa " + fase(6, 2) + "saves:depois,2 foto:fim").split()


def itens(cre):
    """[(item, cargas, marcas)] na ordem da ficha, sem a posicao: o que importa e nada sumir"""
    o, n = struct.unpack_from("<II", cre, 0x2BC)
    return sorted((c.txt(cre[o + 20 * i:o + 20 * i + 8]).upper(), struct.unpack_from("<3H", cre, o + 20 * i + 10)) for i in range(n))


def ler(gam):
    """{nome interno em minusculas: ficha} de todos os recrutaveis do save, na equipe ou fora dela. O save novo ja traz os do BG1 nos lugares
    deles: com nome repetido vale a de mais XP, que e a que andou com a equipe"""
    out = {}
    for off in (0x20, 0x30):
        o, n = struct.unpack_from("<II", gam, off)
        for i in range(n):
            b = gam[o + 352 * i:o + 352 * (i + 1)]
            co, ct = struct.unpack_from("<II", b, 4)
            if ct:
                bruto = gam[co:co + ct]
                x = c.ler_cre(bruto)
                if x["xp"] <= out.get(x["interno"].lower(), {"xp": -1})["xp"]:
                    continue
                x.update(itens=itens(bruto), area=c.txt(b[0x18:0x20]), equipe=off == 0x20, bio=bruto[0xA4 + 4 * 74:0xA4 + 4 * 75],
                         feitos=(struct.unpack_from("<II", b, 0xE4), struct.unpack_from("<4I", b, 0xE4 + 20)))
                out[x["interno"].lower()] = x
    return out


def comparar(antes, depois, nomes=NOMES, ler_item=None):
    """{nome: [diferencas]}; lista vazia = igual"""
    out = {}
    for n in nomes:
        a, d = antes.get(n.lower()), depois.get(n.lower())
        if not a or not d:
            out[n] = ["nao estava no save de ANTES" if not a else "SUMIU"]
            continue
        for x in (a, d):  # 187 = variavel local da pessoa (o mod grava KickedOut e bd_joined); nao e atributo
            x["efeitos"] = type(x["efeitos"])({k: v for k, v in x["efeitos"].items() if k[0] != 187})
        if ler_item and so_vaga_de_item(a, d, ler_item):
            d["memo"] = a["memo"]
        dif = c.diferencas(c.sem_terreno(a), c.sem_terreno(d)) + [f"{k}: {a[k]} -> {d[k]}" for k in ("xp", "feitos", "bio") if a[k] != d[k]]
        falta = [i for i in a["itens"] if a["itens"].count(i) > d["itens"].count(i)]
        sobra = [i for i in d["itens"] if d["itens"].count(i) > a["itens"].count(i)]
        if falta or sobra:
            dif.append(f"itens: faltam {falta}, a mais {sobra}")
        if d["area"].upper() != "AR0406":
            dif.append(f"esta em {d['area']!r}, nao na Coroa de Cobre")
        out[n] = dif
    return out


def vagas_de_item(d):
    """{circulo: vagas de mago} que um item vestido da (efeito 42: valor = quantas, tipo = bit do circulo)"""
    eo, primeiro, quantos = struct.unpack_from("<IHH", d, 0x6A)
    out = {}
    for i in range(primeiro, primeiro + quantos):
        op, = struct.unpack_from("<H", d, eo + 48 * i)
        valor, bits = struct.unpack_from("<iI", d, eo + 48 * i + 4)
        if op == 42 and valor > 0:
            for n in range(9):
                if bits >> n & 1:
                    out[n + 1] = out.get(n + 1, 0) + valor
    return out


def so_vaga_de_item(a, d, ler_item):
    """O descanso da viagem encheu as vagas que um item da pessoa da? So se nada se perdeu e cada magia ganhou, no maximo, as vagas do circulo dela"""
    mais = d["memo"] - a["memo"]
    if not mais or a["memo"] - d["memo"]:
        return False
    vagas = {}
    for i in {x[0] for x in a["itens"]} & {x[0] for x in d["itens"]}:
        for n, q in vagas_de_item(ler_item(i)).items():
            vagas[n] = max(vagas.get(n, 0), q)
    return all(m[:4] == "SPWI" and m[4].isdigit() and q <= vagas.get(int(m[4]), 0) for m, q in mais.items())


def save(pasta):
    """O save rapido mais novo (a data do arquivo se perde na copia)"""
    s = sr.mais_novo(p.parent for p in Path(pasta).rglob("*") if p.name.lower() == "baldur.gam" and p.parent.name.startswith("000000001-"))
    return ler(sr.gam_de(s).read_bytes()) if s else {}


def partida(copia, destino, i, dispensados):
    """Uma partida num processo so dela; devolve {nome: diferencas}"""
    d = destino / f"grupo{i}"
    d.mkdir(parents=True, exist_ok=True)
    for velho in ("antes", "depois"):  # senao uma partida que nem abriu passa com os saves da anterior (aconteceu em 23/12)
        shutil.rmtree(d / velho, ignore_errors=True)
    with (d / "foto_jogo.txt").open("w") as saida:
        subprocess.run([sys.executable, str(Path(f.__file__)), str(copia), str(d), *passos(dispensados), "--console", f"uv{int(dispensados)}{i}"],
                       stdout=saida, stderr=subprocess.STDOUT)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--grupo", type=int, choices=(1, 2, 3, 4, 5), help="so este grupo")
    ap.add_argument("--dispensados", action="store_true")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    quais = [a.grupo] if a.grupo else list(range(1, len(GRUPOS) + 1))
    if not a.so_comparar:
        if not a.copia.resolve().name.startswith("_prova"):
            sys.exit("so roda numa copia chamada _prova-*: escreve um arquivo no override")
        import provar_reforma as r
        alvo, menu = a.copia / "override" / LUA, a.copia / "override" / "ui.menu"
        original = lembra(menu)
        from uma_saida import uma_saida
        signal.signal(signal.SIGTERM, uma_saida)  # senao o finally nao roda
        try:
            alvo.write_text(lua(), encoding="utf-8")
            menu.write_bytes(r.gancho(original.decode("utf-8")).encode("utf-8"))
            with concurrent.futures.ThreadPoolExecutor(2) as ex:  # com 4 e o WeiDU ligado o swap encheu e o jogo nem abriu
                list(ex.map(lambda i: partida(a.copia, a.destino, i, a.dispensados), quais))
        finally:
            devolve(menu, original)
            alvo.unlink(missing_ok=True)
    ruins = 0
    from lojas_itens import Leitor
    jogo = []  # aberto so quando ha ficha a comparar

    def ler_item(n):
        if not jogo:
            jogo.append(Leitor(a.copia))
        return jogo[0].ler(n.lower(), "itm")
    for i in quais:
        d = a.destino / f"grupo{i}"
        antes, depois = save(d / "antes"), save(d / "depois")
        if not antes or not depois:
            ruins += len(GRUPOS[i - 1])
            print(f"SEM PROVA {', '.join(GRUPOS[i - 1])}: a partida nao chegou ao fim; veja {d}/jogo.log", flush=True)
            continue
        for n, dif in comparar(antes, depois, GRUPOS[i - 1], ler_item).items():
            ruins += bool(dif)
            print(f"{'DIFERE' if dif else 'ok    '} {n}", *dif, sep="\n    " if dif else " ", flush=True)
    total = sum(len(GRUPOS[i - 1]) for i in quais)
    print(f"{total - ruins} de {total} iguais")
    return int(bool(ruins))


if __name__ == "__main__":
    sys.exit(main())
