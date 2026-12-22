"""Ce que le depot publie reste coherent : verdicts recalcules, scripts et liens valides.

Les bilans de `docs/mesures/` sont figes, mais le code et les noms de fichiers bougent. Ces
controles lisent des fichiers et ne lancent aucune simulation.
"""

from __future__ import annotations

import ast
import importlib
import importlib.util
import os
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote

import pytest

RACINE = Path(__file__).parents[1]
MESURES = RACINE / "docs/mesures"
VERIFICATEURS = sorted(MESURES.glob("*/verifier.py"))
SCRIPTS = sorted(MESURES.rglob("*.py"))
IGNORES = {".git", ".venv", "venv", "env", "node_modules", "graphify-out"}


def _relatif(chemin: Path) -> str:
    return chemin.relative_to(RACINE).as_posix()


@pytest.mark.parametrize("script", VERIFICATEURS, ids=lambda s: s.parent.name)
def test_verdicts_publies_recalcules_a_l_identique(script):
    """`verifier.py` redonne `verification.txt` depuis les bilans verses avec lui."""
    sortie = subprocess.run(
        [sys.executable, str(script)],
        capture_output=True,
        check=True,
        cwd=RACINE,
        env=os.environ | {"PYTHONIOENCODING": "utf-8"},
        timeout=60,
    ).stdout.decode("utf-8")
    attendu = (script.parent / "verification.txt").read_text(encoding="utf-8")
    assert sortie.splitlines() == attendu.splitlines()


def _noms_absents(script: Path) -> list[str]:
    absents = []
    for noeud in ast.walk(ast.parse(script.read_text(encoding="utf-8"))):
        if not isinstance(noeud, ast.ImportFrom) or not (noeud.module or "").startswith(
            "viscocrowd"
        ):
            continue
        module = importlib.import_module(noeud.module)
        for alias in noeud.names:
            complet = f"{noeud.module}.{alias.name}"
            if not hasattr(module, alias.name) and importlib.util.find_spec(complet) is None:
                absents.append(complet)
    return absents


def test_scripts_de_mesure_importent_des_noms_existants():
    """Renommer une fonction du paquet ne doit pas casser en silence une mesure publiee."""
    assert SCRIPTS
    fautes = {_relatif(s): absents for s in SCRIPTS if (absents := _noms_absents(s))}
    assert not fautes


def test_liens_relatifs_de_la_documentation():
    """Chaque lien relatif d'un fichier Markdown mene a un fichier du depot."""
    morts = []
    for page in sorted(RACINE.rglob("*.md")):
        if IGNORES & set(page.relative_to(RACINE).parts):
            continue
        texte = re.sub(r"```.*?```", "", page.read_text(encoding="utf-8"), flags=re.DOTALL)
        for lien in re.findall(r"\]\(([^)\s]+)\)", texte):
            if re.match(r"[a-z]+:|#", lien):
                continue
            if not (page.parent / unquote(lien.split("#")[0])).exists():
                morts.append(f"{_relatif(page)} -> {lien}")
    assert not morts
