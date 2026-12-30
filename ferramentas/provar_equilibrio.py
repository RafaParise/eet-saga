#!/usr/bin/env python3
"""provar_equilibrio.py - P321 e P340, componente 2420, em partida: um item de cada tipo de mudanca, vestido, e o numero lido na FICHA do jogo (nao no arquivo).

Guerreiro: resistencia, salvamento, CA contra projetil, Forca, ataques, dano do arco (dano e ataques). Ladrao: esconder-se e mover-se em silencio. Regeneracao: a vida que volta em 24 s de jogo.
De cada item a ficha e lida sem ele e com ele. Alem disso, a Capa de Protecao Melhorada: o Ribald a vende, a Cerca Alta nao.
Nao mede: o veneno da Devastadora e o Espigao de Ixil (golpe em luta), a Forca minima das Placas de Mithril nem a protecao contra critico (sorteio): esses ficam no equilibrio_de_itens.py, que le o arquivo.
Uso: python3 ferramentas/provar_equilibrio.py COPIA DESTINO [--so-ler] [--crua]    (~2 min)   --crua: mostra a ficha inteira de cada item
Saida 0 = tudo como na tabela docs/ITENS-EM-EQUILIBRIO.md; 1 = numero diferente; 2 = sem prova
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prova_rapida as p  # noqa: E402
from lojas_itens import Leitor, ler_itm  # noqa: E402

E = p.r.eval_
AJUDA = r"""
function uvS(x) return (tostring(x):gsub('[\r\n]+', ';')) end
function uvFicha(quem)
  local f = characters[currentID]
  if not f then for _, x in pairs(characters) do if type(x) == 'table' and x.proficiencies then f = x end end end
  if not f then uvLog('SEM FICHA ' .. quem) return end
  local q = f.proficiencies
  local h = ''
  for _, x in pairs(q.class_skills or {}) do if type(x) == 'table' then h = h .. uvS(Infinity_FetchString(x.strRef)) .. '=' .. uvS(x.current) .. ';' end end
  local partes = {forca = f.attr.str.current, ca = uvS(f.AC.current) .. ' // ' .. uvS(f.AC.details), ataques = q.numAttacks.current, dano = uvS(f.damage.min) .. '-' .. uvS(f.damage.max) .. ' // ' .. uvS(f.damage.details),
    salva = uvS(q.savingThrows), resiste = uvS(q.resistances), pericia = h, vida = f.HP.current}
  for k, x in pairs(partes) do uvLog('FICHA ' .. quem .. ' ' .. k .. ' ' .. tostring(x)) end
end
function uvVende(loja, item)
  local n = 0
  for _, x in ipairs(store.storeItems or {}) do if string.find(tostring(x.label), item, 1, true) then n = n + 1 end end
  uvLog('LOJA ' .. loja .. ' ' .. n)
end
"""
GUERREIRO = {"z0ring94": "SLOT_RING_LEFT", "z0ring88": "SLOT_RING_LEFT", "uring2b": "SLOT_RING_LEFT", "helm19": "SLOT_HELMET", "z0shld93": "SLOT_SHIELD", "shld07": "SLOT_SHIELD", "hamm09": "SLOT_WEAPON", "ulbow5a": "SLOT_WEAPON",
             "sbowebu": "SLOT_WEAPON", "z0bowc02": "SLOT_WEAPON"}
LADRAO = {"bootqui": "SLOT_BOOTS", "z5clck17": "SLOT_CLOAK", "z5boot14": "SLOT_BOOTS"}
REGENERA = {"z0ring97": 4, "z0ring89": 8}  # item: pontos em 24 s de jogo (1 por rodada; 1 a cada 3 s)
CAPA = "clck31"
TELA = ("attributeItems", "to 'ipairs' (table expected, got nil)")  # a ficha da LeUI reclama no 1o quadro em que abre, antes de os dados chegarem; os numeros vem certos em seguida
SILENCIO, ESCONDER = "Mover-se em Silêncio", "Esconder-se nas Sombras"  # nomes da lista de pericias da ficha


def eu(acao):
    return E(f"ActionOverride(Player1,{acao})")


# o save entra de cajado, que ocupa as duas maos: com ele o escudo nao vale
UMA_MAO = [(700, eu('GiveItemCreate("sw1h04",Myself,1,0,0)')), (900, eu('XEquipItem("sw1h04",Myself,SLOT_WEAPON,EQUIP)'))]


def ficha(quem):
    return [(1000, "e:SelectEngine(characterScreen)"), (900, "Infinity_OnPortraitLClick(0)"), (900, f"uvFicha('{quem}')"), (900, "e:SelectEngine(worldScreen)")]


def vestir(itens):
    out = ficha("nada")
    for i, onde in itens.items():
        flecha = [(600, eu('GiveItemCreate("arow01",Myself,20,0,0)')), (600, eu('XEquipItem("arow01",Myself,SLOT_AMMO,EQUIP)'))] if "bow" in i else []
        out += [*flecha, (600, eu(f'GiveItemCreate("{i}",Myself,1,0,0)')), (900, eu(f'XEquipItem("{i}",Myself,{onde},EQUIP)')), *ficha(i)]
        out += [(600, eu("SelectWeaponAbility(SLOT_FIST,0)"))] if "bow" in i else []  # tirado com a flecha na mao, por comando, o arco deixa o efeito para tras
        out += [(600, eu(f'XEquipItem("{i}",Myself,-1,UNEQUIP)')), (600, eu(f'DestroyItem("{i}")'))]
    return out + ficha("fim")


def casos(nome_da_capa):
    fim, regen = [(500, "uvLog('fim')")], []
    for i in REGENERA:  # a vida desce e o anel trabalha 24 s com o relogio do jogo andando; na ficha ele para
        regen += [(700, eu(f'GiveItemCreate("{i}",Myself,1,0,0)')), (700, eu("ApplyDamagePercent(Myself,90,0)")), (700, eu(f'XEquipItem("{i}",Myself,SLOT_RING_LEFT,EQUIP)')),
                  *ficha(i + "-antes"), (24000, "uvLog('anda')"), *ficha(i + "-depois"), (700, eu(f'XEquipItem("{i}",Myself,-1,UNEQUIP)')), (700, eu(f'DestroyItem("{i}")'))]
    loja = [(1500, "C:CreateCreature('ribald')")]
    for s in ("highhedg", "ribald"):
        loja += [(3500, E(f'ActionOverride("ribald",StartStore("{s}",Player1))')), (4000, f"uvVende('{s}', [[{nome_da_capa}]])")]
    return {"guerreiro": UMA_MAO + vestir(GUERREIRO) + fim, "ladrao": [(6000, eu("ChangeClass(Myself,THIEF)"))] + vestir(LADRAO) + fim, "regenera": regen + fim, "loja": loja + fim}


def passos(fases):
    """uma espera a cada ~15 s de fases: o log: de uma linha so espera 40 s"""
    out, t = [], 0
    for k, (ms, _x) in enumerate(fases, 1):
        t += ms + 300
        if t > 15000 or k == len(fases):
            out.append(f"log:UVREF.fase.{k}[.]")
            t = 0
    return " ".join([*out, p.FIM])


PASSOS_LOJA = " ".join(f"log:UVREF.LOJA.{s} foto:{s} clique:STORE_CHOOSER/DONE_BUTTON" for s in ("highhedg", "ribald")) + " " + p.FIM


def numeros(t):
    """'Frio: 40;Veneno: 14' -> {'Frio': 40, ...}; tambem 'Mover-se em Silencio=17'"""
    return {k.strip(): int(v) for k, v in re.findall(r"([^;:=]+)[:=] *([+-]?\d+)", t)}


def julgar(f):
    """[(item, o que devia ser, o que a ficha disse, certo?)]; f = {item: {campo: texto}} dos casos de vestir"""
    vazio, out = {}, []

    def ve(i, campo, chave, quer, diz=""):
        tem = f.get(i, vazio).get(campo)
        v = None if tem is None else numeros(tem).get(chave, 0) if chave else tem
        out.append((i, f"{chave or campo} {quer}", v, v is not None and (abs(v - quer) <= 1 if diz == "perto" else v == quer)))

    base = {k: f[k] for k in ("nada", "nada-ladrao") if k in f}
    ve("z0ring94", "resiste", "Frio", 40)
    ve("z0ring88", "resiste", "Frio", 60)
    ve("uring2b", "resiste", "Projétil", 10)
    ve("uring2b", "ca", "Projétil", -4)
    ve("shld07", "resiste", "Projétil", 10)
    ve("z0shld93", "ca", "Projétil", -5)  # +1 do escudo e +4 do estilo de espada e escudo do guerreiro da prova
    for k, v in numeros(base.get("nada", vazio).get("salva", "")).items():
        ve("helm19", "salva", k, v - 1)
    ve("hamm09", "forca", "", "21")
    comum = f.get("z0bowc02", vazio).get("ataques", "sem ficha")  # quem nao tem a pericia atira menos que 2: compara com o arco comum
    ve("ulbow5a", "ataques", "", comum)
    ve("sbowebu", "ataques", "", comum)
    ve("z0bowc02", "dano", "Arco Longo Composto de Mestre", 1)
    antes = numeros(base.get("nada-ladrao", vazio).get("pericia", ""))
    for i, soma in {"bootqui": {SILENCIO: 25}, "z5clck17": {ESCONDER: 20, SILENCIO: 20}, "z5boot14": {ESCONDER: 30, SILENCIO: 30}}.items():
        for k, mais in soma.items():
            ve(i, "pericia", k, antes.get(k, -999) + mais)
    for i, mais in REGENERA.items():
        x = f.get(i + "-antes", vazio).get("vida")
        f.setdefault(i, {})["vida"] = f"voltou: {int(f.get(i + '-depois', vazio).get('vida', -999)) - int(x)}" if x else ""
        ve(i, "vida", "voltou", mais, "perto")
    return out


def ler(linhas):
    """{item: {campo: texto}}"""
    out = {}
    for x in linhas:
        if m := re.match(r"FICHA (\S+) (\S+) (.*)", x):
            out.setdefault(m[1], {})[m[2]] = m[3]
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--crua", action="store_true")
    ap.add_argument("--caso", choices=("guerreiro", "ladrao", "regenera"))
    a = ap.parse_args(argv)
    l = Leitor(a.copia)
    cs = casos(l.txt(ler_itm(l.ler(CAPA, "itm"))["ident"]))
    cs = {k: x for k, x in cs.items() if a.caso in (None, k)}
    saiu = p.rodar(a.copia, a.destino, cs, {k: PASSOS_LOJA if k == "loja" else passos(x) for k, x in cs.items()}, extra=AJUDA, ganchos={"name 'STORE_BUYSELL'": "uvTick()"}, juntos=1, prazo=600,
                   base=Path.home() / ".cache/eet-prova-volta/base")
    f, ruim, faltou = {}, 0, []
    for caso, linhas in saiu.items():
        meu = [x for x in linhas if x.startswith(("ERRO", "nao veio", "SEM FICHA")) and not any(k in x for k in TELA)]
        if meu or "fim" not in linhas:
            faltou.append(f"{caso}: {meu[:2] or 'nao chegou ao fim'}")
        f |= {("nada-ladrao" if (k, caso) == ("fim", "ladrao") else k): x for k, x in ler(linhas).items() if (k, caso) != ("nada", "ladrao")}  # a troca de classe demora a chegar a ficha: a do comeco vem zerada
        if a.crua:
            print("==", caso, *(f"  {k} {x}" for k, x in ler(linhas).items()), sep="\n")
    meus = {"guerreiro": set(GUERREIRO), "ladrao": set(LADRAO), "regenera": set(REGENERA)}
    for i, quer, tem, certo in julgar(f):
        if any(i in meus.get(c, ()) for c in cs):
            faltou += [f"{i}: sem ficha"] if tem is None else []
            ruim += tem is not None and not certo
            print("ok   " if certo else "FALHA", i, "devia", quer, "ficha:", tem)
    if "loja" in cs:
        n = {m[1]: int(m[2]) for x in saiu["loja"] if (m := re.match(r"LOJA (\S+) (\d+)", x))}
        certo = n.get("highhedg") == 0 and n.get("ribald", 0) > 0
        faltou += [] if len(n) == 2 else ["loja: nao abriu"]
        ruim += len(n) == 2 and not certo
        print("ok   " if certo else "FALHA", "Capa de Protecao Melhorada: Cerca Alta", n.get("highhedg"), "Ribald", n.get("ribald"))
    print(f"{ruim} numero(s) diferente(s) da tabela" if not faltou else "SEM PROVA: " + "; ".join(faltou))
    return 2 if faltou else int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
