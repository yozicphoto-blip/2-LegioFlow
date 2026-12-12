"""Test de socle — vérifie les garanties de base du dépôt.

Créé depuis VibeShield Quest. Il ne teste pas encore le produit : il verrouille
le socle (secrets, conteneur, dépendances) pour qu'il ne régresse pas.
Remplacez-le par de vrais tests quand le code arrive.

Lancement : python3 -m unittest discover -s tests -v
"""
from __future__ import annotations

import re
import unittest
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]


class SocleTest(unittest.TestCase):
    def test_fichiers_du_socle(self):
        for nom in ("AGENTS.md", ".gitignore", "requirements.txt"):
            self.assertTrue((RACINE / nom).exists(), f"{nom} manquant à la racine")

    def test_gitignore_protege_env(self):
        ignore = (RACINE / ".gitignore").read_text(encoding="utf-8", errors="replace")
        self.assertRegex(ignore, r"(?m)^\.env$", ".gitignore ne protège pas .env")

    def test_conteneur_non_root(self):
        dockerfile = (RACINE / "Dockerfile").read_text(encoding="utf-8", errors="replace")
        noms = re.findall(r"(?m)^USER\s+(\S+)", dockerfile)
        self.assertTrue(noms, "Aucune directive USER dans le Dockerfile")
        self.assertNotIn(noms[-1].strip().lower(), {"root", "0"}, "Le conteneur tourne en root")

    def test_dependances_epinglees(self):
        req = (RACINE / "requirements.txt").read_text(encoding="utf-8", errors="replace")
        lignes = [l.strip() for l in req.splitlines() if l.strip() and not l.strip().startswith("#")]
        souples = [l for l in lignes if "==" not in l and "@" not in l and not l.startswith("-")]
        self.assertEqual(souples, [], f"Dépendances non épinglées : {souples}")


if __name__ == "__main__":
    unittest.main()
