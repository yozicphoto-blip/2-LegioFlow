# SPECS v2 — Application de fascicules interactifs de santé publique

**Projet pilote :** Procédure régionale « Légionellose » (ARS Occitanie)
**Cible d'exécution :** Hermes Agent (génération d'application web locale)
**Statut de ce document :** version 2, révisée et corrigée à partir de la v1 et du PDF « Fiche 6 — Logigramme cliquable paginé »

---

## 0. Consignes à l'agent (à lire en premier)

1. **Source de vérité = documents fournis.** Ne jamais inventer de contenu réglementaire, de seuil, de délai, de rôle ou de texte de courriel. Tout contenu qui ne vient pas d'un document source doit porter un badge visible **« À VALIDER »**.
2. **Statut du document.** Le PDF de la Fiche 6 porte le filigrane **« PROJET »** : la procédure n'est pas figée. L'application gère un statut (`demonstration` / `projet` / `valide`), un numéro de version et une date, et affiche un filigrane « PROJET » tant que le statut n'est pas `valide`.
3. **Aucune donnée de patient.** L'application est un guide de procédure, pas un outil de saisie de cas (voir §12).
4. **Local-first, hors-ligne.** Aucun appel réseau sortant, aucune télémétrie.
5. **Livraison par étapes** (§13), avec à chaque étape les **commandes exactes à copier-coller** et un test de validation simple.
6. **Fidélité visuelle et textuelle** : le texte des blocs reprend celui de la procédure, sans reformulation, sauf champ « résumé » explicitement marqué.

---

## 1. Vision et objectifs

Transformer des procédures administratives et techniques denses (textes, tableaux « Qui fait quoi », modèles de courriels, formulaires CNR) en **supports interactifs** qui permettent de :

1. **Lire vite** : logigramme en couloirs par acteur (swimlanes), une étape = un bloc cliquable.
2. **Comprendre qui fait quoi, quand, avec quel outil** : filtre par rôle, matrice « Qui fait quoi ».
3. **Mémoriser** les étapes clés : parcours guidé, aide-mémoire imprimable, quiz (v1.1).
4. **Agir** : accès contextuel aux courriels types, formulaires annotés, règles de financement.
5. **Réutiliser la méthode** pour d'autres thématiques (arboviroses, rougeole, gale, TIAC, intoxication au CO…) via un éditeur sans code.

---

## 2. Profils utilisateurs

| Profil | Besoin principal |
|---|---|
| Agent CVAGS / IDE | « Que dois-je faire, à quel moment, et avec quel formulaire ou courriel ? » |
| Agent DD SE / DSP SE | Même besoin, côté enquête environnementale et financement |
| Éditeur (référent de procédure) | Créer et mettre à jour un fascicule sans coder, suivre les versions |
| Lecteur occasionnel (nouvel arrivant, astreinte) | Comprendre la logique d'ensemble en quelques minutes |

**Fonction clé transverse : « Je suis… »** — l'utilisateur choisit son rôle (CVAGS, DD SE, etc.) et l'application met en avant ses blocs, atténue les autres et liste ses actions dans l'ordre.

---

## 3. Espaces de l'application

**Espace Consultation (lecteur)**
- Accueil : liste des fascicules (cartes), statut/version, recherche globale.
- Pour un fascicule : navigation latérale par module (Vue d'ensemble Phases I-II-III, Fiche 4, Fiche 6, Boîte à outils & Annexes).
- Chaque module : vue Logigramme, vue Procédure écrite, vue Aide-mémoire.

**Espace Studio (éditeur)**
- Gestionnaire de projets (nouveau vierge, à partir d'un modèle, duplication, import/export).
- Constructeur de logigramme sans code (§6.7).
- Éditeur de procédure écrite, de courriels types, de formulaires annotés.
- Journal des versions et contrôle de couverture (§6.6).

---

## 4. Stack technique (décisions)

| Sujet | Décision |
|---|---|
| Framework | **React + TypeScript**, bundler **Vite** |
| Style | **Tailwind CSS**, icônes **Lucide-React** |
| Logigramme | **Rendu maison** : grille CSS (couloirs × lignes) + **calque SVG** pour les flèches orthogonales. React Flow n'est pas retenu (conçu pour des graphes libres, pas des couloirs). Mermaid n'est pas retenu (rendu non fidèle aux maquettes). |
| Données | Fichier **JSON** validé par **Zod** ; stockage **IndexedDB** (bibliothèque `idb`) ; export/import `.json` |
| Sécurité contenu | Tout HTML venant d'un JSON importé est nettoyé avec **DOMPurify** ; jamais de `dangerouslySetInnerHTML` sans nettoyage |
| Livrable | Build en **un seul fichier `index.html` autonome** (plugin `vite-plugin-singlefile`) utilisable en double-clic, sans serveur |
| Impression | CSS `@media print`, A4 paysage pour logigrammes, A4 portrait pour texte |
| Polices | Inter (repli : police système). Marianne en option si disponible (réservée aux administrations) |
| Accessibilité | Viser **RGAA** : navigation clavier complète, focus visible, contrastes AA, **ne jamais porter l'information par la couleur seule** (badges texte `ARS INTERNE` / `EXTERNE`, libellés de condition) |
| Langue | Interface 100 % français |

---

## 5. Modèle de données

### 5.1 Types (TypeScript, à valider avec Zod)

```ts
type Status = "demonstration" | "projet" | "valide";
type Validation = "source" | "a_valider";           // origine du contenu

interface Fascicule {
  id: string;                       // ex. "proc-legionellose-ars-occitanie"
  title: string;
  organization: string;             // "ARS Occitanie"
  status: Status;
  version: string;                  // "0.1-projet"
  updatedAt: string;                // ISO 8601
  sourceDocuments: SourceDoc[];     // PDF/Docx d'origine, titre, version, date
  settings: OrgSettings;            // adresses, BAL, coordonnées paramétrables
  actors: Actor[];
  modules: Module[];
  templates: { mails: MailTemplate[]; forms: FormTemplate[] };
  glossary: GlossaryEntry[];
}

interface OrgSettings {
  arsName: string;                  // "ARS Occitanie"
  cvagsAddress: string;             // à renseigner, jamais en dur dans le code
  balAlerte: string;
  balServiceSE: string;
}

interface Actor {
  id: string;                       // "cvags", "ddse", "labo", "cnr", "spf", "exploitant"
  name: string;                     // "CVAGS / IDE"
  badge: "ARS INTERNE" | "EXTERNE";
  color: string;                    // hex éditable
  description?: string;
}

interface Module {
  id: string;
  title: string;
  type: "flowchart" | "toolbox";
  variants?: Variant[];             // onglets : "Procédure classique" / "Expositions particulières"
  written?: WrittenProcedure;       // procédure écrite intégrale
  validation: Validation;
}

interface Variant {
  id: string;
  label: string;
  lanes: { actorId: string; label?: string }[];   // ordre des couloirs, libellé local possible ("CVAGS / IDE")
  rows: { id: string; number: number; title: string }[];
  nodes: FlowNode[];
  edges: Edge[];
  mentionedActors?: string[];       // acteurs cités sans couloir (SpF, exploitant…)
  footerLinks?: { label: string; target: string }[];  // "Financement", "Exemple remplissage…"
}

interface FlowNode {
  id: string;
  laneId: string;                   // actorId
  rowId: string;
  kind: "action" | "condition" | "note" | "link";
  title?: string;                   // condition ou action principale (gras)
  text: string;                     // texte du bloc, avec liens {{mail:F6.5.1}} {{form:cnr-comparaison}}
  anchors: string[];                // ids de paragraphes de la procédure écrite (§8.1)
  mailIds?: string[];
  formIds?: string[];
  validation: Validation;
}

interface Edge {
  id: string;
  from: string;
  to: string;
  label?: string;                   // "Si accord CNR"
}

interface WrittenProcedure {
  steps: {
    id: string;                     // "S1"
    number: number;
    title: string;
    actorLabel: string;             // colonne « Qui »
    paragraphs: {
      id: string;                   // "p5"
      number: number;               // numéro dans le texte (1 à 9)
      text: string;                 // texte intégral (Markdown limité)
      tools: string[];              // colonne « Outils »
      actors: string[];
    }[];
  }[];
}
```

### 5.2 Extrait d'exemple

```json
{
  "id": "proc-legionellose-ars-occitanie",
  "title": "Procédure régionale Légionellose",
  "organization": "ARS Occitanie",
  "status": "projet",
  "version": "0.1-projet",
  "actors": [
    { "id": "cvags", "name": "CVAGS", "badge": "ARS INTERNE", "color": "#E2EFDA" },
    { "id": "ddse", "name": "DD SE", "badge": "ARS INTERNE", "color": "#FFF2CC" },
    { "id": "labo", "name": "Laboratoire environnemental", "badge": "EXTERNE", "color": "#F9E6EC" },
    { "id": "cnr", "name": "CNR", "badge": "EXTERNE", "color": "#F1DDF0" }
  ],
  "modules": [
    {
      "id": "fiche-6",
      "title": "Fiche 6 — Comparaison des souches cliniques et environnementales",
      "type": "flowchart",
      "validation": "source",
      "variants": [
        {
          "id": "classique",
          "label": "Procédure classique",
          "lanes": [{ "actorId": "cvags" }, { "actorId": "ddse" }, { "actorId": "labo" }, { "actorId": "cnr" }],
          "rows": [{ "id": "r1", "number": 1, "title": "Obtention de la souche clinique" }],
          "nodes": [
            {
              "id": "C1.1", "laneId": "cvags", "rowId": "r1", "kind": "action",
              "title": "Vérifier la réalisation d'un prélèvement clinique",
              "text": "Se renseigner auprès du médecin clinicien / signalant si un prélèvement respiratoire bas a été effectué. Le cas échéant, le demander pour mise en culture.",
              "anchors": ["p1"], "validation": "source"
            }
          ],
          "edges": [{ "id": "e1", "from": "C1.1", "to": "C1.2", "label": "Si souche disponible" }]
        }
      ]
    }
  ]
}
```

(Les couleurs ci-dessus sont des valeurs de départ : elles doivent être modifiables par acteur dans le Studio.)

---

## 6. Moteur de logigramme à couloirs

### 6.1 Anatomie
- **Couloirs verticaux** : un par acteur, couleur pastel distincte, badge `ARS INTERNE` ou `EXTERNE`.
- **Lignes horizontales numérotées** : bandeaux transversaux (1 Obtention de la souche clinique, 2…, etc.).
- **Blocs** : titre en gras (action ou condition), texte synthétique, liens soulignés intégrés (`mél F6.5.1`, `cf. exemple`).
- **Flèches orthogonales** avec **pastilles de condition** (« Si accord CNR », « Si même espèce/sérogroupe »).
- **Onglets de variantes** en haut : *Procédure classique* / *Expositions particulières*, sans quitter la fiche.
- **Acteurs cités hors couloir** (§6.5).

### 6.2 Rendu
- Positionnement des blocs par `(laneId, rowId)` ; plusieurs blocs dans une même case sont empilés dans l'ordre du JSON.
- Flèches calculées en SVG (routage orthogonal simple : sortie basse du bloc source, entrée haute du bloc cible, coudes aux gouttières entre couloirs). Au minimum en v1 : flèches droites/coudées sans croisement bloquant ; amélioration du routage en v1.1.
- Zoom et défilement horizontal ; ajustement automatique à la largeur de l'écran.

### 6.3 Interactivité (clic sur un bloc)
- Ouvre un **tiroir latéral** avec le(s) paragraphe(s) de la **procédure écrite intégrale** liés au bloc (`anchors`), l'étape correspondante surlignée, la colonne « Qui » et « Outils ».
- Depuis le tiroir : boutons vers les courriels (`mailIds`) et formulaires (`formIds`) du bloc.
- **Bouton « Procédure écrite intégrale »** (haut droite) : bascule vers la vue tableau complète.
- La navigation fonctionne dans les deux sens : depuis la procédure écrite, un lien « Voir dans le logigramme » centre et met en évidence le bloc.
- **Boutons de pied de page** (selon le logigramme) : *Financement*, *Exemple remplissage fiche CNR — comparaison de souches*, *Exemple remplissage fiche CNR — envoi souche environnementale*.

### 6.4 Variantes
Un module peut avoir plusieurs variantes (onglets). Le changement d'onglet conserve le rôle choisi (« Je suis… ») et le niveau de zoom.

### 6.5 Acteurs cités hors couloir
Certains acteurs apparaissent dans les textes sans couloir propre (Santé publique France, exploitant, autre ARS, BAL Alerte). Les afficher comme **pastilles « Acteurs cités »** sous le titre du logigramme et comme chips dans les blocs concernés, avec infobulle (rôle dans la fiche).

### 6.6 Contrôle de couverture (Studio)
- Alerte si un **paragraphe de la procédure écrite n'est lié à aucun bloc** (ex. : le point 3 de la Fiche 6 est absent du logigramme source).
- Alerte si un bloc n'a **aucun renvoi** vers la procédure écrite.
- Alerte si un renvoi pointe vers un paragraphe inexistant (ex. : « point 7 Étape 2 » dans le texte source).

### 6.7 Constructeur sans code (Studio)
- Ajouter/supprimer/réordonner des couloirs, changer couleurs et badges.
- Ajouter/supprimer des lignes (étapes), renommer.
- Créer un bloc (type, texte, renvois, courriels, formulaires), le glisser dans une case.
- Tracer une flèche entre deux blocs avec condition optionnelle.
- Annuler/rétablir. Export/Import JSON complet.

---

## 7. Fonctions d'aide à l'assimilation

1. **Filtre « Je suis… »** : met en avant les blocs du rôle choisi, atténue les autres, affiche la liste ordonnée « Mes actions ».
2. **Matrice « Qui fait quoi »** : tableau acteurs × étapes, généré automatiquement depuis le JSON, exportable en PDF.
3. **Parcours guidé** : avance bloc par bloc selon les flèches ; aux conditions, l'utilisateur répond (« Souche clinique disponible ? oui/non ») et le parcours suit la bonne branche.
4. **Aide-mémoire imprimable** : une page A4 par module (étapes clés, acteurs, courriels à envoyer, pièges à éviter), générée depuis le JSON.
5. **Quiz de mémorisation** *(v1.1)* : questions à choix multiples générées à partir des blocs (« Qui demande l'accord préalable au CNR ? »).
6. **Recherche globale** : blocs, procédure écrite, courriels, glossaire, avec surlignage.
7. **Glossaire** : survol d'un sigle (CVAGS, DD SE, CNR, SpF, IDE, VNI…) → définition.

---

## 8. Contenu du projet pilote

> **Règle de source :** la Fiche 6 est fournie en entier (§8.1 : à reprendre à l'identique). Pour la **Fiche 4** et les **Phases I, II, III**, les documents sources n'ont pas encore été fournis à cette version : Hermès doit attendre le fichier source ou, à défaut, créer un **squelette de démonstration** marqué « DÉMONSTRATION — NON VALIDÉ » (§8.2 et §8.3).

### 8.1 Module C — Fiche 6 : Comparaison des souches cliniques et environnementales

**Références :** Fiche 8 « Analyses microbiologiques » du Guide HCSP ; site internet du CNR Lyon ; lien d'accès aux formulaires CNR.
**Bandeau d'en-tête :** « FICHE 6 / ARS OCCITANIE — De l'obtention des souches à la communication du résultat. Cliquez sur un bloc pour ouvrir le passage de la fiche. »
**Onglets :** *Procédure classique* | *Expositions particulières* (« Si terreau / eaux atypiques… ») | *↗ Procédure écrite intégrale*.

#### 8.1.1 Procédure écrite intégrale (paragraphes à indexer)

| Étape | Qui | Paragraphe | Contenu (résumé fidèle ; texte intégral à reprendre du PDF page 3-5) |
|---|---|---|---|
| **S1 — Obtention de la souche clinique** | CVAGS (IDE) | p1 | Se renseigner auprès du médecin clinicien/signalant si un prélèvement respiratoire bas a été effectué ; le demander pour mise en culture. |
| | | p2 | Souche clinique disponible (culture positive) : contacter le laboratoire de bactériologie pour vérifier l'envoi de la souche au CNR pour typage. Souche non disponible (culture négative) : demander l'envoi du prélèvement au CNR (culture, co-culture amibienne, typage) en cas de suspicion de cas groupés, de cas nosocomial/EHPAD ou d'antigénurie positive. |
| | | p3 | Réceptionner l'information de SpF sur la réception ou l'isolement d'une souche clinique au CNR (le CNR fait un retour à SpF). |
| | | p4 | À la demande de la DD SE, en cas de souche environnementale disponible : vérifier si souche clinique disponible, se renseigner sur l'espèce/sérogroupe ; si identiques : récupérer la référence CNR auprès de SpF, pré-remplir les parties CVAGS des 2 formulaires CNR, les envoyer à la DD SE. Cas particuliers (terreau, VNI / appareil d'apnée du sommeil / eaux atypiques) : vérifier la souche clinique, récupérer la référence CNR, pré-remplir la partie « renseignements épidémiologiques » du formulaire fourni par la DD SE (terreau : seulement si *L. longbeachae* ; VNI/apnée/eaux atypiques : dans tous les cas), indiquer espèce/sérogroupe à la DD SE. Outil : lien formulaires CNR. |
| **S2 — Obtention de la souche environnementale** | DD SE | p5 | Analyse demandée dans le cadre de l'enquête environnementale : préciser à l'exploitant de demander au laboratoire de conserver les souches 3 mois si détection supérieure aux seuils. Si souche disponible : cas domicilié en Occitanie → informer l'IDE CVAGS de l'espèce/sérogroupe et demander la vérification d'une souche clinique (mél F6.5.1) ; cas domicilié hors Occitanie avec exposition en Occitanie → contacter l'ARS ayant transmis le signalement. Exposition terreau/VNI/apnée/eaux atypiques : questionner sur la faisabilité d'un prélèvement ; demander à l'IDE (mél F6.5.2) ; si souche clinique disponible, contacter le CNR pour accord (terreau : seulement si *L. longbeachae*) ; si accord, demander le prélèvement selon les modalités CNR et l'envoi via le formulaire CNR prérempli par la CVAGS ; demander au laboratoire confirmation de l'envoi. |
| **S3 — Demande de comparaison de souches** | DD SE | p6 | Condition : souche clinique et environnementale de même espèce et même sérogroupe. Demander au laboratoire d'envoyer la souche au CNR avec le formulaire (fournir la fiche prérempli par la CVAGS) et demander confirmation. Compléter la partie « prélèvements environnementaux » du formulaire CNR de demande de comparaison ; l'envoyer au CNR par mél avec copie à SpF, BAL Alerte, BAL DD SE. Exposition terreau/VNI/…: la demande de comparaison est comprise dans le formulaire d'envoi du prélèvement. |
| **S4 — Résultat de comparaison** | CVAGS / DD SE | p7 | À réception du résultat, la CVAGS en informe la DD SE si celle-ci n'en a pas été destinataire. |
| | | p8 | Si demande écrite de communication du résultat : communication après occultation des mentions pouvant porter atteinte à la vie privée et au secret médical, en reprenant les termes du CNR (cf. phase III de la procédure). Échange préalable DD SE ↔ CVAGS. |
| **S5 — Financement** | DD SE / DSP SE | p9 | Voir §10 (règles de prise en charge et circuit). |

**Important :** le texte intégral de chaque paragraphe doit être repris **mot pour mot** depuis le PDF source (pages 3 à 5). Le tableau ci-dessus sert uniquement d'index de structure.

#### 8.1.2 Variante « Procédure classique » — couloirs et blocs

**Couloirs :** CVAGS (`ARS INTERNE`) | DD SE (`ARS INTERNE`) | Laboratoire environnemental (`EXTERNE`) | CNR (`EXTERNE`).
**Acteurs cités hors couloir :** Santé publique France (SpF), exploitant, autre ARS, BAL Alerte, BAL DD SE.
**Lignes :** 1 Obtention de la souche clinique · 2 Obtention de la souche environnementale · 3 Concordance et demande de comparaison de souches · 4 Réception du résultat.
**Pied de page :** ↗ Financement · ↗ Exemple remplissage fiche CNR comparaison de souches · ↗ Exemple remplissage fiche CNR envoi souche environnementale.

| ID | Couloir | Ligne | Type | Titre / condition | Texte | Renvoi |
|---|---|---|---|---|---|---|
| C1.1 | CVAGS | 1 | action | Vérifier la réalisation d'un prélèvement clinique | Se renseigner auprès du clinicien/signalant ; demander la mise en culture | p1 |
| C1.2 | CVAGS | 1 | condition | Si souche disponible | Vérifier auprès du laboratoire l'envoi de la souche au CNR | p2 |
| C1.3 | CVAGS | 1 | condition | Si souche non disponible | Demander l'envoi du prélèvement au CNR en cas de suspicion de cas groupés, de cas nosocomial ou en EHPAD, ou d'antigénurie positive | p2 |
| C1.4 | CVAGS | 1 | note | Information SpF *(présent dans l'écrit, absent du logigramme source — à valider)* | Réceptionner l'information de SpF sur la souche clinique reçue ou isolée au CNR | p3 |
| C2.1 | DD SE | 2 | condition | Si analyse environnementale | Demander à l'exploitant de faire conserver les souches par le laboratoire pendant 3 mois si les seuils sont dépassés | p5 |
| C2.2 | DD SE | 2 | condition | Si souche environnementale disponible | (point de bifurcation selon le domicile du cas) | p5 |
| C2.3 | DD SE | 2 | action | Cas domicilié en Occitanie | Saisir l'IDE CVAGS par **mél F6.5.1** en indiquant espèce et sérogroupe de la souche | p5 · mél F6.5.1 |
| C2.4 | DD SE | 2 | action | Cas domicilié hors Occitanie | Contacter l'autre ARS pour obtenir les données cliniques et se caler pour la comparaison de souches | p5 |
| C3.1 | CVAGS | 3 | action | Si souche environnementale disponible | Vérifier disponibilité de la souche clinique ; récupérer la référence CNR de la souche clinique auprès de SpF | p4 |
| C3.2 | CVAGS | 3 | action | Si souche clinique et environnementale de même espèce/sérogroupe : préremplir les 2 formulaires CNR | Renseigner les parties CVAGS (cf. exemple) | p4 · formulaires |
| C3.3 | CVAGS | 3 | action | Transmettre les formulaires préremplis à la DD SE | — | p4 |
| C3.4 | DD SE | 3 | action | Finaliser les 2 formulaires CNR | Renseigner les parties SE (cf. exemple) | p6 · formulaires |
| C3.5 | DD SE | 3 | action | Demander l'envoi de la souche au CNR | Fournir au laboratoire le formulaire prérempli par l'ARS (**mél F6.5.3**) ; demander confirmation d'envoi | p6 · mél F6.5.3 |
| C3.6 | DD SE | 3 | action | Envoyer au CNR la demande de comparaison de souches | Mettre en copie SpF, la BAL Alerte et la BAL DD SE | p6 |
| C3.7 | Laboratoire | 3 | action | Envoie la souche environnementale au CNR avec le formulaire CNR | — | p6 |
| C3.8 | CNR | 3 | action | Compare les souches | — | — |
| C3.9 | CNR | 3 | action | Transmet les résultats via Bluefiles | Courriers réponses envoyés à l'adresse mél indiquée dans le formulaire | p6 |
| C4.1 | CVAGS | 4 | action | Recevoir le résultat et informer la DD SE | Relayer le résultat si la DD SE n'en a pas été destinataire | p7 |
| C4.2 | DD SE | 4 | action | Recevoir le résultat | Par le CNR ou par la CVAGS | p7 |
| C4.3 | CVAGS + DD SE (encart) | 4 | note | Si demande écrite de communication du résultat | Échange préalable entre la DD SE et la CVAGS. Occulter les mentions protégées par le respect de la vie privée et le secret médical. Reprendre les termes employés par le CNR. | p8 · phase III |

**Flèches (de → vers, condition) :**
C1.1 → C1.2 *(Si souche disponible)* · C1.1 → C1.3 *(Si souche non disponible)* · C1.2 → C1.4 · C1.3 → C1.4 ·
C2.1 → C2.2 · C2.2 → C2.3 *(Cas domicilié en Occitanie)* · C2.2 → C2.4 *(Cas domicilié hors Occitanie)* ·
C2.3 → C3.1 · C3.1 → C3.2 *(Si même espèce/sérogroupe)* · C3.2 → C3.3 · C3.3 → C3.4 · C3.4 → C3.5 · C3.4 → C3.6 · C3.5 → C3.7 · C3.7 → C3.8 · C3.6 → C3.8 · C3.8 → C3.9 · C3.9 → C4.1 · C3.9 → C4.2 · C4.1 → C4.2 *(Si DD SE non destinataire)* · C4.2 → C4.3 *(Si demande écrite de communication)*.

*Remarque :* le tracé exact des flèches du PDF doit être reproduit au mieux ; en cas de doute, l'agent signale l'incertitude à l'éditeur plutôt que d'inventer.

#### 8.1.3 Variante « Expositions particulières » (terreau, VNI, appareil d'apnée du sommeil, eaux atypiques)

**Titre :** « Expositions particulières : terreau, VNI, appareil d'apnée du sommeil et eaux atypiques — Envoi du prélèvement environnemental au CNR pour analyse et comparaison de souches ».
**Couloirs :** CVAGS / IDE (`ARS INTERNE`) | DD SE / DSP SE (`ARS INTERNE`) | Laboratoire environnemental (`EXTERNE`) | CNR (`EXTERNE`).
**Lignes :** 1 Faisabilité du prélèvement et vérification de la souche clinique · 2 Accord du CNR, prélèvement et envoi.

| ID | Couloir | Ligne | Type | Titre / condition | Texte | Renvoi |
|---|---|---|---|---|---|---|
| E1.1 | DD SE | 1 | condition | Si un prélèvement est possible (source suspectée disponible) | Questionner pour savoir si un prélèvement est envisageable | p5 |
| E1.2 | DD SE | 1 | action | Saisir l'IDE CVAGS par **mél F6.5.2** | Demander si une souche clinique est disponible et joindre le formulaire CNR à préremplir | p5 · mél F6.5.2 |
| E1.3 | CVAGS / IDE | 1 | action | Interroger l'IDE : vérifier la disponibilité de la souche clinique | Se renseigner sur espèce et sérogroupe ; récupérer la référence CNR auprès de SpF | p4 |
| E1.4 | CVAGS / IDE | 1 | condition | Si souche clinique (terreau : seulement si *L. longbeachae*) | Préremplir le formulaire CNR, partie « renseignements épidémiologiques » (ici 1 seul formulaire) | p4 · formulaire |
| E1.5 | CVAGS / IDE | 1 | action | Transmettre le formulaire prérempli à la DD SE | Avec espèce/sérogroupe de la souche | p4 |
| E2.1 | DD SE | 2 | condition | Si souche clinique disponible (terreau : seulement si *L. longbeachae*) | Demander l'accord du CNR pour réalisation de l'analyse | p5 |
| E2.2 | DD SE | 2 | condition | Si accord CNR | Demander la réalisation du prélèvement et son envoi au CNR selon les modalités requises par le CNR ; remettre au laboratoire le formulaire CNR prérempli par la CVAGS ; demander confirmation d'envoi | p5 |
| E2.3 | Laboratoire | 2 | action | Réalise et envoie le prélèvement au CNR | Avec le formulaire CNR qui intègre la demande de comparaison de souches | p5 · p6 |
| E2.4 | CNR | 2 | action | Analyse le prélèvement | — | — |
| E2.5 | CNR | 2 | action | Compare les souches | — | — |
| E2.6 | CNR | 2 | action | Transmet les résultats via Bluefiles | — | p6 |

**Flèches :** E1.1 → E1.2 · E1.2 → E1.3 · E1.3 → E1.4 · E1.4 → E1.5 · E1.5 → E2.1 · E2.1 → E2.2 *(Si accord CNR)* · E2.2 → E2.3 · E2.3 → E2.4 · E2.4 → E2.5 · E2.5 → E2.6.

**Lien à ajouter dans l'interface :** depuis E2.6, bouton « Suite : réception du résultat (Étape 4, procédure classique) », car le logigramme source ne montre pas cette suite alors que l'étape 4 écrite s'applique.

### 8.2 Module B — Fiche 4 *(squelette de démonstration, à remplacer par la source)*

- **Contenu source attendu :** document « Fiche 4 » de la procédure ARS Occitanie (titre exact à confirmer).
- **En attendant :** créer la structure vide du module (couloirs CVAGS, DD SE, Exploitant / gestionnaire, Laboratoire agréé ; lignes : saisine et préparation, intervention sur site, prélèvements et analyses, interprétation et mesures) avec un **bandeau « DÉMONSTRATION — NON VALIDÉ »** et **aucune valeur chiffrée** (pas de seuils en UFC/L, pas de norme citée).
- **Pourquoi :** les seuils réglementaires dépendent du type d'installation (eau chaude sanitaire, tour aéroréfrigérante, etc.) ; en santé publique, une valeur inventée est dangereuse. Les seuils et normes (par exemple la norme de dénombrement, à vérifier : NF T90-431 ou NF EN ISO 11731) sont à reprendre exclusivement du document source.

### 8.3 Module A — Phases I, II et III *(squelette de démonstration, à remplacer par la source)*

- **Contenu source attendu :** texte des phases I, II, III de la procédure.
- **Squelette provisoire** (reprise de la v1, marqué À VALIDER) :
  - Phase I — Signalement, validation et investigation épidémiologique.
  - Phase II — Évaluation des risques et investigation environnementale.
  - Phase III — Mesures de gestion, suivi et clôture, **dont la règle de communication des résultats avec occultation des mentions protégées (secret médical, vie privée), vers laquelle la Fiche 6 renvoie.**
- **Couloirs proposés :** Déclarant / clinicien / laboratoire de biologie · CVAGS · SpF · DD SE · Exploitant / gestionnaire. Les blocs de détail (délai de 14 jours, seuils, mesures correctives) restent vides tant que la source n'est pas fournie.
- **Renvois croisés à gérer :** Fiche 6 ↔ Phase III ; Fiche 6 ↔ Fiche 5 (commande d'analyses) ; Fiche 6 ↔ Fiche 8 du Guide HCSP.

---

## 9. Boîte à outils : courriels types et formulaires

### 9.1 Bibliothèque de courriels types

Champs dynamiques éditables, **sans donnée nominative** : `[N° SI-VSS]`, `[Espèce et sérogroupe]`, `[Lieu de prélèvement]`, `[Date de prélèvement]`, `[Référence du prélèvement]`.
Actions : **Copier objet**, **Copier corps**, **Ouvrir dans la messagerie** (`mailto:`).
**Limites à signaler à l'utilisateur :** `mailto:` ne joint pas de pièce jointe et a une limite de longueur ; un rappel « Joindre le(s) formulaire(s) CNR » s'affiche avant l'ouverture. Le fichier Outlook original (`.msg`) peut être proposé en téléchargement s'il est fourni.

**Mél F6.5.1 — Vérification de la souche clinique** (de DD SE vers IDE CVAGS)
- **Objet :** N° SI VSS — Signalement souche environnementale — Demande vérification souche clinique
- **Corps :**
  Dossier SI-VSS n° [à compléter]
  Bonjour,
  Suite à la mise en évidence d'une souche environnementale, nous vous informons de l'identification suivante :
  • Espèce et sérogroupe : [à compléter]
  • Lieu de prélèvement : [à compléter]
  • Date de prélèvement : [à compléter]
  Nous vous remercions de bien vouloir :
  - vérifier et nous informer en retour de la disponibilité d'une souche clinique (espèce/sérogroupe) ;
  - dans le cas où les souches environnementale et clinique seraient de la même espèce et du même sérogroupe, nous retourner les 2 formulaires CNR ci-joints après avoir complété : la partie « renseignements épidémiologiques » de la fiche d'envoi de la souche environnementale par le laboratoire ; les parties « ARS » et « Référence du/des cas » de la fiche de demande de comparaison de souche par l'ARS.
  Nous nous chargerons de leurs envois aux destinataires concernés.
  Restant à votre disposition pour toute information complémentaire.
  Cordialement,

**Mél F6.5.2 — Vérification de la souche clinique après une exposition particulière** (de DD SE vers IDE CVAGS)
- **Objet :** N° SI VSS — Exposition Terreau/VNI/apnée sommeil/eau atypique — Demande vérification souche clinique
- **Corps :**
  Dossier SI-VSS n° [à compléter]
  Bonjour,
  Dans le cadre du suivi du dossier en cours, une exposition à du terreau / appareil d'apnée du sommeil / eaux atypiques a été relevée. Nous vous remercions de bien vouloir :
  - vérifier et nous informer en retour de la disponibilité d'une souche clinique (espèce/sérogroupe) ;
  - nous retourner le formulaire CNR ci-joint après avoir complété la partie « renseignements épidémiologiques ». Nous nous chargerons de le fournir au laboratoire qui sera chargé de l'envoyer au CNR.
  Restant à votre disposition pour toute information complémentaire.
  Cordialement,

**Mél F6.5.3 — Demande au laboratoire d'envoyer la souche environnementale** (de DD SE vers laboratoire)
- **Objet :** Envoi d'une souche environnementale de légionelles au CNR
- **Nos réf. :** SI-VSS n° [à compléter] — **PJ :** formulaire à envoyer au CNR avec la souche environnementale
- **Corps :**
  Madame, Monsieur,
  Dans le cadre de l'investigation menée par l'ARS Occitanie, nous vous remercions de transmettre au Centre national de référence (CNR) des légionelles la souche environnementale isolée à partir du prélèvement référencé [référence du prélèvement].
  Nous vous invitons à compléter les rubriques qui vous concernent dans le formulaire prérempli joint à ce courriel, puis à joindre ce formulaire à l'envoi de la souche.
  Une fois l'envoi effectué, merci de nous confirmer la date d'expédition par retour de courriel.
  Cordialement,

Chaque courriel affiche : *expéditeur → destinataire*, *quand l'utiliser* (lien vers le bloc du logigramme), *pièces jointes à ne pas oublier*, et un lien « Retour au logigramme ».
Le nom « ARS Occitanie » dans F6.5.3 vient de `settings.arsName` (réutilisable pour une autre région).

### 9.2 Visionneuse de formulaires annotés

Deux formulaires du CNR des légionelles (Hospices Civils de Lyon). Affichage du formulaire (image ou PDF fourni) avec **zones colorées par acteur**, légende et infobulles d'aide.

**Formulaire 1 — Envoi de souches environnementales pour typage moléculaire (à la demande de l'ARS)**
| Zone | À remplir par | Contenu et aide |
|---|---|---|
| Laboratoire expéditeur (cachet, biologiste, e-mail, tél., date d'envoi) | Laboratoire expéditeur | Transport à température ambiante ; réplicage d'une colonie par milieu gélosé (croissance visible lors de l'envoi) |
| Pour chaque souche environnementale (référence interne, identification Lp1 / Lp2-14 / non *pneumophila*, dates de prélèvement et d'isolement, nature du prélèvement, point et site de prélèvement) | Laboratoire expéditeur | — |
| Renseignements épidémiologiques (cas isolé / cas groupés ; souche envoyée à la demande de l'ARS de la région : Occitanie + département ; coordonnées du correspondant : personne en charge du signal à la CVAGS, personne en charge de l'enquête à la DD ; **référence CNR des souches cliniques, numéro à 12 chiffres fourni par la CVAGS** ; coordonnées du laboratoire ayant isolé les souches cliniques) | **CVAGS** (pré-remplissage) | Seules les souches issues de prélèvements environnementaux dans le cadre d'investigations épidémiologiques et pour lesquelles une ou des souches cliniques ont été isolées seront typées |

**Formulaire 2 — Demande de typage et de comparaison de souches de légionelles d'origine clinique et environnementale**
| Zone | À remplir par | Contenu et aide |
|---|---|---|
| ARS (ARS, délégation territoriale, correspondant, courrier adressé à, adresse, tél., fax, e-mail BAL Alerte ou BAL nominative CVAGS, date de la demande) | **CVAGS** (pré-remplissage) | Les coordonnées viennent des **paramètres de l'organisation** (`settings`), jamais en dur |
| Référence du ou des cas (type : souche / prélèvement pulmonaire / ADN ; date de naissance ; lieu d'hospitalisation ; référence CNR à demander à SpF ; code anonymat) | **CVAGS** (pré-remplissage) | Informations à retrouver sur le questionnaire d'investigation si le cas est déclaré en Occitanie. **Ne jamais saisir ces données dans l'application** |
| Prélèvements environnementaux (souches environnementales / terreau ou assimilé / source d'eau atypique ; sites d'isolement et informations complémentaires ; coordonnées du laboratoire ou de la structure qui envoie) | **DD SE** | Exemple de précision : jacuzzi d'un établissement / douche d'une chambre d'EHPAD |

**Consigne de retour des résultats (encadré rouge du source) :** le CNR envoie ses courriers réponses via **Bluefiles** à l'adresse mél indiquée dans le formulaire → y mettre comme correspondant la personne de la CVAGS **et** de la DD SE en charge du suivi, et indiquer la BAL du service SE et la BAL Alerte.

---

## 10. Financement (Étape 5 de la Fiche 6)

Présenté comme **mini-logigramme + encart de règles**, accessible depuis le bouton de pied de page « ↗ Financement » (dans le logigramme source, c'est un lien d'annexe, pas une ligne de la grille).

**Règles de prise en charge**
- Frais de prélèvements environnementaux et analyses associées : **à la charge du gestionnaire de la source potentielle incriminée** (à titre exceptionnel, certaines analyses peuvent être prises en charge par l'ARS — cf. fiche cas groupés / fiche 5 commande d'analyses).
- Frais de port de la **souche environnementale** vers le CNR (comparaison de souches) : **peuvent être pris en charge par l'ARS**.
- Frais de port d'un **prélèvement de terreau ou d'eau de VNI / appareil d'apnée du sommeil / eaux atypiques** : **à la charge du gestionnaire** de la source potentielle incriminée.

**Circuit en cas de demande de prise en charge des frais de port de la souche environnementale**
1. **DD SE** informe la **CME** de la DSP (pôle SE) par mél : n° SI-VSS du cas + coordonnées du laboratoire + devis/facture des frais de port + les 2 formulaires envoyés au CNR.
2. **CME** soumet la demande à la **direction**.
3. En cas d'accord : la CME fait le relais avec l'**UAR** de la DSP ; la **DD SE** est informée de l'accord pour prévenir le laboratoire.
4. Le **bon de commande** est envoyé au laboratoire par la **DFM**.
5. Après réception de la facture par l'ARS, la CME ou l'UAR demande à la **DD SE** de renseigner l'**ASR** (attestation de service rendu) pour lancer le paiement.

---

## 11. Exigences UI/UX

- **Lisibilité :** typographie sans-serif, contrastes élevés, fonds pastel doux pour les couloirs.
- **Fil d'Ariane persistant :** `Accueil > Procédure Légionellose > Fiche 6 > Procédure classique` ; bouton « Retour au logigramme » depuis toute annexe.
- **Barre d'état du fascicule :** statut (Démonstration / Projet / Validé), version, date de mise à jour, lien vers les documents sources.
- **Filigrane « PROJET »** sur écran (discret) et à l'impression tant que le statut n'est pas `valide`.
- **Responsive :** poste de travail d'abord (1440 px), repli lisible sur tablette ; le logigramme défile horizontalement dans son conteneur.
- **Impression / PDF :** chaque vue exportable ; logigramme en A4 paysage, procédure écrite en A4 portrait ; en-tête avec titre, version, date.
- **États à prévoir :** vide, chargement, erreur d'import JSON (message clair indiquant le champ fautif), conflit de version.

---

## 12. Sécurité et confidentialité

- Application **100 % locale**, aucun envoi de données, aucune télémétrie.
- **Aucune donnée de patient** : les champs de courriels et formulaires n'acceptent que des références de dossier (`N° SI-VSS`), jamais de nom, date de naissance ou lieu d'hospitalisation. Un avertissement s'affiche dans la visionneuse de formulaires.
- Import JSON : validation de schéma (Zod), nettoyage HTML (DOMPurify), refus des fichiers dépassant une taille raisonnable.
- Coordonnées de l'ARS, BAL et adresses : **paramètres de l'organisation**, modifiables, pas dans le code.
- Sauvegarde automatique locale + **export manuel recommandé** (rappel après modification).
- Journal des modifications dans le Studio (date, module, nature, auteur local facultatif).

---

## 13. Plan de livraison pour Hermès

**Étape 0 — Préparation de l'environnement (commandes à copier-coller)**
```bash
node -v
mkdir -p ~/Projets/Fascicules-SP && cd ~/Projets/Fascicules-SP
npm create vite@latest . -- --template react-ts
npm install
npm install lucide-react zod dompurify idb
npm install -D tailwindcss @tailwindcss/vite vite-plugin-singlefile vitest
npm run dev
```

**Étape 1 — Modèle de données** : types, schéma Zod, chargement du JSON pilote (Fiche 6 seulement), test d'import/export.
**Étape 2 — Moteur de logigramme** : grille de couloirs, blocs, flèches, onglets de variantes.
**Étape 3 — Interactivité** : tiroir vers la procédure écrite, navigation bidirectionnelle, bascule vers la vue tableau.
**Étape 4 — Boîte à outils** : courriels (copier / mailto), visionneuse de formulaires annotés, financement.
**Étape 5 — Aides à l'assimilation** : filtre « Je suis… », matrice « Qui fait quoi », parcours guidé, aide-mémoire imprimable.
**Étape 6 — Studio** : constructeur de logigramme, éditeur de procédure, contrôle de couverture, journal.
**Étape 7 — Modules Fiche 4 et Phases I-II-III** : à charger depuis les documents sources dès qu'ils sont fournis.
**Étape 8 — Impression, accessibilité, build mono-fichier** :
```bash
npm run build
open dist/index.html
```

À la fin de chaque étape : message court indiquant **ce qui a été fait, la commande pour le voir fonctionner, et le test de validation**.

---

## 14. Critères d'acceptation

- [ ] La Fiche 6 s'affiche avec ses **2 variantes** (classique, expositions particulières), 4 couloirs, couleurs et badges `ARS INTERNE` / `EXTERNE`.
- [ ] Chaque bloc ouvre le(s) bon(s) paragraphe(s) de la procédure écrite, surligné(s), avec colonnes Qui et Outils.
- [ ] Les 3 courriels types se copient et s'ouvrent dans la messagerie ; le rappel de pièce jointe s'affiche.
- [ ] Les 2 formulaires CNR s'affichent avec zones par acteur (CVAGS, DD SE, laboratoire) et infobulles.
- [ ] Le filtre « Je suis DD SE » ne met en avant que les blocs DD SE et liste « Mes actions » dans l'ordre.
- [ ] La matrice « Qui fait quoi » est générée automatiquement et imprimable.
- [ ] Le contrôle de couverture signale le paragraphe p3 non relié au logigramme et le renvoi « point 7 » erroné du texte source.
- [ ] Le fascicule affiche le statut « Projet » et le filigrane tant que non validé.
- [ ] Export JSON puis réimport : fascicule identique.
- [ ] Impression : logigramme sur une page A4 paysage lisible.
- [ ] Aucune requête réseau sortante (vérifiable dans l'onglet Réseau du navigateur).
- [ ] Navigation clavier complète et contrastes conformes.

---

## 15. Registre des points à valider avec le référent de la procédure

| # | Constat dans les documents sources | Action proposée |
|---|---|---|
| 1 | Le PDF porte le filigrane « PROJET » | Gérer statut/version ; confirmer la version de référence |
| 2 | Étape 3 (expositions particulières) renvoie au « point 7 Étape 2 », alors que les modalités détaillées sont au **point 5** | Corriger le renvoi dans la source ; l'application le signale |
| 3 | Le **point 3** (information de SpF sur la souche clinique au CNR) est dans le texte mais **absent du logigramme** | Ajouter un bloc ou confirmer l'omission volontaire |
| 4 | Le logigramme « Expositions particulières » s'arrête au CNR : pas de réception du résultat (Étape 4) ni de financement | Ajouter un lien de suite vers l'Étape 4, confirmer l'applicabilité |
| 5 | Pour les expositions particulières, le point 4 dit « dans tous les cas » (VNI/apnée/eaux atypiques) alors que le point 5 dit « en cas de souche clinique disponible » | Clarifier la condition exacte |
| 6 | Le financement apparaît comme **étape 5 écrite** mais comme **lien d'annexe** dans le logigramme | Conserver le lien d'annexe (choix de la v2) ou ajouter une ligne 5 |
| 7 | Incohérences de forme : EHPAD / Ehapd, « ad'hoc », « mél » / « courriel », BAL / Bal | Harmoniser dans la source |
| 8 | Sigles non développés dans les sources : **CME, UAR, DFM** (et à confirmer : **IDE**) | Fournir le glossaire officiel |
| 9 | Adresse et coordonnées de l'ARS écrites en exemple dans le formulaire | Les gérer comme paramètres, à confirmer |
| 10 | Seuils et norme de référence pour la Fiche 4 (v1 : valeurs et norme citées sans source) | Reprendre uniquement du document source |
| 11 | Contenus de la Fiche 4 et des Phases I-II-III non fournis | Transmettre les documents pour la prochaine itération |

---

## 16. Glossaire initial *(à compléter et valider)*

| Sigle | Signification |
|---|---|
| ARS | Agence régionale de santé |
| CVAGS | Cellule de veille, d'alerte et de gestion sanitaires |
| DD SE | Délégation départementale — service santé-environnement |
| DSP SE | Direction de la santé publique — pôle santé-environnement |
| SpF | Santé publique France |
| CNR | Centre national de référence des légionelles (Hospices Civils de Lyon) |
| SI-VSS | Système d'information de veille et de sécurité sanitaire |
| HCSP | Haut Conseil de la santé publique |
| EHPAD | Établissement d'hébergement pour personnes âgées dépendantes |
| VNI | Ventilation non invasive |
| BAL | Boîte aux lettres (électronique) |
| ASR | Attestation de service rendu |
| IDE | À confirmer (rôle au sein de la CVAGS) |
| CME, UAR, DFM | À confirmer (circuit de financement, §10) |

---

## 17. Hors périmètre de la v1

Saisie de cas ou de données patients, connexion à SI-VSS ou à la messagerie, envoi automatique de courriels, authentification multi-utilisateurs, hébergement en ligne.

## 18. Évolutions possibles

Quiz et suivi de progression, mode relecture avec commentaires, comparaison de deux versions d'un fascicule, bibliothèque de modèles (arboviroses, rougeole, gale, TIAC, CO), export vers un format partageable en intranet.
