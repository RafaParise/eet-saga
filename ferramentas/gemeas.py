"""gemeas.py - as copias do Norte que o 1970 poe a venda (uvj*) e o item de onde cada uma saiu, lido da tabela do proprio componente.

A copia e o mesmo item, com o motivo de estar a venda no texto: o que foi decidido para o original vale para ela. Os conferidores (nomes, texto, cor, unicos) usam isto (28/12)."""
import re
from pathlib import Path

TPH = Path(__file__).resolve().parent.parent / "mods/univo_eet/lib/itens_do_norte.tph"
DE = {c: o.lower() for c, o in re.findall(r"~(uvj\d+) ([^~\s]+)~", TPH.read_text(encoding="utf-8"))}


def original(item):
    """o item de onde a copia saiu, ou ele mesmo"""
    return DE.get(item.lower(), item)
