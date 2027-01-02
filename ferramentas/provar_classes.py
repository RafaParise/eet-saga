#!/usr/bin/env python3
"""provar_classes.py - P66 e P199, numa COPIA com os componentes 670 e 1280 do univo_eet: o reforco das classes, so o dos livros, vale em jogo, so para quem deve e sem dobrar?

Treze fichas nuas (cada classe e kit que o 670 toca) (sem itens nem efeitos) comecam no nivel 1 (o monge no 0, para a tabela do nivel 1 tambem passar por ele), ganham XP e sobem pela tela do jogo
em tres paradas, a ultima no maximo da tabela. Em cada uma a propria ficha do jogo diz THAC0, dano, ataques e vida; no fim salva, recarrega e mede de novo.
Sem teclado: motor uvTick() do provar_reforma.py. Cinco partidas, duas ao mesmo tempo.
Uso: python3 ferramentas/provar_classes.py COPIA_DO_JOGO DESTINO --base SAVE_DO_EET --equipe SAVE [--so-comparar] [--sem-depuracao]   (~5 min) [--partidas 2,3,4: so estas] [--juntas 1]
Saida 0 = tudo como na tabela; 1 = diferenca; 2 = a partida nao acabou.
"""
import argparse
import collections
import concurrent.futures
import re
import shutil
import signal
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from devolve import devolve, lembra  # noqa: E402
import provar_dupla as d  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_tela_dupla as t  # noqa: E402
import provar_volta as v  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

LADRAO, GUERREIRO_LADRAO, FEITICEIRO, MONGE = 4, 9, 19, 20
ESPADACHIM, DISCIPULO = 0x400C0000, 0x40230000
# (nome, classe, kit, niveis de saida, XP total por parada, e o esperado por parada: niveis, bonus de acerto e de dano dos poderes, ataques, efeitos do univo_eet)
# o discipulo nao tem mais o UVDDAP: o 2190 o trocou pela Apoteose, que o provar_classes_do_livro.py mede
# o Espadachim tem o bonus original dele, 1 a cada 5 niveis; a rajada do monge esta no punho (1a5): ataques 2, 2 e 2 nos niveis 1, 3 e 6, com -2 no acerto ate o 4 e -1 no 5
CASOS = (("ladrao", LADRAO, 0, (1, 1), (5001, 2200001, 8800001),
          (((4,), 1, 0, "1", {"UVLBAC": 1}), ((20,), 5, 0, "2", {"UVLBAC": 5, "UVLBAT": 2}), ((50,), 5, 0, "2", {"UVLBAC": 5, "UVLBAT": 2}))),
         ("espadachim", LADRAO, ESPADACHIM, (1, 1), (160001, 2200001, 8800001),
          (((10,), 2, 2, "3/2", {"UVLBAT": 1}), ((20,), 4, 4, "2", {"UVLBAT": 2}), ((50,), 10, 10, "2", {"UVLBAT": 2}))),
         ("guerreiro/ladrao", GUERREIRO_LADRAO, 0, (1, 1), (16002, 6000002, 21000002),
          (((4, 4), 0, 0, "1", {}), ((20, 23), 0, 0, "2", {}), ((50, 50), 0, 0, "2", {}))),
         ("monge", MONGE, 0, (0, 1), (1, 4001, 20001),
          (((1,), -2, 0, "2", {}), ((3,), -2, 0, "2", {}), ((5,), -1, 0, "2", {}))),
         ("discipulo", FEITICEIRO, DISCIPULO, (1, 1), (60001, 3750001, 15000001),
          (((7,), 0, 0, "1", {}), ((20,), 0, 0, "1", {}), ((50,), 0, 0, "1", {}))),
         *((nome, MONGE, kit, (0, 1), (1, 2700001, 9450001), (((1,), -2, 0, "2", {}), ((20,), 0, 0, "4", {}), ((50,), 0, 0, "4", {})))
           for nome, kit in (("monge ate o 50", 0), ("lua sombria", 0x40240000), ("alma do sol", 0x40250000), ("velha ordem", 0x40320000), ("partidos", 0x40330000))),
         *((nome, LADRAO, kit, (0, 1), (160001, 2200001, 8800001),
            (((10,), 2 + dele, dele, "3/2", {"UVLBAC": 2, "UVLBAT": 1}), ((20,), 5 + dele, dele, "2", {"UVLBAC": 5, "UVLBAT": 2}), ((50,), 5 + dele, dele, "2", {"UVLBAC": 5, "UVLBAT": 2})))
           for nome, kit, dele in (("assassino", 0x400A0000, 1), ("cacador de recompensas", 0x400B0000, 0), ("dancarino das sombras", 0x40210000, 0))))


def vida_monge(nivel):
    """8 da ficha, dado cheio (8) ate o 9, 2 por nivel depois"""
    return 8 + 8 * min(nivel, 9) + 2 * max(0, nivel - 9)


PARTIDAS = ((0, 1, 2), (3, 4), (5, 6, 7), (8, 9), (10, 11, 12))
PARADAS = ("baixo", "meio", "fim", "recarga")
CERTO = "o reforco vale em jogo, so para quem deve, e nao dobra ao recarregar"
PCT_XP = 100  # quanto o heroi humano ganha de cada 100 de experiencia: o main le da copia (o 2460 da 110; 31/12: tudo saia no nivel 21 em vez do 20)
DO_1280 = ("UVLBAC", "UVLBAT", "UVDDAP", "UVMOIN", "UVMOFI", "UVMOVI", "UVLAGO", "UVLAAT", "UVDDPA", "UVDDEN")  # os reforcos que esta prova julga e os velhos do 670; raca (2460) e fichas de classe (2190) tem prova propria
GANCHOS = {**d.GANCHOS, "name 'CHARGEN_CHOOSE_SPELLS'": "uvTick()"}
AJUDA = r"""
uvVez = uvVez or 0
function uvVai(i)
  e:SelectEngine(characterScreen)
  Infinity_OnPortraitLClick(i)
end
function uvMede(quando, i)
  local f = characters[currentID]
  local function s(x) return (tostring(x):gsub('[\r\n]+', ';')) end
  uvLog('MEDE ' .. quando .. ' ' .. i .. ' |thac0=' .. s(f.THAC0.current) .. '|dano=' .. s(f.damage.min) .. '-' .. s(f.damage.max) .. '|ataques=' .. s(f.proficiencies.numAttacks.current)
    .. '|vida=' .. s(f.HP.max) .. '|det=' .. s(f.THAC0.details) .. ' // ' .. s(f.damage.details) .. ' // ' .. s(f.HP.details) .. '|')
end
-- uma tela por vez ate fechar; devolver a fase (uvN - 1) repete
function uvAnda()
  if e:GetActiveEngine() ~= createCharScreen then uvVez = 0 return end
  uvVez = uvVez + 1
  uvLog('tela ' .. uvVez .. ' passo ' .. tostring(createCharScreen:GetCurrentStep()) .. ' magias ' .. tostring(chargen.extraSpells) .. ' pronto ' .. tostring(createCharScreen:IsDoneButtonClickable()))
  if uvVez > 40 then uvVez = 0 uvLog('PRESA') return end
  uvN = uvN - 1
  if (chargen.extraSpells or 0) > 0 and chargen.choose_spell and #chargen.choose_spell > 0 then autopickSpells() end
  if createCharScreen:IsDoneButtonClickable() then createCharScreen:OnDoneButtonClick() return end
  uvGasta()
  uvPoder()
end
"""


def nua(ficha, classe, kit, niveis):
    """a ficha de prova: sem itens, efeitos nem magias, humana, com os niveis e a classe pedidos"""
    b = bytearray(ficha)
    struct.pack_into("<I", b, 0x10, struct.unpack_from("<I", b, 0x10)[0] & ~d.MARCAS)
    struct.pack_into("<I", b, 0x18, 0)
    struct.pack_into("<HH", b, 0x24, 8, 8)
    b[0x52], b[0x53] = 20, 1
    b[0x234:0x237] = bytes((*niveis, 0))
    struct.pack_into("<I", b, 0x244, kit or d.SEM_KIT)
    b[0x272], b[0x273] = d.HUMANO, classe
    vagas = struct.unpack_from("<I", b, 0x2B8)[0]
    b[vagas:vagas + 76] = b"\xff" * 76
    for conta in (0x2A4, 0x2C0, 0x2C8):  # magias conhecidas, itens, efeitos
        struct.pack_into("<I", b, conta, 0)
    return bytes(b)


def pct_xp(uvhumano):
    """a experiencia do humano nesta copia, em %, lida do feitico do 2460 (efeito 104, parametro 2 = 2); sem ele, 100"""
    if not uvhumano:
        return 100
    e = struct.unpack_from("<I", uvhumano, 0x6A)[0]
    return next((p1 for op, p1, p2 in (struct.unpack_from("<H2xii", uvhumano, i) for i in range(e, len(uvhumano) - 47, 48)) if (op, p2) == (104, 2)), 100)


def a_dar(falta):
    """quanto somar para o nivel ver `falta` de experiencia a mais: o humano sobe com PCT_XP por cento do que a ficha guarda"""
    return -(-falta * 100 // PCT_XP)


def ganho(xp, p):
    """o que somar na parada p para o total chegar a xp[p]. A 1a vai inteira, que o bonus pode ainda nao ter entrado: sobra ate 10% dela, longe do nivel seguinte"""
    return xp[0] if not p else -(-(xp[p] - xp[p - 1]) * 100 // PCT_XP)


def fases(casos):
    salva = r.eval_("SaveGame(1)")
    out = [(1000, "uvLog('comeca')")]
    for p, quando in enumerate(PARADAS[:3]):
        for vaga, i in enumerate(casos):
            xp = CASOS[i][4]
            out.append((400, r.eval_(f'AddXPObject("{v.MARCA}{vaga}",{ganho(xp, p)})')))
        for vaga, i in enumerate(casos):
            out += [(800, f"uvVai({vaga + 1})"), (1000, "uvLog('sobe ' .. tostring(characterScreen:IsLevelUpButtonClickable())) characterScreen:OnLevelUpButtonClick()"),
                    (600, "uvAnda()"), (800, f"uvVai({vaga + 1})"), (400, f"uvMede('{quando}', {i})")]
        out += [(1200, "e:SelectEngine(worldScreen)"), (4500, salva)]
    out += [(800, r.eval_('SetGlobal("UVSUJO","GLOBAL",1)')), (9000, "loadScreen:LoadGame(uvNovo())")]
    for vaga, i in enumerate(casos):
        out += [(800, f"uvVai({vaga + 1})"), (400, f"uvMede('recarga', {i})")]
    return out + [(1200, "e:SelectEngine(worldScreen)"), (4500, salva), (1000, "uvLog('fim')")]


def lua(casos):
    return (r.MOTOR + d.GASTA + t.AJUDA + AJUDA + "function uvNovo() return '000000001-(Abdel)-Gravação-Rápida-3' end\nuvP = {\n"
            + "".join(f"  {{{ms}, function() {x} end}},\n" for ms, x in fases(casos)) + "}\n")


def passos(casos):
    texto, n = v.ABRE, 0
    for i, (_, x) in enumerate(fases(casos), 1):
        if "uvMede" in x:
            texto += f"log:UVREF.fase.{i}[.] " * 2
        elif "SaveGame" in x:
            texto += f"log:UVREF.fase.{i}[.] " * 2 + f"saves:{PARADAS[n]},{n + 1} "
            n += 1
    return (texto + "foto:fim").split()


def ler_medidas(log):
    """{(parada, i): {thac0, dano (min, max), ataques, vida, det}}"""
    out = {}
    for quando, i, resto in re.findall(r"UVREF MEDE (\w+) (\d+) \|(.*)\|", log):
        x = dict(p.split("=", 1) for p in resto.split("|"))
        mi, ma = re.findall(r"-?\d+", x["dano"].replace("-", " "))[:2]
        out[quando, int(i)] = {"thac0": int(x["thac0"]), "dano": (int(mi), int(ma)), "ataques": x["ataques"], "vida": int(x["vida"]), "det": x["det"]}
    return out


def vagas(ficha):
    """[magias por dia de cada circulo de mago ou feiticeiro]"""
    o, n = struct.unpack_from("<II", ficha, 0x2A8)
    ls = [struct.unpack_from("<HHHH", ficha, o + 16 * i) for i in range(n)]
    return [cheias for _, _, cheias, tipo in sorted(ls) if tipo == 1]


def bonus(det):
    """(acerto, dano) que a ficha do jogo atribui aos poderes"""
    acerto, dano, _ = det.split(" // ")
    return tuple(sum(int(x) for x in re.findall(r"Bônus de Atributo:: ([+-]\d+)", parte)) * s for parte, s in ((acerto, -1), (dano, 1)))


def conferir(i, p, med, ficha):
    """[o que saiu diferente do esperado]; p = parada (a recarga espera o mesmo da ultima)"""
    niveis, acerto, dano, ataques, efeitos = CASOS[i][5][min(p, 2)]
    tem = {"niveis": tuple(ficha[0x234:0x234 + len(niveis)]), "bonus": bonus(med["det"]), "ataques": med["ataques"], "efeitos": dict(reforcos(ficha))}
    deve = {"niveis": niveis, "bonus": (acerto, dano), "ataques": ataques, "efeitos": efeitos}
    if CASOS[i][1] == MONGE:
        tem["vida"], deve["vida"] = struct.unpack_from("<H", ficha, 0x26)[0], vida_monge(niveis[0])
    if CASOS[i][1] == FEITICEIRO:
        tem["magias"], deve["magias"] = sum(vagas(ficha)), (13, 45, 45)[min(p, 2)]
    return [f"{CASOS[i][0]}, {PARADAS[p]}: {k} {tem[k]}, esperava {deve[k]}" for k in deve if tem[k] != deve[k]]


def reforcos(ficha):
    """{reforco do 1280 ou do 670: quantos efeitos gravados na ficha}"""
    out = collections.Counter()
    for (_, _, rec), n in d.c.ler_cre(ficha)["efeitos"].items():
        if rec.startswith(DO_1280):
            out[rec] += n
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    ap.add_argument("--sem-depuracao", action="store_true")
    ap.add_argument("--juntas", type=int, default=2, help="partidas ao mesmo tempo; 1 com outras sessoes provando")
    ap.add_argument("--partidas", type=lambda x: [int(n) for n in x.split(",")], default=list(range(len(PARTIDAS))))
    a = ap.parse_args(argv)
    global PCT_XP
    PCT_XP = pct_xp(Leitor(a.copia.resolve()).ler("uvhumano", "spl"))
    if not a.so_comparar:
        if not a.copia.resolve().name.startswith("_prova"):
            sys.exit("so roda numa copia chamada _prova-*: mexe no override")
        shutil.rmtree(a.destino, ignore_errors=True)
        reg, ficha = next(x for x in v.criados(v.gam_de(a.equipe).read_bytes()) if x[1][0x273] == 2)
        menu, alvo = a.copia / "override" / "ui.menu", a.copia / "override" / r.LUA
        original = lembra(menu)
        from uma_saida import uma_saida
        signal.signal(signal.SIGTERM, uma_saida)

        def joga(n):
            base = a.destino / f"base{n}"
            shutil.copytree(a.base, base)
            gam = v.gam_de(base)
            gam.write_bytes(v.montar(gam.read_bytes(), [(reg, nua(ficha, *CASOS[i][1:4])) for i in PARTIDAS[n]]))
            v.partida(a.copia, a.destino / f"partida{n}", base, "uvN=1", passos(PARTIDAS[n]),
                      [f"--ini=UVPARTE={n}"] + (["--sem-depuracao"] if a.sem_depuracao else []))
        try:
            # as duas partidas leem o mesmo arquivo: a chave do perfil diz qual lista e a dela (sem depuracao nao ha console)
            alvo.write_text("".join(lua(q) + f"uvP{n} = uvP\n" for n, q in enumerate(PARTIDAS)) + "uvP = _G['uvP' .. Infinity_GetINIValue('Program Options', 'UVPARTE', 0)]\n", encoding="utf-8")
            menu.write_bytes(r.gancho(original.decode("utf-8"), GANCHOS).encode("utf-8"))
            with concurrent.futures.ThreadPoolExecutor(a.juntas) as x:
                list(x.map(joga, a.partidas))
        finally:
            devolve(menu, original)
            alvo.unlink(missing_ok=True)
    ruim = []
    for n in a.partidas:
        casos = PARTIDAS[n]
        pasta = a.destino / f"partida{n}"
        registro = pasta / "jogo.log"
        if not registro.is_file():
            print(f"SEM PROVA: não há jogo.log em {registro.parent}")
            return 2
        med = ler_medidas((pasta / "jogo.log").read_text(encoding="utf-8", errors="replace"))
        for p, quando in enumerate(PARADAS):
            s = v.ultimo(pasta / quando)
            if not s or any((quando, i) not in med for i in casos):
                print(f"SEM PROVA: a partida {n} nao chegou a parada {quando}")
                return 2
            g = v.gam_de(s).read_bytes()
            if quando == "recarga" and b"UVSUJO" in g.upper():
                print(f"SEM PROVA: a partida {n} nao recarregou")
                return 2
            fs = {v.c.txt(f[0x280:0x2A0]): f for _, f in v.criados(g)}
            for vaga, i in enumerate(casos):
                f, m = fs[f"{v.MARCA}{vaga}"], med[quando, i]
                erros = conferir(i, p, m, f)
                ruim += erros
                print(quando, CASOS[i][0], "niveis", tuple(f[0x234:0x234 + len(CASOS[i][5][0][0])]), "thac0", m["thac0"], "dano", m["dano"], "ataques", m["ataques"],
                      "vida", m["vida"], "bonus", bonus(m["det"]), dict(reforcos(f)), *([vagas(f)] if CASOS[i][1] == FEITICEIRO else []), "" if erros else "certo")
    print(*ruim or [CERTO], sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
