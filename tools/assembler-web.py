#!/usr/bin/env python3
"""Assemble les maquettes Stitch de LegioFlow en un site local navigable.

Source : design/stitch/stitch_legioflow/*/code.html (exports Stitch, liens morts)
Sortie : web/*.html (liens réparés, navigation fonctionnelle)

Relancer ce script après toute modification des maquettes.
"""
import re
import pathlib
import shutil

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "design" / "stitch" / "stitch_legioflow"
OUT = ROOT / "web"

PAGES = {
    "accueil_fascicules_de_sant_publique": "index.html",
    "fiche_6_logigramme_couloirs_proc_dure_classique": "logigramme.html",
    "fiche_6_proc_dure_crite_int_grale": "procedure-ecrite.html",
    "bo_te_outils_courriels_types_f6.5.1_f6.5.3": "courriels.html",
    "bo_te_outils_formulaires_cnr_annot_s": "formulaires.html",
    "fiche_6_financement_tape_5": "financement.html",
}

REWRITES = [
    ("../accueil/Accueil.html", "index.html"),
    ("../fiche-6-logigramme/Fiche6Logigramme.html", "logigramme.html"),
    ("../boite-outils-courriels/BoiteOutilsCourriels.html", "courriels.html"),
    ("../boite-outils-formulaires/BoiteOutilsFormulaires.html", "formulaires.html"),
]

LINK_CLASS = (
    "inline-flex items-center gap-gutter-xs px-3 py-1.5 rounded-sm text-light-primary "
    "bg-light-surface-container-lowest border border-light-outline-variant "
    "hover:bg-light-surface-container-low font-label text-label-lg no-underline"
)


def href_to_a(button_html: str, href: str) -> str:
    """Transforme un <button ...>...</button> en <a href> en gardant ses classes."""
    m = re.match(r"<button\b([^>]*)>(.*)</button>$", button_html, re.S)
    if not m:
        return button_html
    attrs, inner = m.group(1), m.group(2)
    attrs = re.sub(r'\s*type="button"', "", attrs)
    attrs = re.sub(r'\s*data-component-(id|type|variant)="[^"]*"', "", attrs)
    return f'<a href="{href}"{attrs}>{inner}</a>'


def build_accueil(html: str) -> str:
    def fix_article(match: re.Match) -> str:
        art = match.group(0)
        demo = 'data-status="demonstration"' in art

        def fix_btn(b: re.Match) -> str:
            if not demo:
                return href_to_a(b.group(0), "logigramme.html")
            btn = b.group(0)
            btn = btn.replace(
                '<button ',
                '<button disabled aria-disabled="true" '
                'title="Fascicule de démonstration — document source non fourni" ',
                1,
            )
            btn = btn.replace("hover:bg-light-primary-container", "")
            btn = btn.replace("active:opacity-90", "")
            btn = btn.replace("bg-light-primary", "bg-light-surface-container-high")
            btn = btn.replace("text-light-on-primary", "text-light-on-surface-variant")
            return btn

        return re.sub(
            r'<button\b[^>]*data-component-id="button-primary"[^>]*>.*?</button>',
            fix_btn,
            art,
            flags=re.S,
        )

    html = re.sub(r"<article\b.*?</article>", fix_article, html, flags=re.S)
    return html


def build_logigramme(html: str) -> str:
    # 1. Lien « Procédure écrite intégrale » à côté des onglets de variantes.
    link = (
        f'<a href="procedure-ecrite.html" class="{LINK_CLASS} self-start">'
        '<span class="material-symbols-outlined text-title-md" aria-hidden="true">article</span>'
        "↗ Procédure écrite intégrale</a>\n          "
    )
    html = html.replace(
        '<div data-component-id="tabs-with-icon"',
        link + '<div data-component-id="tabs-with-icon"',
        1,
    )

    # 2. Onglet « Expositions particulières » : variante non encore fournie.
    html = html.replace(
        '<button role="tab" id="tab-particuliere" aria-selected="false" tabindex="-1"',
        '<button role="tab" id="tab-particuliere" aria-selected="false" aria-disabled="true" '
        'title="Variante « Expositions particulières » : contenu non encore intégré" tabindex="-1"',
        1,
    )

    # 3. Boutons de pied de page -> pages réelles (repérés par leur icône).
    footer_map = {
        "euro": "financement.html",
        "description": "formulaires.html#fiche-comparaison",
        "biotech": "formulaires.html#fiche-envoi",
    }
    for icon, href in footer_map.items():
        pattern = re.compile(
            r'<button type="button"([^>]*)>(?:(?!</button>).)*?' + icon + r"(?:(?!</button>).)*?</button>",
            re.S,
        )
        html = pattern.sub(lambda m, h=href: href_to_a(m.group(0), h), html, count=1)

    # 4. Tiroir latéral : « mél type » et « formulaires CNR ».
    html = re.sub(
        r'<button id="drawer-mail-btn"([^>]*)>(.*?)</button>',
        lambda m: href_to_a(f'<button id="drawer-mail-btn"{m.group(1)}>{m.group(2)}</button>', "courriels.html"),
        html,
        count=1,
        flags=re.S,
    )
    html = html.replace(
        '<button type="button" class="w-full inline-flex items-center justify-between gap-gutter-sm '
        "px-gutter-md py-2 rounded bg-light-surface-container-lowest text-light-on-surface border "
        'border-light-outline-variant hover:bg-light-surface-container-low transition-colors duration-state-change">',
        '<a href="formulaires.html" class="w-full inline-flex items-center justify-between gap-gutter-sm '
        "px-gutter-md py-2 rounded bg-light-surface-container-lowest text-light-on-surface border "
        'border-light-outline-variant hover:bg-light-surface-container-low transition-colors duration-state-change no-underline">',
        1,
    )
    # fermeture du même bouton (le seul footer secondaire du tiroir)
    html = html.replace(
        '<span class="material-symbols-outlined text-title-md" aria-hidden="true">chevron_right</span>\n'
        "          </button>",
        '<span class="material-symbols-outlined text-title-md" aria-hidden="true">chevron_right</span>\n'
        "          </a>",
        1,
    )

    # 5. Lien profond #Cxx : ouvrir le bloc demandé depuis la procédure écrite.
    deep_link = """
  <script>
    (function () {
      function openFromHash() {
        var id = (location.hash || '').replace('#', '');
        if (!id) return;
        var el = document.querySelector('.flow-node[data-node="' + id + '"]');
        if (!el) return;
        el.scrollIntoView({ block: 'center' });
        el.click();
      }
      window.addEventListener('load', function () { setTimeout(openFromHash, 300); });
      window.addEventListener('hashchange', openFromHash);
    })();
  </script>
</body>"""
    html = html.replace("</body>", deep_link, 1)
    return html


NODE_FOR_LABEL = [
    ("C1.1", "C1.1"),
    ("C1.2", "C1.2"),
    ("C1.4", "C1.4"),
    ("C3.1", "C3.1"),
    ("C2.1", "C2.1"),
    ("C3.4", "C3.4"),
    ("C4.1", "C4.1"),
    ("C4.3", "C4.3"),
]


def build_procedure(html: str) -> str:
    def add_hash(m: re.Match) -> str:
        tag = m.group(0)
        label = re.sub(r"<[^>]+>", " ", tag)
        for needle, node in NODE_FOR_LABEL:
            if needle in label:
                return tag.replace('href="logigramme.html"', f'href="logigramme.html#{node}"')
        return tag

    return re.sub(r'<a\b[^>]*href="logigramme.html"[^>]*>.*?</a>', add_hash, html, flags=re.S)


def build_courriels(html: str) -> str:
    anchors = ["mail-f651", "mail-f652", "mail-f653"]
    for anchor in anchors:
        html = re.sub(
            r'<article class="bg-light-surface-container-lowest',
            f'<article id="{anchor}" class="scroll-mt-24 bg-light-surface-container-lowest',
            html,
            count=1,
        )
    return html


def build_formulaires(html: str) -> str:
    html = html.replace(
        '<section id="panel-form-1"',
        '<section id="panel-form-1"',
        1,
    )
    # Ancres d'arrivée (#fiche-envoi / #fiche-comparaison) sans toucher aux ids
    # utilisés par le script d'onglets.
    html = re.sub(
        r'(<section id="panel-form-1"[^>]*>)',
        r'\1<span id="fiche-envoi" class="block scroll-mt-24"></span>',
        html,
        count=1,
    )
    html = re.sub(
        r'(<section id="panel-form-2"[^>]*>)',
        r'\1<span id="fiche-comparaison" class="block scroll-mt-24"></span>',
        html,
        count=1,
    )
    deep_link = """
  <script>
    (function () {
      function openFromHash() {
        var h = (location.hash || '').replace('#', '');
        var tab = h === 'fiche-comparaison' ? document.getElementById('tab-form-2')
                : h === 'fiche-envoi' ? document.getElementById('tab-form-1') : null;
        if (tab) tab.click();
      }
      window.addEventListener('load', function () { setTimeout(openFromHash, 250); });
    })();
  </script>
</body>"""
    return html.replace("</body>", deep_link, 1)


BUILDERS = {
    "index.html": build_accueil,
    "logigramme.html": build_logigramme,
    "procedure-ecrite.html": build_procedure,
    "courriels.html": build_courriels,
    "formulaires.html": build_formulaires,
}


def main() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    for src_dir, name in PAGES.items():
        html = (SRC / src_dir / "code.html").read_text(encoding="utf-8")
        for old, new in REWRITES:
            html = html.replace(old, new)
        builder = BUILDERS.get(name)
        if builder:
            html = builder(html)
        (OUT / name).write_text(html, encoding="utf-8")
        print(f"  {name:22s} <- {src_dir}")
    index = OUT / "index.html"
    if index.exists():
        print(f"\nOK — {len(list(OUT.glob('*.html')))} pages dans {OUT}")


if __name__ == "__main__":
    main()
