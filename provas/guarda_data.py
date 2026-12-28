"""guarda_data.py - troca um arquivo da copia durante a prova e devolve os bytes E a data. A digital do provar_final.sh compara caminho, tamanho e data:
devolver so o conteudo vencia as provas que ja tinham passado (EET, 28/12/2026).
    original = le(arquivo)      ... a prova troca o arquivo ...      devolve(arquivo, original)
"""
import os

_datas = {}


def le(arquivo):
    """os bytes do arquivo, com a data guardada para o devolve"""
    b = arquivo.read_bytes()
    _datas[arquivo.absolute()] = b, arquivo.stat().st_mtime_ns
    return b


def devolve(arquivo, original):
    """grava os bytes lidos pelo le() e repoe a data deles"""
    b, data = _datas[arquivo.absolute()]
    if b != original:
        raise ValueError(f"{arquivo}: nao e o conteudo que o le() guardou")
    arquivo.write_bytes(original)
    os.utime(arquivo, ns=(data, data))
