#!/usr/bin/env python3
"""Décode un EDID sans dépendance externe (edid-decode n'est pas installé).

Usage :
    python3 scripts/03-lire-edid.py /sys/class/drm/card1-DP-3/edid
    xrandr --props | ...                  # non pris en charge
    cat /sys/class/drm/card1-DP-2/edid | python3 scripts/03-lire-edid.py -

Affiche le bloc de base (fabricant, produit, série, date, nom, plage de
fréquences, timing détaillé) et, s'il existe, le bloc CTA-861 étendu.
"""

from __future__ import annotations

import struct
import sys


def _mfg(raw: int) -> str:
    return "".join(chr(((raw >> s) & 0x1F) + 64) for s in (10, 5, 0))


def _descriptor(d: bytes) -> tuple[str, str] | None:
    if len(d) < 18 or d[0:3] != b"\x00\x00\x00":
        return None
    tag = d[3]
    texte = d[5:].split(b"\n")[0].decode("ascii", "replace").strip("\x00 ")
    if tag == 0xFC:
        return ("nom", texte)
    if tag == 0xFE:
        return ("texte", texte)
    if tag == 0xFF:
        return ("série", texte)
    if tag == 0xFD:
        return (
            "plage",
            f"vertical {d[5]}–{d[6]} Hz, horizontal {d[7]}–{d[8]} kHz, "
            f"pixel max {d[9] * 10} MHz",
        )
    return None


def _timing(b: bytes, off: int = 54) -> str | None:
    if b[off : off + 2] == b"\x00\x00":
        return None
    pixel = struct.unpack("<H", b[off : off + 2])[0] * 10  # kHz
    hact = b[off + 2] | ((b[off + 4] & 0xF0) << 4)
    hbl = b[off + 3] | ((b[off + 4] & 0x0F) << 8)
    vact = b[off + 5] | ((b[off + 7] & 0xF0) << 4)
    vbl = b[off + 6] | ((b[off + 7] & 0x0F) << 8)
    htot, vtot = hact + hbl, vact + vbl
    if not htot or not vtot:
        return None
    return (
        f"{hact}×{vact} @ {round(pixel * 1000 / (htot * vtot))} Hz "
        f"(pixel clock {pixel / 1000:.3f} MHz, blanking {hbl}×{vbl})"
    )


def decoder(data: bytes) -> list[str]:
    lignes: list[str] = []
    if len(data) < 128 or data[0:8] != b"\x00\xff\xff\xff\xff\xff\xff\x00":
        return ["Ce fichier n'est pas un EDID valide (en-tête absent)."]
    mfg = _mfg(struct.unpack(">H", data[8:10])[0])
    prod = struct.unpack("<H", data[10:12])[0]
    serie = struct.unpack("<I", data[12:16])[0]
    semaine, annee = data[16], 1990 + data[17]
    version, revision = data[18], data[19]
    lignes.append(f"Fabricant       : {mfg}")
    lignes.append(f"Produit         : 0x{prod:04x}")
    lignes.append(f"Numéro de série : {serie} (0x{serie:08x})")
    lignes.append(f"Date            : semaine {semaine}, {annee}")
    lignes.append(f"Version EDID    : {version}.{revision}")
    lignes.append(f"Taille          : {data[21] * 10} × {data[22] * 10} mm")
    lignes.append(f"Gamma           : {(data[23] + 100) / 100:.2f}")

    for off in (54, 72, 90, 108):
        desc = _descriptor(data[off : off + 18])
        if desc:
            lignes.append(f"{desc[0]:<15} : {desc[1]}")

    timing = _timing(data)
    if timing:
        lignes.append(f"Timing préféré  : {timing}")

    # Extensions CTA-861 : nom éventuel, modes courts.
    nb_ext = data[126]
    for i in range(nb_ext):
        base = 128 * (i + 1)
        bloc = data[base : base + 128]
        if len(bloc) < 128:
            break
        if bloc[0] == 0x02:  # CTA-861
            lignes.append(f"Extension CTA   : révision {bloc[1]}, {bloc[2]} octets de données")
            dtd = bloc[3]
            for off in range(4, 4 + dtd, 18):
                t = _timing(bloc, off)
                if t:
                    lignes.append(f"  mode CTA      : {t}")
            # Data blocks : chercher le HDMI VSDB / colorimétrie.
            pos = 4 + dtd
            fin = min(4 + dtd + (bloc[2] or 0), 127)
            while pos < fin:
                entete = bloc[pos]
                if entete == 0:
                    break
                taille = entete & 0x1F
                type_bloc = entete >> 5
                if type_bloc == 3 and taille >= 3:
                    lignes.append("  bloc           : HDMI VSDB présent")
                pos += 1 + taille
        elif bloc[0] == 0x70:
            lignes.append("Extension       : DisplayID")
        elif bloc[0] == 0xF0:
            lignes.append("Extension       : block map")
    return lignes


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    source = sys.argv[1]
    if source == "-":
        data = sys.stdin.buffer.read()
    else:
        data = open(source, "rb").read()
    if not data:
        print("EDID vide : sortie probablement déconnectée.", file=sys.stderr)
        return 1
    print("\n".join(decoder(data)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
