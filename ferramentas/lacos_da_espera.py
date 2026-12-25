#!/usr/bin/env python3
"""Acha LACO nas saidas do componente 620: quem espera na estalagem, volta e vai embora de novo na mesma hora.

Acontece quando o gatilho que abre a conversa (prazo vencido, variavel) continua valendo depois da saida. Percorre o caminho
exato, do gatilho ate a fala que sai, e confere se alguma acao no caminho mexe numa variavel do gatilho. So le.
Uso: lacos_da_espera.py PASTA_COM_D [DIALOGO:FALA ...]     (sem falas: a tabela inteira de gerar_espera.py)
Saida 0 = nenhum laco; 1 = ha laco. "sem gatilho" = quem abre a conversa e um script ou outro dialogo: ler a mao.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import saidas_da_equipe as s

VAR = re.compile(r'(!?)\b(\w+)\("([^"]+)","([^"]+)"(?:,\s*([^)]*))?\)', re.I)
MUDA = re.compile(r'\b(?:SetGlobal|SetGlobalTimer\w*|IncrementGlobal\w*|RealSetGlobalTimer)\("([^"]+)"', re.I)


class Dialogos:
    def __init__(self, pasta):
        self.arq = {p.stem.upper(): p for p in Path(pasta).iterdir() if p.suffix.lower() == ".d"}
        self.lidos = {}
        self.pais = {}
        for d in self.arq:
            for e, (_g, trans) in self.estados(d).items():
                for acoes, alvo in trans:
                    if alvo:
                        self.pais.setdefault(alvo, []).append(((d, e), acoes))

    def estados(self, d):
        """{estado: (gatilho, [(acoes, (dialogo, estado) ou None)])}"""
        if d not in self.lidos:
            t = self.arq[d].read_text(encoding="utf-8", errors="replace").replace("\r", "")
            m, out = list(s.ESTADO.finditer(t)), {}
            for i, e in enumerate(m):
                corpo = t[e.end():m[i + 1].start() if i + 1 < len(m) else len(t)]
                trans = []
                for x in s.TRANS.finditer(corpo):
                    resto = re.sub(r"/\*.*?\*/", "", x.group(3), flags=re.S)
                    ac = " ".join(s.DO.findall(resto))
                    fora = re.sub(r"~[^~]*~", lambda k: k.group(0) if len(k.group(0)) < 12 else "~~", resto)
                    g, ex = re.search(r"\bGOTO (\S+)", fora), re.search(r"\bEXTERN ~([^~]+)~ (\S+)", fora)
                    trans.append((ac, (d, g[1]) if g else (ex[1].upper(), ex[2]) if ex else None))
                out[e.group(2)] = (re.sub(r"\s+", " ", e.group(1)).strip(), trans)
            self.lidos[d] = out
        return self.lidos[d]

    def antes(self, alvo, passa=lambda acoes: True):
        """todas as falas que chegam ao alvo (ele incluido) por transicoes que passam no filtro; tempo linear"""
        vistos, fila = {alvo}, [alvo]
        while fila:
            for pai, ac in self.pais.get(fila.pop(), []):
                if pai not in vistos and passa(ac):
                    vistos.add(pai)
                    fila.append(pai)
        return vistos


def mexe(gatilho, acoes):
    """True se alguma acao muda uma variavel do gatilho"""
    return bool({m[3].lower() for m in VAR.finditer(gatilho)} & {v.lower() for v in MUDA.findall(acoes)})


def conferir(dlgs, falas, extra=None):
    """extra = {"DIALOGO:FALA": acao que o componente acrescenta na saida}. Laco = existe caminho do gatilho a saida que nao o muda."""
    lacos, soltas = {}, []
    for d, e in falas:
        mais = (extra or {}).get(f"{d}:{e}", "")
        saidas = [ac + " " + mais for ac, _ in dlgs.estados(d)[e][1] if s.SAI.search(ac)]
        raizes = [(r, dlgs.estados(r[0])[r[1]][0]) for r in dlgs.antes((d, e)) if r[0] in dlgs.arq and r[1] in dlgs.estados(r[0])]
        raizes = [(r, g) for r, g in raizes if g]
        if not raizes:
            soltas.append(f"{d}:{e}")
        for r, g in raizes:
            if re.search(r"\bFalse\(\)", g) or g == "True()" or all(mexe(g, ac) for ac in saidas):  # True() = so abre se puxarem conversa
                continue
            if r in dlgs.antes((d, e), lambda ac: not mexe(g, ac)):
                lacos.setdefault(f"{d}:{e}", {})[f"{r[0]}:{r[1]}"] = g
    return lacos, soltas


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv or not Path(argv[0]).is_dir():
        print(__doc__); return 2
    import gerar_espera
    if argv[1:]:
        falas = [tuple(x.upper().split(":")) for x in argv[1:]]
    else:
        falas = [(d, str(e)) for *_, f in gerar_espera.TABELA.values() for d, v in f.items() for e in v]
    lacos, soltas = conferir(Dialogos(argv[0]), falas, gerar_espera.FECHA)
    lacos = {k: v for k, v in lacos.items() if k not in gerar_espera.LACO_ACEITO}
    for k, v in lacos.items():
        for r, g in v.items():
            print(f"LACO {k} (abre em {r}): {g}")
    print("sem gatilho:", " ".join(soltas) or "nenhuma")
    print(f"{'REPROVADO' if lacos else 'PASS'}: {len(lacos)} laco(s) em {len(falas)} fala(s)")
    return 1 if lacos else 0


if __name__ == "__main__":
    sys.exit(main())
