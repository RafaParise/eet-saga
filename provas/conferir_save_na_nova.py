#!/usr/bin/env python3
"""conferir_save_na_nova.py - o save feito na versao ATUAL continua certo na NOVA? (so le; univo-core, 27/12/2026, risco apontado pelo Duet na rodada 36)

O save guarda NUMEROS: o do texto (nome, diario) e o do kit. Se a instalacao nova os deslocar, o personagem muda de kit e o diario troca de texto.
Confere: nenhum texto da atual sumiu; os que mudaram sao poucos (conserto de traducao, nao deslocamento); cada numero de kit e o mesmo kit.
Arquivo que falta (item, magia) quem recusa e o trocar_final.py da EET. O mapa do mundo do save e o provar_mapa_no_save.py.
Uso: python3 conferir_save_na_nova.py ATUAL NOVA      saida 0 = certo; 1 = deslocou
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
TETO = 0.02  # um deslocamento muda quase tudo dali em diante; a revisao de textos mudou 0,5%


def textos(b):
    n, o = struct.unpack_from("<II", b, 10)
    out = []
    for i in range(n):
        f, _s, _v, _t, q, t = struct.unpack_from("<H8sIIII", b, 18 + 26 * i)
        out.append(b[o + q:o + q + t] if f & 1 else b"")
    return out


def kits(tabela):
    """{linha: (nome do kit, numero que o save guarda)}"""
    cab, *linhas = [x.split() for x in tabela.splitlines()[2:] if x.split()]
    n = cab.index("KITIDS") - len(cab)  # as linhas tem uma coluna a mais: a do numero da linha
    return {x[0]: (x[1], x[n].lower()) for x in linhas}


def julgar(ta, tn, ka, kn):
    ruim = []
    if len(tn) < len(ta):
        ruim.append(f"a nova tem {len(ta) - len(tn)} textos a menos")
    mudou = sum(a != b for a, b in zip(ta, tn))
    if mudou > TETO * len(ta):
        ruim.append(f"{mudou} de {len(ta)} textos mudaram: os numeros deslocaram")
    ruim += [f"kit {n}: era {k}, virou {kn.get(n)}" for n, k in ka.items() if kn.get(n) != k]
    return mudou, ruim


def main(atual, nova):
    from chave_jogo import K
    ks = [kits(K(j).pega("KITLIST", 0x3F4).decode("latin-1")) for j in (atual, nova)]
    ruins = []
    for lingua in ("dialog", "dialogf"):
        t = [textos((Path(j) / f"lang/pt_BR/{lingua}.tlk").read_bytes()) for j in (atual, nova)]
        mudou, ruim = julgar(*t, *ks)
        print(f"{lingua}: {len(t[0])} textos na atual, {len(t[1])} na nova, {mudou} mudaram no mesmo numero; {len(ks[0])} kits")
        ruins += ruim
    print(*dict.fromkeys(ruins) or ["o save guarda os mesmos numeros: textos e kits no lugar"], sep="\n")
    return int(bool(ruins))


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:3]) if len(sys.argv) == 3 else __doc__)
