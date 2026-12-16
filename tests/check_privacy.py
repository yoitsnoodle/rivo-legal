"""Run offline with python3 -I tests/check_privacy.py. No third-party packages."""
from html.parser import HTMLParser
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.stack, self.sections, self.links, self.words = [], [], [], []
        self.language = None
        self.feed(path.read_text(encoding="utf-8"))
        self.close()
        if self.stack:
            raise ValueError(f"{path} has unclosed elements {self.stack}")
        self.text = " ".join("".join(self.words).split()).casefold()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "html":
            self.language = attrs.get("lang")
        if tag == "a" and "lang" in attrs:
            self.links.append((attrs["lang"], attrs.get("href")))
        if tag in ("h1", "h2", "h3", "li") or attrs.get("class") == "faq-item":
            self.sections.append(tag)
        if tag not in ("meta", "br", "link", "img", "hr", "input"):
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if not self.stack or self.stack.pop() != tag:
            raise ValueError(f"Unexpected closing {tag} at {self.getpos()}")

    def handle_data(self, data):
        if "body" in self.stack:
            self.words.append(data)


# Wording checks guard the specific contradictions found in the previous pages.
OBSOLETE = (
    "people you follow who follow you back", "anyone who can see the log can see it",
    "only followers you approve", "log meals privately on your phone",
    "the logs you made on that device are added", "your followers' feeds",
    "personas que sigues y que te siguen", "personas que sigues y te siguen de vuelta",
    "solo los seguidores que apruebes", "registrar comidas en privado en tu teléfono",
    "esos registros se agregan", "el feed de tus seguidores",
    "follow request", "make your whole account private", "account is private",
    "on a private account", "private accounts are counted", "may resume after unblocking",
    "trip crew membership can resume", "turns off creator mode", "main photo and date",
    "solicitud de seguimiento", "solicitudes para seguirte", "cuenta privada",
    "cuentas privadas", "si tu cuenta es privada", "puede reanudarse",
    "podrías recuperar el acceso al grupo", "desactiva el perfil de creador",
)
ALL_PAGES = (
    ("regular and creator", "regular y creador"),
    ("only food photos and dish names", "solo ven fotos de comida y nombres de platillos"),
    ("ratings, restaurant names and captions", "calificaciones, nombres de restaurantes y descripciones"),
    ("regular limits immediately", "límites de regular se aplican de inmediato"),
    ("explicitly turn creator on again", "activar creador de nuevo"),
    ("previously restricted meals stay restricted", "las comidas protegidas mantienen sus restricciones"),
    ("explicit consent from the creator and every tagged person", "consentimiento explícito del creador y de cada persona etiquetada"),
    ("in the creator’s circle and able to see the photo", "en el círculo del creador y poder ver la foto"),
    ("withdraw consent", "retirar su consentimiento"),
    ("require fresh consent", "hace falta un nuevo consentimiento"),
)
PRIVACY_AND_SUPPORT = (
    ("former private accounts become regular", "las cuentas que eran privadas pasan a ser de tipo regular"),
    ("logs, photos, followers and circle", "registros, fotos, seguidores y círculo"),
    ("verified rivo account", "cuenta verificada de rivo"),
    ("a draft or a batch", "un borrador o varios registros"),
    ("offline", "sin conexión"),
    ("older guest entries", "registros antiguos de invitados"),
    ("pending, declined, canceled or failed", "pendientes, rechazadas, canceladas o fallidas"),
    ("blocked pairs", "bloqueo entre ellas"),
    ("both follows", "ambos se siguen como antes"),
    ("only your follow", "solo tú dejas de seguir"),
    ("asks you to confirm that both of you will lose access", "te pide confirmar que ambos perderán el acceso"),
    ("new request and acceptance", "enviar y aceptar una nueva solicitud"),
    ("no meals to either home tab", "ninguna de las dos pestañas de inicio"),
    ("creators you follow", "creadores que sigues"),
    ("+1 photos", "fotos +1"),
    ("personal coordinates", "coordenadas personales"),
    ("recipes do not share a location", "las recetas no comparten ubicación"),
    ("may still be pending", "puede quedar pendiente"),
    ("current permission", "permiso vigente"),
    ("does not tell the other person", "no le dice a la otra persona"),
    ("unblocking never restores circle", "desbloquear no restaura el círculo"),
    ("read or edit their guide", "leer ni editar su guía"),
    ("previous contributions stay in the guide", "las aportaciones anteriores se conservan en la guía"),
    ("new personal invitation and the other person must accept", "nueva invitación personal y la otra persona debe aceptarla"),
    ("a shared link cannot replace", "un enlace compartido no sustituye"),
    ("ingredients and instructions", "ingredientes e instrucciones"),
    ("address fields", "campos de dirección"),
)


class PrivacyDrafts(unittest.TestCase):
    def test_pages(self):
        for stem in ("privacy-policy", "support", "terms-of-use"):
            names = (f"{stem}.html", f"{stem}-es.html")
            pages = [Page(ROOT / name) for name in names]
            self.assertEqual(pages[0].sections, pages[1].sections, stem)
            for index, page in enumerate(pages):
                with self.subTest(page=names[index]):
                    self.assertEqual(page.language, ("en", "es")[index])
                    self.assertIn((("es", "en")[index], names[1-index]), page.links)
                    for old in OBSOLETE:
                        self.assertFalse(old in page.text, f"Stale wording: {old}")
                    required = ALL_PAGES
                    if stem != "terms-of-use":
                        required += PRIVACY_AND_SUPPORT
                    for pair in required:
                        self.assertTrue(pair[index] in page.text, f"Missing: {pair[index]}")


if __name__ == "__main__":
    unittest.main()
