#!/usr/bin/env python3
"""provar_paga.py - P331 e P333, em partida, numa COPIA com o 2200 e o 2220: o resto das pagas do lado mau, e a loja e o templo pela tela (29/12/2026)

O que o provar_virtude.py nao ve. As respostas sao as INSTALADAS (so_esta: a prova so poe a fala certa na frente). Em ordem:
  pagas: ovos do dragao (conversa e entrega), Nalia e Cernd na despedida, Trademeet (com o ouro), Garren, Cragmoon e Elgea; experiencia de cada pessoa lida no save, antes e depois de cada uma
  loja: comprar nao mexe na conta de virtude (controle); furtar pelo botao FURTAR tira 1, uma vez, sem gastar ouro
  templo: doar pelo botao DOAR gasta o ouro e sobe a reputacao, e a conta fica igual
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_paga.py COPIA DESTINO [--so-comparar]     ~5 min
Saida 0 = tudo certo; 1 = algo nao andou como devia; 2 = sem prova. Errard e Viekang (xplist e sarvie01) sao so por leitura: test_mau_bem_pago.py
"""
import argparse
import os
import re
import shutil
import struct
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import convidados  # noqa: E402
import moradores_do_vale as mv  # noqa: E402
import provar_compra as pc  # noqa: E402
import provar_virtude as pv  # noqa: E402
import virtude  # noqa: E402
from lojas_itens import Leitor, ler_itm  # noqa: E402

t, ce, E, conta = pv.t, pv.ce, pv.E, pv.conta
# criatura da prova: (conversa, fala, resposta, experiencia de cada um, experiencia dividida pela equipe, ouro)
PAGAS = {"uvpde7": ("uddemon", 7, 9, 25000, 0, 0), "uvpde8": ("uddemon", 8, 0, 74500, 0, 0), "uvpnal": ("naliaj", 280, 0, 25000, 0, 0), "uvpcer": ("cerndj", 111, 0, 25000, 0, 0),
         "uvptre": ("trevil01", 39, 0, 37500, 0, 3000), "uvpfir": ("firkra02", 34, 0, 44500, 0, 0), "uvpins": ("inspect", 19, 0, 0, 10000, 0), "uvpwel": ("welther", 1, 0, 0, 15000, 0)}
LOJA, COMPRA, FURTO = "sto1112", "halb01", "staf01"  # chance de falhar 10, contra os 200 do heroi
LADRAO = 4  # CScreenStore::IsStealItemButtonClickable: o botao FURTAR so existe para ladrao, bardo e as combinacoes com ladrao; o heroi do save e guerreiro
TEMPLO, DOA = "dawnmas", 20000  # a tabela pede no maximo 5.000
GANCHOS = {"name 'STORE_BUYSELL'": "uvTick()", "name 'STORE_DONATE'": "uvTick()"}
LUA = r"""
function uvOuro(q) uvLog('ouro ' .. q .. ' ' .. game:GetPartyGold()) end
function uvAba(menu)  -- a aba que abre aquela tela
  for i = 0, 3 do
    if Infinity_IsMenuOnStack(menu) then return end
    if storeScreen:GetPanelButtonEnabled(i) then setStoreMainPanel(i) end
  end
  if not Infinity_IsMenuOnStack(menu) then uvLog('LOJA NAO ABRIU ' .. menu) end
end
"""


def arquivos(l):
    base = l.ler(mv.lista()[0], "cre")
    return {f"{n}.dlg": pv.so_esta(l.ler(d, "dlg"), f, r) for n, (d, f, r, *_) in PAGAS.items()} | {f"{n}.cre": pv.ficha(base, n, n, pv.GUERREIRO) for n in PAGAS}


def nomes(l):
    x = [ler_itm(l.ler(i, "itm")) for i in (COMPRA, FURTO)]
    return [l.txt(i["ident"]) or l.txt(i["geral"]) for i in x]


def salva(nome):
    return [(9000, E("SaveGame(1)")), (500, f"uvLog('salvou {nome}')"), (6000, "")]


def fases(compra, furto):
    """[(espera DEPOIS, Lua, dentro da loja)]: dentro da loja a linha nao pode esperar a tela do mundo"""
    um = E("ActionOverride(Player1,ClearActions(Myself))")
    abre = lambda s: E(f'ActionOverride("ribald",StartStore("{s}",Player1))')  # noqa: E731
    out = [(5000, E('SetGlobal("UVCENA","GLOBAL",1)')), (6000, "uvAcha = {} uvUltima = false " + conta("comeco")), *salva("antes")]
    for n in PAGAS:
        out += [(1500, um + " " + E(f'ActionOverride(Player1,CreateCreatureObject("{n}",Myself,0,0,0))')), (7000, E(f'ActionOverride("{n}",StartDialogNoSet(Player1))')),
                (500, E(f'ActionOverride("{n}",DestroySelf())')), *salva(n)]
    out += [(4000, um + " C:CreateCreature('ribald') " + E("GiveGoldForce(400000)")), (4500, "uvOuro('loja') " + conta("loja") + " " + abre(LOJA))]
    loja = [(2000, f"uvAba('STORE_BUYSELL') uvMarca([[{compra}]])"), (2500, "storeScreen:OnBuyItemButtonClick()"), (1500, "uvOuro('compra') " + conta("compra")),
            (9000, f"uvMarca([[{furto}]]) uvLog('botao ' .. tostring(storeScreen:IsStealEnabled())) uvLog('furta')"), (9000, "uvOuro('furto') " + conta("furto") + " uvLog('fecha loja')")]
    templo = [(2000, "uvAba('STORE_DONATE')"), (9000, f"storeDonateAmountEdit = '{DOA}' uvOuro('templo') uvLog('doa')"), (9000, "uvOuro('doou') " + conta("doou") + " uvLog('fecha templo')")]
    out = [(ms, x, False) for ms, x in out] + [(ms, x, True) for ms, x in loja] + [(4500, abre(TEMPLO), False)] + [(ms, x, True) for ms, x in templo]
    return out + [(ms, x, False) for ms, x in (*salva("fim"), (2000, "uvLog('fim')"))]


def lua(compra, furto):
    corpo = "".join(f"  {{{ms}, function() {'' if na_loja else t.p.PRONTO}{x} end}},\n" for ms, x, na_loja in fases(compra, furto))
    return t.r.MOTOR + t.vi.conv.FALA + pc.LUA + LUA + "uvP = {\n" + corpo + "}\n"


def roteiro():
    out = t.v.ABRE + "".join(f"log:UVREF.salvou.{n} saves:{n},1 " for n in ("antes", *PAGAS))
    out += "log:UVREF.furta espera:1 foto:loja clique:STORE_BUYSELL/STEAL_BUTTON espera:2 foto:furto log:UVREF.fecha.loja espera:1 clique:STORE_CHOOSER/DONE_BUTTON "
    out += "log:UVREF.doa espera:1 foto:templo clique:STORE_DONATE/DONATE_BUTTON espera:2 foto:doou log:UVREF.fecha.templo espera:1 clique:STORE_CHOOSER/DONE_BUTTON "
    return (out + "log:UVREF.salvou.fim saves:fim,1 log:UVREF.fim foto:fim").split()


def do_save(save):
    """{xp: [de cada pessoa], ouro, rep, itens}"""
    g = t.v.gam_de(save).read_bytes()
    o, n = struct.unpack_from("<II", g, 0x20)
    xp = [struct.unpack_from("<I", g, struct.unpack_from("<I", g, o + 352 * i + 4)[0] + 0x18)[0] for i in range(n)]
    ouro, itens, _ = pc.bolsa_e_ouro(save)
    return {"xp": xp, "ouro": ouro, "rep": struct.unpack_from("<I", g, 0x54)[0] / 10, "itens": itens}


def julgar(log, biblioteca, saves):
    """(saida, [linhas]); saves: {antes, cada paga, fim: do_save}"""
    if "UVREF ERRO" in log:
        return 2, ["SEM PROVA: " + log[log.index("UVREF ERRO"):].splitlines()[0]]
    if "(o jogo morreu)" in log:
        return 1, ["o jogo CAIU"]
    if m := re.search(r"UVREF (LOJA NAO ABRIU|NAO ACHOU).*", log):
        return 2, ["SEM PROVA: " + m[0]]
    if "UVREF botao false" in log:
        return 2, ["SEM PROVA: o jogo nao mostra o botao FURTAR para este heroi"]
    if not re.search(r"UVREF fim\b", log):
        return 2, ["SEM PROVA: a partida parou antes do fim"]
    if falta := [k for k in ("antes", *PAGAS, "fim") if not saves.get(k)]:
        return 2, [f"SEM PROVA: sem o save {falta}"]
    c = {k: int(v) for k, v in re.findall(r"UVREF conta (\w+) (-?\d+)", log)}
    o = {k: int(v) for k, v in re.findall(r"UVREF ouro (\w+) (\d+)", log)}
    if falta := [k for k in ("loja", "compra", "furto", "doou") if k not in c or k not in o] + ["templo"] * ("templo" not in o):
        return 2, [f"SEM PROVA: sem a leitura de {falta}"]
    casos, era = [("a conta existe", c.get("comeco", 0) > 0, c.get("comeco"))], saves["antes"]
    for n, (d, f, r, cada, equipe, ouro) in PAGAS.items():
        x, quer = saves[n], cada + equipe // max(len(era["xp"]), 1)
        veio = [b - a for a, b in zip(era["xp"], x["xp"])]
        casos.append((f"{d} f{f} r{r}: {quer} de experiencia para cada um" + (f" e {ouro} de ouro" if ouro else ""),
                      len(era["xp"]) == len(x["xp"]) > 0 and set(veio) == {quer} and x["ouro"] - era["ouro"] == ouro, (veio, x["ouro"] - era["ouro"])))
        era = x
    fim, lojas = saves["fim"], re.findall(r"^loja (-?\d+) ", biblioteca, re.M)
    casos += [("comprar gasta ouro e nao mexe na conta", o["compra"] < o["loja"] and c["compra"] == c["loja"] and fim["itens"][COMPRA] > era["itens"][COMPRA], (o["loja"], o["compra"], c["loja"], c["compra"])),
              ("furtar traz o objeto sem gastar ouro", o["furto"] == o["compra"] and fim["itens"][FURTO] > era["itens"][FURTO], (o["compra"], o["furto"], fim["itens"][FURTO])),
              ("e tira 1 da conta, uma vez", c["furto"] - c["compra"] == -1 and lojas == ["-1"], (c["compra"], c["furto"], lojas)),
              (f"doar gasta {DOA} e sobe a reputacao", o["templo"] - o["doou"] == DOA and fim["rep"] > era["rep"], (o["templo"], o["doou"], era["rep"], fim["rep"])),
              ("e a conta fica igual", c["doou"] == c["furto"], (c["furto"], c["doou"]))]
    return int(not all(x[1] for x in casos)), [f"{'certo ' if ok else 'ERRADO'} {nome}: {v}" for nome, ok, v in casos]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    bib = Path(f"{a.destino}.virtude.txt")
    if not a.so_comparar:
        l = Leitor(a.copia)
        novos = arquivos(l)
        if ja := [n for n in novos if (a.copia / "override" / n).exists()]:
            sys.exit(f"outra prova esta usando esta copia: {ja}")
        bib.unlink(missing_ok=True)
        os.environ.update(UVABRIU_SO=f"{convidados.compilar()} {virtude.compilar()}", UVVIRTUDE_LOG=str(bib))
        t.r.GANCHOS.update(GANCHOS)  # na loja a barra do mundo nao se desenha
        a.equipe = t.equipe()
        with tempfile.TemporaryDirectory() as tmp:
            a.base = Path(tmp) / "base"
            shutil.copytree(t.BASE, a.base)
            gam = t.v.gam_de(a.base)
            g = bytearray(ce.mm.forte(gam.read_bytes()))
            ele = struct.unpack_from("<I", g, struct.unpack_from("<I", g, 0x20)[0] + 4)[0]
            g[ele + 0x6A], g[ele + 0x273] = 200, LADRAO
            gam.write_bytes(g)
            try:
                for n, d in novos.items():
                    (a.copia / "override" / n).write_bytes(d)
                t.p.jogar(a, lua(*nomes(l)), roteiro(), 4)
            finally:
                for n in novos:
                    (a.copia / "override" / n).unlink(missing_ok=True)
    saves = {}
    for k in ("antes", *PAGAS, "fim"):
        p = a.destino / "partida" / k
        saves[k] = do_save(s) if p.is_dir() and (s := t.v.ultimo(p)) else None
    log = a.destino / "partida/jogo.log"
    s, diz = julgar(log.read_text(encoding="utf-8", errors="replace") if log.is_file() else "", bib.read_text() if bib.is_file() else "", saves)
    print("\n".join(diz))
    return s


if __name__ == "__main__":
    sys.exit(main())
