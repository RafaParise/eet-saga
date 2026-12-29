#!/usr/bin/env python3
"""provar_virtude.py - P333, P182 e P331, em partida, numa COPIA com o 2200, o 2210 e o 2220: a conta anda com o que o heroi diz e faz, a paga do lado mau sai, e o Vale cobra a morte do morador (29/12/2026)

As respostas sao as INSTALADAS: a prova so poe na frente a fala certa da conversa, sem tocar na acao dela. Em ordem:
  paga: Lehtin (25750) e Bodhi (45000), pelo lado mau, somam por pessoa o que o 2220 promete
  conta: um ato bom (11elytha f44 r1) sobe 1, um mau (10firtha f3 r2) desce 1; entre os dois, os atos de uma conversa que segue em outro arquivo:
    solta: quem se rendeu (palern f0 r1) sobe 1
    chantagem, cena: a mesma chantagem em dois arquivos (bdmaxwel f5 r1, depois bdtherto f6 r1) desce 1 na primeira e nada na segunda, com a resposta da segunda dada
  carteira: furto certo tira 1 pela virtude.so
  morador: morto no Vale (ID1100) com a classe que o 2210 devolveu, a reputacao cai e a conta cai junto; a mesma ficha com a classe de antes nao mexe em nada (controle)
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_virtude.py COPIA DESTINO [--so-comparar]     ~3 min
Saida 0 = tudo certo; 1 = algo nao andou como devia; 2 = sem prova. O furto em loja pede clique na tela e nao esta aqui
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
import provar_mina as mina  # noqa: E402
import virtude  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

ce, t, E = mina.ce, mina.t, mina.E
FALAS = {"uvpleh": ("lehtin", 23, 0), "uvpbod": ("bodhi", 22, 0), "uvpbom": ("11elytha", 44, 0), "uvpsol": ("palern", 0, 0),
         "uvpcha": ("bdmaxwel", 5, 0), "uvpcen": ("bdtherto", 6, 0), "uvpmau": ("10firtha", 3, 1)}
PAGA = 25750 + 45000
VALE, PONTO = "ID1100", (1400, 1400)
GUERREIRO = 2  # a classe que a EET tinha posto no lugar de INNOCENT


def so_esta(d, fala, resposta):
    """a mesma conversa, abrindo direto na fala, com uma resposta so (None = todas), que encerra; texto e acao intactos"""
    b = bytearray(d)
    ne, oe, _, orr = struct.unpack_from("<4I", b, 8)
    for s in range(ne):
        struct.pack_into("<i", b, oe + 16 * s + 12, 0 if s == fala else -1)
    de, n = struct.unpack_from("<II", b, oe + 16 * fala + 4)
    if resposta is not None:
        de, n = de + resposta, 1
    struct.pack_into("<II", b, oe + 16 * fala + 4, de, n)
    for p in range(orr + 32 * de, orr + 32 * (de + n), 32):
        struct.pack_into("<I", b, p, struct.unpack_from("<I", b, p)[0] & ~2 | 8)
    struct.pack_into("<II", b, 0x18, len(b), 1)  # a tabela de gatilhos de fala passa a ter um so: True()
    return bytes(b) + struct.pack("<II", len(b) + 8, 6) + b"True()"


def ficha(cre, nome, conversa="", classe=None):
    """a ficha com nome de roteiro, conversa, 1 de vida e, se pedida, outra classe; sem roteiro nenhum, para ficar parada"""
    if cre[:8] != b"CRE V1.0":
        raise ValueError("ficha de outro formato")
    b = bytearray(cre)
    b[0x280:0x2A0], b[0x2CC:0x2D4] = nome.encode().ljust(32, b"\0"), conversa.encode().ljust(8, b"\0")
    b[0x248:0x270] = bytes(40)
    struct.pack_into("<HH", b, 0x24, 1, 1)
    b[0x270], b[0x6A] = 128, 0  # EA NEUTRAL; sem defesa contra furto
    if classe is not None:
        b[0x273] = classe
    return bytes(b)


def com_objeto(cre, item):
    """a ficha levando so um objeto, na primeira casa da mochila: o CreateItem nao chegava la a tempo do furto (29/12)"""
    b = bytearray(cre)
    casas, _, _ = struct.unpack_from("<III", b, 0x2B8)
    struct.pack_into("<40h", b, casas, *[{21: 0, 38: 1000, 39: 0}.get(i, -1) for i in range(40)])  # 38 = a arma escolhida: 1000, a mao
    struct.pack_into("<II", b, 0x2BC, len(b), 1)
    return bytes(b) + struct.pack("<8sHHHHI", item.encode(), 0, 1, 0, 0, 1)


def dedos():
    """magia da prova: +200 em bater carteira, por dez minutos"""
    b = bytearray(0x72 + 0x28 + 0x30)
    b[:8] = b"SPL V1  "
    struct.pack_into("<ii", b, 8, -1, -1)
    struct.pack_into("<HI", b, 0x1C, 2, 0)
    struct.pack_into("<I", b, 0x34, 1)
    struct.pack_into("<IHI", b, 0x64, 0x72, 1, 0x9A)
    struct.pack_into("<BBH", b, 0x72, 1, 0, 2)
    struct.pack_into("<BBHHH", b, 0x72 + 0xC, 5, 1, 20, 1, 0)
    struct.pack_into("<HH", b, 0x72 + 0x1E, 1, 0)
    struct.pack_into("<H", b, 0x72 + 0x26, 1)
    struct.pack_into("<HBBiiBBiBB", b, 0x9A, 91, 1, 0, 200, 0, 0, 0, 600, 100, 0)
    return bytes(b)


def arquivos(l):
    morador = mv.lista()[0]
    base = l.ler(morador, "cre")
    out = {f"{n}.dlg": so_esta(l.ler(d, "dlg"), f, r) for n, (d, f, r) in FALAS.items()}
    out |= {f"{n}.cre": ficha(base, n, n, GUERREIRO) for n in FALAS}
    out |= {"uvpbol.cre": com_objeto(ficha(base, "uvpbol", classe=GUERREIRO), "RING01"), "uvpmor.cre": ficha(base, "uvpmor"), "uvpcon.cre": ficha(base, "uvpcon", classe=GUERREIRO), "uvpdedo.spl": dedos()}
    return out


def conta(rotulo):
    return f"uvLog('conta {rotulo} ' .. Infinity_GetScriptVarInt('UVVIRT'))"


def fases():
    """o tempo e o que se espera DEPOIS da linha"""
    um = E("ActionOverride(Player1,ClearActions(Myself))")
    cria = lambda n: E(f'ActionOverride(Player1,CreateCreatureObject("{n}",Myself,0,0,0))')  # noqa: E731
    vai = " ".join(E(f'ActionOverride(Player{i},LeaveAreaLUA("{VALE}","",[{PONTO[0] + 25 * i}.{PONTO[1]}],0))') for i in range(1, 7))
    out = [(5000, E('SetGlobal("UVCENA","GLOBAL",1)')), (6000, "uvAcha = {} uvUltima = false " + conta("comeco")), (9000, E("SaveGame(1)")), (500, "uvLog('salvou antes')"), (6000, "")]
    for n, espera in (("uvpleh", "paga1"), ("uvpbod", "paga2"), ("uvpbom", "bom"), ("uvpsol", "solta"), ("uvpcha", "chantagem"), ("uvpcen", "cena"), ("uvpmau", "mau")):
        out += [(1500, um + " " + cria(n)), (7000, E(f'ActionOverride("{n}",StartDialogNoSet(Player1))')), (1500, conta(espera)), (500, E(f'ActionOverride("{n}",DestroySelf())'))]
        if n == "uvpbod":
            out += [(9000, E("SaveGame(1)")), (500, "uvLog('salvou pagos')"), (6000, "")]
    out += [(1500, cria("uvpbol") + " " + E('ReallyForceSpellRES("uvpdedo",Player1)')), (1500, E('ActionOverride(Player1,ReallyForceSpellRES("uvpdedo",Myself))'))]
    out += [(6000, um + " " + E('ActionOverride(Player1,PickPockets("uvpbol"))')), (1500, conta("furto")), (500, E('ActionOverride("uvpbol",DestroySelf())'))]
    out += [(16000, "uvLog('viaja') " + vai), (2500, "game:SelectAll() game:CenterOnGroupLeader() uvLog('chegou')"), (1500, conta("vale"))]
    for n in ("uvpcon", "uvpmor"):
        mata = E(f'ActionOverride(Player1,ReallyForceSpellRES("SPWI112","{n}"))')
        out += [(2000, um + " " + cria(n)), (6000, mata), (1500, conta(n)), (500, f"uvLog('morto {n} ' .. Infinity_GetScriptVarInt('SPRITE_IS_DEAD{n}'))")]
        if n == "uvpcon":
            out += [(9000, E("SaveGame(1)")), (500, "uvLog('salvou controle')"), (6000, "")]
    return out + [(12000, E("SaveGame(1)")), (2000, "uvLog('fim')")]


def lua():
    vivo = t.PULSO.replace("Infinity_GetScriptVarInt('UVVOLTOU%d') == 1 and ", "").replace("uvN > %d and ", "")
    return t.r.MOTOR + t.vi.conv.FALA + vivo + t.MENUS + ce.div.MEDE + "uvP = {\n" + "".join(f"  {{{ms}, function() {t.p.PRONTO}{x} end}},\n" for ms, x in fases()) + "}\n"


def do_save(save):
    """(reputacao, experiencia do Player1, variaveis)"""
    g = t.v.gam_de(save).read_bytes()
    cre = struct.unpack_from("<I", g, struct.unpack_from("<I", g, 0x20)[0] + 4)[0]
    return struct.unpack_from("<I", g, 0x54)[0] / 10, struct.unpack_from("<I", g, cre + 0x18)[0], mina.do_save(save)[0]


def julgar(log, biblioteca, saves):
    """(saida, [linhas]); saves: {antes, pagos, controle, fim: (reputacao, experiencia, variaveis)}"""
    if "UVREF ERRO" in log:
        return 2, ["SEM PROVA: " + log[log.index("UVREF ERRO"):].splitlines()[0]]
    if "(o jogo morreu)" in log:
        return 1, ["o jogo CAIU"]
    if not re.search(r"UVREF fim\b", log):
        return 2, ["SEM PROVA: a partida parou antes do fim"]
    if falta := [k for k in ("antes", "pagos", "controle", "fim") if not saves.get(k)]:
        return 2, [f"SEM PROVA: sem o save {falta}"]
    c = {k: int(v) for k, v in re.findall(r"UVREF conta (\w+) (-?\d+)", log)}
    m = {k: int(v) for k, v in re.findall(r"UVREF morto (\w+) (-?\d+)", log)}
    b = [(x[0], int(x[1])) for x in re.findall(r"^(\S+) (-?\d+) -?\d+$", biblioteca, re.M)]
    if not m.get("uvpcon") or not m.get("uvpmor"):
        return 2, [f"SEM PROVA: a magia nao matou os dois: {m}"]
    xp, rep = saves["pagos"][1] - saves["antes"][1], (saves["controle"][0], saves["fim"][0])
    morte = [q for o, q in b if o == "morte"]
    respondeu = "UVREF responde" in log[log.index("UVREF conta chantagem"):log.index("UVREF conta cena")]  # sem isto, conversa que nao abriu passaria por conta parada
    casos = [("a conta comeca", c.get("comeco", 0) > 0, c.get("comeco")), (f"paga de Lehtin e Bodhi = {PAGA}", xp == PAGA, xp), ("ato bom soma 1", c["bom"] - c["paga2"] == 1, (c["paga2"], c["bom"])),
             ("soltar quem se rendeu soma 1", c["solta"] - c["bom"] == 1, (c["bom"], c["solta"])),
             ("chantagem tira 1", c["chantagem"] - c["solta"] == -1, (c["solta"], c["chantagem"])), ("a mesma chantagem no outro arquivo nao tira de novo", respondeu and c["cena"] == c["chantagem"], (c["chantagem"], c["cena"], "respondida" if respondeu else "SEM resposta")),
             ("ato mau tira 1", c["mau"] - c["cena"] == -1, (c["cena"], c["mau"])), ("furto certo tira 1", c["furto"] - c["mau"] == -1 and b.count(("carteira", -1)) == 1, (c["mau"], c["furto"], b)),
             ("controle: guerreiro morto nao mexe", c["uvpcon"] == c["vale"] and saves["controle"][0] == saves["antes"][0], (c["vale"], c["uvpcon"], saves["antes"][0], saves["controle"][0])),
             ("morador morto derruba a reputacao", rep[1] < rep[0], rep), ("e a conta junto, no mesmo tanto", len(morte) == 1 and morte[0] == rep[1] - rep[0] == c["uvpmor"] - c["uvpcon"], (c["uvpcon"], c["uvpmor"], morte))]
    return int(not all(x[1] for x in casos)), [f"{'certo ' if ok else 'ERRADO'} {nome}: {v}" for nome, ok, v in casos]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    bib = Path(f"{a.destino}.virtude.txt")
    if not a.so_comparar:
        bib.unlink(missing_ok=True)
        novos = arquivos(Leitor(a.copia))
        if ja := [n for n in novos if (a.copia / "override" / n).exists()]:
            sys.exit(f"outra prova esta usando esta copia: {ja}")
        os.environ.update(UVABRIU_SO=f"{convidados.compilar()} {virtude.compilar()}", UVVIRTUDE_LOG=str(bib))
        a.equipe = t.equipe()
        with tempfile.TemporaryDirectory() as tmp:
            a.base = Path(tmp) / "base"
            shutil.copytree(t.BASE, a.base)
            gam = t.v.gam_de(a.base)
            g = bytearray(ce.mm.forte(gam.read_bytes()))
            g[struct.unpack_from("<I", g, struct.unpack_from("<I", g, 0x20)[0] + 4)[0] + 0x6A] = 200  # bater carteira do heroi, na ficha
            gam.write_bytes(g)
            passos = t.v.ABRE + "log:UVREF.salvou.antes saves:antes,1 log:UVREF.conta.paga1 foto:paga log:UVREF.salvou.pagos saves:pagos,1 log:UVREF.conta.bom foto:bom log:UVREF.conta.solta foto:solta log:UVREF.conta.chantagem foto:chantagem log:UVREF.conta.cena foto:cena log:UVREF.conta.mau foto:mau " \
                "log:UVREF.conta.furto foto:furto log:UVREF.viaja espera:9 foto:prologo clique:500,657 espera:3 clique:500,657 log:UVREF.chegou foto:vale log:UVREF.salvou.controle saves:controle,1 foto:controle log:UVREF.fim saves:fim,1 foto:fim"
            try:
                for n, d in novos.items():
                    (a.copia / "override" / n).write_bytes(d)
                t.p.jogar(a, lua(), passos.split(), 4)
            finally:
                for n in novos:
                    (a.copia / "override" / n).unlink(missing_ok=True)
    saves = {}
    for k in ("antes", "pagos", "controle", "fim"):
        p = a.destino / "partida" / k
        saves[k] = do_save(s) if p.is_dir() and (s := t.v.ultimo(p)) else None
    log = a.destino / "partida/jogo.log"
    s, diz = julgar(log.read_text(encoding="utf-8", errors="replace") if log.is_file() else "", bib.read_text() if bib.is_file() else "", saves)
    print("\n".join(diz))
    return s


if __name__ == "__main__":
    sys.exit(main())
