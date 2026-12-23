from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Topic:
    slug: str
    nav_label: str
    title: str
    blurb: str
    template: str
    is_home: bool = False
    image: str = ""
    # Where the subject sits in `image`, as a CSS object-position. Both places the photo
    # appears (the page header and the home card) crop it to a wide band, so a portrait
    # shot with its subject off-centre is lost at the default 50% 45%.
    image_position: str = "50% 45%"
    cta_label: str = "Ver más"
    # What search engines and link previews show for the page (`<title>`, meta
    # description, og/twitter). Defaults only: the owner edits both under "Buscadores
    # y redes". Written from the page's own copy, never from facts the site does not
    # state. The home page uses the `seo.*` fields instead.
    seo_title: str = ""
    seo_description: str = ""
    # schema.org type of the page in its JSON-LD: CollectionPage for the pages that
    # list a set of items (the rumbos, the seminars), WebPage otherwise. No page lists
    # dated events, so none of them is an Event.
    schema_type: str = "WebPage"
    # Public URL segment, in Spanish because it is what people search and read. `slug`
    # stays the internal key: the visibility rows and the editable-copy keys in the
    # database are stored under it, so renaming a slug would orphan the owner's edits.
    url: str = ""
    # The path this page was published at before it had a Spanish URL; it redirects.
    legacy_path: str = ""
    # Published, but with nothing on it yet ("Estamos preparando esta sección"). Kept
    # out of the sitemap and marked noindex; clear it when the page gets real content.
    pending: bool = False
    # Reference pages are linked from the home cards and the footer, not the top nav.
    in_nav: bool = True

    @property
    def endpoint(self) -> str:
        return "index" if self.is_home else f"topic_{self.slug.replace('-', '_')}"

    @property
    def path(self) -> str:
        return "/" if self.is_home else f"/{self.url or self.slug}"


TOPICS: list[Topic] = [
    Topic(
        slug="about",
        nav_label="Sobre la Juana María",
        title="Sobre la Juana María",
        blurb="La historia del barco y de su clase, y sus apariciones en pantalla.",
        template="index.html",
        is_home=True,
    ),
    Topic(
        slug="routes",
        url="rumbos",
        legacy_path="/routes",
        nav_label="Los rumbos",
        title="Los rumbos de la Juana María",
        blurb="Los rumbos que toma el barco al salir al Río de la Plata.",
        template="topics/routes.html",
        image="aerial/sailing-away",
        cta_label="Ver los rumbos",
        seo_title="Navegar desde San Isidro: Delta, Buenos Aires y Uruguay",
        seo_description=(
            "Desde San Isidro, la Juana María navega hacia el atardecer frente a Buenos "
            "Aires, fondea en el Delta del Paraná o cruza a la Banda Oriental."
        ),
        schema_type="CollectionPage",
    ),
    Topic(
        slug="crew-program",
        url="tripulantes",
        legacy_path="/crew-program",
        nav_label="Programa de tripulantes",
        title="Programa de tripulantes",
        blurb="Súmate como tripulante a bordo: cómo es y cómo anotarse.",
        template="topics/crew-program.html",
        image="on-deck/deck-sunrise",
        cta_label="Quiero ser tripulante",
        seo_title="Navegar en velero por el Río de la Plata — Juana María",
        seo_description=(
            "Súmate por un día a la tripulación de un velero clásico de 1941 en San Isidro. "
            "Sin experiencia previa; sólo se comparten los gastos operativos."
        ),
    ),
    Topic(
        slug="historic-sailings",
        url="navegaciones-historicas",
        legacy_path="/historic-sailings",
        nav_label="Navegación histórica",
        title="Navegación histórica",
        blurb="Réplicas de derroteros históricos, con historiadores a bordo.",
        template="topics/historic-sailings.html",
        image="heritage/sail-plan-campos",
        image_position="50% 72%",
        cta_label="Ver más",
        seo_title="Navegación histórica en el Río de la Plata — Juana María",
        seo_description=(
            "Cada mes, la Juana María navega rumbos marcados por efemérides —Garay, "
            "Cevallos, Brown, Vito Dumas— con historiadores e historiadoras a bordo."
        ),
    ),
    Topic(
        slug="seminars",
        url="seminarios",
        legacy_path="/seminars",
        nav_label="Seminarios a bordo",
        title="Seminarios a bordo",
        blurb="Seminarios de náutica a cargo de especialistas, sobre cubierta.",
        template="topics/seminars.html",
        image="details/lamp-and-barometer",
        image_position="62% 24%",
        cta_label="Ver los seminarios",
        seo_title="Seminarios de navegación a vela y sextante — Juana María",
        seo_description=(
            "Seminarios a bordo de la Juana María: navegación por estima, astronómica y "
            "satelital, maniobra con mesana, trinquetilla y orza, e historia naval."
        ),
        schema_type="CollectionPage",
    ),
    Topic(
        slug="reading-circle",
        url="ciclo-de-lectura",
        legacy_path="/reading-circle",
        pending=True,
        nav_label="Ciclo de lectura",
        title="Ciclo de lectura",
        blurb="Un ciclo de lectura a bordo de la Juana María.",
        template="topics/reading-circle.html",
        image="interior/books-aboard",
        image_position="50% 68%",
        cta_label="Ver el ciclo",
        seo_title="Ciclo de lectura a bordo — Juana María",
        seo_description=(
            "Un ciclo de lectura a bordo de la Juana María, ballenera de madera de 1941 "
            "que navega el Río de la Plata desde el Yacht Club San Isidro."
        ),
    ),
    Topic(
        slug="other-activities",
        url="otras-actividades",
        legacy_path="/other-activities",
        pending=True,
        nav_label="Otras actividades",
        title="Otras actividades a bordo",
        blurb="Otras propuestas y actividades que ocurren sobre cubierta.",
        template="topics/other-activities.html",
        image="details/bronze-vent",
        image_position="38% 22%",
        cta_label="Ver más",
        seo_title="Otras actividades a bordo — Juana María",
        seo_description=(
            "Otras propuestas y actividades sobre la cubierta de la Juana María, ballenera "
            "de doble proa de 1941 que sigue navegando el Río de la Plata."
        ),
    ),
    Topic(
        slug="ballenera",
        url="ballenera-rioplatense",
        nav_label="Qué es una ballenera",
        title="Qué es una ballenera rioplatense",
        blurb="Doble proa, poco calado y orza rebatible: un velero pensado para este río.",
        template="topics/guide.html",
        image="aerial/overhead-01",
        cta_label="Conocer el tipo",
        in_nav=False,
        seo_title="Qué es una ballenera rioplatense: historia y diseño",
        seo_description=(
            "La ballenera rioplatense es un velero de doble proa, poco calado y orza "
            "rebatible. Su origen, su diseño y por qué se llama así."
        ),
    ),
    Topic(
        slug="manuel-campos",
        nav_label="Manuel M. Campos",
        title="Manuel M. Campos, diseñador naval",
        blurb="El dibujante de la Juana María y del LEHG II de Vito Dumas.",
        template="topics/guide.html",
        image="details/plaque-closeup",
        cta_label="Leer su historia",
        in_nav=False,
        seo_title="Manuel M. Campos: diseñador del LEHG II y las balleneras",
        seo_description=(
            "Manuel M. Campos (1894–1987) dibujó el LEHG II de Vito Dumas y las balleneras "
            "rioplatenses. Su obra, vista desde la Juana María, de 1941."
        ),
    ),
]

HOME_TOPIC: Topic = next(t for t in TOPICS if t.is_home)
TOGGLEABLE_TOPICS: list[Topic] = [t for t in TOPICS if not t.is_home]

# What a topic is until the owner saves something about it in /admin/topics.
_ENABLED_BY_DEFAULT = {"crew-program", "ballenera", "manuel-campos"}
DEFAULT_ENABLED: dict[str, bool] = {t.slug: t.slug in _ENABLED_BY_DEFAULT for t in TOGGLEABLE_TOPICS}


def get_topic(slug: str) -> Topic | None:
    return next((t for t in TOPICS if t.slug == slug), None)
