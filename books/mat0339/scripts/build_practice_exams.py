#!/usr/bin/env python3
"""Produire localement les épreuves d'entraînement alignées sur le manuel actuel."""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

import build_exams as base

EDITION = "2026-12-23"
ORIGINAL = base.ROOT / "exams" / base.EDITION
SUBJECTS_DIR = "01-sujets-entrainement"
TEACHER_DIR = "02-corriges-enseignants"
VARIANT = "variante-complexes"

# Numérateur, dénominateur, conjugué, quotient, quadrant, argument, module, image.
DATA = {
    "A": ("2", "1-i", "1+i", "1+i", "I", r"\pi/4", r"\sqrt{2}", "-1+i"),
    "B": ("-4", "1+i", "1-i", "-2+2i", "II", r"3\pi/4", r"2\sqrt{2}", "-2-2i"),
    "C": ("-6", "1-i", "1+i", "-3-3i", "III", r"-3\pi/4", r"3\sqrt{2}", "3-3i"),
}


def fifth_question(series: str, teacher: bool) -> str:
    n, d, conjugate, z, quadrant, theta, radius, w = DATA[series]
    heading = r"""{\large\bfseries Question 5 -- Quotient et rotation dans le plan complexe}\hfill\textbf{15 points}\par
\begin{enumerate}
"""
    if not teacher:
        return heading + rf"""\item \textbf{{(9 points)}} On pose \(z=\dfrac{{{n}}}{{{d}}}\). Utiliser le conjugué du dénominateur pour obtenir la forme algébrique de \(z\). Vérifier le quotient par multiplication. Calculer le module, justifier le choix de l’argument dans \(] -\pi,\pi]\), puis écrire \(z\) sous forme trigonométrique.
\item \textbf{{(6 points)}} On pose \(w=iz\). Prédire, sans développer, l’effet sur la distance à l’origine et la direction du vecteur associé à \(z\). Justifier ces deux prédictions. Calculer ensuite la forme algébrique de \(w\) et vérifier géométriquement le résultat.
\end{{enumerate}}
\vspace{{3mm}}\textit{{Démarche et réponse :}}\par\vfill

"""
    return heading + rf"""\item \textbf{{9 points.}} Le conjugué de \({d}\) est \({conjugate}\) et leur produit vaut \(2\). On obtient
\[
z=\frac{{{n}({conjugate})}}{{2}}={z},\qquad ({z})({d})={n}.
\]
Les coordonnées ont la même valeur absolue, donc l’angle de référence vaut \(\pi/4\). Les signes placent le point dans le quadrant {quadrant}. On a ainsi
\[
r=\sqrt{{(\Re z)^2+(\Im z)^2}}={radius},\qquad \theta={theta},\qquad
z={radius}\bigl(\cos({theta})+i\sin({theta})\bigr).
\]
\par{{\small\textit{{Barème : }}Conjugaison et vérification : 3; module : 2; argument justifié : 2; forme trigonométrique : 2.}}
\item \textbf{{6 points.}} Puisque \(|i|=1\), la distance à l’origine reste \({radius}\). Un argument de \(i\) vaut \(\pi/2\). La direction tourne donc d’un quart de tour dans le sens antihoraire. Le calcul donne \(w=i({z})={w}\), ce qui correspond bien à la rotation \((x,y)\mapsto(-y,x)\).
\par{{\small\textit{{Barème : }}Distance justifiée : 2; sens et angle de rotation justifiés : 2; calcul et vérification : 2.}}
\end{{enumerate}}
\vfill {{\small\textit{{Ancrage dans le manuel : sections 17.2--17.6.}}}}

"""


def adapted_source(item: dict, variant: bool = False) -> str:
    exam, series = item["exam"], item["series"]
    role = "corrige" if item["teacher"] else "sujet"
    src = ORIGINAL / f"sources/serie_{series}/examen_{exam}_{role}.tex"
    tex = src.read_text().replace("Version de travail révisée -- 10 octobre 2026",
                                  "Entraînement -- à valider -- 23 décembre 2026")
    if exam == 3:
        tex = tex.replace("20 points. Total", r"20 points.\par Total")
    if variant:
        if exam != 3:
            raise ValueError("Seul l’examen 3 possède une variante.")
        pages = tex.split(r"\newpage")
        pages[4] = "\n" + fifth_question(series, item["teacher"])
        tex = r"\newpage".join(pages)
        tex = tex.replace("Examen 3}", "Examen 3 -- Complexes}")
        tex = tex.replace("examen 3 --", "examen 3 (complexes) --")
    elif exam == 3:
        tex = tex.replace("Portée : chapitres 13 à 17; rappel", "Chapitres 13 à 16 et annexe A. Rappel")
        tex = tex.replace("et 17.1--17.8.", "et A.1--A.8.")
    return tex


def compile_practice(item: dict, variant: bool, build: Path, dist: Path) -> Path:
    role = "corrige" if item["teacher"] else "sujet"
    branch = VARIANT if variant else "base"
    source = build / branch
    filename = f"examen_{item['exam']}_{role}.tex"
    src = source / f"sources/serie_{item['series']}" / filename
    src.parent.mkdir(parents=True, exist_ok=True)
    src.write_text(adapted_source(item, variant))
    if variant:
        item = dict(item, name=item["name"].replace("_3_", "_3_complexes_"))
        dist = dist / VARIANT
    result = base.compile_one(item, source, source, dist, edition=EDITION)
    if result["overfull_boxes"]:
        raise RuntimeError(f"Débordement dans {src}")
    return dist / result["file"]


def verify_pages(pdf: Path, teacher: bool, count: int) -> None:
    result = subprocess.run(["pdftotext", "-layout", str(pdf), "-"], check=True,
                            capture_output=True, text=True)
    pages = result.stdout.rstrip().split("\f")
    if len(pages) != count:
        raise ValueError(f"Pagination inattendue dans {pdf}")
    for n, page in enumerate(pages):
        header = "CORRIGÉ ENSEIGNANT" if teacher else "SUJET À VALIDER"
        if header not in page or "Entraînement" not in page or f"Question {n % 6 + 1}" not in page:
            raise ValueError(f"En-tête, pied ou question incorrects dans {pdf}, page {n + 1}")
        if ("Barème" in page) != teacher or ("CORRIGÉ ENSEIGNANT" in page) != teacher:
            raise ValueError(f"Corrigé et sujet mélangés dans {pdf}, page {n + 1}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf-python", default=sys.executable, help="Python avec pypdf")
    args = parser.parse_args()
    subprocess.run([args.pdf_python, "-c", "import pypdf"], check=True)
    subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", str(base.ROOT / "tests"),
                    "-p", "test_*exams*.py"], check=True)
    build = base.ROOT / "build" / "exams" / EDITION
    dist = base.ROOT / "dist" / "exams" / EDITION
    items = json.loads((ORIGINAL / "examens_manifest.json").read_text())
    outputs = []
    for teacher, folder in [(False, SUBJECTS_DIR), (True, TEACHER_DIR)]:
        target = dist / folder
        for item in items:
            if item["teacher"] == teacher:
                for variant in [False, True] if item["exam"] == 3 else [False]:
                    pdf = compile_practice(item, variant, build, target)
                    verify_pages(pdf, teacher, 6)
                    outputs.append(pdf)
        role = "corrige" if teacher else "sujet"
        for series in "ABC":
            inputs = [target / f"serie_{series}/MAT0339_serie_{series}_examen_{n}_{role}.pdf"
                      for n in range(1, 4)]
            dest = target / f"MAT0339_serie_{series}_trois_examens_{role}s.pdf"
            base.merge(args.pdf_python, inputs, dest, series, teacher,
                       subject="Entraînement du 23 décembre 2026. Validation institutionnelle en attente.")
            verify_pages(dest, teacher, 18)
            outputs.append(dest)
    if len(set(outputs)) != 30 or set(dist.rglob("*.pdf")) != set(outputs):
        raise ValueError("Inventaire PDF incomplet ou fichiers étrangers à la banque")
    guide = dist / "README.md"
    shutil.copyfile(base.ROOT / "exams" / EDITION / guide.name, guide)
    (dist / "SHA256SUMS").write_text("".join(
        f"{base.digest(path)}  {path.relative_to(dist)}\n" for path in sorted(outputs + [guide])
    ))
    print(f"Épreuves d’entraînement locales, à valider avant tout usage. {dist}")


if __name__ == "__main__":
    main()
