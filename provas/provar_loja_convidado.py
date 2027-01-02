#!/usr/bin/env python3
"""provar_loja_convidado.py - P228 e P283, numa COPIA com o 1650: a loja, o templo e a estalagem servem os dois convidados.

Seis na equipe, o Minsc e a Dynaheir convidados, ela morta. No templo (11RAGNIB): o retrato do Minsc clicado poe a loja a mostrar as coisas DELE; o retrato da Dynaheir deixa
comprar a Ressurreicao para ela. Na estalagem (BINNKEEP), com a Dynaheir na tela, o quarto cura os seis por igual: ninguem fica acordado por ter cedido a vaga.
O motor lanca UMA vez, no descanso, as curas memorizadas, mesmo com "Heal Party on Rest" em 0 (a opcao so liga o repetir ate curar): o Enfurecer (UVBK01) do UVT4, 2 usos que curam 5, vai para o druida
[Certo, partida de 01/01/2027: sem ele os 10 a mais somem; a Aura do espirito, UVTD01, foi tirada numa partida e os 10 continuaram]. Por isso a magia que fere tambem tira as CURAS_NATAS da ficha: o que se mede e o quarto.
Uso: python3 provar_loja_convidado.py COPIA DESTINO [--so BIBLIOTECA.so] [--so-comparar]      ~3 min
Saida 0 = tudo isso, com o ouro cobrado e a equipe igual ao fim; 1 = algo diferente; 2 = sem prova
"""
import argparse
import os
import re
import struct
import sys
from pathlib import Path

import provar_convidado_luta as l
import provar_desarme as des

d, p, r, v, ida, convidados = l.d, l.p, l.r, l.v, l.ida, l.convidados
TEMPLO, ESTALAGEM, FERE, VIDA = "11RAGNIB", "BINNKEEP", "UVRFIC20", 20
CURAS_NATAS = ("UVBK01",)
PARADAS = ("antes", "templo", "ferido", "dormiu")
PERTO = {"MINSC": (1170, 610), "DYNAHEIR": (1150, 570)}  # ao lado do protagonista: a loja so atende quem esta perto
AJUDA = """
function uvPainel(menu)
  for i = 0, 3 do
    if storeScreen:GetPanelButtonEnabled(i) and storeScreen:GetMenuName(storeScreen:GetPanelButtonPanelId(i)) == menu then setStoreMainPanel(i) uvLog('painel ' .. menu) return end
  end
  uvLog('ERRO sem o painel ' .. menu)
end
function uvCoisas(q)
  local t = {}
  for _, x in ipairs(store.groupItems) do t[#t + 1] = tostring(x.label) end
  uvLog('coisas ' .. q .. ' ' .. #t .. ' [' .. table.concat(t, ';') .. ']')
end
function uvRessuscita()
  local s, qual = {}, nil
  for i, x in ipairs(store.healingSpells) do
    s[#s + 1] = x.value .. '=' .. x.valid
    if x.valid == 1 then qual = i end -- com um morto na tela so valem Reviver e Ressurreicao; a ultima e a Ressurreicao. O preco muda com o nivel dele
  end
  if qual then storeScreen:SelectSpellItem(qual - 1, true) end
  uvLog('curas ' .. table.concat(s, ' ') .. ' custo ' .. tostring(storeScreen:GetSpellCost()))
  if storeScreen:GetSpellCost() > 0 then storeScreen:OnBuySpellButtonClick() end
end
"""


def fases():
    """[(nome, ms de folga DEPOIS, so no mundo?, Lua)]"""
    ev = r.eval_
    salva = p.OLHA + ev("SaveGame(1)")
    cria, vira = d.fases()[1:3]
    perto = " ".join(ev(f'ActionOverride("{q}",{a})') for q, (x, y) in PERTO.items() for a in ("ClearActions(Myself)", f"JumpToPoint([{x}.{y}])"))

    def loja(nome):
        return ev(f'ActionOverride(Player1,StartStore("{nome}",Player1))')
    fere = " ".join(ev(f'ActionOverride(Player{i},ApplySpellRES("{FERE}",Myself))') for i in range(1, 7))
    return [("cria", cria[0], True, cria[1]), ("vira", vira[0], True, vira[1] + " " + ev("GivePartyGold(20000)")), ("perto", 5000, True, perto), ("morre", 5000, True, ev('Kill("DYNAHEIR")')), ("antes", 5000, True, salva),
            ("templo", 5000, True, loja(TEMPLO)), ("vende", 5000, False, "uvPainel('STORE_BUYSELL')"), ("dele", 5000, False, "uvCoisas('minsc')"), ("cura", 5000, False, "uvPainel('STORE_HEALING')"),
            ("compra", 4000, False, "uvRessuscita()"), ("fecha", 6000, False, "storeScreen:OnMainDoneButtonClick()"), ("salva1", 5000, True, salva),
            ("fere", 4000, True, fere), ("salva3", 9000, True, salva), ("estalagem", 5000, True, loja(ESTALAGEM)), ("quartos", 5000, False, "uvPainel('STORE_ROOMS')"),
            ("aluga", 9000, False, "storeScreen:SetRoomType(1) uvLog('quarto ' .. tostring(storeScreen:GetRoomCost())) storeScreen:OnRentRoomButtonClick()"),
            ("fecha2", 6000, False, "if e:GetActiveEngine() == storeScreen then storeScreen:OnMainDoneButtonClick() end"), ("salva2", 5000, True, salva), ("fim", 1000, False, "uvLog('fim')")]


def lua():
    return r.MOTOR + AJUDA + "uvP = {\n" + "".join(f"  {{{ms}, function() {p.PRONTO if mundo else ''}{x} end}},\n" for _, ms, mundo, x in fases()) + "}\n"


def passos():
    n = {nome: i for i, (nome, *_) in enumerate(fases(), 1)}

    def fase(nome):
        return f"log:UVREF.fase.{n[nome]}[.] "

    def retrato(q):
        return f"espera:1.5 clique:{l.RETRATO[q]} espera:1 "
    return (v.ABRE + fase("antes") + "saves:antes,1 " + fase("vende") + retrato("MINSC") + "foto:vende-minsc " + fase("cura") + retrato("DYNAHEIR") + "foto:templo-dynaheir " + fase("compra") + "espera:1 foto:comprou "
            + fase("salva1") + "foto:viva saves:templo,2 " + fase("salva3") + "saves:ferido,3 " + fase("quartos") + retrato("DYNAHEIR") + "foto:quarto " + fase("salva2") + "foto:dormiu saves:dormiu,4 " + fase("fim")).split()


def mochila(b):
    """quantos itens nos 16 lugares da mochila (21 a 36 da tabela; 18 a 20 sao os itens rapidos): a loja so mostra estes, o que se veste nao"""
    o, = struct.unpack_from("<I", b, 0x2B8)
    return sum(x != 0xFFFF for x in struct.unpack_from("<16H", b, o + 2 * 21))


def fere():
    """a magia que poe cada um em VIDA pontos e lhe tira as CURAS_NATAS (efeito 172), que o motor lancaria no descanso"""
    b = bytearray(des.magia(12, VIDA, 1))
    for cura in CURAS_NATAS:
        b += struct.pack("<HBBiiBBIBB8s", 172, 1, 0, 0, 0, 1, 0, 0, 100, 0, cura.encode()).ljust(48, b"\0")
    struct.pack_into("<H", b, 0x72 + 0x1E, 1 + len(CURAS_NATAS))
    return bytes(b)


def ler(save):
    g = v.gam_de(save).read_bytes()
    s = {"ouro": struct.unpack_from("<I", g, 0x18)[0], "equipe": {}, "convidados": {}}
    for desloc in (0x20, 0x30):
        o, n = struct.unpack_from("<II", g, desloc)
        for e in range(o, o + 352 * n, 352):
            co, ct = struct.unpack_from("<II", g, e + 4)
            b = g[co:co + ct]
            x = {"vida": struct.unpack_from("<h", b, 0x24)[0], "morto": bool(struct.unpack_from("<I", b, 0x20)[0] & 0x800), "itens": struct.unpack_from("<I", b, 0x2C0)[0], "mochila": mochila(b)}
            nome = p.c.txt(b[0x280:0x2A0]).upper()
            if desloc == 0x20:
                s["equipe"][struct.unpack_from("<H", g, e + 2)[0]] = x
            elif nome in d.DOIS and b[0x270] == d.FAMILIAR:
                s["convidados"].setdefault(nome, []).append(x)
    return s


def comparar(s, log):
    a, t, f, z = (s[x] for x in PARADAS)
    if sorted(len(a["convidados"].get(q, [])) for q in d.DOIS) != [1, 1] or not a["convidados"]["DYNAHEIR"][0]["morto"]:
        return [f"SEM PROVA: antes deviam ser o Minsc vivo e a Dynaheir morta, convidados: {a['convidados']}"]
    ruim = []
    for nome, x in s.items():
        if len(x["equipe"]) != 6 or any(len(x["convidados"].get(q, [])) != 1 for q in d.DOIS):
            ruim.append(f"{nome}: deviam ser 6 na equipe e os dois convidados uma vez so: {len(x['equipe'])}, { {q: len(y) for q, y in x['convidados'].items()} }")
    if ruim:
        return ruim
    m = re.search(r"UVREF coisas minsc (\d+)", log)
    if not m or int(m[1]) != a["convidados"]["MINSC"][0]["mochila"]:
        ruim.append(f"a loja devia mostrar os {a['convidados']['MINSC'][0]['mochila']} itens da mochila do Minsc: {m and m[0]}")
    if t["convidados"]["DYNAHEIR"][0]["morto"]:
        ruim.append(f"o templo nao ressuscitou a Dynaheir: {re.findall(r'UVREF curas .*', log)}")
    preco = re.search(r"UVREF curas .* custo (\d+)", log)
    if not preco or not int(preco[1]) or a["ouro"] - t["ouro"] != int(preco[1]):
        ruim.append(f"o templo devia cobrar o que mostrou: {preco and preco[1]}, ouro {a['ouro']} -> {t['ouro']}")
    if f["ouro"] <= z["ouro"]:
        ruim.append(f"SEM PROVA: o quarto nao foi alugado: ouro {f['ouro']} -> {z['ouro']}")
    # o protagonista tem menos de VIDA de maximo e nao foi ferido: fica fora da conta
    curou = {k: x["vida"] - f["equipe"][k]["vida"] for k, x in z["equipe"].items() if f["equipe"][k]["vida"] < a["equipe"][k]["vida"]}
    if len(curou) < 5 or len(set(curou.values())) != 1 or min(curou.values()) < 1:
        ruim.append(f"o quarto nao curou os feridos por igual: {curou} (um so com mais: ver se a dormiu.png diz 'Feiticos de cura lancados' e que cura ele tem memorizada)")
    return ruim + ["Lua: " + e for e in re.findall(r"UVREF ERRO (.*)", log)]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar:
        if not convidados.serve(a.copia) or "UV_CONVIDADOS" not in (a.copia / "override/ui.menu").read_text(encoding="utf-8", errors="replace"):
            print("SEM PROVA: a copia nao tem o componente 1650, ou a biblioteca nao conhece o executavel dela")
            return 2
        a.base, a.equipe = ida.BASE, ida.equipe()
        os.environ["UVABRIU_SO"] = str(a.so or convidados.compilar())
        spl = a.copia / "override" / f"{FERE}.SPL"
        try:
            spl.write_bytes(fere())
            p.jogar(a, lua(), passos(), 5)
        finally:
            spl.unlink(missing_ok=True)
    registro = a.destino / "partida" / "jogo.log"
    if not registro.is_file():
        print(f"SEM PROVA: não há jogo.log em {registro.parent}")
        return 2
    log = registro.read_text(encoding="utf-8", errors="replace")
    print(*re.findall(r"UVREF ((?:painel|coisas|curas|quarto|ERRO).*)", log), sep="\n")
    s = {}
    for nome in PARADAS:
        x = v.ultimo(a.destino / "partida" / nome)
        if not x:
            print(f"SEM PROVA: a partida nao chegou a {nome}")
            return 2
        s[nome] = ler(x)
        print(nome, s[nome])
    ruim = comparar(s, log)
    print(*ruim or ["a loja mostra o que e do convidado, o templo ressuscita a convidada e o quarto cura os seis por igual"], sep="\n")
    return 2 if any(x.startswith("SEM PROVA") for x in ruim) else int(bool(ruim))


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))
