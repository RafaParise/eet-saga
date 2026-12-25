#!/usr/bin/env python3
"""origem_override.py - de onde veio cada arquivo solto do override? Compara por SHA-256 com o MESMO recurso
dentro dos .bif (chitin.key) de jogos de referencia. So le; nunca escreve na pasta dos jogos.

Uso:
  python3 ferramentas/origem_override.py OVERRIDE --ref NOME=PASTA_DO_JOGO [--ref ...] [--data AAAA-MM-DD] [--nome PADRAO]
    --data   so os arquivos com essa data de modificacao (ex.: 2004-09-17, o lote de sons antigos)
    --nome   so os nomes que casam com o padrao glob, sem diferenciar maiuscula (ex.: 'cas_*')
Resposta por arquivo: "igual: JOGO" | "difere: JOGO" (existe no jogo, conteudo outro) | "novo" (nenhum jogo tem).
Achado de 19/12/2026: ver docs/PLANO-SAGA.md, "Vozes de feitico".
"""
import argparse
import fnmatch
import hashlib
import struct
import sys
from datetime import date
from pathlib import Path

TIPOS = {"bmp": 0x001, "mve": 0x002, "wav": 0x004, "plt": 0x006, "bam": 0x3E8, "wed": 0x3E9, "chu": 0x3EA,
         "tis": 0x3EB, "mos": 0x3EC, "itm": 0x3ED, "spl": 0x3EE, "bcs": 0x3EF, "ids": 0x3F0, "cre": 0x3F1,
         "are": 0x3F2, "dlg": 0x3F3, "2da": 0x3F4, "gam": 0x3F5, "sto": 0x3F6, "wmp": 0x3F7, "eff": 0x3F8,
         "vvc": 0x3FB, "pro": 0x3FD, "pvrz": 0x404}


class Jogo:
    """Indice de recursos de um jogo pelo chitin.key; le o conteudo do .bif so quando pedem."""

    def __init__(self, pasta):
        self.pasta = Path(pasta)
        d = (self.pasta / "chitin.key").read_bytes()
        if d[:8] != b"KEY V1  ":
            raise ValueError(f"{pasta}: chitin.key sem assinatura KEY V1")
        nbif, nres, obif, ores = struct.unpack_from("<IIII", d, 8)
        arquivos = {p.relative_to(self.pasta).as_posix().lower(): p for p in self.pasta.rglob("*")
                    if p.suffix.lower() == ".bif"}
        self.bifs = []
        for i in range(nbif):
            _, onome, lnome, _ = struct.unpack_from("<IIHH", d, obif + 12 * i)
            nome = d[onome:onome + lnome].rstrip(b"\0").decode("latin-1").replace("\\", "/").lstrip("/").lower()
            self.bifs.append(arquivos.get(nome))
        self.recursos = {}
        for i in range(nres):
            nome, tipo, loc = struct.unpack_from("<8sHI", d, ores + 14 * i)
            self.recursos[(nome.rstrip(b"\0").decode("latin-1").lower(), tipo)] = loc
        self._tabelas = {}

    def _tabela(self, ibif):
        if ibif not in self._tabelas:
            caminho = self.bifs[ibif] if ibif < len(self.bifs) else None
            tab = {}
            if caminho is not None:
                with open(caminho, "rb") as f:
                    cab = f.read(20)
                    if cab[:8] == b"BIFFV1  ":
                        nfile, _, ofile = struct.unpack_from("<III", cab, 8)
                        f.seek(ofile)
                        ent = f.read(16 * nfile)
                        for k in range(nfile):
                            loc, off, tam, _ = struct.unpack_from("<IIIH", ent, 16 * k)
                            tab[loc & 0x3FFF] = (off, tam)
            self._tabelas[ibif] = (caminho, tab)
        return self._tabelas[ibif]

    def conteudo(self, nome, tipo):
        """bytes do recurso, ou None se o jogo nao o tem (ou o .bif e comprimido/ausente)."""
        loc = self.recursos.get((nome.lower(), tipo))
        if loc is None:
            return None
        caminho, tab = self._tabela(loc >> 20)
        pos = tab.get(loc & 0x3FFF)
        if caminho is None or pos is None:
            return None
        with open(caminho, "rb") as f:
            f.seek(pos[0])
            return f.read(pos[1])


def h(b):
    return hashlib.sha256(b).hexdigest()


def classificar(arquivo, jogos):
    """'igual: X' / 'difere: X,Y' / 'novo' / 'tipo?'"""
    nome, _, ext = arquivo.name.rpartition(".")
    tipo = TIPOS.get(ext.lower())
    if tipo is None:
        return "tipo?"
    meu = h(arquivo.read_bytes())
    iguais, diferentes = [], []
    for rotulo, jogo in jogos:
        c = jogo.conteudo(nome, tipo)
        if c is None:
            continue
        (iguais if h(c) == meu else diferentes).append(rotulo)
    if iguais:
        return "igual: " + ",".join(iguais)
    if diferentes:
        return "difere: " + ",".join(diferentes)
    return "novo"


def principal(argv=None):
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    ap.add_argument("override", type=Path)
    ap.add_argument("--ref", action="append", required=True, help="NOME=PASTA (pasta com chitin.key)")
    ap.add_argument("--data")
    ap.add_argument("--nome")
    a = ap.parse_args(argv)
    jogos = []
    for r in a.ref:
        rotulo, _, pasta = r.partition("=")
        jogos.append((rotulo, Jogo(pasta)))
    contagem = {}
    for arq in sorted(a.override.iterdir(), key=lambda p: p.name.lower()):
        if not arq.is_file():
            continue
        if a.data and date.fromtimestamp(arq.stat().st_mtime).isoformat() != a.data:
            continue
        if a.nome and not fnmatch.fnmatch(arq.name.lower(), a.nome.lower()):
            continue
        c = classificar(arq, jogos)
        contagem[c] = contagem.get(c, 0) + 1
        print(f"{arq.name:24} {c}")
    print("--- resumo:", "; ".join(f"{k} = {v}" for k, v in sorted(contagem.items())))
    return 0


if __name__ == "__main__":
    sys.exit(principal())
