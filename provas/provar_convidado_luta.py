#!/usr/bin/env python3
"""provar_convidado_luta.py - P231, numa COPIA com o 1650: os dois convidados (Minsc e Dynaheir) obedecem na luta, no Legado de Bhaal.

Com 6 na equipe, cada um e escolhido pelo RETRATO e recebe a ordem pela BARRA e pelo mouse, como um dos seis:
- o descanso da equipe devolve as magias da Dynaheir (na ficha do jogo ela chega com todas gastas);
- atacar o inimigo clicado: so ele perde vida, e nao o que esta mais perto;
- beber a pocao da barra (uma a menos na mochila) e lancar no inimigo clicado a magia escolhida na lista (uma a menos na memoria);
- em pausa a ordem espera: parado enquanto pausado, anda depois;
- o roteiro automatico: desligado ele nao luta sozinho, ligado luta.
Uso: python3 provar_convidado_luta.py COPIA_DO_JOGO DESTINO [--so BIBLIOTECA.so] [--so-comparar]   (~4 min)
Saida 0 = tudo isso; 1 = algo diferente; 2 = a partida nao provou. As fotos se olham a mao.
"""
import argparse
import os
import re
import struct
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import guarda_data as md  # noqa: E402
import convidados  # noqa: E402
from chave_jogo import K  # noqa: E402
import provar_desarme as des  # noqa: E402
import provar_dois_convidados as d  # noqa: E402
import provar_familiar as p  # noqa: E402
import provar_ida_ao_vale as ida  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_volta as v  # noqa: E402

LEGADO = "Game Options/BD_NIGHTMARE_MODE=1"
ALVO, OUTRO = ("OGRE01", "Ogre", (1310, 500)), ("TROLL01", "TROLL01", (1190, 650))  # arquivo, nome nos roteiros, lugar; o OUTRO fica mais perto do Minsc
MAGIA, NA_LISTA = "SPWI112", 1  # Misseis Magicos, a 2a da lista aberta pela barra (abrir a lista pausa o jogo)
ABERTO = "UVRABRE"  # magia da prova: deixa o ALVO sem armadura, para o golpe nao depender do dado
ROTEIRO = "BDFIGH00"
INCHADO = 80  # o Legado da 80 de vida a mais a quem nasce
ATACAR, LANCAR, POCAO = 1, 6, 9  # botoes da barra
RETRATO = {"DYNAHEIR": "1173,484", "MINSC": "1235,484"}  # menu UV_CONVIDADOS em 1280x720, em ordem de retrato
SOBRE, CHAO = "640,359", "760,360"  # o centro da camera (os pes do ALVO) e um pedaco de rua
PARADAS = ("cansados", "antes", "minsc", "dynaheir", "pocao", "magia", "andou", "sozinho", "ligado")
AJUDA = """
function uvQuem(q) for i, x in ipairs(uvConvidados()) do if x.dica:upper():find(q, 1, true) then return x end end end
uvTickBase = uvTick
function uvTick()
  local t = Infinity_GetClockTicks()
  if uvOnde and t > (uvProx or 0) then
    uvProx = t + 400
    local x = uvQuem(uvDono)
    if x then uvLog('acao ' .. uvOnde .. ' ' .. tostring(uvConvAcao(x.id)) .. ' vida ' .. x.vida) end
  end
  return uvTickBase()
end
"""


def botao(n):
    """o meio do botao n (0 a 11) da barra, em 1280x720: as listas de magia e de item usam os mesmos lugares"""
    return f"{round(190 + 49.1 * n)},557"


def fases():
    """[(nome, ms de folga DEPOIS, so no mundo e sem pausa?, Lua)]"""
    ev = r.eval_
    salva = ev("SaveGame(1)")

    def em(quem, *acoes):
        return " ".join(ev(f'ActionOverride("{quem}",{a})') for a in acoes)

    def olha(ponto):
        return ev(f"MoveViewPoint([{ponto[0]}.{ponto[1]}],INSTANT)")
    para = " ".join(em(q, "ClearActions(Myself)") for q in d.DOIS)
    surge = " ".join(f"C:CreateCreature('{f}') " + em(q, "ClearActions(Myself)", *(f'ChangeAIScript("",{n})' for n in ("OVERRIDE", "CLASS", "RACE", "GENERAL", "DEFAULT")), f"JumpToPoint([{x}.{y}])")
                     for f, q, (x, y) in (ALVO, OUTRO))

    def ordem(nome, quem, ms=16000):
        return [(nome, 9000, True, f"{para} {olha(ALVO[2])} uvDono = '{quem}' uvOnde = '{nome}'"), (nome + "-fim", ms, True, "uvLog('esperou')"),
                (nome + "-salva", 5000, True, "uvOnde = nil " + salva)]
    cria, vira = d.fases()[1:3]
    return [("cria", cria[0], True, cria[1]), ("vira", vira[0], True, vira[1]), ("cansados", 5000, True, p.OLHA + salva), ("descansa", 9000, True, ev("RestParty()")),
            ("surge", 5000, True, "if game:GetPartyAI() then game:ToggleAI() end " + surge + " " + em("UVT0", f'ApplySpellRES("{ABERTO}","{ALVO[1]}")')), ("antes", 5000, True, olha(ALVO[2]) + " " + salva),
            *ordem("minsc", "MINSC"), *ordem("dynaheir", "DYNAHEIR"),
            ("bebe", 9000, True, para + " uvDono = 'DYNAHEIR' uvOnde = 'pocao'"), ("bebeu", 5000, True, salva),
            ("lista", 12000, True, f"{para} {olha(ALVO[2])} uvDono = 'DYNAHEIR' uvOnde = 'magia'"), ("lancou", 7000, True, "uvLog('esperou')"), ("magia-salva", 5000, True, "uvOnde = nil " + salva),
            ("pausa", 16000, True, f"{para} {olha(ALVO[2])} uvDono = 'MINSC' uvOnde = 'pausa'"), ("pausado", 2000, False, "uvLog('pausado ' .. tostring(worldScreen:CheckIfPaused()))"),
            ("solta", 6000, True, "uvOnde = 'andou'"), ("andou", 5000, True, "uvOnde = nil " + salva),
            ("roteiro", 9000, True, f"{para} if game:GetPartyAI() then game:ToggleAI() end " + em("MINSC", f'ChangeAIScript("{ROTEIRO}",DEFAULT)') + " uvLog('ia ' .. tostring(game:GetPartyAI())) uvDono = 'MINSC' uvOnde = 'sozinho'"),
            ("sozinho", 5000, True, salva), ("liga", 9000, True, "game:ToggleAI() uvLog('ia ' .. tostring(game:GetPartyAI())) uvOnde = 'ligado'"), ("ligado", 5000, True, "uvOnde = nil " + salva),
            ("fim", 1000, False, "uvLog('fim')")]


def bateu_no_outro(log):
    """golpe de convidado em quem nao e o Ogro. O guarda da cidade tambem bate no trol (candidata, 27/12): vida perdida so reprova se foi convidado, ou se o log nao trouxe golpe nenhum"""
    log = re.sub(r"\^0x[0-9A-Fa-f]{8}|\^-", "", log)
    golpes = re.findall(r"(\w+) causou \d+ de dano em (\w+)", log)
    return not golpes or any(q in ("Minsc", "Dynaheir") and em != "Ogro" for q, em in golpes)


def lua():
    from medir_regras_combate import OUVE  # aqui dentro: ele importa este arquivo
    return r.MOTOR + OUVE + AJUDA + "uvP = {\n" + "".join(f"  {{{ms}, function() {p.PRONTO if mundo else ''}{x} end}},\n" for _, ms, mundo, x in fases()) + "}\n"


def passos():
    n = {nome: i for i, (nome, *_) in enumerate(fases(), 1)}

    def fase(nome):
        return f"log:UVREF.fase.{n[nome]}[.] "
    def escolhe(quem, n):
        return f"espera:1.5 clique:{RETRATO[quem]} espera:1 clique:{botao(n)} espera:0.7 "
    mira = f"aponta:{SOBRE} espera:0.3 foto:mira-%s clique:{SOBRE} "
    ataques = "".join(fase(q) + escolhe(q.upper(), ATACAR) + mira % q + fase(q + "-fim") + f"foto:{q} " + fase(q + "-salva") + f"espera:3 saves:{q},1 " for q in ("minsc", "dynaheir"))
    return (v.ABRE + fase("cansados") + "espera:3 saves:cansados,1 " + fase("antes") + "espera:2 foto:antes espera:3 saves:antes,1 " + ataques
            + fase("bebe") + escolhe("DYNAHEIR", POCAO) + "foto:pocao " + fase("bebeu") + "espera:3 saves:pocao,1 "
            + fase("lista") + escolhe("DYNAHEIR", LANCAR) + f"foto:lista clique:{botao(NA_LISTA)} espera:0.7 " + mira % "magia" + "espera:1.5 foto:magia " + fase("magia-salva") + "espera:3 saves:magia,1 "
            + fase("pausa") + f"espera:3 tecla:space espera:1 clique:{RETRATO['MINSC']} espera:1 clique:{CHAO} espera:3 foto:pausa " + fase("pausado") + fase("andou") + "foto:andou espera:3 saves:andou,1 "
            + fase("sozinho") + "foto:sozinho espera:3 saves:sozinho,1 " + fase("ligado") + "foto:ligado espera:3 saves:ligado,1 " + fase("fim")).split()


def cre(b):
    """{vida, itens: {nome: quantos}, magias: {nome: quantas prontas}} de uma ficha CRE V1.0"""
    itens, magias = {}, {}
    mo, mn = struct.unpack_from("<II", b, 0x2B0)
    for k in range(mo, mo + 12 * mn, 12):
        nome = p.c.txt(b[k:k + 8]).upper()
        magias[nome] = magias.get(nome, 0) + (struct.unpack_from("<I", b, k + 8)[0] & 1)
    io, n = struct.unpack_from("<II", b, 0x2BC)
    for k in range(io, io + 20 * n, 20):
        nome = p.c.txt(b[k:k + 8]).upper()
        itens[nome] = itens.get(nome, 0) + max(1, struct.unpack_from("<H", b, k + 10)[0])
    return {"vida": struct.unpack_from("<h", b, 0x24)[0], "max": struct.unpack_from("<h", b, 0x26)[0], "itens": itens, "magias": magias}


def inimigos(sav, area):
    """{nome: vida} de ALVO e OUTRO na area do save; morto que ja saiu da area nao aparece"""
    k, vida = 8, {}
    while k < len(sav):
        t, = struct.unpack_from("<I", sav, k)
        nome = p.c.txt(sav[k + 4:k + 4 + t]).upper()
        cheio, c = struct.unpack_from("<II", sav, k + 4 + t)
        k += 12 + t
        if nome == area + ".ARE":
            a = zlib.decompress(sav[k:k + c])
            o, n = struct.unpack_from("<I", a, 0x54)[0], struct.unpack_from("<H", a, 0x58)[0]
            for e in range(o, o + 0x110 * n, 0x110):
                co, ct = struct.unpack_from("<II", a, e + 0x88)
                f = a[co:co + ct]
                quem = p.c.txt(f[0x280:0x2A0]) if ct else ""
                if quem in (ALVO[1], OUTRO[1]):
                    vida[quem] = 0 if struct.unpack_from("<I", f, 0x20)[0] & 0x800 else struct.unpack_from("<h", f, 0x24)[0]
        k += c
    return vida


def ler(save):
    g = v.gam_de(save).read_bytes()
    quem = {}
    for desloc in (0x20, 0x30):
        o, n = struct.unpack_from("<II", g, desloc)
        for e in range(o, o + 352 * n, 352):
            co, ct = struct.unpack_from("<II", g, e + 4)
            x = cre(g[co:co + ct])
            x.update(area=p.c.txt(g[e + 0x18:e + 0x20]).upper(), lugar=struct.unpack_from("<HH", g, e + 0x20), ea=g[co + 0x270], equipe=desloc == 0x20)
            quem["Player1" if x["equipe"] and struct.unpack_from("<H", g, e + 2)[0] == 0 else p.c.txt(g[co + 0x280:co + 0x2A0]).upper()] = x
    sav = next(x for x in save.iterdir() if x.name.lower() == "baldur.sav").read_bytes()
    return {"quem": quem, "inimigos": inimigos(sav, quem["Player1"]["area"])}


def comparar(s, log):
    ruim, a = [], s["antes"]

    def cobra(certo, texto):
        if not certo:
            ruim.append(texto)

    def vida(quando, x=ALVO):
        return s[quando]["inimigos"].get(x[1], 0)
    if set(a["inimigos"]) != {ALVO[1], OUTRO[1]}:
        return [f"SEM PROVA: os dois inimigos deviam estar na area: {a['inimigos']}"]
    if vida("antes") < INCHADO:
        return [f"SEM PROVA: o Legado de Bhaal nao estava ligado: {ALVO[1]} com {vida('antes')} de vida"]
    for quando in PARADAS:
        eq = [n for n, x in s[quando]["quem"].items() if x["equipe"]]
        cobra(len(eq) == 6, f"{quando}: a equipe devia ter 6: {eq}")
        for q in d.DOIS:
            x = s[quando]["quem"].get(q)
            cobra(x and not x["equipe"] and x["ea"] == d.FAMILIAR, f"{quando}: {q} devia estar como convidado")
    if ruim:
        return ruim
    dyn, minsc = ({q: s[q]["quem"][n] for q in PARADAS} for n in ("DYNAHEIR", "MINSC"))
    cobra(sum(dyn["antes"]["magias"].values()) > sum(dyn["cansados"]["magias"].values()), f"o descanso nao devolveu as magias da Dynaheir: {dyn['cansados']['magias']} -> {dyn['antes']['magias']}")
    acoes = {}
    for onde, n in re.findall(r"UVREF acao (\S+) (\S+)", log):
        acoes.setdefault(onde, set()).add(n)
    cobra(vida("minsc") < vida("antes"), f"Minsc: o alvo clicado nao perdeu vida ({vida('antes')} -> {vida('minsc')}); acoes {acoes.get('minsc')}")
    cobra("3" in acoes.get("dynaheir", ()) or vida("dynaheir") < vida("minsc"), f"Dynaheir: nao atacou o alvo clicado ({vida('minsc')} -> {vida('dynaheir')}); acoes {acoes.get('dynaheir')}")
    for quando in ("minsc", "dynaheir"):
        cobra(vida(quando, OUTRO) >= vida("antes", OUTRO) or not bateu_no_outro(log), f"{quando}: quem nao foi clicado perdeu vida ({vida('antes', OUTRO)} -> {vida(quando, OUTRO)})")

    def pocoes(x):
        return sum(n for i, n in x["itens"].items() if i.startswith("POTN"))
    cobra(pocoes(dyn["pocao"]) == pocoes(dyn["dynaheir"]) - 1, f"a pocao da barra nao foi bebida: {pocoes(dyn['dynaheir'])} -> {pocoes(dyn['pocao'])}")
    cobra(dyn["magia"]["magias"].get(MAGIA, 0) == dyn["pocao"]["magias"].get(MAGIA, 0) - 1, f"a magia escolhida nao saiu: {dyn['pocao']['magias']} -> {dyn['magia']['magias']}; acoes {acoes.get('magia')}")
    cobra(vida("magia") < vida("pocao"), f"a magia nao feriu o alvo clicado ({vida('pocao')} -> {vida('magia')})")
    # a ordem dada em pausa ja aparece como a acao dele (23); quem anda chega e volta a 0. Entao: em pausa nunca chega, e so chega depois de solta
    pausa = re.findall(r"UVREF acao pausa (\S+)", log.partition("UVREF pausado")[0])
    cobra("UVREF pausado true" in log and pausa and "0" not in pausa[pausa.index("23") if "23" in pausa else len(pausa):], f"em pausa a ordem devia esperar: acoes {pausa}")
    cobra("23" in acoes.get("andou", ()) and minsc["andou"]["lugar"] != minsc["magia"]["lugar"], f"solta a pausa, ele devia andar: {minsc['magia']['lugar']} -> {minsc['andou']['lugar']}, acoes {acoes.get('andou')}")
    cobra(re.findall(r"UVREF ia (\w+)", log) == ["false", "true"], "o botao do roteiro automatico nao desligou e ligou")
    cobra(not acoes.get("sozinho", {"?"}) & {"3", "134"}, f"com o roteiro desligado ele lutou sozinho: {acoes.get('sozinho')}")
    cobra(acoes.get("ligado", set()) & {"3", "134", "94"}, f"com o roteiro ligado ele nao lutou: {acoes.get('ligado')}")
    return ruim + ["Lua: " + e for e in re.findall(r"UVREF ERRO (.*)", log)]


def no_alvo(spl):
    """a mesma magia, lancada numa criatura dada em vez de em si: pedida pelo proprio inimigo ela nao pegava"""
    s = bytearray(spl)
    s[0x72 + 0xC], s[0x9A + 2] = 1, 2
    return bytes(s)


def legado(g):
    """o save com BD_NIGHTMARE_MODE = 1: a opcao do perfil sozinha nao liga (26/12: o ogro nasceu com 32 de vida)"""
    g = bytearray(g)
    o, n = struct.unpack_from("<II", g, 0x38)
    for e in range(o, o + 84 * n, 84):
        if p.c.txt(g[e:e + 32]).upper() == "BD_NIGHTMARE_MODE":
            struct.pack_into("<i", g, e + 40, 1)
            return bytes(g)
    novo = bytearray(84)
    novo[:17] = b"BD_NIGHTMARE_MODE"
    struct.pack_into("<i", novo, 40, 1)
    tabela = bytes(g[o:o + 84 * n]) + bytes(novo)
    struct.pack_into("<II", g, 0x38, len(g), n + 1)
    return bytes(g) + tabela


def proibir(copia, nome="spwi112"):
    """P276: o Projetil Magico proibido a todo mago especialista, para ver se quem JA o sabe ainda lanca; devolve quem desfaz"""
    pasta = copia / "override"
    achado = next((x for x in pasta.iterdir() if x.name.lower() == f"{nome}.spl"), None)
    antes = md.le(achado) if achado else K(copia).pega(nome.upper(), 0x3EE)
    onde, b = achado or pasta / f"{nome}.spl", bytearray(antes)
    struct.pack_into("<I", b, 0x1E, struct.unpack_from("<I", b, 0x1E)[0] | 0x3FC0)
    onde.write_bytes(b)
    return lambda: md.devolve(onde, antes) if achado else onde.unlink(missing_ok=True)


def jogar(a):
    volta = proibir(a.copia) if getattr(a, "proibida", False) else lambda: None
    try:
        return luta(a)
    finally:
        volta()


def luta(a):
    normal = v.partida

    def partida(copia, pasta, save, funcao, roteiro, extras=()):
        gam = v.gam_de(save)
        gam.write_bytes(legado(gam.read_bytes()))
        return normal(copia, pasta, save, funcao, roteiro, [*extras, "--ini", LEGADO])
    v.partida = partida
    abre = a.copia / "override" / f"{ABERTO}.SPL"
    try:
        abre.write_bytes(no_alvo(des.magia(0, -30, 0)))  # -30 de armadura; o modo 16 (base) so aceita base MELHOR que a atual
        p.jogar(a, lua(), passos(), 5)
    finally:
        v.partida = normal
        abre.unlink(missing_ok=True)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so", type=Path, help="outra biblioteca de convidados, no lugar da fonte da EET (para provar um remendo)")
    ap.add_argument("--proibida", action="store_true", help="o Projetil Magico fica proibido aos especialistas durante a partida: quem ja sabe tem de continuar lancando (escolas_proibidas.tph)")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar:
        if not convidados.serve(a.copia) or "UV_CONVIDADOS" not in (a.copia / "override/ui.menu").read_text(encoding="utf-8", errors="replace"):
            sys.exit("a copia nao tem o componente 1650, ou a biblioteca nao conhece o executavel dela")
        a.base, a.equipe = ida.BASE, ida.equipe()
        os.environ["UVABRIU_SO"] = str(a.so or convidados.compilar())
        jogar(a)
    registro = a.destino / "partida" / "jogo.log"
    if not registro.is_file():
        print(f"SEM PROVA: não há jogo.log em {registro.parent}")
        return 2
    log = registro.read_text(encoding="utf-8", errors="replace")
    print(*re.findall(r"UVREF ((?:ia|pausado|ERRO).*)", log), sep="\n")
    s, falta = {}, []
    for nome in PARADAS:
        save = v.ultimo(a.destino / "partida" / nome)
        if not save:
            falta.append(nome)
            continue
        x = s[nome] = ler(save)
        print(nome, x["inimigos"], {n: (y["vida"], y["lugar"], sum(y["magias"].values()), sum(y["itens"].values())) for n, y in x["quem"].items() if n in d.DOIS},
              "acoes", sorted(set(re.findall(rf"UVREF acao {nome} (\S+)", log))))
    if falta:
        print("SEM PROVA: a partida nao chegou a", *falta)
        return 2
    ruim = comparar(s, log)
    print(*ruim or ["os dois convidados descansam, atacam quem foi clicado, bebem, lancam a magia escolhida, respeitam a pausa e o roteiro automatico"], sep="\n")
    return 2 if any(x.startswith("SEM PROVA") for x in ruim) else int(bool(ruim))


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))
