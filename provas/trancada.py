#!/usr/bin/env python3
"""trancada.py - roda o main() de uma prova com a copia do jogo trancada do comeco ao fim.

Serve as provas que gravam no override por conta propria e devolvem no `finally`: sem isto elas gravavam ANTES da tranca da prova_rapida, por cima da prova que estava jogando (29/12, duas vezes, sem erro na tela).
Prova nova: usar postos={arquivo: bytes} no prova_rapida.rodar e nao precisar daqui. O test_trancada.py reprova a que grava por fora sem um dos dois.
Uso, no fim da prova:   import trancada; sys.exit(trancada.rodar(main))
"""
import contextlib
import os
import sys
from pathlib import Path


def rapida():
    """o prova_rapida que a prova ja carregou; se nenhum, o da EET (ou o de EET_FERRAMENTAS)"""
    if "prova_rapida" not in sys.modules:
        sys.path.append(os.environ.get("EET_FERRAMENTAS") or str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
        import prova_rapida  # noqa: F401
    return sys.modules["prova_rapida"]


def copia_de(args):
    """a 1a pasta _prova-* da linha de comando; None = so leitura (--so-comparar) ou sem copia"""
    if "--so-comparar" in args:
        return None
    return next((c for c in (Path(a).resolve() for a in args if not a.startswith("-")) if c.name.startswith("_prova") and c.is_dir()), None)


def rodar(main, *args):
    copia = copia_de(sys.argv[1:])
    if copia is None:
        return main(*args)
    p = rapida()
    de_antes = p.tranca

    @contextlib.contextmanager
    def ja_e_minha(outra, *a, **k):
        """a mesma copia de novo, dentro da prova: pedir a tranca outra vez esperaria por ela mesma para sempre"""
        if Path(outra).resolve() == copia:
            yield
        else:
            with de_antes(outra, *a, **k):
                yield

    with de_antes(copia):
        p.tranca = ja_e_minha
        try:
            return main(*args)
        finally:
            p.tranca = de_antes
