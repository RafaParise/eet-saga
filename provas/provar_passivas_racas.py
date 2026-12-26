#!/usr/bin/env python3
"""provar_passivas_racas.py [JOGO] - P191 e P206: instala o passivas_racas.tph com o WeiDU num jogo em miniatura com os arquivos do JOGO, que so e lido.
Confere cada mudanca, que nada mais muda, que reinstalar e instalar duas vezes nao muda e que desinstalar devolve. Saida 0 = certo."""
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

import passivas_racas as pr

MAGIAS = ("SPWI936", "UVW936", "IWIN169", "IDIN169", "SPPR405", "OHBANE3")
PACOTES = {"UVS_ESCU": {pr.ORC, pr.GOBLIN, pr.HOBGOBLIN, pr.BUGBEAR}, "UVS_ROCH": {pr.KOBOLD, pr.GOBLIN, pr.HOBGOBLIN, pr.BUGBEAR}}
GIGANTES = ("SR_DWGLD", "SR_DUERG")


def main():
    jogo = Path(sys.argv[1] if sys.argv[1:] and sys.argv[1] != "--ver" else Path.home() / "Jogos/_prova-final-pclx").resolve()
    k = pr.K(jogo)
    antes = {f"{n}.2DA": k.pega(n, pr.DA2) for n in ("K_M_G", "RACETHAC")} | {f"{n}.SPL": k.pega(n, pr.SPL) for n in (*MAGIAS, *PACOTES, *GIGANTES, "SPWI506")}
    with tempfile.TemporaryDirectory(prefix="passivas-", dir=Path.home() / ".cache") as tmp:
        m = Path(tmp)
        for x in ("override", "pr", "lang/pt_BR", "lang/en_US"):
            (m / x).mkdir(parents=True)
        for x in ("chitin.key", "data"):
            (m / x).symlink_to(jogo / x)
        for x in ("dialog.tlk", "lang/pt_BR/dialog.tlk", "engine.lua", "weidu.conf"):
            if (jogo / x).exists():
                shutil.copy(jogo / x, m / x)
        shutil.copy(jogo / "dialog.tlk", m / "lang/en_US/dialog.tlk")
        for n, b in antes.items():
            (m / "override" / n.lower()).write_bytes(b)
        tph = Path(__file__).with_name("passivas_racas.tph").read_text(encoding="utf-8")
        (m / "pr/pr.tp2").write_text(f"BACKUP ~pr/backup~\nAUTHOR ~univo~\nBEGIN ~um~\n{tph}\nBEGIN ~dois~\n{tph}", encoding="utf-8")

        def weidu(modo, n, certo):
            r = subprocess.run([str(jogo / "weidu"), "pr/pr.tp2", "--game", ".", "--noautoupdate", "--no-exit-pause", "--skip-at-view", "--use-lang", "pt_BR", "--language", "0", modo, n],
                               cwd=m, capture_output=True, text=True, errors="replace", timeout=90, stdin=subprocess.DEVNULL)
            if certo not in r.stdout:
                sys.exit("weidu: " + r.stdout[-1800:])
            return {p.name.upper(): p.read_bytes() for p in (m / "override").iterdir() if p.name.upper() in antes}
        um = weidu("--force-install", "0", "SUCCESSFULLY INSTALLED")
        dois = weidu("--force-install", "1", "SUCCESSFULLY INSTALLED")  # por cima do que ja esta certo
        weidu("--force-uninstall", "1", "SUCCESSFULLY REMOVED")
        fim = weidu("--force-uninstall", "0", "SUCCESSFULLY REMOVED")

    def linhas(t):
        return [x.split() for x in t.decode("latin1").splitlines()[2:] if x.split()]

    def crus(b, n=2):
        """os n primeiros efeitos do primeiro cabecalho, sem o nome da magia"""
        fo, ao = struct.unpack_from("<I", b, 0x6A)[0], struct.unpack_from("<I", b, 0x64)[0]
        i = struct.unpack_from("<H", b, ao + 0x20)[0]
        return [b[fo + 48 * (i + x):fo + 48 * (i + x + 1)] for x in range(n)]

    def antes_do_efeito(b):
        """em cada cabecalho com encanto ou sono, os dois testes vem primeiro"""
        fo, (ao, an) = struct.unpack_from("<I", b, 0x6A)[0], struct.unpack_from("<IH", b, 0x64)
        bom = []
        for a in range(an):
            q, i0 = struct.unpack_from("<HH", b, ao + 40 * a + 0x1E)
            ops = [(struct.unpack_from("<H", b, o)[0], struct.unpack_from("<i", b, o + 8)[0]) for o in range(fo + 48 * i0, fo + 48 * (i0 + q), 48)]
            alvo = [i for i, x in enumerate(ops) if x[0] in (5, 39)]
            if alvo:
                bom.append(all((324, p) in ops[:alvo[0]] for p in (15, 19)))
        return bool(bom) and all(bom)

    def so_o_219(a, b):
        """tudo igual, menos o numero escrito no efeito 219"""
        fo, = struct.unpack_from("<I", a, 0x6A)
        onde = {o + 44 for o in range(fo, len(a) - 47, 48) if struct.unpack_from("<H", a, o)[0] == 219}
        return len(a) == len(b) and bool(onde) and {i for i in range(len(a)) if a[i] != b[i]} == onde and {(a[i], b[i]) for i in onde} == {(4, 2)}
    kits = [x[-1] for x in linhas(um["K_M_G.2DA"])[1:]]
    ta, tb = linhas(antes["RACETHAC.2DA"]), linhas(um["RACETHAC.2DA"])
    dif = [(a[0], ta[0][j - 1], x, y) for a, b in zip(ta, tb) for j, (x, y) in enumerate(zip(a, b)) if x != y]
    ef = {n: pr.efeitos(um[n + ".SPL"]) for n in (*MAGIAS, *PACOTES)}
    tira = lambda n: [e for e in ef[n] if not (e[0] == 324 and e[2] in (15, 19)) and e[0] not in (178, 219)]  # noqa: E731
    provas = {
        f"gnomo: o ilusionista na primeira linha, as outras sete escolas e o desvairado, sem repetir ({', '.join(kits)})": kits == ["26"] + [x[-1] for x in linhas(antes["K_M_G.2DA"])[1:] if x[-1] not in ("0", "26")] and len(kits) == 9,
        "gnomo: linhas numeradas de 1 em diante": [x[0] for x in linhas(um["K_M_G.2DA"])[1:]] == [str(i) for i in range(1, len(kits) + 1)],
        f"RACETHAC: so o dardo do halfling muda ({dif})": dif == [("106", "HALFLING", "0", "1")],
        "as seis magias testam elfo (90%) e meio-elfo (30%)": all({(e[2], e[4], e[5]) for e in ef[n] if e[0] == 324 and e[2] in (15, 19)} == {(15, 89, 0), (19, 29, 0)} for n in MAGIAS),
        "em cada nivel da magia o teste vem antes do encanto ou do sono": all(antes_do_efeito(um[n + ".SPL"]) for n in MAGIAS),
        "o teste aponta para a propria magia": all({x[0x14:0x1C].rstrip(b"\0").decode().upper() for x in crus(um[n + ".SPL"])} == {n} for n in MAGIAS),
        "o teste tem potencia 0: globo nenhum o barra": all(x[3] == 0 for n in MAGIAS for x in crus(um[n + ".SPL"])),
        "os outros efeitos dessas magias continuam iguais": all(tira(n) == pr.efeitos(antes[n + ".SPL"]) for n in MAGIAS),
        "escudo e rochas: +1 contra as quatro racas e +2 contra gigantes": all({e[1] for e in ef[n] if e[0] == 178 and e[2] == 4 and e[3] == 1} == q and [e[1:4] for e in ef[n] if e[0] == 219] == [(5, 3, 2)] for n, q in PACOTES.items()),
        "dourado e duergar: so o numero do efeito 219 muda, de 4 para 2": all(so_o_219(antes[n + ".SPL"], um[n + ".SPL"]) for n in GIGANTES),
        "o icone dos dois pacotes continua": all(tira(n) == pr.efeitos(antes[n + ".SPL"]) for n in PACOTES),
        "a SPWI506, que ja testava, nao muda": um["SPWI506.SPL"] == antes["SPWI506.SPL"],
        "instalar por cima do que ja esta certo nao muda": dois == um,
        "desinstalar devolve": fim == antes}
    if "--ver" in sys.argv:
        print(um["K_M_G.2DA"].decode())
    print(*(f"{'certo' if v else 'ERRADO'}: {n}" for n, v in provas.items()), sep="\n")
    return int(not all(provas.values()))


if __name__ == "__main__":
    sys.exit(main())
