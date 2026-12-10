#!/usr/bin/env python3
"""Média de secours « coup fatal 50/50 » — plan B, §6 de docs/presentation_orale.md.

Rejoue les 15 derniers coups de la partie archivée
``games/game-1796904760989-30x16.jsonl`` (classic · expert · seed 6 · 331 coups,
perdue au coup #330 sur un guess p=0.500) et produit :

- ``frames/frame_001.png`` … ``frame_015.png`` : une image par coup (vue
  *après* le coup, heatmap des probabilités comme l'onglet Replay, mines
  visibles sur la dernière frame) — entrée pour ffmpeg le jour J ;
- ``coup-fatal.svg`` : la même séquence en SVG animé (SMIL, 20 s, boucle),
  lisible dans n'importe quel navigateur sans ffmpeg.

Le rendu est calqué sur ``web/app.js`` + ``web/style.css`` (palette, heatmap
W08, mines « B » exposées au dernier coup, ligne de justification W07).

Usage :
    python3 docs/media/generer_coup_fatal.py             # PNG (Pillow) + SVG
    python3 docs/media/generer_coup_fatal.py --sans-png  # SVG seul (stdlib)
"""

from __future__ import annotations

import argparse
import colorsys
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "src"))

from demineur.solvers.classic import analyze  # noqa: E402
from demineur.view import view_from_json  # noqa: E402

# --- palette web/style.css -------------------------------------------------
FOND = "#14161c"
BORD = "#2c313d"
TEXTE = "#e8e6e3"
ACCENT = "#7aa2f7"
CACHEE = "#3a4050"
REVELEE = "#262b36"
DRAPEAU = "#b4782f"
MINE = "#f7768e"
NUM_COULEURS = {1: "#7aa2f7", 2: "#9ece6a", 3: "#f7768e", 4: "#bb9af7",
                5: "#e0af68", 6: "#7dcfff", 7: "#ff9e64", 8: "#a9b1d6"}

# --- gabarit (case 48 px = mode démo du site, --echelle 1.6) ----------------
CELL = 48
MARGE = 24
ENTETE_H = 96
GRILLE_Y = MARGE + ENTETE_H + 10
PIED_Y = GRILLE_Y + 16 * CELL + 14
PIED_H = 110
LARGEUR = 2 * MARGE + 30 * CELL          # 1488
HAUTEUR = PIED_Y + PIED_H + MARGE        # 1046
DUREE_COUP = 20.0                        # 20 s pour N frames → clé SMIL/ffmpeg


def hsl_heat(p: float) -> str:
    """Couleur de heatmap W08 (web/app.js heatColor) : vert → rouge sur [0, 0.5]."""
    t = min(max(p, 0.0), 0.5) / 0.5
    r, g, b = colorsys.hls_to_rgb(120 * (1 - t) / 360, 0.45, 0.75)
    return "#{:02x}{:02x}{:02x}".format(round(r * 255), round(g * 255), round(b * 255))


def heat_texte(p: float) -> str:
    """Texte de heatmap W08 (web/app.js heatText)."""
    return "" if p < 0.005 else str(round(p * 100)) + "%"


def charger_partie(chemin: str):
    with open(chemin, encoding="utf-8") as f:
        lignes = [json.loads(l) for l in f.read().splitlines() if l.strip()]
    header = lignes[0]
    events = [d for d in lignes[1:] if d.get("kind") == "event"]
    result = next((d for d in lignes[1:] if d.get("kind") == "result"), None)
    return header, events, result


def spec_cellule(cell: dict, p, ring: bool):
    """Spécification de rendu d'une case : (fond, texte, couleur_texte, anneau)."""
    etat = cell["state"]
    if etat == "flagged":
        return (DRAPEAU, "F", FOND, ring)
    if etat == "revealed":
        n = cell.get("adjacent_mines") or 0
        return (REVELEE, "" if n == 0 else str(n), NUM_COULEURS.get(n, TEXTE), ring)
    if p is not None:
        return (hsl_heat(p), heat_texte(p), FOND, ring)
    return (CACHEE, "", TEXTE, ring)


def construire_frames(header: dict, events: list, result: dict, nb: int) -> list:
    """Une frame par coup : vue après coup + analyse de la vue avant (W08).

    Sur la frame fatale (dernier coup d'une partie terminée), les mines sont
    « cuites » dans les cellules, comme ``gridHtml(view, mines)`` côté site.
    """
    choix = events[-nb:]
    frames = []
    for event in choix:
        a = event["action"]
        jouee = (a["x"], a["y"]) if a.get("x") is not None else None
        fatal = event is choix[-1]
        analyse = analyze(view_from_json(event["view_before"]))
        probas = analyse.probabilities
        cells = {}
        for y, ligne in enumerate(event["view_after"]["grid"]):
            for x, cell in enumerate(ligne):
                cells[(x, y)] = spec_cellule(cell, probas.get((x, y)), jouee == (x, y))
        if fatal and result:
            for mx, my in result["mines"]:
                cells[(mx, my)] = (MINE, "B", FOND, jouee == (mx, my))
        frames.append({
            "move": event["move"],
            "ligne1": (f"{header['solver']} · {header['difficulty']} · "
                       f"{header['width']}×{header['height']} · {header['mines']} mines · "
                       f"seed {header['seed']}"),
            "compteur": f"coup {event['move'] + 1} / {len(events)}",
            "justif": (f"#{event['move']} {a['kind']} ({a['x']},{a['y']})"
                       f" — {event['justification']} [{event['result']}]"),
            "cells": cells,
            "fatal": fatal,
        })
    return frames


def diff_frames(frames: list) -> list:
    """Cellules dont le rendu change entre deux frames consécutives."""
    patches = []
    for avant, apres in zip(frames, frames[1:]):
        patches.append({pos: spec for pos, spec in apres["cells"].items()
                        if avant["cells"].get(pos) != spec})
    return patches


# ============================ rendu PNG (Pillow) ============================

# Polices système couvrant « → é û · — × » (Helvetica.ttc n'a pas U+2192).
POLICES = (
    ("/System/Library/Fonts/Supplemental/Arial.ttf",
     "/System/Library/Fonts/Supplemental/Arial Bold.ttf"),
    ("/System/Library/Fonts/Helvetica.ttc", None),  # graisse = index 0/1
)


def _font(taille: int, gras: bool = False):
    from PIL import ImageFont
    for regular, gras_path in POLICES:
        try:
            if gras_path is not None:
                return ImageFont.truetype(gras_path if gras else regular, taille)
            return ImageFont.truetype(regular, taille, index=1 if gras else 0)
        except OSError:
            continue
    return ImageFont.load_default(taille)


def rendre_png(frame: dict, chemin: str) -> None:
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (LARGEUR, HAUTEUR), FOND)
    d = ImageDraw.Draw(img)
    f_titre, f_compteur = _font(30, True), _font(30)
    f_justif, f_case, f_heat = _font(28), _font(26, True), _font(20, True)
    f_legende, f_caption, f_second = _font(22), _font(46, True), _font(24)

    d.text((MARGE, MARGE), frame["ligne1"], font=f_titre, fill=TEXTE)
    d.text((LARGEUR - MARGE, MARGE), frame["compteur"], font=f_compteur,
           fill=TEXTE, anchor="ra")
    d.text((MARGE, MARGE + 44), frame["justif"], font=f_justif, fill=ACCENT)

    for (x, y), (fond, texte, coul, ring) in frame["cells"].items():
        px, py = MARGE + x * CELL, GRILLE_Y + y * CELL
        d.rectangle([px, py, px + CELL, py + CELL], fill=fond, outline=BORD)
        if texte:
            d.text((px + CELL / 2, py + CELL / 2), texte,
                   font=f_heat if coul == FOND and texte.endswith("%") else f_case,
                   fill=coul, anchor="mm")
        if ring:
            d.rounded_rectangle([px + 3, py + 3, px + CELL - 3, py + CELL - 3],
                                radius=6, outline=TEXTE if frame["fatal"] else ACCENT,
                                width=5)

    d.text((MARGE, PIED_Y + 8), "heatmap : probabilité de mine — vert (sûr) → rouge (mortel)",
           font=f_legende, fill=TEXTE)
    if frame["fatal"]:
        d.text((LARGEUR / 2, PIED_Y + 46), f"coup #{frame['move']} — p = 0,500",
               font=f_caption, fill=MINE, anchor="mm")
        d.text((LARGEUR / 2, PIED_Y + 90),
               "deux cases à 50 %, aucune information pour trancher — partie perdue",
               font=f_second, fill=TEXTE, anchor="mm")
    img.save(chemin)


# ============================ rendu SVG animé ===============================

def _echap(t: str) -> str:
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _svg_case(x: int, y: int, spec, anneau: str, indent: str) -> str:
    fond, texte, coul, ring = spec
    px, py = MARGE + x * CELL, GRILLE_Y + y * CELL
    lignes = [f'{indent}<rect x="{px}" y="{py}" width="{CELL}" height="{CELL}" '
              f'rx="3" fill="{fond}" stroke="{BORD}" stroke-width="1"/>']
    if texte:
        taille = 20 if texte.endswith("%") else 26
        lignes.append(f'{indent}<text x="{px + CELL / 2}" y="{py + CELL / 2}" '
                      f'text-anchor="middle" dominant-baseline="central" '
                      f'font-size="{taille}" font-weight="bold" fill="{coul}">'
                      f'{_echap(texte)}</text>')
    if ring:
        lignes.append(f'{indent}<rect x="{px + 5.5}" y="{py + 5.5}" '
                      f'width="{CELL - 11}" height="{CELL - 11}" rx="6" fill="none" '
                      f'stroke="{anneau}" stroke-width="5"/>')
    return "\n".join(lignes)


def _svg_titre(frame: dict) -> str:
    return f'<text x="{MARGE}" y="{MARGE + 22}" font-size="30" font-weight="bold" ' \
           f'fill="{TEXTE}">{_echap(frame["ligne1"])}</text>'


def _svg_compteur(frame: dict) -> str:
    return f'<text x="{LARGEUR - MARGE}" y="{MARGE + 22}" text-anchor="end" ' \
           f'font-size="30" fill="{TEXTE}">{_echap(frame["compteur"])}</text>'


def _svg_justif(frame: dict) -> str:
    return f'<text x="{MARGE}" y="{MARGE + 66}" font-size="28" fill="{ACCENT}">' \
           f'{_echap(frame["justif"])}</text>'


def rendre_svg(frames: list, patches: list, chemin: str) -> None:
    n = len(frames)
    morceaux = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {LARGEUR} {HAUTEUR}" '
        f'font-family="Arial, Helvetica, sans-serif">',
        f'  <title>Coup fatal 50/50 — classic · expert · seed 6 · coup #330 (p = 0,500)</title>',
        f'  <rect width="{LARGEUR}" height="{HAUTEUR}" fill="{FOND}"/>',
        "  <g>",
        "    " + _svg_titre(frames[0]),
        "    " + _svg_compteur(frames[0]),
        "    " + _svg_justif(frames[0]),
    ]
    # frame de base : coup #316 complet (les patches suivants s'accumulent dessus)
    for (x, y), spec in frames[0]["cells"].items():
        morceaux.append(_svg_case(x, y, spec, ACCENT, "    "))
    morceaux.append(f'    <text x="{MARGE}" y="{PIED_Y + 24}" font-size="22" fill="{TEXTE}">'
                    f'heatmap : probabilité de mine — vert (sûr) → rouge (mortel)</text>')
    morceaux.append("  </g>")
    # un patch par coup suivant, cumulatif : la fenêtre k reste affichée jusqu'à la fin
    for k, (frame, patch) in enumerate(zip(frames[1:], patches), start=1):
        t0 = k / n
        anneau = TEXTE if frame["fatal"] else ACCENT
        morceaux.append('  <g opacity="0">')
        morceaux.append(
            f'    <animate attributeName="opacity" calcMode="discrete" '
            f'dur="{DUREE_COUP:g}s" repeatCount="indefinite" '
            f'values="0;1;1" keyTimes="0;{t0:.8g};1"/>')
        # couvre compteur (droite) + ligne de justification, puis les redessine
        morceaux.append(f'    <rect x="{LARGEUR // 2}" y="{MARGE}" width="{LARGEUR // 2}" '
                        f'height="36" fill="{FOND}"/>')
        morceaux.append("    " + _svg_compteur(frame))
        morceaux.append(f'    <rect x="0" y="{MARGE + 40}" width="{LARGEUR}" '
                        f'height="40" fill="{FOND}"/>')
        morceaux.append("    " + _svg_justif(frame))
        for (x, y), spec in patch.items():
            morceaux.append(_svg_case(x, y, spec, anneau, "    "))
        if frame["fatal"]:
            morceaux.append(f'    <rect x="0" y="{PIED_Y}" width="{LARGEUR}" '
                            f'height="{PIED_H}" fill="{FOND}"/>')
            morceaux.append(f'    <text x="{MARGE}" y="{PIED_Y + 24}" font-size="22" '
                            f'fill="{TEXTE}">heatmap : probabilité de mine — vert (sûr) '
                            f'→ rouge (mortel)</text>')
            morceaux.append(f'    <text x="{LARGEUR / 2}" y="{PIED_Y + 60}" '
                            f'text-anchor="middle" font-size="46" font-weight="bold" '
                            f'fill="{MINE}">coup #{frame["move"]} — p = 0,500</text>')
            morceaux.append(f'    <text x="{LARGEUR / 2}" y="{PIED_Y + 96}" '
                            f'text-anchor="middle" font-size="24" fill="{TEXTE}">'
                            f'deux cases à 50 %, aucune information pour trancher — '
                            f'partie perdue</text>')
        morceaux.append("  </g>")
    morceaux.append("</svg>")
    with open(chemin, "w", encoding="utf-8") as f:
        f.write("\n".join(morceaux) + "\n")


# ============================================================================

def main(argv=None) -> int:
    global DUREE_COUP
    parser = argparse.ArgumentParser(
        prog="generer_coup_fatal",
        description="Média de secours du coup fatal 50/50 (plan B, §6 présentation)")
    parser.add_argument("--jsonl", default=os.path.join(
        ROOT, "games", "game-1796904760989-30x16.jsonl"))
    parser.add_argument("--sortie", default=os.path.dirname(os.path.abspath(__file__)))
    parser.add_argument("--nb-coups", type=int, default=15)
    parser.add_argument("--duree", type=float, default=DUREE_COUP,
                        help="durée totale visée en secondes (défaut : 20)")
    parser.add_argument("--sans-png", action="store_true",
                        help="ne générer que le SVG animé (aucune dépendance)")
    args = parser.parse_args(argv)

    header, events, result = charger_partie(args.jsonl)
    assert (header["width"], header["height"]) == (30, 16), "grille attendue : 30x16"
    assert events[-1]["justification"] == "R07: guess p=0.500 → (27, 1)", \
        "dernier coup attendu : guess p=0.500"
    print(f"partie : {header['solver']} · {header['difficulty']} · seed {header['seed']} · "
          f"{header['width']}x{header['height']} · {header['mines']} mines · "
          f"{len(events)} coups · résultat {result['state']}")

    DUREE_COUP = args.duree
    frames = construire_frames(header, events, result, args.nb_coups)
    patches = diff_frames(frames)
    fatal = frames[-1]
    print(f"frames : coups #{frames[0]['move']} → #{fatal['move']} "
          f"({len(frames)} × {args.duree / len(frames):.2f} s)")

    os.makedirs(os.path.join(args.sortie, "frames"), exist_ok=True)
    if not args.sans_png:
        try:
            for i, frame in enumerate(frames, start=1):
                rendre_png(frame, os.path.join(args.sortie, "frames", f"frame_{i:03d}.png"))
            print(f"PNG : frames/frame_001.png … frame_{len(frames):03d}.png (Pillow)")
        except ImportError:
            print("Pillow absent — PNG ignorés (pip install pillow, ou --sans-png)")
    svg_path = os.path.join(args.sortie, "coup-fatal.svg")
    rendre_svg(frames, patches, svg_path)
    print(f"SVG animé : coup-fatal.svg ({DUREE_COUP:g} s, boucle)")

    framerate = len(frames) / args.duree
    print(f"\nffmpeg le jour J (depuis docs/media/) :\n"
          f"  ffmpeg -y -framerate {framerate:.4g} -start_number 1 -i frames/frame_%03d.png "
          f"-vf \"fps=30,format=yuv420p,fade=t=in:st=0:d=0.5,"
          f"fade=t=out:st={args.duree - 1.5:.2f}:d=1.5\" "
          f"-c:v libx264 -crf 18 -movflags +faststart coup-fatal.mp4")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
