# Écran « EMA » E180HV — identité, sources, incertitudes

Note établie le 2026-11-29. Aucune donnée n'est inventée : chaque point
indique sa source, et ce qui n'a pas pu être vérifié est signalé.

## 1. Ce que la machine rapporte (EDID)

Source : décodage EDID du 2026-10-16, journal du dépôt
`system/migrations-2026/2026-10-16-ecran-dell-e176fp-sans-video/preuves/diagnostic-ecran-20261016-143431.log` (lignes 238-254) :

- fabricant : **EMA**
- produit : **0x1102** — la mission indique 0x0211 ; ce sont vraisemblablement
  les deux octets EDID (0x11, 0x02) affichés dans deux ordres différents.
  L'écart n'a pas été tranché ici (pas de relecture de l'EDID brut : les nœuds
  `/sys/class/drm/card*-DP-*/edid` font 0 octet sur la machine au 2026-11-29).
- nom : **E180HV**
- numéro de série : **Q3W0D0018500**
- semaine / année : 47 / 2010
- taille EDID : 44 × 25 cm (la diagonale commerciale annoncée est 18,5″ ≈ 47 cm ;
  l'arrondi EDID est un peu large)
- plages : 56–76 Hz, 31–80 kHz, horloge max 140 MHz

## 2. Marque : eMachines (probable, non confirmé par un registre)

Le modèle **E180HV**, 18,5 pouces, 1366 × 768, est commercialisé sous la marque
**eMachines** (annonces de vente et notices tierces de 2010-2011 ; cf. eBay
« eMachines E180HV 18.5" LCD Monitor », Slickdeals, ManualsLib).

Mais aucun élément officiel ne relie l'identifiant PNP `EMA` à eMachines :

- `/usr/share/hwdata/pnp.ids` (hwdata 0.413, 2 557 entrées) **ne contient pas**
  `EMA` (`rpm -qf` : hwdata-0.413-1.1.noarch) ;
- le registre UEFI `https://uefi.org/PNP_ACPI_Registry` répond **403**
  (protection Cloudflare) depuis cette machine, et n'a pas pu être consulté ;
- les requêtes Internet Archive sur `emachines.com` ont échoué (504 côté IA).

→ **Hypothèse forte : eMachines.** Elle reste non confirmée par une source
constructeur ou un registre d'identifiants. Ne pas la présenter comme un fait.

## 3. Manuel

Aucun manuel officiel téléchargeable n'a été trouvé :

- eMachines n'a plus de support actif (marque historique du groupe Acer) ;
- aucun PDF constructeur n'est indexé pour E180HV ;
- les seules copies existantes sont des reproductions tierces (ManualsLib,
  `https://www.manualslib.com/manual/405812/Emachines-E180hv.html`), **non
  officielles** et non téléchargées ici.

Conséquence : le fichier `e180hv-manual.pdf` attendu par
`scripts/hardware/cartes/plateforme.py` (référence ligne 493) **n'a pas pu être
produit**. C'est un manque assumé, pas un oubli.

## 4. Ce qui reste exploitable sans manuel

- Mode natif 1366 × 768 @ 60 Hz (pixel clock ≈ 85,5 MHz, très en dessous des
  140 MHz de l'EDID).
- Entrées : VGA, et DVI selon la variante (la fiche du dépôt note « VGA/DVI
  selon modèle ») ; le câblage réel de Hauru passe par un adaptateur DP→VGA.
- Aucun réglage logiciel documenté : tout passe par l'OSD du moniteur.
