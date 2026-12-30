#!/usr/bin/env python3
"""provar_terremoto.py - P162, numa COPIA: o Terremoto (SPPR720) tira vida de quem esta na area? Tres ogros de 400 de vida no ponto, a vida lida no save antes e depois de cada tremor.

  forcado   a magia sai na hora, sem gesto (ReallyForceSpellPointRES)      gesto   com o tempo de lancamento, como o jogador faz (ForceSpellPointRES)
Uso: python3 ferramentas/provar_terremoto.py COPIA DESTINO [--magia SPPR720]       ~1 min, os dois casos juntos. Saida 0 = os dois tiraram vida; 1 = algum nao; 2 = sem prova."""
import argparse
import shutil
import struct
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(Path.home() / "Projetos/univo-core/entregas-eet")]
import provar_risco as r  # noqa: E402

mm, v, p, E, LANCA = r.mm, r.v, r.p, r.E, r.LANCA
PONTO = mm.LONGE  # na estrada; o BEM_LONGE do provar_risco cai em cima da muralha e a magia nao alcanca ninguem (25/12)
CASOS = {"forcado": "ReallyForceSpellPointRES", "gesto": "ForceSpellPointRES"}
ESPERAS = (3500, 9000, 15000)  # depois do 1o, do 2o e do 3o tremor (1, 12 e 24 s dos dados, contados do impacto)


def fases(magia, acao):
    salva = E("SaveGame(1)")
    out = [(800, "uvLog('comeca')"), (900, "game:SelectAll() game:CenterOnGroupLeader()")]
    out += [(400, E(f'ActionOverride(Player1,CreateCreature("uvmalva",[{PONTO}],0))'))] * 3
    out += [(2500, salva), (4500, E(f'ActionOverride("{LANCA}",{acao}("{magia}",[{PONTO}]))')), (300, "uvLog('foto')")]
    for ms in ESPERAS:
        out += [(ms, "uvLog('espera')"), (2500, salva)]
    return out + [(500, "uvLog('fim')")]


def vidas(pasta):
    """[(relogio do save, vida de cada ogro)] em ordem"""
    out = [(struct.unpack_from("<I", v.gam_de(s).read_bytes(), 8)[0], sorted(struct.unpack_from("<H", f, 0x24)[0] for c, f in r.vivos(s) if c == "VMALVA")) for s in pasta.glob("s*/000000001-*")]
    return sorted(out)


def julga(lista):
    """(tirou vida?, texto); None = sem prova"""
    if len(lista) < 2 or not lista[0][1]:
        return None, f"faltam saves ou ogros: {lista}"
    perda = [sum(lista[0][1]) - sum(z) for _, z in lista]
    return perda[-1] > 0, f"vida dos ogros {[z for _, z in lista]}; perda somada {perda}"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--magia", default="SPPR720")
    a = ap.parse_args(argv)
    copia = a.copia.resolve()
    if not copia.name.startswith("_prova"):
        ap.error("so em copia _prova-*")
    reg, molde = next(z for z in v.criados(v.gam_de(r.equipe_padrao()).read_bytes()) if z[1][0x273] == 2)
    base = a.destino / "base"
    shutil.rmtree(base, ignore_errors=True)
    shutil.copytree(p.BASE, base)
    gam = v.gam_de(base)
    gam.write_bytes(mm.forte(v.montar(gam.read_bytes(), [(reg, mm.ficha(molde, 1, (mm.NIVEL, mm.NIVEL))), (reg, mm.ficha(molde, 2, (mm.NIVEL, 0)))])))
    ogro = copia / "override/uvmalva.cre"
    try:
        ogro.write_bytes(mm.alvo(mm.gm.Leitor(copia), "a"))
        linhas = p.rodar(copia, a.destino, {c: fases(a.magia, x) for c, x in CASOS.items()}, {c: "log:UVREF.foto foto:tremor log:UVREF.fim saves:s0,0" for c in CASOS}, base=base, juntos=2, postos=p.quieto(copia))
    finally:
        ogro.unlink(missing_ok=True)
    out = []
    for c in CASOS:
        ok, texto = julga(vidas(a.destino / c))
        out.append(ok)
        print(f"{c}: {'SEM PROVA' if ok is None else 'ok' if ok else 'NADA'}: {texto}", *(z for z in linhas[c] if z.startswith("ERRO")))
    return 2 if None in out else int(not all(out))


if __name__ == "__main__":
    sys.exit(main())
