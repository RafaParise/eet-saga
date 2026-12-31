"""gemeas.py - as copias do Norte que o 1970 poe a venda (uvj*) e o item de onde cada uma saiu, lido da tabela do proprio componente.

A copia e o mesmo item, com o motivo de estar a venda no texto: o que foi decidido para o original vale para ela. Os conferidores (nomes, texto, cor, unicos) usam isto (28/12)."""
import json
import re
from pathlib import Path

TPH = Path(__file__).resolve().parent.parent / "mods/univo_eet/lib/itens_do_norte.tph"
DE = {c: o.lower() for c, o in re.findall(r"~(uvj\d+) ([^~\s]+)~", TPH.read_text(encoding="utf-8"))}

# a irma de duas maos de cada bastarda (componente 2100): a mesma arma, com o mesmo nome, segurada de outro jeito (29/12)
IRMA = {i.lower(): b.lower() for b, i in json.loads((Path(__file__).resolve().parent / "bastarda2m.json").read_text(encoding="utf-8")).items()}
EMPUNHA = {x.upper().encode() for par in IRMA.items() for x in par}  # quem aparece na habilidade de trocar de empunhadura


def original(item):
    """o item de onde a copia saiu, ou ele mesmo; da irma de duas maos, a bastarda (e, se ela for copia, o de onde veio)"""
    item = IRMA.get(item.lower(), item)
    return DE.get(item.lower(), item)


def com_copias(item):
    """[o item, as copias dele]: remendo escrito por nome vale para todas. No jogo em que o componente entra antes do 1970 elas ainda nao existem, e nascem ja certas (31/12: na leva 18 o univo_aparencia entrou por ultimo e cinco copias ficaram com a tinta velha)"""
    return [item, *sorted(c.upper() for c, o in DE.items() if o == item.lower())]
