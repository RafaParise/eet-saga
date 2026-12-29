#!/bin/bash
# liberar_balance.sh - o Rafael roda UMA vez: sudo bash ferramentas/liberar_balance.sh     (desfazer: sudo bash ferramentas/liberar_balance.sh --desfazer)
# Deixa o usuario dele rodar sem senha SO estes comandos do btrfs, que juntam blocos meio vazios de /var/home e devolvem o espaco ao sistema (nenhum arquivo e apagado). Nada mais ganha root.
set -eu
R=/etc/sudoers.d/eet-balance
[ "$(id -u)" = 0 ] || { echo "rode com sudo"; exit 2; }
if [ "${1:-}" = --desfazer ]; then rm -f "$R"; echo "regra tirada"; exit 0; fi
Q=${SUDO_USER:?rode com sudo, a partir do seu usuario}; B=$(readlink -f "$(command -v btrfs)"); P=$(command -v btrfs)
T=$(mktemp); trap 'rm -f "$T"' EXIT
for b in $(printf '%s\n' "$B" "$P" | sort -u); do
  for a in "balance start -dusage=30 /var/home" "balance start -musage=30 /var/home" "balance status /var/home" "balance cancel /var/home"; do echo "$Q ALL=(root) NOPASSWD: $b $a"; done
done | sed 's/=30/\\=30/' > "$T"
visudo -cf "$T" > /dev/null || { echo "regra mal escrita: nada foi instalado"; exit 1; }
install -m 0440 -o root -g root "$T" "$R"
echo "pronto: $R"
