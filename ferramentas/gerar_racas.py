#!/usr/bin/env python3
"""gerar_racas.py - P111 e P112: as nove racas do Complete Book of Humanoids na criacao de personagem (componente 2 do univo_aparencia).

gerar_racas.py montar JOGO | instalar JOGO [--aplicar] | tirar JOGO [--aplicar] | conferir JOGO     sem --aplicar so diz o que faria
Os numeros saem de docs/racas-jogaveis.json, nenhum fica escrito aqui. O motor so conhece sete racas na criacao: as novas entram na MESMA lista como humano (sem ajuste nem dual),
e, quando a pessoa chega ao jogo, a fila da janela de aparencia entrega a raca verdadeira, os atributos, a vida, a classe de armadura e os poderes (m_uvraca.lua). Vale para a equipe inteira.
"""
import argparse
import json
import re
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gerar_aparencias as g  # noqa: E402
import iwd2_ui  # noqa: E402
from chave_jogo import K  # noqa: E402

DADOS = Path(__file__).resolve().parent.parent / "docs" / "racas-jogaveis.json"
SPL, IDS, DOISDA, BCS = 0x3EE, 0x3F0, 0x3F4, 0x3EF
# raca: (sigla das magias, numero em RACE.IDS, nome em RACETEXT, corpo em gerar_aparencias.RACAS, cor de pele rgb, texto tirado do livro)
RACAS = {
    "orc": ("ORC", 143, "ORC", (104, 128, 60), "Orcs parecem humanos primitivos, de pele verde-acinzentada e pelo grosso, um pouco curvados, com testa baixa, focinho e caninos à mostra. Vivem em tribos, em guerra quase constante com humanos, elfos, anões, goblins e outros orcs. Para eles, a maior prova é a batalha."),
    "goblin": ("GOB", 161, "GOBLIN", (120, 140, 70), "Goblins mal passam de um metro e vinte. Têm rosto achatado, nariz largo, orelhas pontudas e presas pequenas. Preferem a emboscada ao confronto e não acreditam em luta justa. Os poucos que viram aventureiros costumam ser tidos por loucos pelo próprio povo."),
    "hobgoblin": ("HOB", 111, "HOBGOBLIN", (150, 90, 60), "Hobgoblins são robustos, de pelo entre o vermelho-escuro e o cinza e dentes amarelos. Vivem numa sociedade militar, orgulhosos da posição, das bandeiras e da qualidade das armas. Ser guerreiro é a vocação mais alta que conhecem. Odeiam elfos acima de tudo."),
    "kobold": ("KOB", 112, "KOBOLD", (125, 75, 45), "Kobolds chegam a noventa centímetros. Têm couro escamoso entre o marrom-escuro e o negro-ferrugem, olhos vermelhos que brilham e dois chifres pequenos na cabeça de cão. São mestres da trapaça e das armadilhas, e não toleram piada sobre o tamanho deles."),
    "gnoll": ("GNO", 110, "GNOLL", (130, 125, 85), "Gnolls são humanoides de uns dois metros e dez com feições de hiena, pele cinza-esverdeada e uma juba curta. Vivem em bandos sob a terra ou em ruínas, onde manda o mais forte. As fêmeas lutam tão bem quanto os machos."),
    "bugbear": ("BUG", 165, "BUGBEAR", (150, 110, 60), "Bugbears são parentes gigantes e peludos dos goblins, com uns dois metros e dez, orelhas em cunha e presas longas. Enxergam e ouvem muito bem e, apesar do tamanho, andam com um silêncio espantoso. Caçadores por natureza, preferem a emboscada."),
    "meio-ogro": ("MOG", 188, "HALF_OGRE", (165, 130, 90), "Meio-ogros nascem de ogros e humanos. Têm muito do tamanho e da força do lado ogro e boa parte da razão do lado humano. Medem de dois metros e dez a dois e quarenta e parecem humanos enormes e feios, o que lhes facilita achar lugar entre as pessoas."),
    "ogro": ("OGR", 113, "OGRE", (165, 140, 70), "Ogros passam de dois metros e setenta. Têm couro amarelo-opaco coberto de verrugas escuras, olhos roxos e cabelo comprido e oleoso. Vivem de emboscada e saque, comem de tudo e cobiçam o que veem. São fortes como poucos, e pouco dados a conversa."),
    "ogro mago": ("OGM", 192, "OGRE_MAGE", (80, 110, 160), "Ogros magos têm pele azul ou verde-clara, chifres de marfim na testa, unhas negras e olhos escuros de pupila branca, e passam de três metros. Mais espertos que os ogros comuns, moram em fortalezas ou cavernas e temem acima de tudo perder a honra."),
}
ROTULO = {"ogro mago": "Ogro mago", "meio-ogro": "Meio-ogro"}
CLASSES = {"guerreiro": 2, "clerigo": 3, "ladrao": 4, "xama": 21, "mago": 1, "guerreiro/mago": 7, "guerreiro/clerigo": 8, "guerreiro/ladrao": 9, "guerreiro/mago/ladrao": 10, "mago/ladrao": 13, "clerigo/ladrao": 15}
ACENTO = {"clerigo": "clérigo", "ladrao": "ladrão", "xama": "xamã"}
SEM_MOTOR = {"guerreiro/xama", "xama/ladrao"}  # multiclasse que o jogo nao tem
COM_LADRAO = {4, 9, 10, 13, 15}
ATRIBUTO = (44, 15, 10, 19, 49, 6)  # efeito de cada um, na ordem do livro e da tela: FOR DES CON INT SAB CAR
LADRAO = (92, 90, 91, 59, 275)  # bolsos, fechaduras, armadilhas, furtividade, esconder; ouvir, escalar e ler o jogo nao tem
NOME_LADRAO = ("furtar bolsos", "abrir fechaduras", "achar armadilhas", "mover-se em silêncio", "esconder-se")
ANAO, GNOMO = 4, 6
SOL = ("orc", "goblin", "kobold")
TEXTOS = ("RACETEXT", "BGRACTXT", "SODRACE")  # cada campanha le a sua (coluna RACETEXT de CAMPAIGN.2DA)
CAMPANHAS = ("baldur", "baldur25", "bdbaldur")
# poderes do ogro mago: nivel -> [(magia nova, magia do jogo, a vontade)]; o voo e a metamorfose em bipede o motor nao tem
PODERES = {1: [("UVOGAS", "BDGASFOR", False)], 2: [("UVOINV", "SPWI206", True), ("UVOENC", "SPWI104", False)], 3: [("UVOSON", "SPWI116", False)], 4: [("UVOESC", "SPWI228", True)], 5: [("UVOCON", "SPWI503", False)]}


def dados():
    return json.loads(DADOS.read_text(encoding="utf-8"))["racas"]


def efeito(op, p1=0, p2=0, timing=9, dur=0, res=b"", especial=0):
    return struct.pack("<HBBiiBBIBB8sIIiii", op, 2, 1, p1, p2, timing, 2, dur, 100, 0, res, 0, 0, 0, 0, especial)


def magia(efeitos):
    """magia muda, sem icone, que so carrega efeitos para quem a recebe"""
    b = bytearray(g.magia(0, 0)[:0x9A])
    struct.pack_into("<H", b, 0x72 + 0x1E, len(efeitos))
    return bytes(b) + b"".join(efeitos)


def grande(r):
    return any("criatura grande" in x for x in r["outros"])


def da_raca(nome, r):
    """os efeitos fixos da raca (fora os atributos, que dependem da rolagem)"""
    out = [efeito(72, RACAS[nome][1], 2, timing=1)]
    if r["vida_nivel_1"]:
        out.append(efeito(18, r["vida_nivel_1"]))
    if r["ca"] < 10:
        out.append(efeito(0, r["ca"], 16))
    if any("infravisao" in x for x in r["outros"]):
        out.append(efeito(63))
    if nome in ("ogro", "meio-ogro"):
        out += [efeito(178, GNOMO, 4, especial=-4), efeito(178, ANAO, 4, especial=-4 if nome == "ogro" else -2)]
    if nome == "ogro mago":
        out += [efeito(104, 50, 2)] + [efeito(171, res=m.encode()) for m, _, _ in PODERES[1]]
    if grande(r):  # SRD 3.5, Size Modifiers: -1 no ataque e na armadura; o componente 2540 poe o mesmo nos jogos ja montados. O dano contra grandes e o 2110, pela raca
        out += [efeito(278, -1), efeito(0, -1)]
    return out


def do_ladrao(r):
    return [efeito(op, v) for op, v in zip(LADRAO, r["ladrao"]) if v]


def inata(b, nova, velha, vontade):
    """a magia do jogo em poder de nascenca; a vontade = ao usar, tira o que sobrou e devolve um"""
    b = bytearray(b)
    struct.pack_into("<H", b, 0x1C, 4)
    struct.pack_into("<I", b, 0x1E, 0)
    struct.pack_into("<I", b, 0x34, 1)
    ho, hn, fo = struct.unpack_from("<IHI", b, 0x64)
    habs, efs = [bytearray(b[ho + 40 * i:ho + 40 * i + 40]) for i in range(hn)], []
    globais = struct.unpack_from("<HH", b, 0x6E)
    glob = [bytes(b[fo + 48 * (globais[0] + i):fo + 48 * (globais[0] + i) + 48]) for i in range(globais[1])]
    for h in habs:
        n, p = struct.unpack_from("<HH", h, 0x1E)
        meus = [bytearray(b[fo + 48 * (p + i):fo + 48 * (p + i) + 48]) for i in range(n)]
        for e in meus:
            if e[0x14:0x1C].split(b"\0")[0].upper() == velha.encode():
                e[0x14:0x1C] = nova.encode().ljust(8, b"\0")
            if nova == "UVOCON" and struct.unpack_from("<H", e)[0] == 12:  # 8d8 do livro
                struct.pack_into("<i", e, 4, 0)
                struct.pack_into("<II", e, 0x1C, 8, 8)
        if vontade:
            meus = [bytearray(efeito(172, res=nova.encode(), timing=1)), bytearray(efeito(171, res=nova.encode(), timing=1))] + meus
            for e in meus[:2]:
                e[2] = 1  # quem lanca
        h[2] = 4
        struct.pack_into("<HH", h, 0x1E, len(meus), len(glob) + len(efs))
        efs += meus
    struct.pack_into("<IHIHH", b, 0x64, 0x72, hn, 0x72 + 40 * hn, 0, len(glob))
    return bytes(b[:0x72]) + b"".join(map(bytes, habs)) + b"".join(glob) + b"".join(map(bytes, efs))


def bonito(c):
    return "/".join(ACENTO.get(x, x) for x in c.split("/"))


def descricao(nome, r):
    sinal = lambda v: f"{v:+d}"  # noqa: E731
    at = ("Força", "Destreza", "Constituição", "Inteligência", "Sabedoria", "Carisma")
    t = [ROTULO.get(nome, nome.capitalize()).upper() + ": " + RACAS[nome][4], "", "Características:"]
    aj = ", ".join(f"{sinal(v)} {n}" for v, n in zip(r["ajuste"], at) if v)
    t += [f"- {aj}." if aj else "- Sem ajuste de atributo.", "- Atributos ao nascer, já com o ajuste: " + ", ".join(f"{n} {a} a {b}" for n, a, b in zip(at, r["min"], r["max"])) + ". O que passar do limite é cortado nele."]
    if r["ca"] < 10:
        t.append(f"- Classe de armadura natural {r['ca']}.")
    if r["vida_nivel_1"]:
        t.append(f"- {r['vida_nivel_1']} pontos de vida a mais no primeiro nível.")
    if any("infravisao" in x for x in r["outros"]):
        t.append("- Infravisão.")
    if nome in SOL:
        t.append("- -1 no ataque a céu aberto durante o dia.")
    if nome == "ogro":
        t.append("- -4 no ataque contra gnomos e anões.")
    if nome == "meio-ogro":
        t.append("- -4 no ataque contra gnomos e -2 contra anões.")
    if nome == "ogro mago":
        t += ["- Poderes: Forma Gasosa (nível 1); Invisibilidade à vontade e Encantar Pessoa (nível 2); Dormir e regenerar 1 ponto de vida por rodada (nível 3); Escuridão à vontade (nível 4); Cone de Frio, 8d8 (nível 5). Os demais, uma vez por dia.",
              "- Precisa do dobro da experiência para subir de nível.", "- Só tendências leais."]
    if r["ladrao"] and (l := ", ".join(f"{sinal(v)}% {n}" for v, n in zip(r["ladrao"], NOME_LADRAO) if v)):
        t.append(f"- Como ladrão: {l}.")
    if grande(r):
        t.append("- Tamanho grande: -1 no ataque e na classe de armadura, e sofre o dano que as armas causam em criaturas grandes.")
    t += ["- Classes: " + ", ".join(bonito(c) for c in [*r["niveis"], *(m for m in r["multi"] if m not in SEM_MOTOR)]) + ".", "", "Fonte: The Complete Book of Humanoids."]
    return "\n".join(t)


def pele(graus, cor):
    return min(range(256), key=lambda n: sum((a - b) ** 2 for a, b in zip(graus[n][5], cor)))


def lua(racas, graus):
    """a tabela que o m_uvraca.lua le; %uv_nX% e %uv_dX% o WeiDU troca pelos numeros dos textos"""
    nomes, um = [x[0] for x in g.RACAS], lambda v: "{ " + ", ".join(map(str, v)) + " }"
    out = "-- gerado por ferramentas/gerar_racas.py\nuvRacasNovas = {\n"
    for nome, (sigla, num, _, cor, _) in RACAS.items():
        r = racas[nome]
        ids = sorted(CLASSES[c] for c in [*r["niveis"], *r["multi"]] if c not in SEM_MOTOR)
        out += (f"  {{ corpo = {nomes.index(nome)}, raca = {num}, nome = %uv_n{sigla}%, desc = %uv_d{sigla}%, magia = 'UVR{sigla}', ladrao = {repr('UVT' + sigla) if r['ladrao'] and do_ladrao(r) else 'nil'}, pele = {pele(graus, cor)},\n"
                f"    ajuste = {um(r['ajuste'])}, min = {um(r['min'])}, max = {um(r['max'])}, classes = {{ {', '.join(f'[{i}] = true' for i in ids)} }}{', leal = true' if nome == 'ogro mago' else ''} }},\n")
    return out + "}\n"


def roteiro(estado):
    """o que depende da hora ou do nivel: um bloco por pessoa da equipe"""
    out = ""
    for p in range(1, 7):
        quem = f"Player{p}"
        out += (f"IF\n  AreaType(OUTDOOR)\n  TimeOfDay(DAY)\n  InParty({quem})\n  OR(3)\n" + "".join(f"    Race({quem},{RACAS[n][2]})\n" for n in SOL)
                + f"  !CheckSpellState({quem},UV_SOL)\nTHEN\n  RESPONSE #100\n    ActionOverride({quem},ApplySpellRES(\"UVRSOL\",Myself))\n    Continue()\nEND\n\n")
        for n in range(2, 6):
            out += (f"IF\n  InParty({quem})\n  Race({quem},OGRE_MAGE)\n  LevelGT({quem},{n - 1})\n  !CheckSpellState({quem},UV_OGRO{n})\nTHEN\n  RESPONSE #100\n"
                    f"    ActionOverride({quem},ApplySpellRES(\"UVOGM{n}\",Myself))\n    Continue()\nEND\n\n")
    return out


def magias(f, racas, estado):
    out = {}
    for nome, r in racas.items():
        out[f"UVR{RACAS[nome][0]}"] = magia(da_raca(nome, r))
        if r["ladrao"] and do_ladrao(r):
            out[f"UVT{RACAS[nome][0]}"] = magia(do_ladrao(r))
    for i, op in enumerate(ATRIBUTO):
        for v in range(2, 21):
            out[f"UVN{i + 1}{v:02d}"] = magia([efeito(op, v, 1, timing=1)])
    out["UVRSOL"] = magia([efeito(278, -1, 0, timing=0, dur=12), efeito(328, 0, estado["UV_SOL"], timing=0, dur=12, especial=1)])
    for n, ps in PODERES.items():
        for nova, velha, vontade in ps:
            out[nova] = inata(f.k.pega(velha, SPL), nova, velha, vontade)
        if n > 1:
            out[f"UVOGM{n}"] = magia([efeito(328, 0, estado[f"UV_OGRO{n}"], especial=1)] + ([efeito(98, 6, 3)] if n == 3 else []) + [efeito(171, res=m.encode()) for m, _, _ in ps])
    return out


def estados(k):
    usados = {int(x.split()[0], 0) for x in k.pega("SPLSTATE", IDS).decode("latin1").splitlines() if re.match(r"\s*\d", x)}
    livres = (n for n in range(254, 0, -1) if n not in usados)
    return {n: next(livres) for n in ("UV_SOL", "UV_OGRO2", "UV_OGRO3", "UV_OGRO4", "UV_OGRO5")}


def montar(jogo, mod=g.MOD):
    f = g.Fonte(jogo)
    racas, d = dados(), mod / "dados/raca"
    assert set(racas) == set(RACAS)
    ids = {int(x.split()[0], 0): x.split()[1].upper() for x in f.k.pega("RACE", IDS).decode("latin1").splitlines() if re.match(r"\s*\d", x)}
    novos = {num: n for _, num, n, _, _ in RACAS.values() if num not in ids}
    assert all(ids.get(num, n) == n for _, num, n, _, _ in RACAS.values()), "numero de raca ja usado por outra"
    estado = estados(f.k)
    shutil.rmtree(d, ignore_errors=True)
    (d / "spl").mkdir(parents=True)
    for p in g.FONTE.iterdir():
        shutil.copy2(p, mod)
    for n, b in magias(f, racas, estado).items():
        assert not f.tem(n, SPL), f"{n} ja existe no jogo"
        (d / "spl" / f"{n}.spl").write_bytes(b)
    (d / "M_UVRACD.lua").write_text(lua(racas, g.degrades(f)), encoding="utf-8")
    (d / "roteiro.baf").write_text(roteiro(estado))
    t = "// gerado por ferramentas/gerar_racas.py\n"
    for nome, (sigla, num, chave, _, _) in RACAS.items():
        t += f"OUTER_SET uv_n{sigla} = RESOLVE_STR_REF(~{ROTULO.get(nome, nome.capitalize())}~)\nOUTER_SET uv_d{sigla} = RESOLVE_STR_REF(~{descricao(nome, racas[nome])}~)\n"
    for num, n in novos.items():
        t += f"APPEND ~race.ids~ ~{num} {n}~\n"
    for n, e in estado.items():
        t += f"APPEND ~splstate.ids~ ~{e} {n}~\n"
    for tab in TEXTOS:
        linhas = f.k.pega(tab, DOISDA).decode("latin1").upper()
        for sigla, num, chave in (x[:3] for x in RACAS.values() if not re.search(rf"^{x[2]}\s", linhas, re.M)):
            t += f"APPEND ~{tab.lower()}.2da~ ~{chave} {num} %uv_n{sigla}% -1 %uv_n{sigla}% -1~\n"
    (d / "racas.tpa").write_text(t, encoding="utf-8")
    return racas


def instalado(jogo):
    return bool(re.search(r"^~UNIVO_APARENCIA/\S+ #\d+ #2 ", (Path(jogo) / "WeiDU.log").read_text(errors="replace"), re.M | re.I))


def conferir(jogo):
    k = K(jogo)
    k.pega("ANIMATE", IDS)
    falhas, racas = [] if instalado(jogo) else ["componente 2 do univo_aparencia fora do WeiDU.log"], dados()
    for nome, r in racas.items():
        n = f"UVR{RACAS[nome][0]}.SPL"
        if n not in k.ov or k.ov[n].read_bytes() != magia(da_raca(nome, r)):
            falhas.append(f"{nome}: {n} falta ou difere do livro")
    falhas += [f"falta {n}" for n in ("M_UVRACA.LUA", "M_UVRACD.LUA", "UVRSOL.SPL", "UVOCON.SPL", "UVN620.SPL") if n not in k.ov]
    falhas += [f"{n}: nome com mais de 8 letras, o motor nao le" for n in k.ov if n.startswith("M_UV") and len(n.split(".")[0]) > 8]
    if "M_UVRACD.LUA" in k.ov and "%" in k.ov["M_UVRACD.LUA"].read_text(encoding="utf-8"):
        falhas.append("textos das racas sem numero")
    ids, textos = k.pega("RACE", IDS).decode("latin1"), {t: k.pega(t, DOISDA).decode("latin1").upper() for t in TEXTOS}
    falhas += [f"{nome} fora de RACE.IDS ou de {" ".join(TEXTOS)}" for nome, (_, num, chave, _, _) in RACAS.items() if not re.search(rf"^{num}\s+{chave}\b", ids, re.M) or not all(re.search(rf"^{chave}\s+{num}\s", t, re.M) for t in textos.values())]
    camp = [x.split() for x in k.pega("CAMPAIGN", DOISDA).decode("latin1").splitlines()[2:] if x.split()]
    falhas += [f"campanha {x[0]} usa outra tabela de raca: {x[1 + camp[0].index('RACETEXT')]}" for x in camp[1:] if x[1 + camp[0].index("RACETEXT")] not in (*TEXTOS, "*")]
    if k.ov["UI.MENU"].read_text(encoding="utf-8", errors="replace").count("uvRacaInfo(chargen.information)") != 1:
        falhas.append("a criacao nao chama uvRacaInfo")
    falhas += [f"{c}.bcs sem os blocos das racas" for c in CAMPANHAS if k.ov[f"{c.upper()}.BCS"].read_bytes().count(b"UVRSOL") != 6]
    return falhas


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("acao", choices=("montar", "instalar", "tirar", "conferir"))
    p.add_argument("jogo", type=Path)
    p.add_argument("--aplicar", action="store_true")
    p.add_argument("--final", action="store_true")
    a = p.parse_args(argv)
    jogo = a.jogo.resolve()
    if a.acao == "montar":
        montar(jogo)
        return 0
    if a.acao == "conferir":
        falhas = conferir(jogo)
        print("\n".join(falhas) or f"{len(RACAS)} racas novas na criacao, iguais ao livro")
        return int(bool(falhas))
    if jogo == iwd2_ui.FINAL.resolve() and not a.final:
        print("RECUSADO: a versao final so muda com o Rafael (--final)")
        return 2
    tem = instalado(jogo)
    if not a.aplicar:
        print(f"simulacao: {a.acao} em {jogo} (instalado agora: {'sim' if tem else 'nao'})")
        return 0
    if tem:
        g.weidu(jogo, "--force-uninstall", "2")
        if instalado(jogo):
            print("nao desinstalou")
            return 1
    if a.acao == "tirar":
        return 0
    if not g.instalado(jogo):
        print("falta o componente 0: gerar_aparencias.py instalar")
        return 1
    montar(jogo, jogo / "univo_aparencia")
    saida = g.weidu(jogo, "--force-install", "2")
    falhas = conferir(jogo)
    print("\n".join(falhas + saida.splitlines()[-25:]) if falhas else "nove racas novas: instaladas e conferidas")
    return int(bool(falhas))


if __name__ == "__main__":
    sys.exit(main())
