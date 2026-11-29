# Écrans — Dell S3221QS 4K, Dell E176FP, E180HV

> **En une phrase.** Trois moniteurs pilotés par la Radeon HD 7750 : le Dell S3221QS en 4K sur DP-3, le Dell E176FP en 1280×1024 sur DP-2 et un E180HV en 1366×768 sur DP-5.

**Fiche autonome** : tout ce qui est nécessaire pour identifier, diagnostiquer, remplacer et remettre en service ce composant de **Hauru** sans Internet. Dernière vérification : **2026-11-28** — openSUSE Tumbleweed (snapshot 20260919), noyau `7.2.6-1-default`.

> ⚠️ La liaison DisplayPort de cette machine est **fragile** : un flap d'un seul écran fait réappliquer tout le layout par KScreen et peut faire perdre à KWin son contexte OpenGL (bureau figé). Voir `2026-10-31-radeon-blocage-gpu-recidive/`.
>
> ⚠️ Ne pas utiliser `Ctrl+Alt+Backspace` : `terminate:ctrl_alt_bksp` est actif dans la configuration X et tue le serveur.

## 1. Identité

| Champ | Valeur |
|---|---|
| **Carte graphique** | AMD Radeon HD 7750 (Cape Verde PRO), `a1:00.0`, pilote `amdgpu` |
| **Sortie primaire** | **DP-3** — Dell S3221QS, 3840×2160, EDID 697×392 mm, série `8P5W6N3` |
| **Sortie 2** | **DP-2** — Dell E176FP, 1280×1024, EDID 338×270 mm, série `6418061644AS` |
| **Sortie 3** | **DP-5** — E180HV (marque probable eMachines, non confirmée), 1366×768, EDID 409×230 mm, série `Q3W0D0018500` |
| **Sorties libres** | DP-1, DP-4, DP-6 (`disconnected`) |
| **Bureau** | 5206×2160 logiques (DP-3 à 0,0 ; DP-2 et DP-5 empilés à droite) |
| **Carte X** | `card1` pour la Radeon ; `card0` et `card2` = Quadro sans écran |

## 2. Rôle et emplacement dans la machine

Les écrans sont branchés **uniquement sur la Radeon**, pas sur les Quadro : `AutoAddGPU off` dans Xorg et aucun module X `nvidia`. Les deux Quadro restent dédiées au calcul CUDA.

Cette séparation est volontaire : elle évite que le pilote NVIDIA preine le dessus sur l'affichage et laisse les GPU libres pour Drave. Conséquence : toute panne d'affichage se diagnostique sur `card1` et `amdgpu`, jamais sur `nvidia`.

### Emplacement

Les trois moniteurs sont sur le bureau, à droite de la tour. Le S3221QS est le grand écran paysage (4K), l'E176FP le 17″ carré à droite, l'E180HV le petit 18,5″ en dessous. Les câbles DisplayPort partent de la Radeon ; l'E176FP passe par un **adaptateur DP→VGA** (propriété DRM `subconnector: VGA`).

| Sortie | Écran | Mode | Câble |
|---|---|---|---|
| DP-3 | Dell S3221QS | 3840×2160 @ 60 | DisplayPort direct |
| DP-2 | Dell E176FP | 1280×1024 @ 60 | DP→VGA actif (seule entrée du moniteur) |
| DP-5 | E180HV | 1366×768 @ 60 | DP→VGA ou DP→DVI (à confirmer) |

## 3. Caractéristiques techniques

| Caractéristique | Valeur |
|---|---|
| **Dell S3221QS** | 31,5″ VA incurvé, 3840×2160, 60 Hz, FreeSync, 2× HDMI 2.0 + 1× DP 1.2 |
| **Dell E176FP** | 17″ TN, 1280×1024 (5:4), 60 Hz, **VGA seul** (pas de DVI sur ce modèle), rétroéclairage CCFL |
| **E180HV** | 18,5″ TN, 1366×768 (16:9), 60 Hz, entrée VGA (modèle eMachines probable) |
| **Radeon HD 7750** | 2× mini-DP, 1× HDMI, 1× DVI sur ce modèle HIS ; 3 sorties actives ici |
| **Adaptateur DP→VGA** | actif, identifié `subconnector: VGA` sur DP-2 |
| **Configuration X** | `modesetting`/`amdgpu`, `SWcursor on`, `amdgpu.dc=-1` |
| **Densité** | S3221QS : 140 ppi ; E176FP : 96 ppi ; E180HV : 85 ppi |

## 4. Pilotes, firmware et configuration

| Élément | Valeur |
|---|---|
| **Noyau** | `amdgpu` (KMS), firmware `amdgpu/cape_verde_*.bin` |
| **Xorg** | `modesetting` + `amdgpu`, pas de `radeon` |
| **Compositeur** | KWin X11, backend OpenGL (`gl2`) |
| **Configuration** | `/etc/X11/xorg.conf.d/20-bureau-amd.conf`, KScreen dans `~/.local/share/kscreen/` |
| **Outils** | `xrandr`, `kscreen-doctor`, `edid-decode` (**absent**), `ddcutil` (**à vérifier**) |

Extrait de `/etc/X11/xorg.conf.d/20-bureau-amd.conf` :

```text
Section "Device"
    Identifier "Radeon"
    Driver "amdgpu"
    Option "SWcursor" "on"
EndSection
```

Le paramètre noyau `amdgpu.dc` vaut `-1` (valeur par défaut) : ne pas le forcer sans mesure. `vblank_mode=0` est encore exporté dans `~/.config/plasma-workspace/env/50-clients-qt-sans-opengl.sh`.

## 5. Diagnostic

`edid-decode` n'est pas installé. Le script `scripts/03-lire-edid.py` de ce dépôt décode les blocs EDID sans dépendance. Les commandes `xrandr` ont besoin de `DISPLAY` et `XAUTHORITY` ; le script les retrouve depuis le processus `plasmashell`.

Le script [`scripts/01-identifier.sh`](scripts/01-identifier.sh) rejoue l'identification ; [`scripts/02-sante.sh`](scripts/02-sante.sh) contrôle la santé. Les deux sont en **lecture seule**.

**Sorties et modes**

```bash
xrandr --query
```

**Détail d'une sortie**

```bash
xrandr --props | sed -n '/DP-3 connected/,/^[^ ]/p' | head -40
```

**EDID bruts**

```bash
for c in /sys/class/drm/card1-DP-*; do [ -s "$c/edid" ] && echo "$c $(wc -c < $c/edid) octets"; done
```

**Décodage EDID**

```bash
python3 scripts/03-lire-edid.py /sys/class/drm/card1-DP-3/edid
```

**État du lien**

```bash
for c in /sys/class/drm/card1-DP-*; do echo "$(basename $c) $(cat $c/status) $(cat $c/enabled)"; done
```

**Erreurs amdgpu**

```bash
journalctl -k -b 2>/dev/null | grep -iE 'amdgpu|drm|ring.*timeout|flip_done' | tail -30 || true
```

**Configuration KScreen**

```bash
ls -l ~/.local/share/kscreen/ 2>/dev/null | tail -10
```

## 6. Pannes connues et remèdes

**Flap DP-4 (31/10/2026)** — 13 connexions/déconnexions en 17 s, 8 réapplications du layout, 29 pertes de contexte KWin. Le câble/connecteur DP-4 est le premier suspect ; la sortie est aujourd'hui inutilisée.

**E176FP sans vidéo (16/10/2026)** — la synchro et le DDC passaient, mais l'écran restait sur un motif cyan. Suspect : adaptateur DP→VGA. Depuis le recâblage du 28/10, l'écran est sur DP-2 et affiche ; le défaut n'est pas formellement clos.

**4K absent (13/10/2026)** — X ne proposait que 1920×2160 sur DP-3 ; après recâblage, le 4K est négocié. Ce n'était pas `amdgpu.dc`.

**Bureau figé / OpenGL perdu** — `Could not delete framebuffer because no context is current` dans le journal utilisateur, précédé de `Failed to set CTM property: -13`. Remède : `systemctl --user restart plasma-kwin_x11.service` (SIGKILL si bloqué). Les applications X survivent.

**Pose de mode lente** — sur l'E176FP, `xrandr --mode 1280x1024` peut bloquer plusieurs dizaines de secondes sans geler X. Vérifier avec `xrandr --query` depuis un autre shell avant de conclure.

**Écran qui clignote** — un flap d'une seule sortie déclenche KScreen sur tout le layout ; ce n'est pas un problème de carte graphique.

## 7. Remplacer ou remettre en service

1. Éteindre l'écran et la machine avant de débrancher un DisplayPort : le +5 V du connecteur n'aime pas les arcs.
2. Pour tester un câble : brancher l'écran fautif seul sur DP-3 avec un câble neuf, puis `xrandr --query` ; si le mode natif apparaît, le câble était en cause.
3. Pour l'E176FP : tester un adaptateur DP→VGA actif de qualité (le passif ne suffit pas), puis un câble VGA neuf ; vérifier `xrandr --props` et la propriété `subconnector`.
4. Après rebranchement : `kscreen-doctor -o` pour vérifier que KScreen a bien enregistré les positions, puis redémarrer KWin si le bureau reste figé.
5. Ne pas modifier `/etc/X11/xorg.conf.d/20-bureau-amd.conf` sans sauvegarde : c'est la seule configuration qui empêche X de charger `nvidia`.

## 8. Références hors-ligne

Les fichiers listés ci-dessous sont versionnés dans [`references/`](references/). Les URL et empreintes sont dans [`references/SOURCES.md`](references/SOURCES.md).

| Référence | Usage | Fichier local |
|---|---|---|
| Guide utilisateur Dell S3221QS | branchements, OSD, spécifications | `dell-s3221qs-user-guide.pdf` |
| Guide utilisateur Dell E176FP (archive HTML) | branchements, modes, dépannage | `dell-e176fp-user-guide-archive/index.htm` |
| Identité de l'E180HV (EDID, marque) | identification, modes | `ema-e180hv-identite.md` |
| Spécifications AMD Radeon HD 7750 | sorties, résolutions, consommation | `amd-radeon-hd-7750-specs.pdf` |

## 9. Journal des interventions

## 2026-11-28 — création de la fiche

- Trois sorties actives relevées : DP-3 (S3221QS 4K), DP-2 (E176FP), DP-5 (E180HV).
- DP-4 est déconnecté depuis le flap du 31/10 ; DP-1 et DP-6 libres.
- Aucune erreur `amdgpu` au démarrage courant (à confirmer par `journalctl -k`).


---

## 10. Naviguer dans le corpus

| Document | Contenu |
|---|---|
| [`equipment-hauru/hardware/README.md`](https://github.com/stephanedenis/equipment-hauru/blob/main/hardware/README.md) | index des cartes, topologie et schéma de bus |
| [`equipment-hauru/docs/AUTONOMIE-HORS-LIGNE.md`](https://github.com/stephanedenis/equipment-hauru/blob/main/docs/AUTONOMIE-HORS-LIGNE.md) | fonctionnement prolongé sans Internet, sauvegardes, vérifications |
| [`equipment-hauru/AGENTS.md`](https://github.com/stephanedenis/equipment-hauru/blob/main/AGENTS.md) | état de la machine et pièges connus |

> **Cette fiche est autonome.** Les manuels constructeur sont dans
> [`references/`](references/) avec leurs empreintes SHA-256 : si un lien
> externe meurt, la copie locale reste la source de vérité.

*Fiche générée le 2026-11-28 — toute modification manuelle doit être reportée dans
le générateur `scripts/hardware/cartes/` du dépôt parent.*
