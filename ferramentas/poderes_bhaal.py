#!/usr/bin/env python3
"""poderes_bhaal.py - P223: os poderes de filho de Bhaal do protagonista ficam com ele ate o fim da saga? (so le o jogo)

Poderes: os seis dos sonhos do BG1 (SPIN101 a SPIN106), a forma do Matador (SPIN822) e o Plano de Bolso (SPIN649).
Le 100% de quem os tira: efeito 172 de magia e item, e RemoveSpell de roteiro e conversa. Tirar so passa com motivo que o proprio jogo prova:
  RECARGA    a mesma magia devolve o poder no mesmo ato (e o jeito de o jogo recarregar)
  COPIA      a magia age na copia do mago (Simulacro, Projetar Imagem, Despistar), nao nele
  AVULSA     so em campanha comecada do zero (ENDOFBG1 = 0) ou no primeiro minuto do BG1, quando ainda nao ha poder; quem atravessa a saga nao passa por ali
  HISTORIA   a cena do Irenicus roubando a alma no Spellhold (CUT41I): fica como no original (decisao do Rafael, 25/12/2026)
  CONTA      a conta do 1340 em Brynnlaw: RemoveSpellRES gasta UM uso, nao apaga (visto em jogo, 25/12/2026), e a cena UVBHCON descansa em seguida; sem essa cena no jogo, nao vale
  DEVOLVIDO  o Plano de Bolso, que o BALDUR25 poe de volta sozinho
CORRIDA: bloco que lanca a limpeza e da o mesmo poder logo atras reprova sempre: a limpeza chega depois e as vezes o leva (29/12/2026: Trono novo, 2 de 3 partidas).
Conserto: mods/univo_eet/lib/poderes_bhaal.tph (1320) e matador_no_trono.tph (2140).
Uso: python3 ferramentas/poderes_bhaal.py JOGO [--md docs/PODERES-DE-BHAAL.md]   (~20 s)   saida 0 = nada tira poder sem motivo; 1 = lista o que tira
"""
import argparse
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor, res  # noqa: E402

SONHOS = [f"spin10{n}" for n in range(1, 7)]
PODERES = [*SONHOS, "spin822", "spin649"]
COPIAS = {"mislead", "projimag", "simulacr"}
BLOCO = re.compile(r"CR\n.*?CR\n", re.S)
ACAO = re.compile(r"AC\n(\d+)OB\n(.*?)AC\n", re.S)
PARTES = re.compile(r'(-?\d+) -?\d+ -?\d+ -?\d+ -?\d+ ?"([^"\n]*)"')
TIRAR, LANCAR, DAR = {147}, {31, 113, 160, 181, 191, 313, 318, 319, 337}, {279}


def dados_e_tirados(b):
    """({poder que a magia ou item da}, {poder que tira}): efeitos 171 e 172"""
    da, tira = set(), set()
    if len(b) < 0x72 or b[:4] not in (b"SPL ", b"ITM "):
        return da, tira
    for p in range(struct.unpack_from("<I", b, 0x6A)[0], len(b) - 47, 48):
        op = struct.unpack_from("<H", b, p)[0]
        if op in (171, 172) and (r := res(b[p + 20:p + 28])) in PODERES:
            (da if op == 171 else tira).add(r)
    return da, tira


def numero(n):
    """3838 -> spin838 (numero de magia dos roteiros; so as inatas interessam)"""
    return f"spin{n[1:]}" if len(n) == 4 and n[0] == "3" else ""


def acoes(bloco):
    """[(acao, magia)] da resposta do bloco"""
    out = []
    for a, corpo in ACAO.findall(bloco.split("RS\n", 1)[-1]):
        if m := PARTES.findall(corpo):
            out.append((int(a), m[-1][1].lower() or numero(m[-1][0])))
    return out


def comeco_do_zero(bloco):
    """a condicao do bloco pede ENDOFBG1 = 0 (campanha avulsa)?"""
    return bool(re.search(r'\n16399 0 0 0 0 "GLOBALENDOFBG1"', bloco.split("CO\nRS", 1)[0]))


def julgar(magias, blocos):
    """[(quem, poderes, motivo ou '')]; magias = {nome: (da, tira)}, blocos = [(roteiro, bloco)]"""
    descansa = any(r == "uvbhcon" and re.search(r"AC\n96OB", b) for r, b in blocos)
    out, volta = [], any(a in LANCAR and "spin649" in magias.get(m, ((), ()))[0] for r, b in blocos if r == "baldur25" for a, m in acoes(b))
    for m, (da, tira) in sorted(magias.items()):
        falta = tira - da
        if not tira:
            continue
        if not falta:
            out.append((m, tira, "RECARGA"))
        elif m in COPIAS:
            out.append((m, tira, "COPIA"))
        else:
            for r, b in blocos:
                if any(a in LANCAR and x == m for a, x in acoes(b)):
                    out.append((f"{r} lanca {m}", falta, "HISTORIA" if (r, m) == ("cut41i", "spin838") else "AVULSA" if r == "bg2600" or comeco_do_zero(b) else ""))
    for r, b in blocos:
        ac = acoes(b)
        for m in {x for a, x in ac if a in LANCAR}:
            da, tira = magias.get(m, (set(), set()))
            if p := (tira - da) & {x for a, x in ac if a in DAR}:
                out.append((f"{r} lanca {m} e da em seguida, no mesmo bloco", p, ""))
        for a, x in ac:
            if a in TIRAR and x in PODERES:
                out.append((f"{r} tira", {x}, "DEVOLVIDO" if x == "spin649" and volta else "CONTA" if descansa and x in SONHOS and "UVBHCON" in b else ""))
    return out


def medir(l):
    magias = {}
    for ext in ("spl", "itm"):
        for n in l.nomes(ext):
            d = dados_e_tirados(l.ler(n, ext) or b"")
            if d[0] or d[1]:
                magias[n] = d
    blocos = [(n, b) for n in sorted(l.nomes("bcs")) for b in BLOCO.findall(l.ler(n, "bcs").decode("latin-1")) if re.search(r"AC\n(147|96|31|113|160|181|191|279|313|318|319|337)OB", b)]
    achados = julgar(magias, blocos)
    ids = {b.upper(): numero(a) for a, b in re.findall(r"^\s*(\d+)\s+(\S+)", l.ler("spell", "ids").decode("latin-1"), re.M)}
    for n in sorted(l.nomes("dlg")):
        for x in re.findall(r"RemoveSpell(?:RES)?\s*\(\s*\"?([\w#]+)", l.ler(n, "dlg").decode("latin-1"), re.I):
            if (p := ids.get(x.upper(), x.lower())) in PODERES:
                achados.append((f"conversa {n} tira", {p}, ""))
    dao = {p: sorted({r for r, b in blocos for a, x in acoes(b) if a in DAR and x == p or a in LANCAR and p in magias.get(x, ((), ()))[0]}) for p in PODERES}
    return achados, dao


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--md", type=Path)
    a = ap.parse_args(argv)
    l = Leitor(a.jogo)
    achados, dao = medir(l)
    nome = {p: l.txt(struct.unpack_from("<i", l.ler(p, "spl"), 8)[0]) for p in PODERES}
    ruim = [x for x in achados if not x[2]]
    for quem, ps, _ in ruim:
        print(f"TIRA PODER: {quem}: {', '.join(nome[p] for p in sorted(ps))}")
    print(f"{len(PODERES)} poderes, {len(achados)} lugares que tiram algum, {len(ruim)} sem motivo")
    if a.md:
        t = ["# Poderes de filho de Bhaal (P223)", "", f"Gerado por `ferramentas/poderes_bhaal.py` sobre `{a.jogo.name}`; não editar à mão.", "", "| Poder | Arquivo | Roteiros que dão |", "|---|---|---|"]
        t += [f"| {nome[p]} | `{p}` | {', '.join(dao[p]) or 'os sonhos, pelo motor'} |" for p in PODERES]
        t += ["", "Nos sonhos do BG1 quem dá é o motor do jogo, conforme a reputação (tabelas `DRMTXT*.2DA`).", "", "| Quem tira | O quê | Motivo |", "|---|---|---|"]
        t += [f"| {q} | {', '.join(nome[p] for p in sorted(ps))} | {m or '**SEM MOTIVO**'} |" for q, ps, m in achados]
        a.md.write_text("\n".join(t) + "\n", encoding="utf-8")
    return int(bool(ruim) or not achados)


if __name__ == "__main__":
    sys.exit(main())
