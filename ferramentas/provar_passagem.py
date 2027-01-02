#!/usr/bin/env python3
"""provar_passagem.py - P1, P50 e P51, numa COPIA: a mesma equipe criada vai do BG1 a Dragonspear e dai ao BG2, pelos roteiros do proprio jogo.

Uma partida so: equipe do Rafael em Candlekeep com itens de marca, ouro e uma bolsa CHEIA > cena do fim do BG1 (BDSODTRN) > palacio (BD0103, que guarda as
mochilas no bau do quarto) > emboscada final (BD6100, o roteiro dela chama a captura) > masmorra do Irenicus (AR0602) > escombros da AR0700 (componente 2 do univo_continuidade).
O console so faz o que seria andar (MoveToArea) e perder a luta da emboscada. Nenhum comando tira coisa de bau: na 2a metade a equipe recebe de novo os itens de marca, e a conta
da captura parte do save "pegou". Salva em cada parada.
Uso: python3 ferramentas/provar_passagem.py COPIA_DO_JOGO DESTINO --base SAVE_DO_EET --equipe SAVE [--so-saida] [--so-comparar]   (~6 min; --so-saida retoma do save da masmorra ja feito, ~2 min)
Saida 0 = mesma equipe, mesma ficha, nenhum item nem ouro perdido em nenhuma parada; 1 = mudou ou perdeu; 2 = a partida nao acabou.
"""
import argparse
import collections
import shutil
import signal
import struct
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from devolve import devolve, lembra  # noqa: E402
import comparar_personagem as c  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_volta as v  # noqa: E402

DADOS = {1: ("SW1H16", "HELM07", "BAG01"), 2: ("CHAN06", "MISC47"), 3: ("SW1H06", "BOOK03"), 4: ("STAF06", "POTN08"), 5: ("RING25", "SCRL75"), 6: ("SW1H15", "MISC73")}
NA_BOLSA = (("POTN52", 3), ("SCRL07", 1), ("RING06", 1))
OURO = 4321
# (nome do save, area em que a equipe tem de estar)
PARADAS = (("bg1", "BG2600"), ("palacio", "BD0103"), ("pegou", "BD0103"), ("masmorra", "AR0602"), ("saida", "AR0700"))


def arquivo(pasta, nome):
    return next(p for p in Path(pasta).iterdir() if p.name.lower() == nome)


def ler_sav(b):
    """{NOME: conteudo} dos arquivos guardados no .sav"""
    out, p = {}, 8
    while p < len(b):
        n = struct.unpack_from("<I", b, p)[0]
        nome = c.txt(b[p + 4:p + 4 + n]).upper()
        z = struct.unpack_from("<I", b, p + 8 + n)[0]
        out[nome] = zlib.decompress(b[p + 12 + n:p + 12 + n + z])
        p += 12 + n + z
    return out


def por_no_sav(b, nome, dado):
    z, n = zlib.compress(dado), nome.encode() + b"\0"
    return b + struct.pack("<I", len(n)) + n + struct.pack("<II", len(dado), len(z)) + z


def encher(sto, itens):
    """a bolsa (STO V1.0) com estes (item, quantos)"""
    s = bytearray(sto)
    struct.pack_into("<II", s, 0x34, len(s), len(itens))
    for nome, quantos in itens:
        s += struct.pack("<8sH3H3I", nome.encode(), 0, 1, 0, 0, 1, quantos, 0)
    return bytes(s)


def itens_sto(s):
    o, n = struct.unpack_from("<II", s, 0x34)
    out = collections.Counter()
    for i in range(n):
        out[c.txt(s[o + 28 * i:o + 28 * i + 8]).upper()] += struct.unpack_from("<I", s, o + 28 * i + 20)[0]
    return out


def itens_cre(b):
    o, n = struct.unpack_from("<II", b, 0x2BC)
    return [c.txt(b[o + 20 * i:o + 20 * i + 8]).upper() for i in range(n)]


def baus(are):
    """{bau: [itens]} de uma area"""
    co, cn, i_n, io = struct.unpack_from("<IHHI", are, 0x70)
    out = {}
    for i in range(cn):
        b = are[co + 0xC0 * i:co + 0xC0 * (i + 1)]
        p, n = struct.unpack_from("<II", b, 0x40)
        if n:
            out.setdefault(c.txt(b[:32]), []).extend(c.txt(are[io + 20 * k:io + 20 * k + 8]).upper() for k in range(p, min(p + n, i_n)))
    return out


def ler(save):
    """tudo o que interessa de um save: area, ouro, fichas da equipe, itens dela, dos baus e da bolsa"""
    g = v.gam_de(save).read_bytes()
    s = ler_sav(arquivo(save, "baldur.sav").read_bytes())
    o, n = struct.unpack_from("<II", g, 0x20)
    fichas, itens, area = {}, collections.Counter(), ""
    for i in range(n):
        b = g[o + 352 * i:o + 352 * (i + 1)]
        co, ct = struct.unpack_from("<II", b, 4)
        x = c.ler_cre(g[co:co + ct])
        x["feitos"] = (struct.unpack_from("<II", b, 0xE4), struct.unpack_from("<4I", b, 0xE4 + 20))
        fichas[c.txt(b[0xC0:0xE0]) or x["interno"]] = x
        itens.update(itens_cre(g[co:co + ct]))
        area = c.txt(b[0x18:0x20]).upper() if struct.unpack_from("<H", b, 2)[0] == 0 else area
    return {"area": area, "ouro": struct.unpack_from("<I", g, 0x18)[0], "fichas": fichas, "itens": itens,
            "baus": {(a, k): x for a, b in s.items() if a.endswith(".ARE") for k, x in baus(b).items()}, "bolsa": itens_sto(s["BAG01.STO"]) if "BAG01.STO" in s else None}


def perdidos(antes, depois, areas):
    """o que a equipe tinha e nao esta nem com ela nem num bau destas areas"""
    tem = depois["itens"].copy()
    for (a, _), x in depois["baus"].items():
        if a[:-4] in areas:
            tem.update(x)
    return antes["itens"] - tem


def comparar(lidas):
    """[defeitos] de todas as paradas contra o BG1"""
    a, ruim = lidas["bg1"], []
    for nome, area in PARADAS:
        d = lidas[nome]
        if d["area"] != area:
            ruim.append(f"{nome}: a equipe esta em {d['area']}, esperava {area}")
        if nome == "bg1":
            continue
        novos = [q for q in d["fichas"] if q not in a["fichas"]]
        if [q for q in d["fichas"] if q not in novos] != list(a["fichas"]) or novos not in ([], ["Imoen2"] if nome in ("masmorra", "saida") and len(a["fichas"]) < 6 else []):  # com vaga, a Imoen da masmorra entra na equipe, como na historia (30/12)
            ruim.append(f"{nome}: equipe {list(a['fichas'])} -> {list(d['fichas'])}")
        for q, x in a["fichas"].items():
            y = d["fichas"].get(q)
            if y:
                ruim += [f"{nome} {q}: {t}" for t in c.diferencas(c.sem_terreno(x), c.sem_terreno(y)) + [f"{k} {x[k]} -> {y[k]}" for k in ("xp", "feitos") if x[k] != y[k]]]
        falta = collections.Counter() if nome == "pegou" else perdidos(lidas["pegou"] if nome == "saida" else a, d, {"BD0103"} if nome == "palacio" else {"AR0700"} if nome == "saida" else set())
        if nome != "masmorra":  # la a historia deixa a equipe sem nada; a conta e na saida
            ruim += [f"{nome}: sumiu {dict(falta)}"] if falta else []
            ruim += [f"{nome}: ouro {a['ouro']} -> {d['ouro']}"] if d["ouro"] < a["ouro"] else []
        elif d["itens"]["BAG01"]:
            ruim.append("masmorra: a equipe acordou com os itens (a cena de captura mudou)")
        if d["bolsa"] != a["bolsa"]:
            ruim.append(f"{nome}: a bolsa tinha {a['bolsa']} e tem {d['bolsa']}")
    return ruim


def fases():
    """[(ms de folga DEPOIS, Lua)]. uvMundo: o Escape que pula filme tambem abre as Opcoes; volta ao mundo (e tira a pausa: pausado, a viagem nao acontece) antes de agir"""
    ev, salva = r.eval_, r.eval_("SaveGame(1)")
    da = " ".join(ev(f'GiveItemCreate("{i}",Player{p},1,0,0)') for p, x in DADOS.items() for i in x) + f" uvC:AddGold({OURO})"
    de_novo = da.replace(f" uvC:AddGold({OURO})", "")
    out = [(3000, da), (7000, salva), (50000, ev('StartCutSceneMode()') + " " + ev('StartCutScene("BDSODTRN")')), (7000, salva), (3000, de_novo), (7000, salva),
           (30000, "game:SelectAll() uvC:MoveToArea('BD6100')"), (70000, ev('SetGlobal("bd_finale","bd6100",5)')), (7000, salva)]
    # a Imoen solta a equipe e o respondedor (uvFala) a aceita: com 7 o jogo abre a tela de tirar alguem e nao deixa andar
    out += [(25000, ev('SetGlobal("UVIMO","GLOBAL",1)')), (2500, "uvSemImoen()"), (15000, "worldScreen:OnPickPartyDoneButtonClick()"),
           # MoveToArea manda so em quem esta SELECIONADO (GroupAction no executavel): tirar a Imoen deixa todos sem selecao. Duas vezes: na despedida o jogo ignora a viagem
           (15000, "game:SelectAll() uvC:MoveToArea('AR0700')"), (12000, "uvLog('falas ' .. #worldPlayerDialogChoices .. ' ha ' .. (Infinity_GetClockTicks() - uvD)) game:SelectAll() uvC:MoveToArea('AR0700')"), (12000, ev('SetGlobal("CutScene01","AR0700",5)')), (7000, salva), (1000, "uvLog('fim')")]
    return [(ms, f"if uvMundo() then return end uvLog('faz {i}.') {x}") for i, (ms, x) in enumerate(out, 1)]


SEM_IMOEN = """
function uvSemImoen()
  for i = 0, 9 do
    local p = tostring(worldScreen:GetPickPartyPortrait(i))
    uvLog('vaga ' .. i .. ' ' .. p)
    if p:lower():find('imoen') then worldScreen:OnPickPartyPortraitButtonClick(i) worldScreen:RemoveCharacterFromParty() uvLog('Imoen sai') return end
  end
end
"""


def lua():
    return (r.MOTOR + SEM_IMOEN + "function uvMundo()\n"
            "  if e:GetActiveEngine() ~= worldScreen then e:SelectEngine(worldScreen) uvN = uvN - 1 uvQ = Infinity_GetClockTicks() + 1000 return true end\n"
            "  if worldScreen:CheckIfPaused() then uvLog('estava pausado') worldScreen:TogglePauseGame(true) end\nend\n"
            "uvP = {\n" + "".join(f"  {{{ms}, function() {x} end}},\n" for ms, x in fases()) + "}\nuvN = math.max(uvN, Infinity_GetINIValue('Program Options', 'UVDE', 1))\n")


def passos(so_saida=False):
    def faz(n):
        return f"log:UVREF.faz.{n}[.] "
    def pula(n):
        return f"pula:UVREF.faz.{n}[.] "
    if so_saida:
        return (v.ABRE + faz(10) + faz(14) * 3 + "espera:4 foto:andou " + faz(16) * 3 + "saves:saida,1 foto:saida").split()
    return (v.ABRE + faz(2) + "saves:bg1,1 " + faz(3) + "espera:3 " + pula(4) + "saves:palacio,2 foto:palacio " + faz(6) * 3 + "saves:pegou,3 "
            + faz(7) + "espera:3 " + pula(8) + "foto:emboscada espera:3 " + pula(9) + "saves:masmorra,4 foto:masmorra " + faz(10) + faz(14) * 3 + "espera:4 foto:andou " + faz(16) * 3 + "saves:saida,5 foto:saida").split()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--so-saida", action="store_true")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar:
        if not a.copia.resolve().name.startswith("_prova"):
            sys.exit("so roda numa copia chamada _prova-*: mexe no override")
        menu, alvo = a.copia / "override" / "ui.menu", a.copia / "override" / r.LUA
        if alvo.exists():
            sys.exit("outra prova esta usando esta copia")
        base, onde = a.destino / "base", a.destino / "partida"
        if a.so_saida:
            onde = a.destino / "saida"
            shutil.rmtree(base, ignore_errors=True)
            shutil.copytree(v.ultimo(a.destino / "partida" / "masmorra"), base)
        else:
            shutil.rmtree(a.destino, ignore_errors=True)
            shutil.copytree(a.base, base)
            gam, sav = v.gam_de(base), arquivo(base, "baldur.sav")
            gam.write_bytes(v.montar(gam.read_bytes(), v.criados(v.gam_de(a.equipe).read_bytes()), marca=False))
            sav.write_bytes(por_no_sav(sav.read_bytes(), "BAG01.STO", encher(arquivo(a.copia / "override", "bag01.sto").read_bytes(), NA_BOLSA)))
        original = lembra(menu)
        from uma_saida import uma_saida
        signal.signal(signal.SIGTERM, uma_saida)
        try:
            alvo.write_text(lua(), encoding="utf-8")
            menu.write_bytes(r.gancho(original.decode("utf-8")).encode("utf-8"))
            v.partida(a.copia, onde, base, "uvN=1", passos(a.so_saida), ["--sem-depuracao"] + ["--ini=UVDE=10"] * a.so_saida)
            if a.so_saida and (onde / "saida").is_dir():
                shutil.rmtree(a.destino / "partida" / "saida", ignore_errors=True)
                shutil.copytree(onde / "saida", a.destino / "partida" / "saida")
        finally:
            devolve(menu, original)
            alvo.unlink(missing_ok=True)
    lidas = {}
    for nome, _ in PARADAS:
        s = v.ultimo(a.destino / "partida" / nome)
        if not s:
            print(f"SEM PROVA: a partida nao chegou a {nome}")
            return 2
        x = lidas[nome] = ler(s)
        print(f"{nome}: {x['area']}, ouro {x['ouro']}, {len(x['fichas'])} na equipe, {sum(x['itens'].values())} itens com ela, bolsa {dict(x['bolsa'] or {})}")
    ruim = comparar(lidas)
    print(*ruim or ["mesma equipe, mesmas fichas, nada perdido do BG1 ao BG2"], sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
