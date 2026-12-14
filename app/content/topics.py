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

    @property
    def endpoint(self) -> str:
        return "index" if self.is_home else f"topic_{self.slug.replace('-', '_')}"

    @property
    def path(self) -> str:
        return "/" if self.is_home else f"/{self.slug}"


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
        nav_label="Los rumbos",
        title="Los rumbos de la Juana María",
        blurb="Los rumbos que toma el barco al salir al Río de la Plata.",
        template="topics/routes.html",
        image="aerial/sailing-away",
        cta_label="Ver los rumbos",
        seo_title="Los rumbos: Buenos Aires, Delta y Uruguay — Juana María",
        seo_description=(
            "Desde San Isidro, la Juana María navega hacia el atardecer frente a Buenos "
            "Aires, fondea en el Delta del Paraná o cruza a la Banda Oriental."
        ),
        schema_type="CollectionPage",
    ),
    Topic(
        slug="crew-program",
        nav_label="Programa de tripulantes",
        title="Programa de tripulantes",
        blurb="Súmate como tripulante a bordo: cómo es y cómo anotarse.",
        template="topics/crew-program.html",
        image="on-deck/deck-sunrise",
        cta_label="Quiero ser tripulante",
        seo_title="Programa de tripulantes — Juana María",
        seo_description=(
            "Súmate un día a la tripulación de la Juana María, ballenera de 1941, en el "
            "Río de la Plata. Sin experiencia previa; sólo se comparten gastos operativos."
        ),
    ),
    Topic(
        slug="historic-sailings",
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
        nav_label="Seminarios a bordo",
        title="Seminarios a bordo",
        blurb="Seminarios de náutica a cargo de especialistas, sobre cubierta.",
        template="topics/seminars.html",
        image="details/lamp-and-barometer",
        image_position="62% 24%",
        cta_label="Ver los seminarios",
        seo_title="Seminarios de navegación a bordo — Juana María",
        seo_description=(
            "Seminarios a bordo de la Juana María: navegación por estima, astronómica y "
            "satelital, maniobra con mesana, trinquetilla y orza, e historia naval."
        ),
        schema_type="CollectionPage",
    ),
    Topic(
        slug="reading-circle",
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
]

HOME_TOPIC: Topic = next(t for t in TOPICS if t.is_home)
TOGGLEABLE_TOPICS: list[Topic] = [t for t in TOPICS if not t.is_home]

DEFAULT_ENABLED: dict[str, bool] = {t.slug: (t.slug == "crew-program") for t in TOGGLEABLE_TOPICS}


def get_topic(slug: str) -> Topic | None:
    return next((t for t in TOPICS if t.slug == slug), None)
