#!/usr/bin/env python3
"""provar_estados.py - P391, componente 2790, em partida: o roteiro muda de verdade com o estado que voltou? Antes e depois na mesma rodada, no lugar aberto (BG5600).

  mago   roteiro do SCS (dw#mgNNN; quem e o mago, mago_que_petrifica escolhe), so com 6 Carne para Pedra na memoria, contra um da equipe: imune (Protecao contra Petrificacao), o velho repete e o novo para no 1o;
         contra quem nao tem o estado mas nao vira pedra (efeito 101), o novo continua a lancar (controle: a pergunta nao calou o mago). O roteiro so petrifica quem tem salvaguarda acima de 6: alvo com 20
  genio  Nazramu ferido: em nevoa, o velho ataca; o novo nao ataca enquanto ela dura. Conta ATAQUES (roteiro no alvo): em nevoa o golpe acerta com 0 de dano
  bodhi  vida que volta por segundo, com o anel dobrado e com um so
         Quem ninguem da equipe ve volta 3 vezes mais devagar (31/12): a Bodhi fica ao lado do protagonista
  bardo  Eldoth na equipe, com arco e sem sair do lugar, 3 inimigos em fila: o velho atira no 3o mais perto, o novo no 1o; mandado cantar, o novo canta e atira
O roteiro, a ficha e o feitico de antes saem da copia de seguranca do WeiDU (univo_eet/backup/2790), com outro nome.
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_estados.py COPIA DESTINO [--so-comparar]      ~3,5 min; COPIA ja com o 2790
Saida 0 = tudo como a regra; 1 = algo diferente; 2 = falta prova.
"""
import argparse
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import classes_do_livro as cl  # noqa: E402
import equipe_padrao as ep  # noqa: E402
import estados_certos as ec  # noqa: E402
import lugar_aberto as la  # noqa: E402
import medir_estados as me  # noqa: E402
import provar_invocados as pi  # noqa: E402
from lojas_itens import Leitor  # noqa: E402
import saves_rapidos as sr  # noqa: E402

q, E = pi.q, pi.E
EQUIPE, NEUTRO, INIMIGO, VIDA = 2, 128, 255, 3000
SCRIPTS = (0x248, 0x250, 0x258, 0x260, 0x268)
SALVA = E("SaveGame(1)")
SONDA = 'IF\n  True()\nTHEN\n  RESPONSE #100\n    SetGlobal("%s","GLOBAL",1)\nEND\n\n'
# todo golpe conta: AttackedBy pelo NOME nunca respondeu (01/01/2027: a foto mostra o golpe do genio e a conta ficou em 0). Inimigo de fora na cena
# (os lobos de 01/01, que bateram 4 vezes no alvo) se ve no save, e a cena fica sem prova: estranhos()
CONTADOR = 'IF\n  AttackedBy([ANYONE],DEFAULT)\nTHEN\n  RESPONSE #100\n    IncrementGlobal("UVATACOU","GLOBAL",1)\nEND\n\n'
CONTA = lambda nome: me.ef(265, 1, 1, rec=nome, alvo=1)  # noqa: E731


def nome_em(d, lugar, nome):
    d[lugar:lugar + 8] = nome.upper().encode().ljust(8, b"\0")


def guardado(copia, nome):
    """o arquivo como era antes do 2790"""
    return next(p for p in (copia / "univo_eet/backup/2790").iterdir() if p.name.lower() == nome).read_bytes()


def com_conta(spl, nome):
    """o feitico de um degrau so, mais um efeito que soma 1 na variavel global a cada lancamento"""
    b = bytearray(spl)
    oh, n, _ = struct.unpack_from("<IHI", b, 0x64)
    if n != 1:
        raise ValueError("feitico com mais de um degrau")
    struct.pack_into("<H", b, oh + 0x1E, struct.unpack_from("<H", b, oh + 0x1E)[0] + 1)
    return bytes(b) + CONTA(nome)


def ficha(d, nome, lado, troca=None, vida=None, scripts=None):
    """a criatura do jogo com nome de prova; troca = {roteiro: roteiro}; scripts = os unicos que ficam"""
    b = bytearray(d)
    b[0x270] = lado
    b[0x280:0x2A0] = nome.encode().ljust(32, b"\0")
    nome_em(b, 0x2CC, "")  # sem conversa
    if vida:
        struct.pack_into("<HH", b, 0x24, *vida)
    for o in SCRIPTS:
        s = b[o:o + 8].split(b"\0")[0].decode("latin1").lower()
        if scripts is not None and s not in scripts:
            nome_em(b, o, "")
        elif s in (troca or {}):
            nome_em(b, o, troca[s])
    return bytes(b)


def depressa(d):
    """5 ataques por rodada, no velho e no novo: com 1, a janela dava 0 a 3 golpes e a cena ficava sem prova por acaso (31/12)"""
    b = bytearray(d)
    b[0x53] = 5
    return bytes(b)


def so_petrifica(d):
    """na memoria, so os lugares do 6o circulo, todos com Carne para Pedra"""
    b = bytearray(d)
    o, n = struct.unpack_from("<II", b, 0x2B0)
    for z in range(o, o + 12 * n, 12):
        sexto = b[z:z + 5].lower() == b"spwi6"
        if sexto:
            nome_em(b, z, "spwi604")
        struct.pack_into("<I", b, z + 8, int(sexto))
    return bytes(b)


def mago_que_petrifica(l, tem_antes):
    """(ficha, roteiro): mago de gente, nivel 20, 6 lugares no 6o circulo, com roteiro do SCS que lanca Carne para Pedra (2604) e que o 2790 mudou.
    Pelo conteudo: o SCS sorteia as magias a cada instalacao, e na _prova-zero o dw#mg149 do fsmage04 nao tem a 2604 (01/01/2027)"""
    for n in sorted(l.nomes("cre"), key=lambda n: (n != "fsmage04", n)):
        d = l.ler(n, "cre")
        if not d or len(d) < 0x2D4 or d[0x234] != 20 or d[0x273] != 1 or not 0x6000 <= struct.unpack_from("<H", d, 0x28)[0] < 0x6300:
            continue
        o, m = struct.unpack_from("<II", d, 0x2B0)
        if sum(d[z:z + 5].lower() == b"spwi6" for z in range(o, o + 12 * m, 12)) < 6:
            continue
        for s in (d[o:o + 8].split(b"\0")[0].decode("latin1").lower() for o in SCRIPTS):
            if s.startswith("dw#mg") and f"{s}.bcs" in tem_antes and b"2604" in (l.ler(s, "bcs") or b""):
                return n, s
    raise LookupError("nenhum mago de nivel 20 com roteiro que lance Carne para Pedra: a prova do mago nao mede nada nesta copia")


def lancou(cre):
    o, n = struct.unpack_from("<II", cre, 0x2B0)
    return sum(1 for z in range(o, o + 12 * n, 12) if cre[z:z + 7].lower() == b"spwi604" and not struct.unpack_from("<I", cre, z + 8)[0] & 1)


def flecha_comum(cre):
    """a ficha com flecha que so fere na hora: a AROW14 do Eldoth envenena por 40 s, e o veneno de uma fase cai na conta da seguinte (02/01/2027, tres vermelhas falsas)"""
    b = bytearray(cre)
    o, n = struct.unpack_from("<II", b, 0x2BC)
    for z in range(o, o + 20 * n, 20):
        if b[z:z + 4].lower() == b"arow":
            nome_em(b, z, "arow01")
    return bytes(b)


def montar(copia):
    l = Leitor(copia)
    molde = q.mm.alvo(q.mm.gm.Leitor(copia), "a")
    boneco = lambda n, lado, **k: q.bicho(molde, n, {0x270: lado, 0x271: 1, 0x234: 9, 0x273: 2}, **k)  # noqa: E731

    def cheio(n, lado):
        b = bytearray(boneco(n, lado))
        struct.pack_into("<HH", b, 0x24, VIDA, VIDA)
        b[0x54:0x59] = bytes([20] * 5)
        if lado == EQUIPE:
            nome_em(b, SCRIPTS[-1], "uvconta")
        return bytes(b)
    baf = lambda texto: b"SC\n" + ep.compilar(copia, texto) + b"SC\n"  # noqa: E731
    arq = {f"{n}.cre": cheio(n, lado) for n, lado in {"uvqalvo": EQUIPE, "uvqi1": INIMIGO, "uvqi2": INIMIGO, "uvqi3": INIMIGO}.items()}
    quem, dele = mago_que_petrifica(l, {p.name.lower() for p in (copia / "univo_eet/backup/2790").iterdir()})
    print(f"mago da prova: {quem}, roteiro {dele}")
    mago = so_petrifica(l.ler(quem, "cre"))
    for n, s in {"uvqmv": "uvmagov", "uvqmn": dele}.items():
        arq[f"{n}.cre"] = ficha(mago, n, INIMIGO, {dele: s}, (400, 400), (dele,))
    genio = l.ler("bdnazram", "cre")
    for n, s in {"uvqgv": "uvgeniov", "uvqgn": "bddjinno"}.items():
        arq[f"{n}.cre"] = depressa(ficha(genio, n, INIMIGO, {"bddjinno": s}, (30, 83)))
    for n, d in {"uvqbv": guardado(copia, "c6bodhi.cre"), "uvqbn": l.ler("c6bodhi", "cre")}.items():
        arq[f"{n}.cre"] = ficha(d, n, NEUTRO, vida=(20, 183), scripts=())
    bardo = bytearray(flecha_comum(ficha(l.ler("eldoth", "cre"), "uvqeld", NEUTRO, vida=(400, 400), scripts=())))
    bardo[0x52] = 256 - 20
    struct.pack_into("<h", bardo, struct.unpack_from("<I", bardo, 0x2B8)[0] + 4, -1)  # de escudo nao se puxa o arco (31/12: preso no lugar com a espada, 0 golpe)
    arq["uvqeld.cre"] = depressa(bardo)
    arq["uvmagov.bcs"] = guardado(copia, f"{dele}.bcs")
    arq["uvgeniov.bcs"] = l.ler("bddjinno", "bcs").replace(b"BDGASFOR", b"UVGASFOR")
    arq["uvbardov.bcs"] = guardado(copia, "bdeldotc.bcs")
    arq["uvgasfor.spl"] = com_conta(guardado(copia, "bdgasfor.spl").replace(b"BDGASFOR", b"UVGASFOR"), "UVNEVOAV")
    arq["bdgasfor.spl"] = com_conta(l.ler("bdgasfor", "spl"), "UVNEVOAN")
    b = type("B", (), {"l": l})
    um = lambda *es: cl.cabeca([(1, b"".join(es))], alvo=5, alcance=1)  # noqa: E731
    arq["uvqcanta.spl"] = um(me.ef(326, ec.nomes(b)["BARD_SONG"], min(ec.linhas_do_estado(ec.linhas(b))), rec="uvqsim"))
    arq["uvqsim.spl"] = um(me.ef(265, 1, 1, rec="UVCANTOU"))
    arq |= {"uvconta.bcs": baf(CONTADOR), "uvsclas.bcs": baf(SONDA % "UVSCLAS"), "uvsdef.bcs": baf(SONDA % "UVSDEF")}
    arq["uvqfirme.spl"] = um(me.ef(101, 0, 134, 0, 600))
    arq["uvqpreso.spl"] = um(me.ef(126, 0, 1, 0, 600))
    return arq | {pi.AREA: pi.area_da_prova(l)}


# o 1o bloco do roteiro dele poe BDAI_SKILL_MODE em 3 (cantar), e cantando o velho e o novo atacam igual: em tres rodadas a cena do tiro nao mediu diferenca nenhuma (01/01/2027)
SO_ATIRA = " ".join(E(f'ActionOverride("uvqeld",SetGlobal("{n}","LOCALS",{x}))') for n, x in {"BDAI_INIT_NPC": 1, "BDAI_ATTACK_MODE": 2, "BDAI_DISABLE_ITEMS": 1, "BDAI_SKILL_MODE": 0}.items())
TIRO = 50000  # ele leva uns 15 s ate a 1a flecha: com 20 s o velho so comecava a mirar o 3o e saia 0, 0, 0 (01/01/2027, duas vezes)
# a espera de cada fase vem DEPOIS dela: sem parar o roteiro antes do save, as flechas do velho durante o save caiam na conta do novo (01/01/2027: 164, 0, 83)
CALA = (3000, E('ActionOverride("uvqeld",ChangeAIScript("",CLASS))') + " " + E('ActionOverride("uvqeld",ClearActions(Myself))'))
CENAS = {"v": 1, "n": 1, "c": 3}


def fases(caso):
    nasce = lambda n, x, y=250: E(f'ActionOverride(Player1,CreateCreature("{n}",[{x}.{y}],0))')  # noqa: E731
    some = lambda *ns: " ".join(E(f'ActionOverride("{n}",DestroySelf())') for n in ns)  # noqa: E731
    aplica = lambda s, n: E(f'ApplySpellRES("{s}","{n}")')  # noqa: E731
    fim = [(2500, "uvLog('salvo.')"), (400, "uvLog('fim')")]
    # o protagonista fica fora da vista de todos: ao lado da cena ele matou o mago (31/12)
    comeco = la.fases(E("ActionOverride(Player1,JumpToPoint([150.850]))"))

    def mago(m, imune):
        return [(800, aplica("spwi108", "uvqalvo") if imune else aplica("uvqfirme", "uvqalvo")), (28000, nasce(m, 1050)), (2500, SALVA), (500, some(m) + " uvLog('cena0.')")]
    if caso in "vn":
        m, g = f"uvqm{caso}", f"uvqg{caso}"
        return [*comeco, (1500, nasce("uvqalvo", 810) + " " + nasce(f"uvqb{caso}", 300, 850)), (300, SALVA), *mago(m, True),
                (300, "uvLog('antes ' .. uvLe('UVATACOU') .. '.')"), (13000, nasce(g, 890)), (300, "uvLog('atacou ' .. uvLe('UVATACOU') .. '.')"), (300, f"uvLog('nevoa ' .. uvLe('UVNEVOA{caso.upper()}') .. '.')"), (2500, SALVA), *fim]
    atira = lambda i, s: [(300, E("ActionOverride(\"uvqeld\",ClearActions(Myself))") + " " + SO_ATIRA), (TIRO, E(f'ActionOverride("uvqeld",ChangeAIScript("{s}",CLASS))')), CALA, (2500, SALVA), (200, f"uvLog('cena{i}.')")]  # noqa: E731
    poe = lambda s, onde: E(f'ActionOverride("uvqeld",ChangeAIScript("{s}",{onde}))')  # noqa: E731
    sonda = [(4000, poe("uvsclas", "CLASS") + " " + poe("uvsdef", "DEFAULT")), (500, "uvLog('ia ' .. tostring(game:GetPartyAI()) .. ' classe ' .. uvLe('UVSCLAS') .. ' padrao ' .. uvLe('UVSDEF') .. '.') if not game:GetPartyAI() then game:ToggleAI() end"),
             (4000, "uvLog('ligada')"), (500, "uvLog('ia ' .. tostring(game:GetPartyAI()) .. ' classe ' .. uvLe('UVSCLAS') .. ' padrao ' .. uvLe('UVSDEF') .. '.')"), (500, poe("", "DEFAULT"))]
    return [*comeco, (1500, nasce("uvqalvo", 810)), *mago("uvqmn", False), (300, some("uvqalvo")),
            (1500, nasce("uvqeld", 750)), (1500, E('ActionOverride("uvqeld",JoinParty())')), *sonda, (500, aplica("uvqpreso", "uvqeld")),
            (800, " ".join(nasce(f"uvqi{i + 1}", 860 + 60 * i) for i in range(3))), *atira(1, "uvbardov"), *atira(2, "bdeldotc"),
            (3000, E('ActionOverride("uvqeld",SetGlobal("BDAI_SKILL_MODE","LOCALS",3))') + " " + poe("bdeldotc", "CLASS")), *[(3000, aplica("uvqcanta", "uvqeld"))] * 6, (300, "uvLog('cantou ' .. uvLe('UVCANTOU') .. '.')"), (2500, SALVA), *fim]


def vida(f):
    return struct.unpack_from("<h", f, 0x24)[0]


def estranhos(outros):
    """inimigos de fora da cena; COPY e a imagem que o proprio genio faz dele"""
    return [f for f in outros if f[0x270] >= 200 and f[0x280:0x2A0].split(b"\0")[0] != b"COPY"]


def ler(destino, caso):
    """[(relogio, {nome: ficha; "estranhos": [fichas]})]"""
    return [(sr.relogio(s), {**{n: f for n, (_, _, f) in g.items()}, "estranhos": estranhos(o)}) for s in sr.em_ordem((destino / caso / "s0").glob("000000001-*")) for g, o in [pi.gente(s)]]


def numero(linhas, nome):
    return next((int(x.split()[1].rstrip(".")) for x in linhas if x.startswith(nome + " ")), None)


def julgar(saves, linhas):
    """[(certo? ou None = sem prova, frase)]"""
    fim = []

    def diz(certo, texto):
        fim.append((certo, texto))
    lanc, nevoa, golpe, volta = {}, {}, {}, {}
    for v in "vn":
        s = saves[v]
        if len(s) == 3:
            (t0, a), (t1, b), (_, c) = s
            lanc[v] = lancou(b[f"uvqm{v}"]) if f"uvqm{v}" in b else None
            volta[v] = (vida(b[f"uvqb{v}"]) - vida(a[f"uvqb{v}"])) / (t1 - t0) if f"uvqb{v}" in a and f"uvqb{v}" in b else None
            contas = [numero(linhas[v], x) for x in ("antes", "atacou")]
            golpe[v] = contas[1] - contas[0] if None not in contas and f"uvqg{v}" in c and not any(x.get("estranhos") for x in (a, b, c)) else None
            nevoa[v] = numero(linhas[v], "nevoa")
    c = saves["c"]
    solto = lancou(c[0][1]["uvqmn"]) if c and "uvqmn" in c[0][1] else None
    falta = None in (lanc.get("v"), lanc.get("n"), solto)
    diz(None if falta or lanc["v"] < 2 or solto < 2 else lanc["n"] <= 1, f"mago contra imune: antes {lanc.get('v')} Carne para Pedra, agora {lanc.get('n')}; contra quem nao e imune {solto}")
    falta = None in (nevoa.get("v"), nevoa.get("n"), golpe.get("v"), golpe.get("n"))
    diz(None if falta or not nevoa["n"] or not nevoa["v"] or golpe["v"] < 2 else nevoa["n"] == 1 and golpe["n"] <= 0,
        f"genio em nevoa: antes {nevoa.get('v')} nevoa(s) e {golpe.get('v')} ataque(s), agora {nevoa.get('n')} e {golpe.get('n')}")
    falta = None in (volta.get("v"), volta.get("n"))
    diz(None if falta else 3.5 <= volta["v"] <= 4.5 and 1.5 <= volta["n"] <= 2.5, "Bodhi, vida por segundo: antes %s, agora %s" % tuple(None if volta.get(v) is None else round(volta[v], 1) for v in "vn"))
    perdas = [[vida(x[1][f"uvqi{i}"]) if f"uvqi{i}" in x[1] else None for i in (1, 2, 3)] for x in c[1:]]
    if len(perdas) != 3 or any(None in p for p in perdas) or any(x.get("estranhos") for _, x in c):
        diz(None, f"bardo: saves incompletos, ou com inimigo de fora na cena {perdas}")
        return fim
    tirou = [[a - b for a, b in zip(x, y)] for x, y in zip([[VIDA] * 3, *perdas], perdas)]
    diz(None if not any(tirou[0]) else tirou[1][0] > 0 and not tirou[1][1] and not tirou[1][2] and not tirou[0][0], f"bardo, dano no 1o, 2o e 3o mais perto: antes {tirou[0]}, agora {tirou[1]}")
    canta = numero(linhas["c"], "cantou")
    diz(None if canta is None else canta > 0 and tirou[2][0] > 0, f"bardo mandado cantar: cantando em {canta} de 6 perguntas, dano {tirou[2]}")
    return fim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia = a.copia.resolve()
    if not a.copia.name.startswith("_prova") or a.copia.name == "_prova-congelada":
        ap.error("so em copia _prova-*, nunca na congelada")
    diario = a.destino / "linhas.txt"
    if not a.so_comparar:
        if not la.conferir(Leitor(a.copia)):
            sys.exit("o lugar aberto da prova mudou: rode lugar_aberto.py e escolha outro")
        shutil.rmtree(a.destino, ignore_errors=True)
        base = a.destino / "base"
        shutil.copytree(q.p.BASE, base)
        gam = q.v.gam_de(base)
        gam.write_bytes(q.mm.forte(gam.read_bytes()))
        vigia = lambda cenas: la.VAZIA + "".join(f"{f' log:UVREF.cena{i}[.]' * 2} foto:cena{i}" for i in range(cenas)) + " log:UVREF.salvo[.]" * 2 + " foto:fim saves:s0,0 log:UVREF.fim"  # noqa: E731  (o passo repetido soma os prazos: 80 s)
        saiu = q.p.rodar(a.copia, a.destino, {k: fases(k) for k in "vnc"}, {k: vigia(CENAS[k]) for k in "vnc"}, base=base, juntos=2, postos={a.copia / "override" / n: d for n, d in montar(a.copia).items()})
        diario.write_text("\n".join(f"{k}\t{x}" for k, xs in saiu.items() for x in xs), encoding="utf-8")
    linhas = {k: [x.split("\t", 1)[1] for x in diario.read_text(encoding="utf-8").splitlines() if x.startswith(k + "\t")] for k in "vnc"}
    for k, xs in linhas.items():
        print("".join(f"{k}: {x}\n" for x in xs if x.startswith(("ERRO", "nao", "ia "))), end="")
    fim = julgar({k: ler(a.destino, k) for k in "vnc"}, linhas)
    for certo, texto in fim:
        print({True: "certo", False: "ERRADO", None: "SEM PROVA"}[certo], texto)
    return 2 if any(x is None for x, _ in fim) else int(any(x is False for x, _ in fim))


if __name__ == "__main__":
    sys.exit(main())
