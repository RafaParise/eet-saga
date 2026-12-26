"""ler_conversa.py - le um .d desmontado pelo WeiDU: {estado: [(condicao, resposta, acao, destino)]} (univo-core, 26/12/2026)"""
import re


def ler(texto):
    texto = re.sub(r"/\*.*?\*/|(?m://[^\n]*$)", "", texto, flags=re.S)
    out = {}
    for m in re.finditer(r"IF\s+(?:WEIGHT\s+#-?\d+\s+)?~([^~]*)~\s+THEN BEGIN (\S+)(.*?)^END", texto, re.S | re.M):
        saidas = []
        for s in re.finditer(r"(?m)^\s+IF ~([^~]*)~ THEN((?:[^~]|~[^~]*~)*?)(?=^\s+IF ~|\Z)", m[3]):
            resto = s[2]
            fala = re.search(r"REPLY #(\d+)", resto)
            acao = re.search(r"DO ~([^~]*)~", resto)
            vai = re.search(r"(GOTO \S+|EXIT|EXTERN\s+~?\w+~?\s+\S+)\s*$", resto.strip())
            saidas.append((" ".join(s[1].split()), int(fala[1]) if fala else None, " ".join(acao[1].split()) if acao else "", vai[1] if vai else ""))
        out[m[2]] = saidas
    return out
