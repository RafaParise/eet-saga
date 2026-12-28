#!/usr/bin/env python3
"""gerar_objetos.py - escreve mods/univo_eet/lib/objetos.tpa e uvpocao.baf (componente 690): quem nao faz magia leva o que o oficio dele pede (P59).

So LE o jogo; so escreve os dois arquivos do mod. Criterio (OFICIOS): soldado, guarda e guerreiro levam pocao de cura; cacador, ladrao e monge levam tambem antidoto;
do nivel 9 em diante, duas curas. So objeto comum e barato, para nao virar mina de ouro. Quem ja tem alguma pocao, ou ganha a do SCS e tem roteiro que a bebe, fica como esta.
Todo adulto sem uma moeda ganha uns trocados. Quem nao tem roteiro que beba pocao ganha o uvpocao, num espaco de roteiro VAZIO.
Fora: recrutavel, aliado do jogador, morto-vivo, construto, preso, escravo, crianca, cena de sonho (FORA e auditar_fichas.EXCECOES).
Uso: python3 ferramentas/gerar_objetos.py JOGO [--aplicar | --conferir]     --conferir: sai 1 se alguem que devia levar algo nao leva
"""
import argparse
import collections
import re
import struct
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import auditar_fichas as af  # noqa: E402
import medir_recrutaveis as mr  # noqa: E402
from gerar_fichas import LIB, recrutavel  # noqa: E402
from lojas_itens import Leitor, res  # noqa: E402

CURA, ANTIDOTO, POCAO, HUMANOIDE = "potn08", "potn20", 9, 1
GUARDAS = {156: "Punho Flamejante", 211: "vigia de Candlekeep", 212: "soldado de Amn", 213: "guarda da cidade"}
CIVIL = 155
OFICIOS = {**{c: (CURA,) for c in (2, 6, *GUARDAS)}, **{c: (CURA, ANTIDOTO) for c in (4, 9, 12, 20)}}  # guerreiro e paladino; ladrao, guerreiro/ladrao, patrulheiro, monge
FORA = re.compile(r"^Dargab|prisioneir|prisoner|escrav[oa]\b|slave\b|thrall|cad[aá]ver|corpse|est[aá]tua|espectr|fantasma|\bmort[oa]\b|\bdead\b|apari[cç]|ghost|esquelet|skelet|zumbi|zombie|dread warrior|"
                  r"(clockwork|stone|brass|crystalline|iron|sand) monk|crian[cç]a|menin[oa]|garot[oa]|child|suplicante|encapuzad|^imoen$|^$", re.I)
ROTEIROS = (0x248, 0x250, 0x258, 0x260, 0x268)


def morto(d):
    """a ficha ja nasce cadaver: estado de morto, sem vida ou nome de roteiro de corpo"""
    return bool(struct.unpack_from("<I", d, 0x20)[0] & 0xFC0) or struct.unpack_from("<H", d, 0x24)[0] == 0 or bool(re.search(r"dead|corpse|body", res(d[0x280:0x2A0])))


def leva(classe, nivel):
    """[(objeto, quantos)] do oficio; vazio = nao e oficio de luta, ou e novato demais"""
    return [(o, 2 if o == CURA and nivel >= 9 else 1) for o in OFICIOS.get(classe, ())] if nivel >= 2 or classe in GUARDAS else []


def trocados(nome, nivel):
    return 3 + zlib.crc32(nome.encode()) % 10 + min(nivel, 20)


def textos(jogo):
    """funcao numero > texto do dialog.tlk em portugues"""
    d = (Path(jogo) / "lang" / "pt_BR" / "dialog.tlk").read_bytes()
    n, o = struct.unpack_from("<II", d, 10)

    def le(i):
        if not 0 <= i < n:
            return ""
        a, t = struct.unpack_from("<II", d, 18 + 26 * i + 18)
        return d[o + a:o + a + t].decode("utf-8", "replace").strip()
    return le


def montar(jogo):
    """{pessoa: ([(objeto, quantos)], precisa de roteiro?, ouro a dar)}"""
    l, le = Leitor(jogo), textos(jogo)
    itens, fichas = af.levantar(l)
    da_equipe = mr.pessoas(l) - {"bdcaelar"}  # a Caelar luta contra a equipe e so a acompanha numa cena
    vazios = [n for n in l.nomes("itm") if not l.ler(n, "itm")]
    if len(vazios) > 50:  # copia de comparacao sem os bifs das expansoes: a conta sairia errada, calada
        sys.exit(f"{jogo}: {len(vazios)} itens do indice nao foram achados; faltam arquivos do jogo nesta pasta")
    sabe = {}

    def bebe(s, objeto):
        if s not in sabe:
            sabe[s] = (l.ler(s, "bcs") or b"").lower() if s not in ("", "none") else b""
        return objeto.encode() in sabe[s]
    out = {}
    for n, f in fichas.items():
        if not 0x5000 <= f["anim"] < 0x7000 or f["ea"] < 30 or recrutavel(n) or FORA.search(le(f["nome"])) or af.excecao(n, "*", ""):
            continue
        d = l.ler(n, "cre")
        if n not in mr.NAO_ENTRA and res(d[0x280:0x2A0]) in da_equipe:  # RECRUTAVEIS nao tem os do BG2: o Yoshimo bebia sozinho as pocoes do jogador (27/12)
            continue
        if d[0x271] != HUMANOIDE or morto(d) or not (f["classe"] in af.CLASSES or f["classe"] in GUARDAS or f["classe"] == CIVIL):
            continue
        tem_pocao = any(itens.get(i, {}).get("cat") == POCAO for i in f["itens"])
        ouro = 0 if struct.unpack_from("<I", d, 0x1C)[0] else trocados(n, f["nivel"])
        roteiros = [res(d[o:o + 8]) for o in ROTEIROS]
        # o SCS (6100) marca a pessoa com dw#rndNN e as pocoes dele (dw#ptnNN) so aparecem durante o jogo: nao se veem na ficha
        do_scs = any(i.startswith("dw#rnd") for i in f["itens"]) and any(bebe(r, "dw#ptn") for r in roteiros)
        da = [] if tem_pocao or do_scs or f["magias"] else leva(f["classe"], f["nivel"])
        roteiro = any(not any(bebe(r, o) for r in roteiros) for o, _ in da)
        if da or ouro:
            out[n] = (da, roteiro, ouro)
    return out


def roteiro():
    def bloco(gatilho, objeto):
        return (f'IF\n  {gatilho}\n  HasItem("{objeto}",Myself)\n  ActionListEmpty()\n  !GlobalTimerNotExpired("uv_pocao","LOCALS")\nTHEN\n  RESPONSE #100\n'
                f'    SetGlobalTimer("uv_pocao","LOCALS",12)\n    UseItem("{objeto}",Myself)\nEND\n')
    # primeiro a do SCS, que some com o dono; a nossa fica por ultimo
    return "\n".join(bloco(g, o) for g, c in (("StateCheck(Myself,STATE_POISONED)", ANTIDOTO), ("HPPercentLT(Myself,50)", CURA)) for o in ("dw#" + c.replace("potn", "ptn"), c))


def tpa(gente):
    out = ["// GERADO por ferramentas/gerar_objetos.py: mudar la, nao aqui."]
    por = collections.defaultdict(list)
    for n, (da, rot, ouro) in gente.items():
        por[tuple(da), rot, ouro].append(n)
    for (da, rot, ouro), ns in sorted(por.items()):
        out.append("ACTION_FOR_EACH uv_c IN " + " ".join(f"~{n}~" for n in sorted(ns)) + " BEGIN")
        out.append("  ACTION_IF FILE_EXISTS_IN_GAME ~%uv_c%.cre~ BEGIN\n    COPY_EXISTING ~%uv_c%.cre~ ~override~")
        out += [f"      LPF uv_dar INT_VAR quantos = {q} STR_VAR objeto = ~{o}~ END" for o, q in da]
        if rot:
            out.append("      LPF uv_roteiro STR_VAR nome = ~uvpocao~ END")
        if ouro:
            out.append(f"      READ_LONG 0x1c uv_ouro PATCH_IF uv_ouro = 0 BEGIN WRITE_LONG 0x1c {ouro} END")
        out.append("    BUT_ONLY\n  END\nEND")
    return "\n".join(out) + "\n"


def ler_tpa(texto):
    """o contrario de tpa(): {pessoa: (objetos, roteiro?, ouro)} do arquivo ja escrito"""
    out = {}
    for ns, corpo in re.findall(r"^ACTION_FOR_EACH uv_c IN (.+?) BEGIN\n(.*?)^END$", texto, re.M | re.S):
        da = [(o, int(q)) for q, o in re.findall(r"uv_dar INT_VAR quantos = (\d+) STR_VAR objeto = ~(\w+)~", corpo)]
        ouro = re.search(r"WRITE_LONG 0x1c (\d+)", corpo)
        out.update({n: (da, "uv_roteiro" in corpo, int(ouro[1]) if ouro else 0) for n in re.findall(r"~([^~]+)~", ns)})
    return out


def guardar_ausentes(novo, antigo, existe):
    """quem ja estava na lista e cuja ficha este jogo nao tem (mod que entra depois) continua nela: em 27/12 47 pessoas de outros mods sumiram assim"""
    fica = {n: x for n, x in antigo.items() if n not in novo and not existe(n)}
    return {**novo, **fica}, sorted(fica)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pasta")
    ap.add_argument("--aplicar", action="store_true")
    ap.add_argument("--conferir", action="store_true")
    a = ap.parse_args(argv)
    g = montar(a.pasta)
    objetos = {n: x for n, x in g.items() if x[0]}
    conta = collections.Counter(o for da, _, _ in objetos.values() for o, q in da for _ in range(q))
    print(f"{len(objetos)} pessoas sem o objeto do oficio ({sum(x[1] for x in objetos.values())} sem roteiro que o use), {sum(bool(x[2]) for x in g.values())} sem uma moeda; {dict(conta)}")
    if a.conferir:
        print(*sorted(g)[:40])
        return int(bool(g))
    if a.aplicar:
        l = Leitor(a.pasta)
        arq = LIB / "objetos.tpa"
        g, ficam = guardar_ausentes(g, ler_tpa(arq.read_text(encoding="utf-8")) if arq.exists() else {}, lambda n: bool(l.ler(n, "cre")))
        if ficam:
            print(f"{len(ficam)} de mod que este jogo nao tem continuam na lista: {' '.join(ficam)}")
        (LIB / "objetos.tpa").write_text(tpa(g), encoding="utf-8")
        (LIB / "uvpocao.baf").write_text(roteiro(), encoding="utf-8")
        print("escrito:", LIB / "objetos.tpa")
    return 0


if __name__ == "__main__":
    sys.exit(main())
