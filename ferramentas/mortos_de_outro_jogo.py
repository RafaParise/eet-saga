#!/usr/bin/env python3
"""mortos_de_outro_jogo.py - P82: quem pergunta "X morreu?" num jogo, quando outro jogo da saga tem outro X para matar. So le, ~15 s.

O motor guarda a morte pelo nome interno (SPRITE_IS_DEADx), para sempre e para a saga inteira. Cada jogo sozinho esta certo; na saga unida, a mumia que abre o Cerco de Dragonspear
responde pela mumia da tumba do Korgan, no BG2: ele entra na equipe e manda falar sem ter o que dizer (achado em 02/01/2027).
De cada pergunta (Dead, NumDead..., SPRITE_IS_DEADx): o jogo de quem pergunta, pelo lugar; e os jogos onde ha um X para morrer, posto na area ou criado por roteiro dela.
Nao conta: companheiro (a mesma pessoa em todo jogo) e a morte que o EET ja zera na passagem para o BG2 (k#telbgt: Sendai, Gorf, Carbos...) ou ao fim do primeiro Icewind Dale (id0000: Malavon, Nym...).
Uso: python3 ferramentas/mortos_de_outro_jogo.py JOGO [--todos]     Saida 0 = toda colisao tem motivo em docs/mortos-de-outro-jogo-motivos.json; 1 = ha sem motivo. --todos mostra tambem as com motivo
"""
import collections
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor, res  # noqa: E402
from matriz_mods import jogo_da_area  # noqa: E402

MOTIVOS = Path(__file__).resolve().parent.parent / "docs/mortos-de-outro-jogo-motivos.json"
BCS = re.compile(rb'TR\r?\n(\d+) [^"]*"([^"]*)"')
DLG = re.compile(rb'(?i)\b(?:Dead|NumDead\w*)\(\s*"([^"]+)"|SPRITE_IS_DEAD([^"]+)"')
ORDEM = {"BP": 0, "BG1": 1, "SoD": 2, "BG2": 3, "ToB": 4}  # os dois Icewind Dale cabem em qualquer ponto da viagem: antes de todos e depois de todos
CRIA = re.compile(rb'OB\r?\n-?\d+(?: -?\d+){4} ?"([^"]{2,8})"')  # o texto de uma acao (CreateCreature e parentes), nao o nome de quem age


def perguntas(d, tipo, mortes):
    """nomes internos cuja morte este roteiro ou conversa pergunta"""
    if tipo == "dlg":
        return {(a or b).decode("latin-1").strip().lower() for a, b in DLG.findall(d)}
    out = set()
    for i, s in BCS.findall(d):
        s = s.decode("latin-1").strip().lower()
        if int(i) in mortes and s:
            out.add(s)
        elif s.startswith("globalsprite_is_dead"):
            out.add(s[20:])
    return out


def atores(b):
    """{(ficha, nome que o ator impoe ou '')}: com a bandeira 8 o rotulo do ator vale no lugar do nome interno da ficha; sem ela o rotulo nao vale nada (a 'MUMMY' de BD0130 e BDMUMM01)"""
    o, n = struct.unpack_from("<I", b, 0x54)[0], struct.unpack_from("<H", b, 0x58)[0]
    return {(res(b[k + 0x80:k + 0x88]).lower(), b[k:k + 32].split(b"\0")[0].decode("latin-1").strip().lower() if b[k + 0x28] & 8 else "") for k in range(o, o + 0x110 * n, 0x110)}


def antes(outro, este):
    if {outro, este} == {"IWD1", "IWD2"}:
        return outro == "IWD1"  # 1281 e 1312: o segundo so abre com o primeiro acabado
    return outro not in ORDEM or este not in ORDEM or ORDEM[outro] < ORDEM[este]


def levantar(l):
    """{(nome, jogo de quem pergunta): ({quem pergunta}, {jogo: onde morre})}"""
    mortes = {int(m[1], 0) for x in l.ler("trigger", "ids").decode("latin-1").splitlines() if (m := re.match(r"\s*(0x[0-9a-f]+)\s+(?:Dead|NumDead\w*)\(", x, re.I))}
    fichas, lugar, usa = {}, collections.defaultdict(set), collections.defaultdict(set)
    for n in l.nomes("cre"):
        b = l.ler(n, "cre")
        if b[:8] == b"CRE V1.0":
            fichas[n.lower()] = b
    roteiros = {n.lower(): l.ler(n, "bcs") for n in l.nomes("bcs")}
    for a in l.nomes("are"):
        b = l.ler(a, "are")
        if b[:8] != b"AREAV1.0" or not (j := jogo_da_area(a.lower())):
            continue
        r = res(b[0x94:0x9C]).lower()
        usa[r].add(j)
        for c, nome in atores(b) | {(x.decode("latin-1").lower(), "") for x in CRIA.findall(roteiros.get(r, b""))}:
            if c in fichas:
                lugar[c].add((j, a.lower(), nome))
    onde = collections.defaultdict(lambda: collections.defaultdict(set))
    for c, b in fichas.items():
        dv = b[0x280:0x2A0].split(b"\0")[0].decode("latin-1").strip().lower()
        for j, a, nome in lugar.get(c, ()):
            onde[nome or dv][j].add(f"{a}:{c}")
            for o in (*range(0x248, 0x270, 8), 0x2CC):
                usa[("dlg " if o == 0x2CC else "") + res(b[o:o + 8]).lower()].add(j)
    zera = {x.decode("latin-1").lower() for x in re.findall(rb'(?i)OB\r?\n0(?: 0){4} ?"GLOBALSPRITE_IS_DEAD([^"]+)"', roteiros.get("k#telbgt", b""))}  # o EET esquece estas mortes ao passar para o BG2
    norte = {x.decode("latin-1").lower() for x in re.findall(rb'(?i)OB\r?\n0(?: 0){4} ?"GLOBALSPRITE_IS_DEAD([^"]+)"', roteiros.get("id0000", b""))}  # e o IWD2_EET estas, ao fim do primeiro Icewind Dale
    gente = {x.split()[0].lower() for x in l.ler("pdialog", "2da").decode("latin-1").splitlines()[3:] if x.split()}  # companheiro e a mesma pessoa em todo jogo
    out = {}
    for tipo in ("bcs", "dlg"):
        for n in l.nomes(tipo):
            n = n.lower()
            d = roteiros[n] if tipo == "bcs" else l.ler(n, "dlg")
            js = {j} if (j := jogo_da_area(n[:6])) else usa.get(("dlg " if tipo == "dlg" else "") + n) or {"?"}
            if len(js) > 1:
                js = {"equipe"}  # companheiro: anda por todos os jogos com a pergunta
            for x in perguntas(d, tipo, mortes):
                j = next(iter(js))
                if x not in gente and not (j == "?" and x in zera | norte) and len(onde.get(x, ())) > 1 and any(antes(o, j) and not (x in zera and o in ("BG1", "SoD") and j not in ("BG1", "SoD")) and not (x in norte and o == "IWD1") for o in onde[x] if o != j):
                    q = out.setdefault((x, j), (set(), onde[x]))
                    q[0].add(f"{n}.{tipo}")
    return out


def main(argv=None):
    argv = argv or sys.argv[1:]
    if not argv or argv[0].startswith("-"):
        print(__doc__)
        return 2
    r = levantar(Leitor(Path(argv[0])))
    lido = json.loads(MOTIVOS.read_text(encoding="utf-8")) if MOTIVOS.exists() else {}
    novos = 0
    for (x, j), (quem, onde) in sorted(r.items()):
        chave = f"{x} {j}"
        novos += chave not in lido
        if chave not in lido or "--todos" in argv:
            print(f"{'lido' if chave in lido else 'VER '} {x} | pergunta no {j}: {' '.join(sorted(quem))[:160]} | morre em " + "; ".join(f"{k}: {' '.join(sorted(v)[:4])}{' +' + str(len(v) - 4) if len(v) > 4 else ''}" for k, v in sorted(onde.items())) + (f" | {lido[chave]}" if chave in lido else ""))
    print(f"{len(r)} nomes perguntados num jogo e mortos em outro; {novos} sem motivo escrito")
    return 1 if novos else 0


if __name__ == "__main__":
    sys.exit(main())
