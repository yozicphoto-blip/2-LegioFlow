# Graph Report - 2-LegioFlow  (2026-12-12)

## Corpus Check
- 6 files · ~7,497 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 3 file(s) not represented in the graph (top: (none) 2, .example 1)

## Summary
- 63 nodes · 58 edges · 9 communities (7 shown, 2 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `bd260bb5`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- SPECS v2 — Application de fascicules interactifs de santé publique
- test_socle.py
- 6. Moteur de logigramme à couloirs
- 8.1 Module C — Fiche 6 : Comparaison des souches cliniques et environnementales
- Charte IA — règles du projet
- 5. Modèle de données
- 9. Boîte à outils : courriels types et formulaires
- hooks

## God Nodes (most connected - your core abstractions)
1. `SPECS v2 — Application de fascicules interactifs de santé publique` - 20 edges
2. `6. Moteur de logigramme à couloirs` - 8 edges
3. `hooks` - 6 edges
4. `SocleTest` - 5 edges
5. `8.1 Module C — Fiche 6 : Comparaison des souches cliniques et environnementales` - 4 edges
6. `8. Contenu du projet pilote` - 4 edges
7. `Charte IA — règles du projet` - 4 edges
8. `repos` - 3 edges
9. `5. Modèle de données` - 3 edges
10. `9. Boîte à outils : courriels types et formulaires` - 3 edges

## Surprising Connections (you probably didn't know these)
- None detected - all connections are within the same source files.

## Import Cycles
- None detected.

## Communities (9 total, 2 thin omitted)

### Community 0 - "SPECS v2 — Application de fascicules interactifs de santé publique"
Cohesion: 0.12
Nodes (16): 0. Consignes à l'agent (à lire en premier), 10. Financement (Étape 5 de la Fiche 6), 11. Exigences UI/UX, 12. Sécurité et confidentialité, 13. Plan de livraison pour Hermès, 14. Critères d'acceptation, 15. Registre des points à valider avec le référent de la procédure, 16. Glossaire initial *(à compléter et valider)* (+8 more)

### Community 2 - "6. Moteur de logigramme à couloirs"
Cohesion: 0.25
Nodes (8): 6.1 Anatomie, 6.2 Rendu, 6.3 Interactivité (clic sur un bloc), 6.4 Variantes, 6.5 Acteurs cités hors couloir, 6.6 Contrôle de couverture (Studio), 6.7 Constructeur sans code (Studio), 6. Moteur de logigramme à couloirs

### Community 3 - "8.1 Module C — Fiche 6 : Comparaison des souches cliniques et environnementales"
Cohesion: 0.29
Nodes (7): 8.1.1 Procédure écrite intégrale (paragraphes à indexer), 8.1.2 Variante « Procédure classique » — couloirs et blocs, 8.1.3 Variante « Expositions particulières » (terreau, VNI, appareil d'apnée du sommeil, eaux atypiques), 8.1 Module C — Fiche 6 : Comparaison des souches cliniques et environnementales, 8.2 Module B — Fiche 4 *(squelette de démonstration, à remplacer par la source)*, 8.3 Module A — Phases I, II et III *(squelette de démonstration, à remplacer par la source)*, 8. Contenu du projet pilote

### Community 4 - "Charte IA — règles du projet"
Cohesion: 0.40
Nodes (4): Avant de livrer, Charte IA — règles du projet, Commandes et gestes interdits (règles explicites), Le projet

### Community 5 - "5. Modèle de données"
Cohesion: 0.67
Nodes (3): 5.1 Types (TypeScript, à valider avec Zod), 5.2 Extrait d'exemple, 5. Modèle de données

### Community 6 - "9. Boîte à outils : courriels types et formulaires"
Cohesion: 0.67
Nodes (3): 9.1 Bibliothèque de courriels types, 9.2 Visionneuse de formulaires annotés, 9. Boîte à outils : courriels types et formulaires

### Community 7 - "hooks"
Cohesion: 0.22
Nodes (8): entry, id, language, name, pass_filenames, repos, hooks, repo

## Knowledge Gaps
- **2 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `SPECS v2 — Application de fascicules interactifs de santé publique` connect `SPECS v2 — Application de fascicules interactifs de santé publique` to `6. Moteur de logigramme à couloirs`, `8.1 Module C — Fiche 6 : Comparaison des souches cliniques et environnementales`, `5. Modèle de données`, `9. Boîte à outils : courriels types et formulaires`?**
  _High betweenness centrality (0.323) - this node is a cross-community bridge._
- **Should `SPECS v2 — Application de fascicules interactifs de santé publique` be split into smaller, more focused modules?**
  _Cohesion score 0.11764705882352941 - nodes in this community are weakly interconnected._
- **Why does `6. Moteur de logigramme à couloirs` connect `6. Moteur de logigramme à couloirs` to `SPECS v2 — Application de fascicules interactifs de santé publique`?**
  _High betweenness centrality (0.122) - this node is a cross-community bridge._
- **Why does `8. Contenu du projet pilote` connect `8.1 Module C — Fiche 6 : Comparaison des souches cliniques et environnementales` to `SPECS v2 — Application de fascicules interactifs de santé publique`?**
  _High betweenness centrality (0.103) - this node is a cross-community bridge._