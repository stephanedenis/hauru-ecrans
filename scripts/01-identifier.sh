#!/usr/bin/env bash
# Écrans — Dell S3221QS 4K, Dell E176FP, E180HV
#
# But         : identifier le composant et son état.
# Effets      : aucun (sortie standard uniquement).
# Mode d'emploi : scripts/01-identifier.sh
#
# Ce script est en lecture seule : il n'écrit ni ne modifie rien sur le
# système. Il peut être rejoué hors ligne, sans root, sauf mention
# explicite d'une commande privilégiée.


set -euo pipefail

HOTE="$(hostname)"
echo "=== ${HOTE} — Écrans — Dell S3221QS 4K, Dell E176FP, E180HV ==="
echo "Date : $(date -Is)"
echo "Noyau: $(uname -r)"
echo
echo "--- Sorties et modes ---"
(
  xrandr --query
) 2>&1 || echo "(commande indisponible ou périphérique absent)"
echo
echo "--- Détail d'une sortie ---"
(
  xrandr --props | sed -n '/DP-3 connected/,/^[^ ]/p' | head -40
) 2>&1 || echo "(commande indisponible ou périphérique absent)"
echo
echo "--- EDID bruts ---"
(
  for c in /sys/class/drm/card1-DP-*; do [ -s "$c/edid" ] && echo "$c $(wc -c < $c/edid) octets"; done
) 2>&1 || echo "(commande indisponible ou périphérique absent)"
echo
echo "--- Décodage EDID ---"
(
  python3 scripts/03-lire-edid.py /sys/class/drm/card1-DP-3/edid
) 2>&1 || echo "(commande indisponible ou périphérique absent)"
echo
echo "--- État du lien ---"
(
  for c in /sys/class/drm/card1-DP-*; do echo "$(basename $c) $(cat $c/status) $(cat $c/enabled)"; done
) 2>&1 || echo "(commande indisponible ou périphérique absent)"
echo
echo "--- Erreurs amdgpu ---"
(
  journalctl -k -b 2>/dev/null | grep -iE 'amdgpu|drm|ring.*timeout|flip_done' | tail -30 || true
) 2>&1 || echo "(commande indisponible ou périphérique absent)"
echo
echo "--- Configuration KScreen ---"
(
  ls -l ~/.local/share/kscreen/ 2>/dev/null | tail -10
) 2>&1 || echo "(commande indisponible ou périphérique absent)"
echo
echo "=== fin ==="
