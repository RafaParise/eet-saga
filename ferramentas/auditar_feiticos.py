#!/usr/bin/env python3
"""auditar_feiticos.py - P138: TODOS os feiticos e poderes do jogo, novos e originais (so le).

Confere em cada um: arquivo inteiro, habilidades e niveis em ordem, efeitos com numero, tempo e chance validos, tudo o que o efeito cita existe (criatura, item, magia,
arte, som, efeito externo, projetil) e, nos que o jogador ve, nome, descricao, icone e se o texto bate com os dados (nivel e tempo de execucao).
Uso: python3 ferramentas/auditar_feiticos.py JOGO [--md docs/AUDITORIA-FEITICOS.md] [--todos]     saida 1 = ha defeito sem motivo
  --todos  mostra tambem o que ja vinha assim nos jogos originais
"""
import argparse
import collections
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import auditar_progressao as a  # noqa: E402
from chave_jogo import K  # noqa: E402

MOTIVOS = Path(__file__).resolve().parent.parent / "docs/feiticos-motivos.json"
TIPOS = {"BAM": 1000, "VVC": 0x3FB, "WAV": 4, "ITM": 0x3ED, "SPL": 0x3EE, "CRE": 0x3F1, "EFF": 0x3F8, "PRO": 0x3FD, "2DA": 0x3F4, "BMP": 1, "PVRZ": 0x404, "WBM": 0x3FF}
# efeito -> o que o recurso dele pode ser
CITA = {67: ("CRE",), 151: ("CRE",), 111: ("ITM",), 112: ("ITM",), 122: ("ITM",), 123: ("ITM",), 255: ("ITM",), 143: ("ITM",), 146: ("SPL",), 147: ("SPL",), 148: ("SPL",),
        171: ("SPL",), 172: ("SPL",), 232: ("SPL",), 333: ("SPL",), 326: ("SPL",), 174: ("WAV",), 177: ("EFF",), 283: ("EFF",), 248: ("EFF",), 249: ("EFF",), 272: ("EFF",),
        215: ("VVC", "BAM"), 296: ("VVC", "BAM"), 214: ("2DA",), 135: ("CRE",)}
MAXIMO = 367  # o ultimo efeito do motor 2.6


def barrados(efs):
    """efeitos que a imunidade a nivel de feitico (102), posta ANTES pela propria magia, barra na mesma criatura.

    Visto em jogo em 25/12 (Casco de Tartaruga): depois dos 102 de nivel 1 a 9 nenhum efeito de poder 1 a 9 entrou, nem o que prende o alvo.
    A imunidade a UM efeito (101) seguida do mesmo efeito nao conta: os jogos originais fazem assim (Conto de Curran) e nao foi medido."""
    niveis, out = set(), []
    for e in efs:
        op, alvo, poder, p1 = *struct.unpack_from("<HBB", e), struct.unpack_from("<i", e, 4)[0]
        if (alvo, poder) in niveis:
            out.append(op)
        elif op == 102 and p1 and e[0xC] in (0, 1, 2, 9, 10) and (e[0x13], e[0x12]) == (0, 100):
            niveis.add((alvo, p1))
    return list(dict.fromkeys(out))


class Feiticos(a.Auditoria):
    def __init__(self, jogo):
        super().__init__(jogo)
        K.EXT.update({t: e.lower() for e, t in TIPOS.items() if t not in K.EXT})
        self.pro = {}
        for x in self.k.pega("PROJECTL", 0x3F0).decode("latin1").split("\n"):
            p = x.split()
            if len(p) > 1 and a.num(p[0]) is not None:
                self.pro[a.num(p[0])] = p[1].upper()

    def existe(self, n, tipos):
        return any(self.tem(n, TIPOS[t]) for t in tipos)

    def raio(self, numero):
        """raio da explosao em metros: 256 pontos = 15 pes, medido em 53 magias do jogo; None se o projetil nao e de area"""
        n = self.pro.get(numero - 1)
        if not n or not self.tem(n, TIPOS["PRO"]):
            return None
        b = self.k.pega(n, TIPOS["PRO"])
        return struct.unpack_from("<H", b, 0x206)[0] * 15 / 256 * 0.3048 if struct.unpack_from("<H", b, 8)[0] == 3 else None

    def nomes(self):
        return sorted({n for n, t in self.k.r if t == a.SPL} | {n[:-4] for n in self.k.ov if n.endswith(".SPL")})

    def do_jogador(self):
        """magias que se aprendem (pergaminho), as das faixas de sacerdote e os poderes que classe e kit dao"""
        out = set()
        for n in {n for n, t in self.k.r if t == a.ITM} | {n[:-4] for n in self.k.ov if n.endswith(".ITM")}:
            b = self.k.pega(n, a.ITM)
            if len(b) < 0x72:
                continue
            oe, = struct.unpack_from("<I", b, 0x6A)
            for q in range(oe, len(b) - 47, 48):
                if struct.unpack_from("<H", b, q)[0] == 147:
                    out.add(b[q + 0x14:q + 0x1C].split(b"\0")[0].decode("latin1").upper())
        out |= {n for n in self.nomes() if re.fullmatch(r"SPPR[1-7](0[1-9]|[1-4]\d|50)", n)}
        for n in {n for n, t in self.k.r if t == a.DOISDA} | {n[:-4] for n in self.k.ov if n.endswith(".2DA")}:
            if n.startswith(("CLAB", "LU", "OH", "PL")):
                t = self.tab(n)
                out |= {m[1].upper() for _, v in t.lin for c in v if (m := re.fullmatch(r"GA_(\S+)", c, re.I))} if t else set()
        return out

    def ve(self, n, b, jogador):
        """[(tipo, detalhe)] de um feitico"""
        out = []
        if len(b) < 0x72 or b[:4] != b"SPL ":
            return [("arquivo cortado", f"{len(b)} bytes")]
        oh, nh, oe = struct.unpack_from("<IHI", b, 0x64)
        tipo, nivel = struct.unpack_from("<H", b, 0x1C)[0], struct.unpack_from("<I", b, 0x34)[0]
        if nh and oh + 40 * nh > len(b):
            return [("arquivo cortado", "habilidades fora do arquivo")]
        if jogador:
            nome = self.texto(struct.unpack_from("<i", b, 8)[0])
            texto = self.texto(struct.unpack_from("<i", b, 0x50)[0])
            icone = b[0x3A:0x42].split(b"\0")[0].decode("latin1")
            if not nome:
                out.append(("sem nome", ""))
            if not texto:
                out.append(("sem descricao", nome or ""))
            if icone and not self.existe(icone, ("BAM",)):
                out.append(("icone que falta", icone))
            if not nh:
                out.append(("sem efeito nenhum", nome or ""))
            if texto and tipo in (1, 2) and nh:
                m = re.search(r"(?:N[ií]vel|C[ií]rculo)\s*:\s*(\d+)", texto)
                if m and int(m[1]) != nivel:
                    out.append(("nivel do texto diferente", f"{nome}: texto {m[1]}, arquivo {nivel}"))
                m = re.search(r"Tempo de (?:Execu\w+|Conjura\w+|Lan\w+)\s*:\s*(\d+)(?!\d| *rodada)", texto, re.I)
                tempo = b[oh + 0x12]
                if m and int(m[1]) != tempo:
                    out.append(("tempo do texto diferente", f"{nome}: texto {m[1]}, arquivo {tempo}"))
                m = re.search(r"rea de Efeito:\s*Raio de\s*([\d,.]+)\s*m", texto)
                raio = self.raio(struct.unpack_from("<H", b, oh + 0x26)[0])
                if m and raio and not 0.7 <= float(m[1].replace(",", ".")) / raio <= 1.35:
                    out.append(("raio do texto diferente", f"{nome}: texto {m[1]} m, motor {raio:.1f} m"))
        niveis = [struct.unpack_from("<H", b, oh + 40 * i + 0x10)[0] for i in range(nh)]
        if niveis != sorted(niveis):
            out.append(("niveis fora de ordem", str(niveis)))
        if jogador and len(set(niveis)) != len(niveis):
            out.append(("nivel repetido", str(niveis)))
        faixas = []
        for i in range(nh):
            h = oh + 40 * i
            ne, pe = struct.unpack_from("<HH", b, h + 0x1E)
            proj = struct.unpack_from("<H", b, h + 0x26)[0]
            if proj > 275 and proj - 1 not in self.pro:  # ate 275 os projeteis moram no proprio motor (Misseis Magicos: 68 a 72)
                out.append(("projetil que falta", f"numero {proj}"))
            elif proj - 1 in self.pro and jogador and not self.existe(self.pro[proj - 1], ("PRO",)):
                out.append(("projetil que falta", self.pro[proj - 1]))
            faixas.append((ne, pe))
            preso = barrados([b[oe + 48 * j:oe + 48 * j + 48] for j in range(pe, pe + ne) if oe + 48 * j + 48 <= len(b)])
            if preso:
                out.append(("a propria imunidade barra", "efeitos " + ", ".join(map(str, preso))))
        visto = set()
        for ne, pe in faixas:
            for j in range(pe, pe + ne):
                q = oe + 48 * j
                if j in visto:
                    continue
                visto.add(j)
                if q + 48 > len(b):
                    out.append(("arquivo cortado", f"efeito {j} fora do arquivo"))
                    break
                op, tempo, alta, baixa = struct.unpack_from("<H", b, q)[0], b[q + 0xC], b[q + 0x12], b[q + 0x13]
                res = b[q + 0x14:q + 0x1C].split(b"\0")[0].decode("latin1").upper()
                if op > MAXIMO:
                    out.append(("efeito que o motor nao tem", f"{op}"))
                if alta < baixa or alta > 100:
                    out.append(("chance que nunca acontece", f"efeito {op}: {baixa} a {alta}"))
                if tempo > 10 and tempo not in (4096,):
                    out.append(("tempo que nao existe", f"efeito {op}: {tempo}"))
                if op in CITA and res and res not in ("NONE", "NULL") and not self.existe(res, CITA[op]):
                    out.append(("cita o que falta", f"efeito {op} -> {res}"))
                if op == 67 and not res:
                    out.append(("invoca ninguem", ""))
        return list(dict.fromkeys(out))

    def tudo(self):
        """[(tipo, feitico, detalhe, 'original' | 'mod')]"""
        meus, out = self.do_jogador(), []
        for n in self.nomes():
            b = self.k.pega(n, a.SPL)
            achados = self.ve(n, b, n in meus)
            if not achados:
                continue
            try:
                velho = set(self.ve(n, self.k.ler(n, a.SPL), n in meus)) if (n, a.SPL) in self.k.r and f"{n}.SPL" in self.k.ov else set(achados) if (n, a.SPL) in self.k.r else set()
            except (KeyError, StopIteration, TypeError):
                velho = set()
            out += [(t, n, d, ("jogador" if n in meus else "interno") + (", original" if (t, d) in velho else ", mod")) for t, d in achados]
        return out, len(meus)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--md", type=Path)
    ap.add_argument("--todos", action="store_true")
    o = ap.parse_args(argv)
    x = Feiticos(o.jogo)
    todos, meus = x.tudo()
    motivos = json.loads(MOTIVOS.read_text(encoding="utf-8")) if MOTIVOS.is_file() else {}
    sem = [f for f in todos if not any(re.search(p, " | ".join(f)) for p in motivos)]
    linhas = [f"{len(x.nomes())} feiticos e poderes, {meus} ao alcance do jogador; {len(sem)} achados sem motivo, {len(todos) - len(sem)} com motivo", ""]
    for (tipo, de), n in sorted(collections.Counter((f[0], f[3]) for f in sem).items(), key=lambda q: ("interno" in q[0][1], "original" in q[0][1], -q[1])):
        linhas += [f"## {tipo} ({de}): {n}", *(f"- {n2}: {d}" for t, n2, d, e in sem if (t, e) == (tipo, de)), ""]
    print("\n".join(linhas))
    if o.md:
        o.md.write_text("# Auditoria dos feiticos (P138)\n\nGerado por `ferramentas/auditar_feiticos.py`. Nao editar a mao.\n\n" + "\n".join(linhas), encoding="utf-8")
    return int(bool(sem))


if __name__ == "__main__":
    sys.exit(main())
