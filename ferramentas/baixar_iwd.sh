#!/bin/bash
# baixar_iwd.sh - baixa os 4 mods do Icewind Dale (commit fixo do GitHub) para downloads/; NAO instala nada.
# "Sim" do Rafael em 23/12/2026: ele comprou o IWD:EE (Steam) e o IWD2 (GOG). Os zips trazem arte dos jogos: nunca vao a git, Duet nem IA externa.
# Uso: ferramentas/baixar_iwd.sh [--aplicar]   (sem opcao so mostra; repetir nao baixa o que ja foi conferido)
# Resultado: downloads/IWD-SHA256.txt (SHA nosso, do primeiro download). Desfazer: apagar os 4 zips e esse arquivo.
set -u
D="$(cd "$(dirname "$0")/.." && pwd)/downloads"; S="$D/IWD-SHA256.txt"; erros=0
while read -r nome repo commit; do
  z="$nome-${commit:0:7}.zip"
  if [ -f "$D/$z" ] && grep -q "  $z\$" "$S" 2>/dev/null && (cd "$D" && grep "  $z\$" "$S" | sha256sum -c --quiet); then echo "ok     $z"; continue; fi
  if [ "${1:-}" != --aplicar ]; then echo "falta  $z"; continue; fi
  echo "baixando $z"
  if curl -fsSL -A preparar-eet --retry 5 --retry-all-errors --connect-timeout 30 --speed-limit 1000 --speed-time 120 -o "$D/$z.part" "https://codeload.github.com/$repo/zip/$commit" \
     && python3 -I -c 'import sys,zipfile; sys.exit(zipfile.ZipFile(sys.argv[1]).testzip() is not None)' "$D/$z.part"; then
    mv "$D/$z.part" "$D/$z"; [ -f "$S" ] && sed -i "/  $z\$/d" "$S"; (cd "$D" && sha256sum "$z") >> "$S"; echo "conferido $z"
  else echo "ERRO   $z"; erros=1; fi
done <<L
IWD1_EET The-Gate-Project/IWD1_EET 58d69b283f26f174da85c2f06a21cdb143362ead
IWD2_EET The-Gate-Project/IWD2_EET e3edc8be2b80f721e77daa70e302dd3053bcb99a
IWD_EET_End The-Gate-Project/IWD_EET_End ae5728f9c1da5705468ef81452fd477af96750da
IWD_EET_Integration subtledoctor/IWD_EET_Integration a024b02817c2731ac381db72a5ea5c694fb99a07
L
[ $erros = 0 ] && echo FIM || echo "FIM COM ERRO"; exit $erros
