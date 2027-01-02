#!/usr/bin/env python3
"""provar_poderes_dos_seis.py - P370 e P378, numa COPIA com o componente 2740: os seis recebem o que e deles pelo roteiro do mundo, lancam pelo botao e cada poder faz o que o texto diz, em partida.

Tres partidas com as seis fichas prontas (400 de vida, para ninguem morrer na prova):
  nivel1   a entrega no nivel 1: o Rafael, a Elowen e a Astrid ainda sem o feitico. O save dela, com todos no nivel 3, e o comeco da proxima
  poderes  a entrega; o poder e depois o feitico de cada um, gastos da ficha (SpellRES so lanca o que esta memorizado), o Rafael em silencio; dreno, planta, sono, golpe de 500 e o ataque do desafiado
  olhos    a Valkyrja cega ataca um inimigo invisivel com De Olhos Fechados; o Rafael, sem ele, recebe a mesma ordem
Quem nao tem o poder serve de comparacao na mesma partida. O juiz le os saves e a conta que o jogo escreve a cada golpe.
Uso: python3 ferramentas/provar_poderes_dos_seis.py COPIA DESTINO [--so-comparar]    ~2 min; usar o eet-vaga.sh    Saida 0 = tudo como o texto; 1 = diferente; 2 = falta prova
"""
import argparse
import re
import shutil
import struct
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gerar_itens_da_equipe as g  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_monte_da_equipe as pe  # noqa: E402
import provar_talentos as t  # noqa: E402
import saves_rapidos as sr  # noqa: E402

E, mm = t.E, t.mm
NOMES = "Rafael", "Elowen", "Valkyrja", "Astrid", "Kaira", "Bodil"
R, L, V, A, K, B = range(6)
MARCA = (91, 0, 0, 0, 300)  # nada muda; fica na ficha de quem recebeu: sem ela, "nao pegou" e "nem chegou" sao a mesma leitura
TESTE = {"UVTSIL": [MARCA, (38, 0, 0, 0, 200)], "UVTCEG": [(74, 0, 0, 0, 200)], "UVTDRE": [MARCA, (216, 1, 0, 1, 0)], "UVTDAN": [(12, 500, 0, 1, 0)], "UVTFER": [(12, 330, 0, 1, 0)], "UVTQUB": [(12, 420, 0, 1, 0)], "UVTQUD": [(12, 460, 0, 1, 0)], "UVTARR": [(12, 30, 0, 1, 0)], "UVTAZA": [(325, -40, 0, 0, 200)],
         "UVTCON": [(232, 0, 3, 9, 0, "UVTDEP")], "UVTDEP": [MARCA, (12, 500, 0, 4, 2), (206, -1, 0, 0, 300, "UVTDEP")]}  # AZA: falha em toda jogada. QUD: o da Bodil, que tira 345 pela resistencia dela; com 420 a que chegava inteira ficava em 104 de 415, um ponto acima de um quarto, e o gatilho nao disparava (02/01/2027). CON: quando a vida cai de um quarto (a mesma hora em que o motor olha a da Bodil), 2 s depois um golpe de 500, e um so (o 206 por ultimo): o gatilho volta a cada rodada, e o segundo golpe a matava 10 s depois, ja sem a protecao, ora antes ora depois do save (02/01/2027)
MEDE = "function uvCaixa() for i, z in ipairs(combatLog) do uvLog('CAIXA ' .. (tostring(z):gsub('[\\r\\n]+', '; '))) end end\n"


def magia(efs):
    """.spl que so aplica isto no alvo: [(op, p1, p2, modo, segundos[, recurso])]"""
    d = bytearray(0x9A)
    d[:8] = b"SPL V1  "
    for o in (8, 12, 0x50, 0x54):
        struct.pack_into("<i", d, o, -1)
    struct.pack_into("<H", d, 0x1C, 4)
    struct.pack_into("<I", d, 0x34, 1)
    struct.pack_into("<IHI", d, 0x64, 0x72, 1, 0x9A)
    struct.pack_into("<BxH8sBxHHH", d, 0x72, 1, 4, b"", 1, 100, 1, 0)
    struct.pack_into("<HHHH", d, 0x72 + 0x1E, len(efs), 0, 0, 0)
    struct.pack_into("<H", d, 0x98, 1)
    for op, a, b, modo, dura, *res in efs:
        e = bytearray(48)
        struct.pack_into("<HBBiiBBIBB", e, 0, op, 2, 0, a, b, modo, 0, dura, 100, 0)
        e[20:28] = (res[0] if res else "").encode().ljust(8, b"\0")
        d += e
    return bytes(d)


def bichos(copia):
    x = mm.gm.Leitor(copia)
    molde, falas = mm.alvo(x, "a"), [i for i, z in enumerate(x.tlk) if re.fullmatch(r"[A-Z][a-z]{5,9}", z)][:3]
    faz = lambda n, efs=(), nome=None, **k: bytearray(t.bicho(molde, n, efs, {0x53: 4, 0x52: 10, 0x234: 3}, vida=(9000, 9000), lado=255, **k))  # noqa: E731
    out = {"uvpb": faz("uvpb", t.IMORTAL, itens=[(t.ARMA1, t.ESPADA)]), "uvpk": faz("uvpk")} | {f"uvpi{i}": faz(f"uvpi{i}", [(20, 0, 0)]) for i in (1, 2)}
    struct.pack_into("<II", out["uvpb"], 8, falas[0], falas[0])
    return {f"{n}.cre": bytes(b) for n, b in out.items()} | {f"{n.lower()}.spl": magia(e) for n, e in TESTE.items()}, x.tlk[falas[0]]


def esperado(i, nivel):
    """os inatos do i-esimo dos seis (1 a 6) neste nivel"""
    return [f"UVS{i}F", f"UVS{i}H"] if nivel > 2 or i not in (1, 2, 4) else [f"UVS{i}H"]


def no_nivel(gam, nivel):
    """o .gam com a equipe inteira neste nivel"""
    b = bytearray(gam)
    o, n = struct.unpack_from("<II", b, 0x20)
    for i in range(n):
        b[struct.unpack_from("<I", b, o + 0x160 * i + 4)[0] + 0x234] = nivel
    return bytes(b)


def eu(i, acao):
    return E(f'ActionOverride(Player{i + 1},{acao})')


def sobre(magia_, *quem):
    return " ".join(eu(i, f'ApplySpellRES("{magia_}",Myself)') for i in quem)


def nasce(n, i, dx, dy=0):
    return eu(i, f'CreateCreatureObjectOffset("{n}",Myself,[{dx}.{dy}])')


def fases(caso):
    salva = lambda n: [(300, E("SaveGame(1)")), (2500, f"uvLog('salvo {n}.')")]  # noqa: E731
    # na estrada: junto da casa o Rafael nascia espremido entre a parede e os outros, andava e nunca chegava a lancar (partida de 31/12)
    x0, y0, dx = (1000, 560, 60) if caso == "olhos" else (1150, 580, 50)
    lugar = " ".join(eu(i, f"JumpToPoint([{x0 + dx * (i % 3)}.{y0 + dx * (i // 3)}])") for i in range(6))
    ini = [(2500, E("EndCutSceneMode()")), (2500, lugar), (5000, "uvLog('comeca')")]
    if caso == "nivel1":
        return ini + salva("nivel1") + [(500, "uvLog('fim')")]
    if caso == "olhos":
        return ini + [(800, sobre("UVTCEG", V)), (2500, nasce("uvpi1", V, 160) + " " + nasce("uvpi2", R, -160)), (4000, eu(V, 'SpellRES("UVS3H",Myself)')), *salva("cega"),
                      (9000, eu(V, 'Attack("uvpi1")') + " " + eu(R, 'Attack("uvpi2")')), (6000, "uvCaixa()"), (1000, "uvCaixa()"), (500, "uvLog('fim')")]
    # o Rafael e o Player1, quem executa o console: a ordem dele vai por ultimo e sozinha, porque a do vizinho, dada logo depois, apaga a que ele ainda nao comecou (partida de 31/12)
    lanca = lambda x, alvos: [(1500, " ".join(eu(i, f'SpellRES("UVS{i + 1}{x}",{z})') for i, z in enumerate(alvos) if i)), (4500, eu(R, f'SpellRES("UVS1{x}",{alvos[0]})'))]  # noqa: E731
    return ini + [*salva("entrega"), (1500, nasce("uvpi1", A, 120) + " " + nasce("uvpi2", A, 350, -170)), (1000, sobre("UVTFER", K) + " " + sobre("UVTARR", B)), (1500, sobre("UVTSIL", R)),
                  *lanca("H", ("Player4", "Player1", "Myself", "Myself", "Player2", "Myself")), (300, "uvCaixa()"), (300, "uvLog('poderes')"), *salva("poderes"),
                  (1000, E('ActionOverride("uvpi2",ApplySpellRES("UVTDRE",Myself))')), (1500, sobre("UVTDRE", R)), (2500, nasce("uvpk", K, 0, -110) + " " + nasce("uvpb", B, 60)),
                  *lanca("F", ("Player6", "Player5", "Myself", "Player2", '"uvpk"', '"uvpb"')), (300, "uvCaixa()"), *salva("feiticos"),
                  (200, sobre("UVTDAN", V)), (4500, E('ActionOverride("uvpb",Attack(Player6))')), (300, "uvCaixa()"), (9000, E('ActionOverride("uvpb",Attack(Player2))')), (300, "uvCaixa()"),
                  (800, sobre("UVTAZA", A, L)), (2500, " ".join(E(f'ActionOverride("uvpk",ApplySpellRES("{m}",{z}))') for m, z in (("SPPR105", "Player2"), ("SPPR105", "Myself"), ("SPWI116", "Player4"), ("SPWI116", "Myself")))), *salva("resiste"),
                  (300, E('ActionOverride("uvpb",DestroySelf())')), (300, E('ActionOverride("uvpk",DestroySelf())')), (1500, sobre("UVTCON", B, L)), (10000, sobre("UVTQUB", L) + " " + sobre("UVTQUD", B)), *salva("quase"), (500, "uvLog('fim')")]

def ler(ficha):
    """{efeitos: [(op, p1, p2, recurso, fonte)], vida, inatos: {nome: (prontos, sabidos)}, spec, nivel}"""
    c = lambda b: b.split(b"\0")[0].decode("latin1").upper()  # noqa: E731
    o, n = struct.unpack_from("<II", ficha, 0x2C4)
    efs = [(*struct.unpack_from("<I", ficha, z + 8), *struct.unpack_from("<iI", ficha, z + 0x14), c(ficha[z + 0x28:z + 0x30]), c(ficha[z + 0x8C:z + 0x94]), c(ficha[z + 0xA0:z + 0xC0])) for z in range(o, o + 264 * n, 264)]
    ko, kn, _, _, mo, mn = struct.unpack_from("<6I", ficha, 0x2A0)
    sabe = [c(ficha[ko + 12 * i:ko + 12 * i + 8]) for i in range(kn)]
    pronto = [c(ficha[mo + 12 * i:mo + 12 * i + 8]) for i in range(mn) if struct.unpack_from("<I", ficha, mo + 12 * i + 8)[0] & 1]
    return {"efs": efs, "vida": struct.unpack_from("<h", ficha, 0x24)[0], "sabe": sabe, "pronto": pronto, "spec": ficha[0x274], "nivel": ficha[0x234], "estado": struct.unpack_from("<I", ficha, 0x20)[0], "con": ficha[0x23D], "classe": ficha[0x273]}


def vida_na_tela(x, tabela):
    """a vida que o jogo mostra: o save guarda a vida SEM o bonus de Constituicao (31/12: a Bodil viva, com 1 na tela, estava gravada com -4). So para classe simples, que e o caso dos seis"""
    linha = next(z.split() for z in tabela.splitlines() if z.split()[:1] == [str(x["con"])])
    return x["vida"] + int(linha[2 if x["classe"] in (2, 6, 12) else 1]) * x["nivel"]


def saves(pasta):
    """[{"equipe": [6 leituras], "area": {nome: leitura}}], do primeiro save ao ultimo"""
    out = []
    for s in sorted(pasta.glob("s[0-9]"), key=lambda z: int(z.name[1:])):  # cada pasta tem tambem os saves de antes: vale o mais novo
        for z in sr.em_ordem(s.glob("000000001-*"))[-1:]:
            gam = next(f for f in z.iterdir() if f.name.lower() == "baldur.gam").read_bytes()
            o, n = struct.unpack_from("<II", gam, 0x20)
            onde = [struct.unpack_from("<II", gam, o + 0x160 * i + 4) for i in range(n)]
            out.append({"equipe": [ler(gam[a:a + k]) for a, k in onde], "area": {k: ler(v) for k, v in t.pr.por_nome(z).items() if k.startswith("uvp")}})
    return out


def julgar(ss, caixa, nome, tabela):
    """[(certo? ou None, texto)]"""
    if len(ss) < 5:
        yield None, f"so {len(ss)} de 5 saves"
        return
    ent, pod, fei, res, qua = ss
    tem = lambda s, i, fonte, *v: any(e[4] == fonte and e[:len(v)] == v for e in s["equipe"][i]["efs"])  # noqa: E731
    for i, q in enumerate(NOMES):
        x = ent["equipe"][i]
        todos = [z for z in x["sabe"] if re.fullmatch("UVS[1-6][HF]", z)]
        yield x["nivel"] == 3 and sorted(todos) == esperado(i + 1, 3), f"{q} no nivel {x['nivel']}: recebeu {todos}, uma vez cada"
        yield all(pod["equipe"][i]["pronto"].count(f"UVS{i + 1}{z}") == n for z, n in (("H", 0), ("F", 1))) and f"UVS{i + 1}F" not in fei["equipe"][i]["pronto"], f"{q}: lancou o poder e o feitico, 1 vez por dia"
    yield [x["spec"] for x in ent["equipe"]] == [0] * 5 + [236], "o numero 236 so na Bodil"
    yield tem(ent, R, "UVS1P", 101, 0, 38) and tem(pod, R, "UVTSIL", 91) and not any(e[0] == 38 for e in pod["equipe"][R]["efs"]), "Voz que se Sente: o silencio chegou e nao pegou"
    yield tem(pod, A, "UVS1H", 190, 2) and tem(pod, A, "UVS1H", 189, 2), "Luz de Prata na Astrid: 2 pontos mais cedo na arma e ao conjurar"
    yield tem(fei, B, "UVS1F", 101, 0, 24) and tem(fei, B, "UVS1V", 18, 5), "Cancao de Ilivarra na Bodil: sem medo e 5 de vida"
    yield fei["equipe"][R]["nivel"] == ent["equipe"][R]["nivel"] and tem(fei, R, "UVTDRE", 91) and not any(e[0] == 216 for e in fei["equipe"][R]["efs"]) and any(e[0] == 216 for e in fei["area"].get("uvpi2", {"efs": []})["efs"]), "Folha que Nao Seca: o dreno nao pegou no Rafael e pegou no inimigo"
    yield fei["equipe"][K]["vida"] > pod["equipe"][K]["vida"] or res["equipe"][K]["vida"] > pod["equipe"][K]["vida"], f"Espirito que Cura na Kaira: {pod['equipe'][K]['vida']}, {fei['equipe'][K]['vida']}, {res['equipe'][K]['vida']} de vida"
    outro = res["area"].get("uvpk", {"efs": []})
    planta = lambda x: [e[0] for e in x["efs"] if e[4] == "SPPR105" and e[0] in (0, 126, 154)]  # noqa: E731
    yield not planta(res["equipe"][L]) and 154 in planta(outro), f"Passo da Mata: Emaranhar na Elowen {planta(res['equipe'][L])}, no inimigo {planta(outro)}"
    yield tem(ent, V, "UVS3P", 91, 10), "Ouvir a Rocha: +10 em achar armadilhas"
    yield tem(fei, V, "UVS3F", 185) and res["equipe"][V]["vida"] == ent["equipe"][V]["vida"], f"Entrar na Pedra: parada, e o golpe de 500 nao a feriu ({res['equipe'][V]['vida']} de vida)"
    inv = lambda n: [e[0] for e in pod["area"].get(n, {"efs": []})["efs"] if e[0] == 20]  # noqa: E731
    yield ({"uvpi1", "uvpi2"} <= set(pod["area"]) or None) and (not inv("uvpi1") and bool(inv("uvpi2"))), "Olho na Palma: o invisivel de perto apareceu, o de longe nao"
    yield tem(fei, L, "UVS4F", 0, 1) and tem(fei, L, "UVS4F", 325, 1), "Elo do Guardiao na Elowen: +1 na armadura e nas salvaguardas"
    dorme = lambda x: any(e[0] == 39 for e in x["efs"])  # noqa: E731
    yield not dorme(res["equipe"][A]) and dorme(outro), f"Vigilancia: Dormir na Astrid {dorme(res['equipe'][A])}, no inimigo {dorme(outro)}"
    yield tem(pod, L, "UVS5H", 37, 5), "Voz na Mente na Elowen: +5 contra feitico"
    yield tem(ent, K, "UVS5P", 33, 1), "A Taca que Nao Seca: +1 contra morte"
    k, dano = fei["area"].get("uvpk"), [int(x) for x in re.findall(r"Kaira[^\n]{0,30}causou (\d+) de dano", caixa)][:1]
    yield (1 <= dano[0] <= 18 and any(e[0] == 24 for e in k["efs"])) if k and dano else None, f"Sussurro sem Boca: {dano} de dano (3d6, ou metade) e medo {any(e[0] == 24 for e in k['efs']) if k else '?'}"
    antes = [int(x) for x in re.findall(r"Bodil[^\n]{0,40}Dano Sofrido \((\d+)\)", caixa)][:1]
    curou = pod["equipe"][B]["vida"] - ent["equipe"][B]["vida"] + antes[0] if antes else 0
    mais = ent["equipe"][B]["nivel"] // 2
    yield 1 + mais <= curou <= 10 + mais if antes else None, f"Dor que Sustenta: levou {antes}, recuperou {curou} (1d10 + {mais})"
    b = fei["area"].get("uvpb")
    yield (any(e[:2] == (54, -5) for e in b["efs"]) and any(e[:3] == (178, 236, 6) for e in b["efs"])) if b else None, "Desafio da Tribo: -5 no desafiado, com a excecao da Bodil"
    contra, alvo = {"Bodil": set(), "Elowen": set()}, None
    for linha in re.findall(rf"CAIXA \S*{nome}\S*: .*", caixa.rsplit("UVREF salvo feiticos", 1)[-1]):  # a caixa repete as linhas velhas a cada leitura: o alvo e o do ultimo "Atacando"
        if m := re.search(r"Atacando (\w+)", linha):
            alvo = m[1]
        elif (m := re.search(r"Roll:.*\+Special Target:(-?\d+)", linha)) and alvo in contra:
            contra[alvo].add(int(m[1]))
    contra = [contra["Bodil"], contra["Elowen"]]
    yield (contra[0] == {5} and contra[1] == {0}) if contra[0] and contra[1] else None, f"Desafio: na conta do jogo, contra a Bodil {sorted(contra[0])}, depois contra a Elowen {sorted(contra[1])}"
    q, sem = qua["equipe"][B], qua["equipe"][L]
    morta = lambda x: bool(x["estado"] & 0x800)  # noqa: E731
    chegou = tem(qua, B, "UVTDEP", 91) or morta(q) or None  # a morte apaga a marca: morta e ERRO, e nao falta de prova
    fica, cai = vida_na_tela(q, tabela), vida_na_tela(sem, tabela)
    yield chegou and fica == 1 and not morta(q) and any(e[0] == 206 and e[3] == "UVS6V" for e in q["efs"]) and cai <= 0 and morta(sem), f"Levanta ou Morre: abaixo de um quarto, mais um golpe de 500: a Bodil fica com {fica} de vida, a Elowen com {cai} (morta: {morta(sem)}); e so amanha de novo"

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    o.copia, o.destino = o.copia.resolve(), o.destino.resolve()
    if not o.copia.name.startswith("_prova"):
        ap.error("so em copia _prova-*")
    postos, nome = bichos(o.copia)
    if not o.so_comparar:
        with tempfile.TemporaryDirectory(dir=Path.home() / ".cache") as tmp:
            base = Path(tmp) / "000000007-Prova"
            base.mkdir()
            gente = [pe.ficha(o.copia, n) for n in g.NUM]
            for f in p.BASE.iterdir():
                (base / f.name).write_bytes(mm.forte(pe.com_equipe(f.read_bytes(), gente)) if f.name.lower() == "baldur.gam" else f.read_bytes())
            grava = lambda *ns: " ".join(f"log:UVREF.salvo.{n}[.] foto:{n} saves:s{i},0" for i, n in enumerate(ns))  # noqa: E731
            passos = {"nivel1": f"{grava('nivel1')} {p.FIM}", "poderes": f"{grava('entrega', 'poderes', 'feiticos', 'resiste', 'quase')} {p.FIM}", "olhos": f"{grava('cega')} log:UVREF.CAIXA foto:luta {p.FIM}"}
            joga = lambda casos, de: p.rodar(o.copia, o.destino, {c: fases(c) for c in casos}, {c: passos[c] for c in casos}, base=de, juntos=2, extra=MEDE, postos={o.copia / "override" / n: b for n, b in postos.items()})  # noqa: E731
            r = joga(("nivel1", "olhos"), base)
            um = sr.mais_novo((o.destino / "nivel1/s0").glob("000000001-*"))
            if um:
                tres = Path(tmp) / "tres/000000007-Prova"
                shutil.copytree(um, tres)
                gam = next(f for f in tres.iterdir() if f.name.lower() == "baldur.gam")
                gam.write_bytes(no_nivel(gam.read_bytes(), 3))
                r |= joga(("poderes",), tres)
        print(*(f"{c}: {z}" for c, x in r.items() for z in x if z.startswith(("ERRO", "nao"))), sep="\n")
    log = {c: (o.destino / c / "jogo.log").read_text(errors="replace") if (o.destino / c / "jogo.log").exists() else "" for c in ("poderes", "olhos")}
    js = list(julgar(saves(o.destino / "poderes"), log["poderes"], nome, mm.gm.Leitor(o.copia).ler("hpconbon", "2da").decode("latin1")))
    um = saves(o.destino / "nivel1")
    for i, x in enumerate(um[0]["equipe"] if um else []):
        tem = sorted(z for z in x["sabe"] if re.fullmatch("UVS[1-6][HF]", z))
        js.append((x["nivel"] == 1 and tem == esperado(i + 1, 1), f"{NOMES[i]} no nivel {x['nivel']}: tem so {tem}"))
    if not um:
        js.append((None, "a partida do nivel 1 nao salvou"))
    golpes = {q: len(re.findall(rf"CAIXA \S*{q}\S*[^\n]*?Roll:", log["olhos"])) for q in ("Valkyrja", "Rafael")}
    js.append((golpes["Valkyrja"] > 0 and not golpes["Rafael"], f"De Olhos Fechados: golpes no invisivel, Valkyrja cega {golpes['Valkyrja']}, Rafael {golpes['Rafael']}"))
    print(*(f"{'SEM PROVA' if ok is None else 'ok' if ok else 'ERRO':9} {z}" for ok, z in js), sep="\n")
    return 2 if any(ok is None for ok, _ in js) else int(not all(ok for ok, _ in js))


if __name__ == "__main__":
    sys.exit(main())
