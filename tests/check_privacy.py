"""Run offline with python3 -I tests/check_privacy.py. No third-party packages."""
from html.parser import HTMLParser
from pathlib import Path
import re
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
    "following shows new posts", "siguiendo muestra publicaciones",
    "the tag shows on your log and in the feed to the same people",
    "la etiqueta aparece en tu registro y en el feed para las mismas personas",
    "explicit consent from the creator", "consentimiento explícito del creador",
    "followers and circle can react", "seguidores y tu círculo pueden reaccionar",
    "follow you or are in your circle can react", "te siguen o están en tu círculo pueden reaccionar",
    "optional post alerts for a regular account", "avisos opcionales de publicaciones de una cuenta regular",
    "following each other alone gives no circle", "seguirse mutuamente no da acceso al círculo",
    "circle requires a new request and acceptance", "para volver al círculo hay que enviar",
    "does not put you in their circle", "no te agrega a su círculo",
    "turn on alerts for a regular account", "activas los avisos de una cuenta regular",
)
ALL_PAGES = (
    ("regular and creator", "regular y creador"),
    ("only food photos and dish names", "solo ven fotos de comida y nombres de platillos"),
    ("ratings, restaurant names and captions", "calificaciones, nombres de restaurantes y descripciones"),
    ("regular limits immediately", "límites de regular se aplican de inmediato"),
    ("explicitly turn creator on again", "activar creador de nuevo"),
    ("previously restricted meals stay restricted", "las comidas protegidas mantienen sus restricciones"),
    ("tagged people who are creators themselves show to everyone", "las personas etiquetadas que también son creadores se muestran a todos"),
    ("tagged people with a regular account show only to the creator’s circle",
     "las personas etiquetadas con una cuenta regular solo se muestran al círculo del creador"),
    ("only when everyone tagged is a creator", "solo se muestra en público cuando todas las personas etiquetadas son creadores"),
    ("confirm before switching from creator to regular", "confirmar el cambio de creador a regular"),
    ("logs, photos, guides, followers and circle", "registros, fotos, guías, seguidores y círculo"),
    ("does not automatically republish", "no vuelve a publicar tus comidas automáticamente"),
    ("republish eligible shared meals one at a time",
     "volver a publicar las comidas compartidas que cumplan los requisitos, una por una"),
)
PRIVACY_AND_SUPPORT = (
    ("former private accounts become regular", "las cuentas que eran privadas pasan a ser de tipo regular"),
    ("existing guides become private", "guías existentes pasan a ser privadas"),
    ("meals from before the change and meals you log before confirming the privacy notice in the updated app",
     "comidas anteriores al cambio y las que registres antes de confirmar el aviso de privacidad en la app actualizada"),
    ("only your circle can see the meals you share from that period", "si las compartes, solo tu círculo puede verlas"),
    ("private meals remain yours alone", "las privadas solo las ves tú"),
    ("can’t republish these earlier meals as a creator", "ninguna de esas comidas se puede volver a publicar como creador"),
    ("once you confirm the notice, people outside your circle can preview new meals",
     "una vez que confirmes el aviso, las personas fuera de tu círculo podrán ver una vista previa de las nuevas comidas"),
    ("whether they follow you or not", "te sigan o no"),
    ("aren’t signed in see none", "quien no ha iniciado sesión no ve ninguna"),
    ("verified rivo account", "cuenta verificada de rivo"),
    ("a draft or a batch", "un borrador o varios registros"),
    ("offline", "sin conexión"),
    ("older guest entries", "registros antiguos de invitados"),
    ("pending, declined, canceled or failed", "pendientes, rechazadas, canceladas o fallidas"),
    ("blocked pairs", "bloqueo entre ellas"),
    ("both follows", "ambos se siguen como antes"),
    ("only your follow", "solo tú dejas de seguir"),
    ("asks you to confirm that both of you will lose access", "te pide confirmar que ambos perderán el acceso"),
    ("follow each other", "se siguen mutuamente"),
    ("automatically in each other’s circle", "automáticamente al círculo del otro"),
    ("every version of the app", "todas las versiones de la app"),
    ("their following you doesn’t bring you back", "que esa persona te siga no te trae de vuelta"),
    ("unfollow", "deja de seguirla y síguela otra vez"),
    ("no meals to either home tab", "ninguna de las dos pestañas de inicio"),
    ("appear on home only if you’re in each other’s circle", "solo aparecen en inicio si están en el mismo círculo"),
    ("post alerts only from creators you follow and people in your circle",
     "avisos de publicaciones solo de creadores que sigues y de personas de tu círculo"),
    ("following a regular account gives no alerts", "seguir una cuenta regular no da avisos"),
    ("share a post with their circle only", "compartir una publicación solo con su círculo"),
    ("only their circle can open the follower and following lists", "solo su círculo puede abrir las listas de seguidores y seguidos"),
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
    ("someone else’s guide, a block leaves you both in that guide",
     "la guía de otra persona, el bloqueo no los saca de esa guía"),
    ("still see each other’s shared stops, notes and photos", "seguir viendo las paradas, notas y fotos que comparte el otro"),
    ("ingredients and instructions", "ingredientes e instrucciones"),
    ("address fields", "campos de dirección"),
)


class PrivacyDrafts(unittest.TestCase):
    def test_ask_rivo(self):
        for lang, suffix, word in (("en", "", "AI"), ("es", "-es", "IA")):
            with self.subTest(lang=lang):
                policy = f"privacy-policy{suffix}.html"
                pages = [(ROOT / f"{stem}{suffix}.html").read_text(encoding="utf-8")
                         for stem in ("privacy-policy", "terms-of-use", "support")]
                privacy, terms, support = pages
                date = "January 2, 2027" if lang == "en" else "2 de enero de 2027"
                for page in (privacy, terms):
                    self.assertNotIn("<!-- Ask Rivo: update the publication date", page)
                    self.assertIn(date, page.split('<p class="last-updated">')[1].split("</p>")[0])
                    self.assertEqual(page.count('id="ask-rivo"'), 1)
                section = privacy.split('id="ask-rivo">')[1].split("<h2")[0]
                plan = terms.split('id="ask-rivo">')[1].split("<h2")[0]
                self.assertNotIn("can remain on record" if lang == "en" else "puede quedar registrado", section)
                faq = support.split("<!-- Ask Rivo FAQ -->")[1].split("<!-- End Ask Rivo FAQ -->")[0]
                for part in (section, plan, faq):
                    self.assertEqual(len(re.findall(r"\b" + word + r"\b", part)), 1)
                for provider in ("Anthropic", "OpenAI"):
                    self.assertIn(provider, section)
                    self.assertIn(provider, faq)
                    self.assertIn(f"<strong>{provider}</strong>", privacy)
                for url in ("https://privacy.claude.com/en/articles/7996866",
                            "https://privacy.claude.com/en/articles/7996868",
                            "https://developers.openai.com/api/docs/guides/your-data"):
                    self.assertIn(f'href="{url}', section)
                for part in (plan, faq):
                    self.assertIn(f'href="{policy}#ask-rivo"', part)
                    self.assertIn("Business Pro", part)
                    self.assertIn("UTC", part)
                for en, es in (
                    ("without keeping the files on Rivo’s servers", "sin conservar los archivos en los servidores de Rivo"),
                    ("in your browser until you save or discard them", "en tu navegador hasta que los guardes o descartes"),
                    ("Guided setup saves no files in the browser", "La configuración guiada no guarda archivos en el navegador"),
                    ("only when you choose “Save dish and photo”", "cuando eliges “Guardar plato y foto”"),
                    ("which dishes you track and when", "qué platillos sigues y desde cuándo"),
                ):
                    self.assertIn(en if lang == "en" else es, section)
                self.assertIn("Rivo+ Business also apply to Business Pro" if lang == "en" else
                              "Rivo+ Business también se aplican a Business Pro", plan)
                self.assertIn("If you have a free period" if lang == "en" else "Si tienes un periodo gratis", plan)
                self.assertNotIn("$", plan)
                self.assertEqual(faq.count('class="faq-item"'), 10)
                self.assertEqual(faq.count("<h3>"), 10)
                self.assertEqual(faq.count("<p>"), 10)
                self.assertIn(word, faq.split("</p>")[0])
                self.assertIn("Forget everything" if lang == "en" else "Olvidar todo", faq)
                self.assertIn("Don’t record guests" if lang == "en" else "No grabes a tus clientes", section)
                unit = "days" if lang == "en" else "días"
                for n in (30, 60, 90):
                    self.assertIn(f"{n} {unit}", section)
                self.assertIn("13 months" if lang == "en" else "13 meses", section)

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
