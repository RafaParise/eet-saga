#!/usr/bin/env python3
"""provar_icones_certos.py PASTA_DOS_BAM [JOGO [--por-cima ESPELHO] [--tph REMENDO]] - P121: instala o icones_certos.tph no WeiDU, num jogo em miniatura, e confere item a item. Só lê o jogo.
--tph: outro remendo do mesmo feitio (o tinta_inicial.tph, do 1160) no lugar do icones_certos.tph.
Confere: só o ícone e as tintas citadas mudam no item; o ícone novo abre; repetir não muda nada; desinstalar devolve o byte. Saída 0 = tudo certo; 1 = não; 2 = uso errado."""
import re
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI)]
from estocada_antiga import Bam  # noqa: E402
from icones_certos import com_tintas  # noqa: E402
from lojas_itens import Leitor  # noqa: E402


def eval_int(t):
    """"123" ou "(0 - 123)" em 32 bits sem sinal"""
    return (-int(t[5:-1]) if t[0] == "(" else int(t)) & 0xFFFFFFFF


def pedido(tph):
    """{item: (ícone, {lugar: tinta}, {lugar com a velocidade: cor do brilho})} do que o remendo diz que faz"""
    return {n: ((re.findall(r"WRITE_ASCII 0x3a ~(\w+)~", c) or [""])[0], {int(a): int(b) for a, b in re.findall(r"match_opcode = 7 match_parameter2 = (\d+) parameter1 = (\d+)", c)},
                {int(b): eval_int(a) for a, b in re.findall(r"opcode = 9 target = 1 .*? parameter1 = (\d+|\(0 - \d+\)) parameter2 = (\d+)", c)})
            for n, c in re.findall(r"FILE_EXISTS_IN_GAME ~([^~]+)\.itm~ BEGIN //(.*?)\nEND", tph, re.S)}


def devolvidas(tph):
    """{item: {lugar: tinta}} da parte de cima do remendo"""
    return {n: {int(b): int(a) for a, b in re.findall(r"parameter1 = (\d+) parameter2 = (\d+)", c)}
            for n, c in re.findall(r"FILE_EXISTS_IN_GAME ~([^~]+)\.itm~ BEGIN\n(.*?)\nEND", tph, re.S) if "ADD_ITEM_EQEFFECT" in c}


def esperado(b, ic, tintas, brilho, novas=None):
    b = bytearray(com_tintas(b, novas or {}))
    if ic:
        b[0x3A:0x42] = ic.encode().ljust(8, b"\0")
    of, ini, n = struct.unpack_from("<IHH", b, 0x6A)
    for p in range(of + 48 * ini, of + 48 * (ini + n), 48):
        op, lugar = struct.unpack_from("<H", b, p)[0], struct.unpack_from("<I", b, p + 8)[0]
        if op == 7 and lugar in tintas:
            struct.pack_into("<I", b, p + 4, tintas[lugar])
    return com_tintas(bytes(b), brilho, 9) if brilho else bytes(b)


def main():
    if len(sys.argv) < 2 or not Path(sys.argv[1]).is_dir():
        print(__doc__)
        return 2
    jogo = Path(sys.argv[2] if len(sys.argv) > 2 else Path.home() / "Jogos/_prova-iwd2ui").resolve()
    qual = Path(sys.argv[sys.argv.index("--tph") + 1]) if "--tph" in sys.argv else next(p for p in (Path(sys.argv[1]).resolve().parent / "lib/icones_certos.tph", Path(sys.argv[1]).resolve() / "icones_certos.tph") if p.is_file())
    tph, l, erros = qual.read_text(encoding="utf-8"), Leitor(jogo), []
    alvo, novas = pedido(tph), devolvidas(tph)
    alvo = {n: ("", {}, {}) for n in novas} | alvo
    antes = {n: l.ler(n.lower(), "itm") for n in alvo}
    if len(alvo) != len(set(re.findall(r"FILE_EXISTS_IN_GAME ~([^~]+)~", tph))):
        raise SystemExit("a prova não entendeu todos os blocos do remendo")
    if "--por-cima" in sys.argv:  # põe o resultado num espelho do jogo feito de atalhos, para as réguas medirem antes de instalar
        ov = Path(sys.argv[sys.argv.index("--por-cima") + 1]) / "override"
        ha = {p.name.lower(): p for p in ov.iterdir()}
        novos = {f"{n.lower()}.itm": esperado(antes[n], *alvo[n], novas.get(n)) for n in alvo} | {p.name.lower(): p.read_bytes() for p in Path(sys.argv[1]).glob("*.BAM")}
        for n, b in novos.items():
            p = ha.get(n, ov / n)
            if p.exists() and not p.is_symlink():
                raise SystemExit(f"{p} não é atalho: isto não é um espelho")
            p.unlink(missing_ok=True)
            p.write_bytes(b)
        return 0
    with tempfile.TemporaryDirectory(prefix="icones-certos-") as tmp:
        m = Path(tmp)
        for x in ("override", "certos", "lang/pt_BR", "lang/en_US"):
            (m / x).mkdir(parents=True)
        for x in ("chitin.key", "data"):
            (m / x).symlink_to(jogo / x)
        for x in ("dialog.tlk", "lang/pt_BR/dialog.tlk", "engine.lua", "weidu.conf"):
            shutil.copyfile(jogo / x, m / x)
        shutil.copyfile(jogo / "dialog.tlk", m / "lang/en_US/dialog.tlk")
        shutil.copytree(sys.argv[1], m / "certos/icones")
        for n, b in antes.items():
            (m / f"override/{n.lower()}.itm").write_bytes(b)
        (m / "certos/icones_certos.tph").write_text(tph, encoding="utf-8")
        (m / "certos/certos.tp2").write_text("BACKUP ~certos/backup~\nAUTHOR ~univo~\nBEGIN ~icones certos~\nINCLUDE ~certos/icones_certos.tph~\n", encoding="utf-8")

        def weidu(modo, certo):
            r = subprocess.run([str(jogo / "weidu"), "certos/certos.tp2", "--game", ".", "--noautoupdate", "--no-exit-pause", "--skip-at-view", "--use-lang", "pt_BR", "--language", "0", modo, "0"],
                               cwd=m, capture_output=True, text=True, errors="replace", timeout=60, stdin=subprocess.DEVNULL)
            if certo not in r.stdout:  # ele devolve 0 até em erro fatal
                raise SystemExit(r.stdout[-1500:])
            return {p.name.lower(): p.read_bytes() for p in (m / "override").iterdir()}
        um = weidu("--force-install", "SUCCESSFULLY INSTALLED")
        for n, (ic, tintas, brilho) in alvo.items():
            if um[f"{n.lower()}.itm"] != esperado(antes[n], ic, tintas, brilho, novas.get(n)):
                erros.append(f"{n}: o item não ficou como o remendo diz")
            if ic and not sum(q[0].size for q in Bam(um[f"{ic.lower()}.bam"]).quadros):
                erros.append(f"{ic}: ícone vazio")
        if weidu("--force-install", "SUCCESSFULLY INSTALLED") != um:
            erros.append("instalar de novo mudou o resultado")
        if weidu("--force-uninstall", "SUCCESSFULLY REMOVED") != {f"{n.lower()}.itm": b for n, b in antes.items()}:
            erros.append("desinstalar não devolveu o que havia")
    print(f"{len(alvo)} itens, {len(novas)} com tinta devolvida, {len(erros)} erros", *erros, sep="\n")
    return int(bool(erros))


if __name__ == "__main__":
    sys.exit(main())
