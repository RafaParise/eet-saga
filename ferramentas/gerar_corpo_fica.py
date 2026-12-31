#!/usr/bin/env python3
"""gerar_corpo_fica.py - P112, P119, P98: o corpo escolhido (raca nova, manto, classico do BG1) volta depois de ressuscitar. Componente 3 do univo_aparencia.

O motor, no efeito 32 (ressuscitar), poe em QUALQUER pessoa o corpo padrao da classe, ate em quem esta vivo; a passagem do BG1 a Dragonspear faz isso com a equipe toda (24/12/2026).
  UVBnnn   da o corpo do modelo nnn e grava o numero dele na pessoa: nove estados de feitico (UVBIT0 a 8), um por bit. Eram oito ate 30/12: 260 modelos e 16 antigos passam de 255. Save velho segue valendo, porque o bit novo so existe acima de 255
  UVCORPO  tenta as UVCnnn; cada uma so passa em quem tem exatamente os bits do numero nnn, e devolve o corpo. Quem nao tem marca fica como esta
  Toda magia e item que ressuscita chama a UVCORPO logo depois.
O numero de cada modelo fica em docs/modelos-marca.json e NUNCA muda (esta nos saves): modelo novo entra no fim.
Uso: python3 ferramentas/gerar_corpo_fica.py montar|instalar|tirar|conferir|cabe JOGO [--aplicar] [--final]     (depois dos componentes 0, 1 e 2; ~20 s)
"""
import argparse
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import linhas_fixas  # noqa: E402
import gerar_aparencias as g  # noqa: E402
import gerar_racas as gr  # noqa: E402
import iwd2_ui  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

MARCAS = Path(__file__).resolve().parent.parent / "docs/modelos-marca.json"
DAS_RACAS = 5  # UV_SOL e UV_OGRO2 a 5, do gerar_racas.py
BITS, IGUAL, DIFERE = 9, "SPLSTATE=n", "UV_SPLSTATE!=n"


def modelos(jogo):
    t = next(p for p in (jogo / "override").iterdir() if p.name.upper() == "M_UVAPAD.LUA").read_text(encoding="utf-8")
    return [int(x) for x in re.findall(r"\{ id = (\d+)", t)]


def marcas(ids, velhas):
    """{id: numero}: os que ja tinham numero ficam com ele"""
    out = dict(velhas)
    for i in ids:
        out.setdefault(i, max(out.values(), default=0) + 1)
    assert max(out.values()) < 2 ** BITS, "mais modelos do que cabe na marca"
    return out


def ler_marcas():
    return {int(k, 16): n for k, n in json.loads(MARCAS.read_text()).items()} if MARCAS.is_file() else {}


def ids(texto):
    return {x.split()[1].upper(): int(x.split()[0], 0) for x in texto.splitlines() if re.match(r"\s*\d\S*\s+\S", x)}


def linhas_2da(texto):
    """[nome sem o numero da frente], na ordem do motor; ha nomes repetidos no jogo"""
    return [x.split()[0].split("_", 1)[-1] if re.match(r"\d+_", x) else x.split()[0] for x in texto.splitlines()[3:] if x.split()]


def magias(marca, estado, igual, difere):
    chama = lambda n: gr.efeito(146, 1, 1, timing=1, res=n.encode())  # noqa: E731
    out = {f"UVBIT{j}": gr.magia([gr.efeito(328, 0, estado[j], especial=1)]) for j in range(BITS)}
    for corpo, n in marca.items():
        veste = gr.efeito(53, corpo, 2, timing=1)
        out[f"UVB{n:03d}"] = gr.magia([gr.efeito(321, res=f"UVBIT{j}".encode(), timing=1) for j in range(BITS)] + [chama(f"UVBIT{j}") for j in range(BITS) if n >> j & 1] + [veste])
        out[f"UVC{n:03d}"] = gr.magia([gr.efeito(318, estado[j], difere if n >> j & 1 else igual, timing=0, dur=1, res=f"UVC{n:03d}".encode()) for j in range(BITS)] + [veste])
    out["UVCORPO"] = gr.magia([chama(f"UVC{n:03d}") for n in sorted(marca.values())])
    return out


def efeitos(b):
    return [struct.unpack_from("<HBBiiBBIBB8s", b, k) for k in range(struct.unpack_from("<I", b, 0x6A)[0], len(b) - 47, 48)] if b and b[:4] in (b"SPL ", b"ITM ") else []


def ressuscitam(leitor):
    """[(nome, tipo, ja chama a UVCORPO)] de tudo o que tem o efeito 32"""
    out = []
    for t in ("spl", "itm"):
        for n in leitor.nomes(t):
            es = efeitos(leitor.ler(n, t))
            if any(e[0] == 32 for e in es):
                out.append((n, t, any(e[0] == 146 and e[10].rstrip(b"\0").upper() == b"UVCORPO" for e in es)))
    return out


def sobra(texto):
    """quantos estados sobram depois de por os componentes 2 e 3, contando de volta os que eles ja usam (negativo = faltam). O 0 e o 255 nao contam: nunca provados"""
    usa = {int(x.split()[0], 0): x.split()[1].upper() for x in texto.splitlines() if re.match(r"\s*\d\S*\s+\S", x)}
    livres = sum(1 for n in range(1, 255) if n not in usa or re.fullmatch(r"UV_SOL|UV_OGRO[2-5]|UV_CORPO\d", usa[n]))
    return livres - DAS_RACAS - BITS


def montar(jogo, mod):
    f, d = g.Fonte(jogo), mod / "dados/fica"
    marca = marcas(modelos(jogo), ler_marcas())
    MARCAS.write_text(json.dumps({f"0x{k:04X}": n for k, n in marca.items()}, indent=0) + "\n")
    usados = set(ids(f.k.pega("SPLSTATE", gr.IDS).decode("latin1")).values())
    estado = [n for n in range(1, 255) if n not in usados][:BITS]
    assert len(estado) == BITS, "faltam estados de feitico livres"
    tab = linhas_2da(f.k.pega("SPLPROT", gr.DOISDA).decode("latin1"))
    g.shutil.rmtree(d, ignore_errors=True)
    (d / "spl").mkdir(parents=True)
    for p in g.FONTE.iterdir():
        g.shutil.copy2(p, mod)
    for n, b in magias(marca, estado, tab.index(IGUAL), len(tab)).items():
        assert not f.tem(n, g.SPL), f"{n} ja existe no jogo"
        (d / "spl" / f"{n}.spl").write_bytes(b)
    (d / "M_UVMARC.lua").write_text("-- gerado por ferramentas/gerar_corpo_fica.py: modelo -> numero da marca\nuvMarca = { " + ", ".join(f"[{k}] = {n}" for k, n in marca.items()) + " }\n")
    t = "// gerado por ferramentas/gerar_corpo_fica.py\n" + "".join(f"APPEND ~splstate.ids~ ~{e} UV_CORPO{j}~\n" for j, e in enumerate(estado))
    t += f"APPEND ~splprot.2da~ ~{len(tab)}_{DIFERE} 0x112 -1 5~\n"
    for n, tipo, _ in ressuscitam(Leitor(jogo)):
        t += (f"COPY_EXISTING ~{n}.{tipo}~ ~override~\n  LPF CLONE_EFFECT INT_VAR silent=1 match_opcode=32 opcode=146 parameter1=1 parameter2=1 timing=1 duration=0 power=0 resist_dispel=2 "
              "dicenumber=0 dicesize=0 savingthrow=0 savebonus=0 STR_VAR insert=below resource=~UVCORPO~ END\n")
    (d / "fica.tpa").write_text(linhas_fixas.com_reserva(t))


def instalado(jogo):
    return bool(re.search(r"^~UNIVO_APARENCIA/\S+ #\d+ #3 ", (jogo / "WeiDU.log").read_text(errors="replace"), re.M | re.I))


def conferir(jogo):
    k, marca = g.K(jogo), ler_marcas()
    falhas = [] if instalado(jogo) else ["componente 3 do univo_aparencia fora do WeiDU.log"]
    nomes, tab = ids(k.pega("SPLSTATE", gr.IDS).decode("latin1")), linhas_2da(k.pega("SPLPROT", gr.DOISDA).decode("latin1"))
    estado = [nomes.get(f"UV_CORPO{j}") for j in range(BITS)]
    if None in estado or DIFERE not in tab:
        return falhas + ["estados ou linha do SPLPROT faltando"]
    if len(set(estado)) < BITS or any(list(nomes.values()).count(e) > 1 for e in estado):
        falhas.append("estado de feitico dividido com outro mod")
    falhas += [f"modelo 0x{i:04X} sem numero" for i in modelos(jogo) if i not in marca]
    falhas += [f"{n}.SPL falta ou difere" for n, b in magias(marca, estado, tab.index(IGUAL), tab.index(DIFERE)).items() if f"{n}.SPL" not in k.ov or k.ov[f"{n}.SPL"].read_bytes() != b]
    lua = k.ov["M_UVMARC.LUA"].read_text() if "M_UVMARC.LUA" in k.ov else ""
    if {int(a): int(b) for a, b in re.findall(r"\[(\d+)\] = (\d+)", lua)} != marca or "uvMarca" not in k.ov["M_UVAPAR.LUA"].read_text(encoding="utf-8"):
        falhas.append("a janela de aparencia nao grava a marca")
    return falhas + [f"{n}.{t} ressuscita e nao devolve o corpo" for n, t, ok in ressuscitam(Leitor(jogo)) if not ok]


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("acao", choices=("montar", "instalar", "tirar", "conferir", "cabe"))
    p.add_argument("jogo", type=Path)
    p.add_argument("--aplicar", action="store_true")
    p.add_argument("--final", action="store_true")
    a = p.parse_args(argv)
    jogo = a.jogo.resolve()
    if a.acao == "cabe":
        n = sobra(g.K(jogo).pega("SPLSTATE", gr.IDS).decode("latin1"))
        print(f"estados de feitico: os componentes 2 e 3 pedem {DAS_RACAS + BITS}; " + (f"sobram {n}" if n >= 0 else f"FALTAM {-n}"))
        return int(n < 0)
    if a.acao == "conferir":
        falhas = conferir(jogo)
        print("\n".join(falhas) or "o corpo volta depois de ressuscitar: marca, magias e tudo o que ressuscita no lugar")
        return int(bool(falhas))
    if a.acao != "montar" and jogo == iwd2_ui.FINAL.resolve() and not a.final:
        print("RECUSADO: a versao final so muda com o Rafael (--final)")
        return 2
    if a.acao == "montar":
        montar(jogo, g.MOD)
        return 0
    tem = instalado(jogo)
    if not a.aplicar:
        print(f"simulacao: {a.acao} em {jogo} (instalado agora: {'sim' if tem else 'nao'})")
        return 0
    if tem:
        g.weidu(jogo, "--force-uninstall", "3")
        if instalado(jogo):
            print("nao desinstalou")
            return 1
    if a.acao == "tirar":
        return 0
    if not g.instalado(jogo):
        print("falta o componente 0: gerar_aparencias.py instalar")
        return 1
    montar(jogo, jogo / "univo_aparencia")
    saida = g.weidu(jogo, "--force-install", "3")
    falhas = conferir(jogo)
    print("\n".join(falhas[:20] + saida.splitlines()[-25:]) if falhas else "o corpo volta depois de ressuscitar: instalado e conferido")
    return int(bool(falhas))


if __name__ == "__main__":
    sys.exit(main())
