#!/usr/bin/env python3
"""provar_aprender.py - P93, P155 e P156, numa COPIA com os componentes 975 e 977 e a interface do IWD2: os caminhos ate o feitico novo ou oculto, pela tela.

  sobe     um feiticeiro passa do 3o ao 4o nivel, ESCOLHE Escuridao na tela de subida, descansa e a lanca do proprio livro no inimigo
  compra   um mago compra na loja do Orrick os nove pergaminhos dos feiticos liberados, copia cada um para o livro, memoriza, descansa e lanca um
  novas1, novas2  o mesmo com TODOS os pergaminhos das magias do IWD2 (975): 1o ao 4o nivel (lanca Adaga de Gelo) e 5o ao 9o (lanca Esfolar)
  paladino um paladino passa do 1o ao 5o nivel pela tela e ganha mais quatro usos da Protecao contra o Mal (P94, componente 1040)
  clerigo  um clerigo passa do 13o ao 14o nivel, ganha Invocar Monstro VII, VIII e IX no livro (poder uvmmon7), memoriza a VII, descansa e a lanca
Uso: python3 provar_aprender.py COPIA DESTINO --base SAVE --equipe SAVE [--casos sobe,compra,novas1,novas2,clerigo] [--so-comparar]     (~1,5 min)
Saida 0 = tudo certo; 1 = algo diferente; 2 = alguma partida nao acabou.
"""
import argparse
import collections
import json
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import auditar_progressao as au  # noqa: E402
import gerar_magias_iwd2 as gm  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_classes as pc  # noqa: E402
import provar_compra as cp  # noqa: E402
import provar_dupla as d  # noqa: E402
import provar_magias_novas as pn  # noqa: E402
import provar_ocultos as po  # noqa: E402
import provar_progressao as g  # noqa: E402
import provar_tela_dupla as t  # noqa: E402
import provar_volta as v  # noqa: E402

E, EU = pn.E, pn.LANCA
LOJA = "kuork1"
GANCHOS = {**g.GANCHOS, **cp.GANCHOS}
LANCADA = {"compra": ("Invocar Vaca", 6), "novas1": ("Adaga de Gelo", 5), "novas2": ("Esfolar", 20)}  # o que se lanca do livro, e o menor dano possivel
LUA = r"""
function uvMarcaCurta(nome)
  local qual, tam
  for i, x in ipairs(store.storeItems) do
    local r = tostring(x.label)
    if string.find(r, nome, 1, true) and (not tam or #r < tam) then qual, tam = i, #r end
  end
  if not qual then uvLog('NAO ACHOU ' .. nome) return end
  if store.storeItems[qual].highlight ~= 1 then storeScreen:SelectStoreItem(qual - 1, true) end
end
function uvQuer(nome)
  autopickSpells = function()
    for i, s in ipairs(chargen.choose_spell) do
      local b = spellBook and spellBook[chargen.currentSpellLevelChoice] and spellBook[chargen.currentSpellLevelChoice][s.key]
      local n = b and tostring(Infinity_FetchString(b.name)) or '?'
      if n == nome and not s.known and not s.enabled then createCharScreen:OnLearnMageSpellButtonClick(i) uvLog('escolheu ' .. n) return end
    end
    for i, s in ipairs(chargen.choose_spell) do
      if chargen.extraSpells > 0 and not s.known and not s.enabled then createCharScreen:OnLearnMageSpellButtonClick(i) end
    end
  end
end
function uvReza(nome)
  local n = 0
  for _, m in pairs(characters[id].priestSpells[7] or {}) do
    if tostring(Infinity_FetchString(m.name)) == nome or tostring(m.name) == nome then priestScreen:MemorizeSpell(m.level, m.index) n = n + 1 end
  end
  uvLog('memorizou ' .. n)
end
function uvMemoriza()
  local n, f = 0, characters[id]
  for nivel = 1, 9 do
    for _, m in pairs(f.mageSpells[nivel] or {}) do mageScreen:MemorizeSpell(m.level, m.index) n = n + 1 end
  end
  uvLog('memorizou ' .. n)
end
"""


def comprados(copia, caso="compra"):
    l = gm.Leitor(copia)
    if caso.startswith("novas"):
        fs = json.loads((copia / "univo_eet/magias_iwd2/feitas.json").read_text(encoding="utf-8"))
        return [(f["perg"], f["pt"], f["spl"]) for f in fs if f.get("perg") and (f["nivel"] < 5) == (caso == "novas1")]
    fs = json.loads((copia / "univo_eet/ocultos/feitas.json").read_text(encoding="utf-8"))
    return [(f["perg"], f["pt"], f["spl"]) for f in fs if f["tipo"] == 1 and l.ler(f["perg"], "itm")]


def fases(caso, copia, x):
    salva = E("SaveGame(1)")
    if caso == "sobe":
        falta = g.limiar(x, "SORCERER", 4) - g.limiar(x, "SORCERER", 3)
        return [(1000, "uvLog('comeca')"), (900, "uvQuer('Escuridão, Raio de 4,5 metros')"), (500, E(f'AddXPObject("{EU}",{falta})')), (800, "uvVai(1)"),
                (900, "characterScreen:OnLevelUpButtonClick()"), (900, "createCharScreen:OnDoneButtonClick()"), (3500, "autopickSpells()"), (900, "uvAnda()"), (1000, "e:SelectEngine(worldScreen)"), (9000, E(f'ActionOverride("{EU}",RestParty())')),
                (2500, salva), (900, E(f'ActionOverride(Player1,CreateCreature("uvmalva",[{pn.PERTO}],0))')), (5000, E(f'ActionOverride("{EU}",SpellPointRES("SPWI228",[{pn.PERTO}]))') + " game:SelectAll() game:CenterOnGroupLeader()"),
                (900, "uvLog('foto')"), (3000, salva), (500, "uvLog('fim')")]
    if caso == "paladino":
        falta = g.limiar(x, "PALADIN", 5) - g.limiar(x, "PALADIN", 1)
        return [(1000, "uvLog('comeca')"), (2500, salva), (500, E(f'AddXPObject("{EU}",{falta})')), (800, "uvVai(1)"), (900, "characterScreen:OnLevelUpButtonClick()"),
                (900, "createCharScreen:OnDoneButtonClick()"), (900, "uvAnda()"), (900, "uvAnda()"), (900, "e:SelectEngine(worldScreen)"), (900, "uvLog('foto')"), (3000, salva), (500, "uvLog('fim')")]
    if caso == "clerigo":
        falta = g.limiar(x, "CLERIC", 14) - g.limiar(x, "CLERIC", 13)
        return [(1000, "uvLog('comeca')"), (500, E(f'AddXPObject("{EU}",{falta})')), (800, "uvVai(1)"), (900, "characterScreen:OnLevelUpButtonClick()"),
                (900, "createCharScreen:OnDoneButtonClick()"), (900, "uvAnda()"), (1500, "e:SelectEngine(priestScreen) Infinity_OnPortraitLClick(1)"), (900, "currentSpellLevel = 7"),
                (1500, "uvReza('Invocar Monstro VII')"), (1500, "uvLog('livro')"), (1000, "e:SelectEngine(worldScreen)"), (9000, E(f'ActionOverride("{EU}",RestParty())')), (1500, "e:SelectEngine(priestScreen) Infinity_OnPortraitLClick(1)"), (900, "currentSpellLevel = 7"),
                (2500, "uvLog('acordou')"), (1500, "e:SelectEngine(worldScreen)"), (2500, salva),
                (7000, E(f'ActionOverride("{EU}",SpellPointRES("SPPR760",[{pn.PERTO}]))') + " game:SelectAll() game:CenterOnGroupLeader()"), (900, "uvLog('foto')"), (3000, salva), (500, "uvLog('fim')")]
    itens = comprados(copia, caso)
    vaca = next(m for _, n, m in itens if n == LANCADA[caso][0])
    nomes = " ".join(f"uvMarcaCurta([[{n}]])" for _, n, _ in itens)  # o rotulo mais curto: "Invocar Monstro I" tambem esta dentro de "Invocar Monstro II"
    return [(1500, "C:CreateCreature('ribald') " + E("GiveGoldForce(400000)")), (900, f"Infinity_OnPortraitLClick(1)"), (3500, E(f'ActionOverride("ribald",StartStore("{LOJA}","{EU}"))')), (1500, nomes), (900, "uvLog('marcou')"),
            (2500, "storeScreen:OnBuyItemButtonClick()"), (10000 + 5000 * len(itens), "uvLog('comprou')"), (1500, "e:SelectEngine(mageScreen) Infinity_OnPortraitLClick(1)"), (1500, "uvMemoriza()"), (1000, "e:SelectEngine(worldScreen)"),
            (9000, E(f'ActionOverride("{EU}",RestParty())')), (900, E(f'ActionOverride(Player1,CreateCreature("uvmalva",[{pn.PERTO}],0))')), (2500, salva),
            (4500, E(f'ActionOverride("{EU}",SpellRES("{vaca.upper()}","uvalvoa"))') + " game:SelectAll() game:CenterOnGroupLeader()"), (900, "uvLog('foto')"), (3000, salva), (500, "uvLog('fim')")]


def copiar(n):
    """a mochila enche por coluna, de duas em duas (16 lugares)"""
    return " ".join(f"direito:{483 + 46 * (k // 2)},{380 + 48 * (k % 2)} espera:0.8 " + ("foto:pergaminho " if not k else "") + "clique:640,549 espera:1 " + ("foto:copia " if not k else "") + "clique:637,391 espera:0.8" for k in range(n))


def compra(n):
    return (f"log:UVREF.marcou foto:marcou log:UVREF.comprou foto:comprou clique:1024,475 espera:2 clique:849,553 espera:1 tecla:i espera:2 foto:mochila {copiar(n)} foto:copiou tecla:i "
            "log:UVREF.memorizou foto:livro log:UVREF.foto foto:lancou log:UVREF.fim saves:s0,0")


PASSOS = {"paladino": "log:UVREF.foto foto:subiu log:UVREF.fim saves:s0,0",
          "sobe": "log:UVREF.escolheu espera:1 foto:escolheu log:UVREF.foto foto:lancou log:UVREF.fim saves:s0,0",
          "clerigo": "log:UVREF.livro foto:livro log:UVREF.acordou foto:acordou log:UVREF.foto foto:lancou log:UVREF.fim saves:s0,0"}


def ficha(molde, caso):
    if caso == "sobe":
        b = bytearray(pc.nua(molde, 19, 0, (3, 0)))
        g.sem_memorizadas(b)
        struct.pack_into("<I", b, 0x18, 5000)
    elif caso == "paladino":
        b = bytearray(pc.nua(molde, 6, 0, (1, 0)))
        struct.pack_into("<I", b, 0x18, 0)
    elif caso == "clerigo":
        b = bytearray(pc.nua(molde, 3, 0, (13, 0)))
        g.sem_memorizadas(b)
        struct.pack_into("<I", b, 0x18, 1125000)  # o 13o nivel do clerigo
        b[0x23B] = 25
    else:
        b = bytearray(pn.ficha(molde, 1, (20, 0)))
        o, n = struct.unpack_from("<II", b, 0x2A8)
        for k in range(o, o + 16 * n, 16):
            if struct.unpack_from("<H", b, k + 6)[0] == 1:  # quatro vagas de mago por nivel, as do 20o
                struct.pack_into("<HH", b, k + 2, 4, 4)
    struct.pack_into("<HH", b, 0x24, 400, 400)
    b[0x23A] = 25  # inteligencia: copiar nunca falha
    return bytes(b)


def conhece(f):
    o, n = struct.unpack_from("<II", f, 0x2A0)
    return {v.c.txt(f[o + 12 * k:o + 12 * k + 8]).lower() for k in range(n)}


def conferir(copia, destino, caso):
    ss = pn.lidos(destino / caso)
    if len(ss) != 2:
        return [("SEM PROVA", f"{len(ss)} saves de 2")]
    (_, antes, eram), (_, depois, vivas) = ss
    if caso == "paladino":
        usos = [sum(v.c.txt(f[o + 12 * k:o + 12 * k + 8]).lower() == "spcl213" for o, n in [struct.unpack_from("<II", f, 0x2B0)] for k in range(n)) for f in (antes[EU], depois[EU])]
        return [("ok" if depois[EU][0x234] == 5 and usos[1] - usos[0] == 4 else "ERRO", f"nivel {antes[EU][0x234]} > {depois[EU][0x234]}; usos da Protecao contra o Mal {usos}")]
    if caso == "clerigo":
        tres, sabe = {"sppr760", "sppr761", "sppr762"}, conhece(antes[EU])
        rez = [f"{v.c.txt(f[o + 12 * k:o + 12 * k + 8]).lower()}:{struct.unpack_from('<I', f, o + 12 * k + 8)[0] & 1}" for f in (antes[EU], depois[EU]) for o, n in [struct.unpack_from("<II", f, 0x2B0)] for k in range(n)]
        veio = collections.Counter(c for c, _ in vivas) - collections.Counter(c for c, _ in eram)
        pode = {c for c, _ in pn.lista_de(pn.dados()[next(f["iwd"] for f in json.loads((copia / "univo_eet/magias_iwd2/feitas.json").read_text(encoding="utf-8")) if f["spl"] == "sppr760")])}
        return [("ok" if tres <= sabe else "ERRO", f"nivel {antes[EU][0x234]}; no livro: {sorted(tres & sabe)}"),
                ("ok" if veio and set(veio) <= pode and "sppr760:1" in rez and "sppr760:0" in rez else "ERRO", f"Invocar Monstro VII do livro (memorizada antes e depois: {rez}); veio {dict(veio)}")]
    a, b = dict(eram).get("uvmalva"), dict(vivas).get("uvmalva")
    quer = {"spwi228"} if caso == "sobe" else {m for _, _, m in comprados(copia, caso)}
    falta = quer - conhece(antes[EU])
    out = [("ERRO" if falta else "ok", f"no livro: {sorted(quer - falta)}" + (f"; FALTA {sorted(falta)}" if falta else ""))]
    if not b:
        return out + [("SEM PROVA", "o inimigo sumiu")]
    if caso == "sobe":
        cego = any(e[0] == 74 for e in pn.efeitos(b, "spwi228"))
        return out + [("ok" if cego else "ERRO", f"Escuridao lancada do livro; inimigo cego: {cego}")]
    nome, minimo = LANCADA[caso]
    eu = next(m for _, n, m in comprados(copia, caso) if n == nome)
    perdeu = struct.unpack_from("<H", a, 0x24)[0] - struct.unpack_from("<H", b, 0x24)[0] if a else 0
    gasta = [struct.unpack_from("<I", f, o + 12 * k + 8)[0] & 1 for f in (antes[EU], depois[EU]) for o, n in [struct.unpack_from("<II", f, 0x2B0)] for k in range(n) if v.c.txt(f[o + 12 * k:o + 12 * k + 8]).lower() == eu]
    rep = [r_ for _, r_ in sorted(po.reputacao(destino / caso).items())]
    ok = perdeu >= minimo and gasta == [1, 0] and len(set(rep)) == 1  # sem teto: o protagonista tambem bate no ogro
    return out + [("ok" if ok else "ERRO", f"{nome} lancada do livro (memorizada antes e depois: {gasta}); inimigo perdeu {perdeu}; reputacao {rep}")]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, default=p.BASE)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--casos", default="sobe,compra,novas1,novas2,clerigo")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia, quais = a.copia.resolve(), a.casos.split(",")
    x = au.Auditoria(a.copia)
    if not a.so_comparar:
        reg, molde = next(z for z in v.criados(v.gam_de(a.equipe).read_bytes()) if z[1][0x273] == 2)
        bases = {}
        for c in quais:
            bases[c] = a.destino / f"base-{c}"
            shutil.rmtree(bases[c], ignore_errors=True)
            shutil.copytree(a.base, bases[c])
            gam = v.gam_de(bases[c])
            gam.write_bytes(pn.forte(v.montar(gam.read_bytes(), [(reg, ficha(molde, c))])))
        posto = a.copia / "override/uvmalva.cre"
        try:
            posto.write_bytes(pn.alvo(gm.Leitor(a.copia), "a"))
            for n, linhas in p.rodar(a.copia, a.destino, {c: fases(c, a.copia, x) for c in quais}, {c: PASSOS.get(c) or compra(len(comprados(a.copia, c))) for c in quais}, base=bases, ganchos=GANCHOS, extra=d.GASTA + t.AJUDA + pc.AJUDA + cp.LUA + LUA, postos=p.quieto(a.copia)).items():
                print(*(f"{n}: {y}" for y in linhas if not y.startswith(("fase", "console"))), sep="\n")
        finally:
            posto.unlink(missing_ok=True)
    ruim = 0
    for c in quais:
        for estado, texto in conferir(a.copia, a.destino, c):
            ruim = max(ruim, {"ok": 0, "ERRO": 1, "SEM PROVA": 2}[estado])
            print(f"{estado:9} {c}: {texto}")
    return ruim


if __name__ == "__main__":
    sys.exit(main())
