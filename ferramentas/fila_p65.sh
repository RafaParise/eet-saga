#!/bin/bash
# fila_p65.sh COPIA - as duas provas do componente 760 (poder de kit com duas classes), uma depois da outra, na mesma copia. Saida em ~/.cache/eet-p65.out e eet-semkit.out
cd "$(dirname "$0")/.." || exit 2
export COPIA=${1:?copia _prova-*}
SAIDA=~/.cache/eet-p65 bash ferramentas/provas_dupla.sh unidas --sem-depuracao > ~/.cache/eet-p65.out 2>&1; echo "saida $?" >> ~/.cache/eet-p65.out
python3 ferramentas/contar_poderes.py ~/.cache/eet-p65 >> ~/.cache/eet-p65.out 2>&1
bash ferramentas/lancar_prova.sh --dentro semkit provar_dupla.py "$COPIA" --sem-kit
