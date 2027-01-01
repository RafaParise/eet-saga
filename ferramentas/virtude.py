#!/usr/bin/env python3
"""virtude.py - P333, componente 2200: compila a biblioteca da conta de virtude (virtude/virtude.c), que o lancador poe no jogo quando o componente esta instalado, e confere os enderecos dela

Uso: python3 ferramentas/virtude.py compilar [DESTINO.so]     (padrao ~/.cache/eet-convidados/virtude.so; so recompila se o .c mudou)
     python3 ferramentas/virtude.py montar                    escreve mods/univo_eet/lib/virtude_atos.tph a partir de docs/atos-vereditos.json
     python3 ferramentas/virtude.py enderecos EXECUTAVEL      saida 0 = os bytes trocados e as voltas das chamadas sao os deste executavel
"""
import collections
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import convidados  # noqa: E402

FONTE = Path(__file__).resolve().parent / "virtude" / "virtude.c"
SO = convidados.SO.with_name("virtude.so")
MARCA = "uvvirtud.2da"  # com ela no override o lancador liga a biblioteca
CHAMA = {"MORTE_1": "MUDA", "MORTE_2": "MUDA", "MORTE_FICHA": "AJUSTA", "DA_LOJA": "TIRA", "DO_BOTAO": "PUNGA"}

CENA = {"bdtherto": "bdmaxwel", "bdaraya": "bdmaxwel"}  # a mesma chantagem corre por tres arquivos de conversa: desconta uma vez so

RAIZ = Path(__file__).resolve().parent.parent
VEREDITOS, ATOS = RAIZ / "docs/atos-vereditos.json", RAIZ / "mods/univo_eet/lib/virtude_atos.tph"


def montar(ver):
    """o tph dos atos: a acao entra na resposta sem tocar no resto, uma vez por conversa (ou por CENA) e por peso (IncrementGlobalOnceEx, como o Icewind Dale 2 faz com a conta dele)"""
    por = collections.defaultdict(list)
    for k, (peso, _) in ver.items():
        if peso:
            c, f, r = re.match(r"(.+) f(\d+) r(\d+)$", k).groups()
            por[c].append((int(f), int(r) - 1, peso))
    t = ["// virtude_atos.tph - gerado por ferramentas/virtude.py montar; nao editar a mao", "OUTER_SPRINT uv_d ~~"]
    for c, v in sorted(por.items()):
        t.append(f"ACTION_IF FILE_EXISTS_IN_GAME ~{c}.dlg~ BEGIN")
        t.append(f"  OUTER_SET uv_c = 0 COPY_EXISTING - ~{c}.dlg~ ~override~ uv_c = INDEX_BUFFER(~UVA_~) >= 0")
        t.append("  ACTION_IF uv_c = 0 BEGIN OUTER_SPRINT uv_d ~~~~~%uv_d%")
        t += [f'ADD_TRANS_ACTION {c if re.fullmatch(r'\w+', c) else f'~{c}~'} BEGIN {f} END BEGIN {r} END ~IncrementGlobalOnceEx("GLOBALUVA_{"B" if p > 0 else "MP"[-p - 1]}_{CENA.get(c, c)}","GLOBALUVVIRT",{p})~' for f, r, p in sorted(v)]
        t.append("~~~~~ END\nEND")
    return "\n".join(t) + "\n<<<<<<<< .../uvatos.d\n%uv_d%\n>>>>>>>>\nCOMPILE EVALUATE_BUFFER ~.../uvatos.d~\n"


def compilar(destino=SO):
    return convidados.compilar(destino, FONTE)


def no_arquivo(b, v):
    """a posicao no ELF do endereco virtual v"""
    o, n = struct.unpack_from("<Q", b, 0x20)[0], struct.unpack_from("<H", b, 0x38)[0]
    for k in range(n):
        t, _, off, va, _, fs, _, _ = struct.unpack_from("<IIQQQQQQ", b, o + 56 * k)
        if t == 1 and va <= v < va + fs:
            return off + v - va
    raise ValueError(hex(v))


def enderecos(b):
    """[o que nao bate]: os bytes de cada gancho, e cada volta vem logo depois de um call para a funcao que ela diz"""
    c = FONTE.read_text(encoding="utf-8")
    d = {k: int(v, 16) for k, v in re.findall(r"#define (\w+) (0x[0-9a-f]+)", c)}
    ruim = []
    for nome, n, bs in re.findall(r"\{(\w+), (\d+), \{([^}]*)\}", c.split("} G[]")[1]):
        q, p = bytes(int(x, 16) for x in bs.split(",")), no_arquivo(b, d[nome])
        if len(q) != int(n) or int(n) < 13 or b[p:p + len(q)] != q:
            ruim.append(f"{nome}: os bytes de {d[nome]:#x} sao outros")
    for volta, funcao in CHAMA.items():
        p = no_arquivo(b, d[volta]) - 5
        if b[p] != 0xE8 or d[volta] + struct.unpack_from("<i", b, p + 1)[0] != d[funcao]:
            ruim.append(f"{volta}: antes de {d[volta]:#x} nao ha chamada para {funcao}")
    return ruim


def main(a):
    if a[:1] == ["compilar"] and len(a) <= 2:
        so = compilar(*map(Path, a[1:]))
        print(so or "sem gcc")
        return int(so is None)
    if a == ["montar"]:
        ATOS.write_text(montar(json.loads(VEREDITOS.read_text(encoding="utf-8"))), encoding="utf-8")
        print(ATOS)
        return 0
    if a[:1] == ["enderecos"] and len(a) == 2:
        ruim = enderecos(Path(a[1]).read_bytes())
        print(*(ruim or [f"virtude: {len(re.findall(r', &[a-z]+_velha[}],', FONTE.read_text(encoding='utf-8')))} funcoes e {len(CHAMA)} chamadas no lugar"]), sep="\n")
        return int(bool(ruim))
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
