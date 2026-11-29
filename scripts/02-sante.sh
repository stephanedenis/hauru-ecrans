#!/usr/bin/env bash
# Écrans — Dell S3221QS 4K, Dell E176FP, E180HV
#
# But         : contrôler la santé du composant.
# Effets      : aucun (sortie standard uniquement).
# Mode d'emploi : scripts/02-sante.sh
#
# Ce script est en lecture seule : il n'écrit ni ne modifie rien sur le
# système. Il peut être rejoué hors ligne, sans root, sauf mention
# explicite d'une commande privilégiée.


set -euo pipefail

HOTE="$(hostname)"
echo "=== Santé — Écrans — Dell S3221QS 4K, Dell E176FP, E180HV ==="
echo "Date : $(date -Is)"
echo
echo "--- Mode et rafraîchissement ---"
(
  xrandr --current | grep -E ' connected|\*'
) 2>&1 || echo "(mesure indisponible)"
echo
echo "--- Perte de contexte OpenGL ---"
(
  journalctl --user -b 2>/dev/null | grep -c 'Could not delete framebuffer' || true
) 2>&1 || echo "(mesure indisponible)"
echo
echo "--- Flaps récents ---"
(
  journalctl -k -b 2>/dev/null | grep -iE 'DP-[0-9].*(disconnect|connect)|link training' | tail -20 || true
) 2>&1 || echo "(mesure indisponible)"
echo
echo "--- Température GPU ---"
(
  cat /sys/class/drm/card1/device/hwmon/hwmon*/temp1_input 2>/dev/null
) 2>&1 || echo "(mesure indisponible)"
echo
echo "--- Compositeur ---"
(
  qdbus org.kde.KWin /Compositor active 2>/dev/null || true
) 2>&1 || echo "(mesure indisponible)"
echo
echo "=== fin ==="
