#!/usr/bin/env python3
"""provar_uso_na_volta.py - P51 e P319 (componente 2970), em partida, numa COPIA: recrutar, sair e voltar duas vezes nao soma uso de poder nem vida.

Cinco recrutados de uma vez: o Kivan (a ficha dele inteira, nivel 2, com outro nome interno: o do mundo ja existe no save, e na recarga o motor chama o errado), um patrulheiro, um mago e um clerigo montados ja no nivel 9 e um clerigo no 2. Seis saves, cada um com a marca UVPARADA:
  1 entrou   2 fora   3 voltou   4 subiu de nivel   5 fora outra vez; o jogo RECARREGA este save   6 voltou
Em 1, 3, 4 e 6 os usos de cada poder que a tabela da classe da por AP_ tem de ser os que ela manda ate aquele nivel, nem mais nem menos (a conta segue a cadeia 326 > 171 do proprio jogo,
com ou sem o 2970); a vida da entrada e a da ficha mais o que a tabela soma; e de 1 para 3 e de 4 para 6 nada muda em nivel, atributo, vida, magia e poder.
Durante a prova o DPLAYER2 fica mudo: fora da equipe ele abriria a conversa de dispensa. Ficha de estatua (a Branwen, de pedra) nao serve: entra e fica morta a partida toda (02/01/2027). O caminho pela tela e o da provar_reforma.py.
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_uso_na_volta.py COPIA DESTINO [--base SAVE] [--so-comparar]     (~4 min)
Saida 0 = certo; 1 = somou, faltou ou mudou; 2 = sem prova (a partida nao acabou, alguem nao entrou, nao saiu, morreu ou nao subiu).
"""
import argparse
import collections
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import auditar_progressao as a  # noqa: E402
import comparar_personagem as c  # noqa: E402
import provar_cancoes as can  # noqa: E402
import provar_progressao as g  # noqa: E402
import provar_recrutaveis_nivel as rn  # noqa: E402
import provar_volta as v  # noqa: E402
import usos_uma_vez as u  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

E = can.E
SEM_KIT, VIDA = 0x40000000, "VIDA"
# nome interno: (ficha de onde sai, nivel com que entra ou None = a ficha como e, so com outro nome e sem conversa, nivel a que sobe)
QUEM = {"UVNVK2": ("kivan6", None, 11), "UVNVR9": ("kivan4", 9, 11), "UVNVM9": ("edwin6", 9, 12), "UVNVC2": ("viconi6", 2, 10), "UVNVC9": ("viconi6", 9, 10)}
PARADAS = {1: "entrou", 2: "fora", 3: "voltou", 4: "subiu", 5: "fora outra vez", 6: "voltou depois da recarga"}
DENTRO = (1, 3, 4, 6)
SAVE_5 = "000000001-(Abdel)-Gravação-Rápida"  # o motor guarda quatro: o 5o grava por cima do 1o, com o nome dele


def molde(b, nome, nivel, xp):
    """a ficha b com outro nome, sem kit, sem roteiro e sem conversa, ja no nivel"""
    b = bytearray(b)
    struct.pack_into("<I", b, 0x18, xp)
    b[0x234] = nivel
    struct.pack_into("<I", b, 0x244, SEM_KIT)
    b[0x248:0x270] = bytes(40)
    b[0x280:0x2A0] = nome.encode().ljust(32, b"\0")
    b[0x2CC:0x2D4] = bytes(8)
    return bytes(b)


def outro_nome(b, nome):
    """a ficha b inteira, so com outro nome interno e sem conversa"""
    return bytes(b[:0x280]) + nome.encode().ljust(32, b"\0") + bytes(b[0x2A0:0x2CC]) + bytes(8) + bytes(b[0x2D4:])


def caido(f):
    """morto, de pedra ou congelado (STATE 0xFC0), ou sem vida: nao age, e a volta dele nao prova nada"""
    return bool(struct.unpack_from("<I", f, 0x20)[0] & 0xFC0) or struct.unpack_from("<h", f, 0x24)[0] <= 0


def kit(f):
    """o valor que o motor compara: as duas metades do campo da ficha vem trocadas"""
    return struct.unpack_from("<H", f, 0x246)[0] | struct.unpack_from("<H", f, 0x244)[0] << 16


def condicoes(l):
    """{linha da splprot: nome sem o numero}"""
    linhas = [x.split() for x in l.ler("splprot", "2da").decode("latin1").splitlines()[3:] if x.strip()]
    return {i: x[0].partition("_")[2] for i, x in enumerate(linhas)}


def vale(cond, p1, f, nivel):
    if cond == "CLASS=n":
        return f[0x273] == p1
    if cond == "STAT(KIT)=n":
        return kit(f) == p1 & 0xFFFFFFFF
    if cond == "UVNIVEL>n":
        return nivel > p1
    raise ValueError(f"condicao que esta conta nao conhece: {cond}")


def aplica(le, cond, n, f, nivel, tem, fundo=0):
    """soma em `tem` os usos (171) e a vida (18) que o feitico n da a ficha f"""
    b = le(n)
    if fundo > 8 or len(b) > 0x71 and struct.unpack_from("<H", b, 0x68)[0] > 1:
        raise ValueError(f"{n}: cadeia funda demais ou com mais de uma habilidade")
    for op, p1, p2, t, r in u.efeitos(b):
        if op == 171:
            tem[r.upper()] += 1
        elif op == 172:
            tem[r.upper()] = 0
        elif op == 18 and t in (1, 9) and p2 in (0, 3):
            tem[VIDA] += p1
        elif op == 326 and vale(cond[p2], p1, f, nivel):
            aplica(le, cond, r, f, nivel, tem, fundo + 1)


def da_tabela(le, cond, celulas, f, nivel):
    """{poder: usos} que as celulas AP_ mandam ate o nivel, mais VIDA. So as que somariam na volta; zero tambem conta: e poder que ainda nao pode estar na ficha"""
    tem = collections.Counter({VIDA: 0})
    for n, x in sorted(celulas, key=lambda z: z[0]):
        if not u.soma(le, x):
            continue
        antes = collections.Counter(tem)
        aplica(le, cond, x, f, nivel, tem)
        if n > nivel:
            tem = collections.Counter({**dict.fromkeys(tem, 0), **antes})
    return dict(tem)


def celulas(x, l, caso):
    k = rn.do_kit(caso, caso.partes[0])
    return u.celulas(l.ler(k["ABILITIES"] if k and k["ABILITIES"] != "*" else f"CLAB{g.PADRAO[caso.partes[0]]}01", "2da"))


def elenco(l, x):
    """{nome: ficha com que entra}"""
    out = {}
    for nome, (arq, nivel, _) in QUEM.items():
        b = l.ler(arq, "cre")
        out[nome] = outro_nome(b, nome) if nivel is None else molde(b, nome, nivel, g.limiar(x, a.CLASSES[b[0x273]], nivel) + 1)
    return out


def fases(x, fichas):
    todos = lambda acao: " ".join(E(f'ActionOverride("{n}",{acao})') for n in fichas)  # noqa: E731

    def grava(k):
        return [(500, E(f'SetGlobal("UVPARADA","GLOBAL",{k})')), (5000, E("SaveGame(1)")), (500, f"uvLog('gravou {k}.')")]
    out = [(1000, "uvLog('comeca')")]
    for n in QUEM:
        out.append((2500, f"C:CreateCreature('{n}') " + E(f'ActionOverride("{n}",SetNumTimesTalkedTo(1))') + " " + E(f'ActionOverride("{n}",JoinParty())')))
    out += [(5000, "uvLog('entrou')"), *grava(1), (5000, todos("LeaveParty()")), *grava(2), (5000, todos("JoinParty()")), *grava(3)]
    for n, f in fichas.items():
        falta = g.limiar(x, a.CLASSES[f[0x273]], QUEM[n][2]) + 1 - struct.unpack_from("<I", f, 0x18)[0]
        out.append((300, E(f'AddXPObject("{n}",{falta})')))
    for vaga, n in enumerate(fichas, 1):
        out += [(600, f"uvVai({vaga})"), (800, f"uvLog('sobe {n} ' .. tostring(characterScreen:IsLevelUpButtonClickable())) characterScreen:OnLevelUpButtonClick()"), (450, "uvAnda()")]
    out += [(2000, "e:SelectEngine(worldScreen)"), *grava(4), (5000, todos("LeaveParty()")), *grava(5), (1000, E('SetGlobal("UVSUJO","GLOBAL",1)')),
            (14000, f"loadScreen:LoadGame('{SAVE_5}')"), (500, "uvLog('recarregou ' .. uvLe('UVPARADA') .. ' ' .. uvLe('UVSUJO'))"), (5000, todos("JoinParty()")), (5000, "uvLog('espera')"), *grava(6)]
    return out + [(500, "uvLog('fim')")]


PASSOS = " ".join(f"{f'log:UVREF.gravou.{k}[.] ' * vezes}saves:p{k},{min(k, 4)}" for k, vezes in ((1, 2), (2, 2), (3, 2), (4, 6), (5, 2), (6, 3))) + " log:UVREF.fim foto:fim"


def global_de(gam, nome):
    """o valor de uma GLOBAL no save, ou None"""
    o, n = struct.unpack_from("<II", gam, 0x38)
    return next((struct.unpack_from("<i", gam, o + 84 * i + 0x28)[0] for i in range(n) if c.txt(gam[o + 84 * i:o + 84 * i + 32]).upper() == nome), None)


def paradas(pasta):
    """{parada: save}, pela marca gravada nele: nem o nome nem o relogio dizem qual e qual quando o rodizio de quatro da a volta"""
    out = {}
    for s in sorted(Path(pasta).glob("p*/000000001-*")):
        k = global_de(v.gam_de(s).read_bytes(), "UVPARADA")
        if k in PARADAS:
            out.setdefault(k, s)
    return out


def conferir(nome, entra, fotos, manda):
    """entra = a ficha antes da equipe; fotos = {parada: ficha}; manda(ficha, nivel) = da_tabela. Devolve (defeitos, avisos)"""
    ruim, aviso = [], []
    lidas = {k: c.sem_terreno(c.ler_cre(f)) for k, f in fotos.items()}
    antes = c.ler_cre(entra)
    for k, x in lidas.items():
        quer = manda(fotos[k], x["niveis"][0])
        for s, q in sorted(quer.items()):
            if s != VIDA and x["memo"][s] != q:
                ruim.append(f"{nome}, {PARADAS[k]}, nivel {x['niveis'][0]}: {s} com {x['memo'][s]} uso(s), a tabela da {q}")
        if k == 1 and x["vida max"] - antes["vida max"] != quer[VIDA]:
            ruim.append(f"{nome}, {PARADAS[k]}: vida maxima {antes['vida max']} -> {x['vida max']}, a tabela soma {quer[VIDA]}")
    for de, para in ((1, 3), (4, 6)):
        dif = c.diferencas(lidas[de], lidas[para])
        ruim += [f"{nome}, {PARADAS[para]}: {d}" for d in dif if not d.startswith("efeitos")]
        aviso += [f"{nome}, {PARADAS[para]}: {d}" for d in dif if d.startswith("efeitos")]
    return ruim, aviso


def sem_prova(linhas, saves, equipes):
    """por que a partida nao prova nada, ou ''"""
    if falta := [PARADAS[k] for k in PARADAS if k not in saves]:
        return f"faltam os saves: {', '.join(falta)}"
    if not any(z == "recarregou 5 0" for z in linhas):
        return "a recarga nao aconteceu ou veio do save errado: " + next((z for z in linhas if z.startswith("recarregou")), "sem linha")
    for k, e in equipes.items():
        if fora := [n for n in QUEM if (n in e) != (k in DENTRO)]:
            return f"{PARADAS[k]}: {', '.join(fora)} {'nao esta' if k in DENTRO else 'ainda esta'} na equipe"
        if mortos := [n for n in e if n in QUEM and caido(e[n])]:
            return f"{PARADAS[k]}: {', '.join(mortos)} sem vida ou de pedra"
    if parado := [n for n in QUEM if equipes[4][n][0x234] <= equipes[3][n][0x234]]:
        return f"nao subiu de nivel: {', '.join(parado)}"
    return ""


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, default=can.BASE)
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    copia = o.copia.resolve()
    l, x = Leitor(copia), a.Auditoria(copia)
    fichas, cond, le = elenco(l, x), condicoes(l), lambda n: l.ler(n, "spl") or b""
    casos = {n: rn.caso_da(x, n, QUEM[n][0], f) for n, f in fichas.items()}
    tabelas = {n: celulas(x, l, q) for n, q in casos.items()}
    manda = {n: (lambda f, nivel, t=tabelas[n]: da_tabela(le, cond, t, f, nivel)) for n in QUEM}
    for n, f in fichas.items():
        if caido(f):
            print(f"SEM PROVA: a ficha de onde sai {n} ({QUEM[n][0]}) ja vem sem vida ou de pedra")
            return 2
        ja = c.ler_cre(f)["memo"]
        if tem := [s for s in manda[n](f, 50) if ja[s]]:
            print(f"SEM PROVA: a ficha de {n} ja traz {tem}: nao se sabe de onde veio cada uso")
            return 2
    if not o.so_comparar:
        ov = copia / "override"
        postos = {ov / "dplayer2.bcs": b"SC\nSC\n"} | {ov / f"{n.lower()}.cre": f for n, f in fichas.items()}
        g.p.rodar(copia, o.destino, {"volta": fases(x, fichas)}, {"volta": PASSOS}, base=o.base, ganchos=g.GANCHOS, extra=g.d.GASTA + g.t.AJUDA + g.pc.AJUDA, postos=postos, prazo=900)
    log = o.destino / "volta/jogo.log"
    linhas = [z.split("UVREF ", 1)[1].strip() for z in log.read_text(errors="replace").splitlines() if "UVREF " in z] if log.is_file() else []
    saves = paradas(o.destino / "volta")
    equipes = {k: can.equipe(s)[0] for k, s in saves.items()}
    if por := sem_prova(linhas, saves, equipes):
        print("SEM PROVA:", por)
        return 2
    ruins = 0
    for n in QUEM:
        ruim, aviso = conferir(n, fichas[n], {k: equipes[k][n] for k in DENTRO}, manda[n])
        ruins += len(ruim)
        print(*ruim, *(f"AVISO {z}" for z in aviso), sep="\n", end="\n" if ruim or aviso else "")
        print(f"{n}: niveis {equipes[1][n][0x234]} e {equipes[4][n][0x234]}, {'certo' if not ruim else f'{len(ruim)} defeito(s)'}")
    return int(bool(ruins))


if __name__ == "__main__":
    sys.exit(main())
