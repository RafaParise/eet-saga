"""o arquivo que uma prova poe na copia so existe enquanto ela tem a tranca (29/12: a prova que esperava a vez trocou o item da que rodava)"""
import threading
import time

import pytest

import prova_rapida as p


def test_a_segunda_prova_nao_grava_enquanto_a_primeira_roda(tmp_path, monkeypatch):
    monkeypatch.setattr(p.Path, "home", lambda: tmp_path)
    copia, visto = tmp_path / "_prova-teste", []
    (copia / "override").mkdir(parents=True)
    arq = copia / "override/uvx.itm"

    def roda(*_a, **_k):
        for _ in range(10):
            visto.append((threading.current_thread().name, arq.read_bytes()))
            time.sleep(.02)
    monkeypatch.setattr(p, "_rodar", roda)
    ts = [threading.Thread(name=n, target=p.rodar, args=(copia, tmp_path, {}, {}), kwargs={"postos": {arq: n.encode()}}) for n in "ab"]
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    assert len(visto) == 20 and all(n.encode() == b for n, b in visto) and not arq.exists()


def copia_com_area(tmp_path, monkeypatch):
    monkeypatch.setattr(p.Path, "home", lambda: tmp_path)
    copia = tmp_path / "_prova-teste"
    (copia / "override").mkdir(parents=True)
    (copia / "override/BG5600.ARE").write_bytes(b"da copia")
    return copia, {copia / "override/Bg5600.are": b"da prova", copia / "override/uvx.itm": b"novo"}


def tudo(copia):
    return {x.name: x.read_bytes() for x in (copia / "override").iterdir()}


@pytest.mark.parametrize("cai", [False, True])
def test_o_que_a_copia_tinha_volta_mesmo_com_erro_na_prova(tmp_path, monkeypatch, cai):
    copia, postos = copia_com_area(tmp_path, monkeypatch)

    def roda(*_a, **_k):
        assert tudo(copia) == {"BG5600.ARE": b"da prova", "uvx.itm": b"novo", **{x.name: b for x, b in p.quieto(copia).items()}}  # sem o segundo arquivo de outra caixa: o jogo leria o velho
        if cai:
            raise RuntimeError
    monkeypatch.setattr(p, "_rodar", roda)
    if cai:
        with pytest.raises(RuntimeError):
            p.rodar(copia, tmp_path, {}, {}, postos=postos)
    else:
        p.rodar(copia, tmp_path, {}, {}, postos=postos)
    assert tudo(copia) == {"BG5600.ARE": b"da copia"} and not p.guardada(copia).exists()


def test_quem_pega_a_tranca_depois_de_um_processo_morto_devolve_por_ele(tmp_path, monkeypatch):
    copia, postos = copia_com_area(tmp_path, monkeypatch)
    p.por(copia, postos)  # e o processo morre aqui, sem finally
    with p.tranca(copia):
        assert tudo(copia) == {"BG5600.ARE": b"da copia"}


def test_quem_morreu_guardando_nao_trocou_nada(tmp_path, monkeypatch):
    copia, postos = copia_com_area(tmp_path, monkeypatch)
    p.guardada(copia).mkdir(parents=True)
    (p.guardada(copia) / "0").write_bytes(b"meio")  # sem lista.json: morreu antes da 1a troca
    monkeypatch.setattr(p, "_rodar", lambda *_a, **_k: None)
    p.rodar(copia, tmp_path, {}, {}, postos=postos)
    assert tudo(copia) == {"BG5600.ARE": b"da copia"}


def test_arquivo_fora_da_copia_e_recusado_antes_de_gravar(tmp_path, monkeypatch):
    """29/12: a prova do 2390 passou nome sem pasta, gravou no projeto e a partida rodou sem os alvos"""
    copia = tmp_path / "_prova-x"
    (copia / "override").mkdir(parents=True)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(p, "guardada", lambda c: tmp_path / "guarda")
    for f in ("alvo.cre", tmp_path / "alvo.cre", copia / "../alvo.cre"):
        with pytest.raises(ValueError, match="fora da copia"):
            p.por(copia, {f: b"x"})
    assert not (tmp_path / "alvo.cre").exists() and not (tmp_path / "guarda").exists()
