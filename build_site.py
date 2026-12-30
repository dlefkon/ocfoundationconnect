#!/usr/bin/env python3
"""Build the Wave 1 static site for Orange County Foundation & Basement Connect.
Static output only — no build tools needed at deploy time."""
import os
import re
import json

BASE = os.path.expanduser(
    "~/workspace/goals/become-a-billionaire/files/ocfoundationconnect-site")
BIZ = "Orange County Foundation &amp; Basement Connect"
BIZ_PLAIN = "Orange County Foundation & Basement Connect"
EMAIL = "contact@ocfoundationconnect.com"

# Audience phone separation (Lead-Gen Kinks Q14, Dec 29, 2026): the
# homeowner call-tracking number belongs on homeowner pages ONLY; the
# contractor line belongs on the contractor page ONLY. The two numbers
# must never cross audiences — check_audience_numbers() enforces this
# at build time (see WRITE OUT).
HOMEOWNER_PHONE_DISPLAY = "(845) 697-1794"
HOMEOWNER_PHONE_TEL = "+18456971794"
HOMEOWNER_PHONE_SCHEMA = "+1-845-697-1794"
CONTRACTOR_PHONE_DISPLAY = "(845) 322-6893"
CONTRACTOR_PHONE_TEL = "+18453226893"
CONTRACTOR_PHONE_SCHEMA = "+1-845-322-6893"
CONTRACTOR_PAGE_REL = "contractors-refer-a-job/index.html"

DISCLOSURE_EN = (
    "<strong>Please read:</strong> Orange County Foundation &amp; Basement Connect is a "
    "<strong>referral service, not a contractor</strong>. We connect Orange County homeowners "
    "with <strong>one</strong> independent local foundation and basement waterproofing specialist. "
    "We do not perform foundation or waterproofing work ourselves, we are not the contractor who "
    "will contact you, and we are not affiliated with that contractor beyond sending them your request."
)
DISCLOSURE_ES = (
    "<strong>Importante:</strong> Orange County Foundation &amp; Basement Connect es un "
    "<strong>servicio de referidos, no un contratista</strong>. Conectamos a propietarios del condado "
    "de Orange con <strong>un</strong> especialista local independiente en cimientos y en "
    "impermeabilización de sótanos. No hacemos el trabajo de cimientos ni de impermeabilización, "
    "no somos el contratista que lo contactará y no tenemos otra relación con ese contratista que "
    "la de enviarle su solicitud."
)

PROBLEM_OPTIONS_EN = [
    ("", "Choose the closest match"),
    ("cracks", "Wall cracks"),
    ("water", "Water in the basement"),
    ("bowing", "Bowing or leaning walls"),
    ("mold", "Musty smell or mold"),
    ("floors", "Sloping or uneven floors"),
    ("sump", "Sump pump problem"),
    ("crawl", "Crawl space moisture"),
    ("other", "Something else / not sure"),
]
PROBLEM_OPTIONS_ES = [
    ("", "Elija la opción más parecida"),
    ("cracks", "Grietas en las paredes"),
    ("water", "Agua en el sótano"),
    ("bowing", "Paredes combadas o inclinadas"),
    ("mold", "Olor a humedad o moho"),
    ("floors", "Pisos inclinados o desnivelados"),
    ("sump", "Problema con la bomba de sumidero"),
    ("crawl", "Humedad en el espacio de acceso (crawl space)"),
    ("other", "Otra cosa / no estoy seguro"),
]

TCPA_EN = (
    "By checking this box, I agree to be contacted by phone call or text message about my request "
    "by the one independent local contractor my request is sent to, and by this referral service "
    "about my request. Calls and texts may be recorded. Consent is not a condition of receiving "
    "service, and I can opt out at any time."
)
TCPA_ES = (
    "Al marcar esta casilla, acepto que me contacten por llamada o mensaje de texto sobre mi "
    "solicitud el contratista local independiente al que se envíe mi solicitud, y este servicio de "
    "referidos. Las llamadas y los mensajes pueden grabarse. El consentimiento no es condición "
    "para recibir el servicio y puedo cancelarlo en cualquier momento."
)

# Form action for every lead form: the same FormSubmit AJAX endpoint the
# site.js handler posts to (site.js always preventDefault()s and fetches
# CONFIG.FORM_ENDPOINT, so this only serves as the no-JS fallback and
# must be non-empty for valid HTML).
FORM_ACTION = "https://formsubmit.co/ajax/contact@ocfoundationconnect.com"

TRUSTEDFORM_COMMENT = """    <!-- TrustedForm Certify integration point (account pending):
         when the ActiveProspect TrustedForm account is active, add the
         Certify script here and capture the certificate URL into the
         hidden field below, one certificate per submitted lead.
         <input type="hidden" name="tf_cert_url" value=""> -->"""

HONEYPOT = """    <input type="hidden" name="_honey" style="display:none">
    <div class="hp" aria-hidden="true">
      <label>Company website <input type="text" name="company_website" tabindex="-1" autocomplete="off"></label>
    </div>"""

# Lead source capture (F2, Dec 29, 2026): hidden on every lead form;
# assets/site.js fills them first-touch from the landing URL's UTM/gclid
# parameters (sessionStorage persistence), and the FormData -> JSON
# submit handler includes them in the FormSubmit submission unchanged.
# Empty on a direct/organic visit — that emptiness IS the organic signal
# the lead sheet's cost_basis stamp (M44) reads. Never required, never
# visible, never validated.
SOURCE_FIELDS = """    <input type="hidden" name="utm_source" value="">
    <input type="hidden" name="utm_medium" value="">
    <input type="hidden" name="utm_campaign" value="">
    <input type="hidden" name="utm_term" value="">
    <input type="hidden" name="gclid" value="">
    <input type="hidden" name="landing_page" value="">"""

# Google tag block (Lead-Gen Kinks A8 / search-ranking panel move 1,
# Dec 30, 2026): the container lives IN the generator now, emitted by
# render() immediately after <head> on every page. Before this, the
# block existed only in built HTML (hand-inserted Dec 12–13, 2026), so
# every rebuild silently stripped tracking from all pages — it happened
# once on Dec 30 and had to be restored by hand. Byte-for-byte the
# block that has been live since Dec 12, 2026. render() asserts its
# presence on every page it emits, so a future edit that drops it
# fails the build instead of shipping untracked pages.
GTM_HEAD = """<!-- Google tag - Ads account 764-248-3229, container GTM-KCKTBXHX - installed Dec 12, 2026 -->
<script async src="https://www.googletagmanager.com/gtm.js?id=GTM-KCKTBXHX"></script>
<script>
window.dataLayer = window.dataLayer || [];
function gtag(){dataLayer.push(arguments);}
gtag('js', new Date());
</script>
"""


# Weekly capacity line (Lead-Gen Kinks I24, board id 173): the ONLY place
# the homeowner pages' capacity state lives. Refreshed every Monday from
# the K10 bench-capacity check (vendor fit-and-capacity profile: max
# leads/week, planned pauses, profile status \u2014 see
# hidden_files/vendor-fit-and-capacity-profile.md). state is "open" only
# when a cleared vendor can actually take this week's requests; "full" /
# "paused" flip the line to the I1 waitlist. A week_of older than 7 days
# renders the neutral no-claim line (see capacity_line()).
WEEKLY_CAPACITY = {
    "state": "open",            # "open" | "full" | "paused"
    "week_of": "2026-12-28",      # Monday of the current week (ET)
    "checked_from": "David's go, Dec 30, 2026 \u2014 search-ranking panel "
                    "move 1 / B-2: the lead form is live and accepting "
                    "requests, so the pages no longer carry the "
                    "schedule-full waitlist line into the Jan 3 burst",
}


def header(lang, toggle_href, audience="homeowner"):
    if lang == "es":
        nav = [
            ("/es/reparacion-de-cimientos/", "Reparación de cimientos"),
            ("/es/impermeabilizacion-de-sotanos/", "Impermeabilización"),
            ("/es/agua-en-el-sotano-despues-de-la-lluvia/", "Agua tras la lluvia"),
            ("/contact/", "Contacto"),
        ]
        tag = "Servicio de referidos para propietarios del condado de Orange, NY"
        help_text, call_text, toggle_text = "Pedir ayuda", "Llame para una cotización gratuita", "English"
        home = "/es/impermeabilizacion-de-sotanos/"
        skip = "Saltar al contenido principal"
    else:
        nav = [
            ("/", "Home"),
            ("/foundation-repair-orange-county-ny/", "Foundation Repair"),
            ("/basement-waterproofing-orange-county-ny/", "Waterproofing"),
            ("/how-it-works/", "How It Works"),
            ("/contact/", "Contact"),
        ]
        tag = "A referral service for Orange County, NY homeowners"
        help_text, call_text, toggle_text = "Get Help", "Call for a free estimate", "Español"
        home = "/"
        skip = "Skip to main content"
    items = "\n          ".join(
        f'<li><a href="{href}">{label}</a></li>' for href, label in nav)
    if audience == "contractor":
        # Contractor page header dials the contractor line directly. The
        # button deliberately does NOT carry the .call-btn class:
        # assets/site.js rewrites every .call-btn to the homeowner
        # tracking number, which must never be what a contractor dials.
        call_btn = (f'<a class="btn btn-ghost contractor-call-btn" '
                    f'href="tel:{CONTRACTOR_PHONE_TEL}">Call {CONTRACTOR_PHONE_DISPLAY}</a>')
    else:
                call_btn = f'<a class="btn btn-ghost call-btn" href="tel:{HOMEOWNER_PHONE_TEL}">{call_text}</a>' 
    return f"""<a class="skip-link" href="#main">{skip}</a>
<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="{home}">
      <span class="brand-logo" role="img" aria-label="Orange County Foundation &amp; Basement Connect logo"></span>
      <span class="brand-text">
      <span class="brand-name">{BIZ}</span>
      <span class="brand-tag">{tag}</span>
      </span>
    </a>
    <nav class="main-nav" aria-label="Main">
      <ul>
          {items}
      </ul>
    </nav>
    <div class="header-actions">
      {call_btn}
      <a class="btn btn-accent" href="/get-help/">{help_text}</a>
      <a class="btn btn-ghost" href="{toggle_href}" hreflang="{'en' if lang == 'es' else 'es'}">{toggle_text}</a>
    </div>
  </div>
</header>"""


def footer(lang):
    if lang == "es":
        disc = ("Orange County Foundation &amp; Basement Connect es un servicio de referidos. "
                "No somos contratistas, no hacemos trabajos de cimientos ni de impermeabilización "
                "y no estamos afiliados con el especialista independiente que recibe su solicitud.")
        links = [("/privacy-policy/", "Privacidad"), ("/terms/", "Términos"),
                 ("/accessibility/", "Accesibilidad"), ("/contact/", "Contacto"),
                 ("/how-it-works/", "Cómo funciona")]
        wrong = "¿Algo salió mal con su solicitud o con este sitio?"
        write = "Escríbanos a"
        fine = "Un servicio de referidos con base en Newburgh, NY. Atendemos a propietarios en todo el condado de Orange, NY."
    else:
        disc = ("Orange County Foundation &amp; Basement Connect is a referral service. "
                "We are not a contractor, we do not perform foundation or waterproofing work, "
                "and we are not affiliated with the independent specialist who receives your request.")
        links = [("/privacy-policy/", "Privacy Policy"), ("/terms/", "Terms"),
                 ("/accessibility/", "Accessibility"), ("/contact/", "Contact"),
                 ("/how-it-works/", "How It Works")]
        wrong = "Something wrong with your request or this site?"
        write = "Email us at"
        fine = "A referral service based in Newburgh, NY. Serving homeowners across Orange County, NY."
    items = "\n        ".join(f'<li><a href="{h}">{t}</a></li>' for h, t in links)
    return f"""<footer class="site-footer">
  <div class="wrap footer-inner">
    <p class="footer-name">{BIZ}</p>
    <p>{disc}</p>
    <ul class="footer-links">
        {items}
    </ul>
    <p>{wrong} {write} <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
    <p class="footer-fine">&copy; <span data-year>2026</span> {BIZ}. {fine}</p>
  </div>
</footer>"""


def disclosure(lang):
    return f'<div class="disclosure" role="note"><p>{DISCLOSURE_ES if lang == "es" else DISCLOSURE_EN}</p></div>'


def _svg(path):
    return ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
            'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" '
            f'focusable="false">{path}</svg>')


ICON_SHIELD = _svg('<path d="M12 3l7 3v5c0 4.5-3 7.6-7 9-4-1.4-7-4.5-7-9V6l7-3z"/>'
                   '<path d="M9 11.5l2 2 4-4"/>')
ICON_PERSON = _svg('<circle cx="12" cy="8" r="3.5"/>'
                   '<path d="M5 20c1.4-3.4 4-5 7-5s5.6 1.6 7 5"/>')
ICON_CHECK = _svg('<circle cx="12" cy="12" r="9"/><path d="M8.5 12.5l2.5 2.5 4.5-5"/>')
ICON_PHONE = _svg('<path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 '
                  '19.5 19.5 0 0 1-6-6A19.79 19.79 0 0 1 2.12 4.18 2 2 0 0 1 4.11 2h3a2 2 0 0 1 '
                  '2 1.72c.13.96.36 1.9.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 '
                  '2.11-.45c.91.34 1.85.57 2.81.7A2 2 0 0 1 22 16.92z"/>')
ICON_LOCK = _svg('<rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>')
ICON_PIN = _svg('<path d="M12 21s-7-5.6-7-11a7 7 0 0 1 14 0c0 5.4-7 11-7 11z"/>'
                '<circle cx="12" cy="10" r="2.5"/>')


def trust_bar(lang, audience="homeowner"):
    """Honest trust strip: only statements that are true of this business.
    Design icons only — no imitation certification seals."""
    if lang == "es":
        items = [
            (ICON_SHIELD, "Negocio local registrado — DBA presentado en el condado de Orange, NY (nov. de 2026)"),
            (ICON_PERSON, "Su solicitud va a <strong>un solo</strong> contratista local — nunca se vende a una lista ni se comparte con varias empresas"),
            (ICON_CHECK, "Cotización gratuita — sin compromiso y sin presión"),
            (ICON_PHONE, 'Le atiende una persona local de verdad: <a href="tel:+18456971794">(845) 697-1794</a>'),
        ]
    else:
        items = [
            (ICON_SHIELD, "Registered local business — DBA filed with Orange County, NY (Nov 2026)"),
            (ICON_PERSON, "Your request goes to <strong>ONE</strong> local contractor — never sold to a list, never shared with multiple companies"),
            (ICON_CHECK, "Free estimate request — no obligation, no pressure"),
            (ICON_PHONE, 'Contractors: call <a href="tel:+18453226893">(845) 322-6893</a>') if audience == "contractor" else (ICON_PHONE, 'A real local person answers: <a href="tel:+18456971794">(845) 697-1794</a>'),
        ]
    lis = "\n        ".join(
        f'<li class="trust-item">{icon}<span>{text}</span></li>' for icon, text in items)
    return f"""<div class="trust-bar" role="note">
      <ul>
        {lis}
      </ul>
    </div>"""


def promises_block(lang):
    """Anti-fraud promises block (Lead-Gen Kinks H19, approved Dec 22, 2026):
    'what we will never do'. Every statement matches the real flow exactly —
    the estimate is always free; no money, card, or bank details are ever
    requested on any form or by phone; this service calls only from the
    tracking number (845) 697-1794; the specialist calls from their own
    business number, and the homeowner is told the specialist's name AND
    that number before the specialist calls (H35; delivery at release is
    F24 / registry R-93 — this block states the promise, F24 performs it)."""
    if lang == "es":
        heading = "Nuestras promesas — lo que nunca haremos"
        aria = "Nuestras promesas"
        items = [
            "<strong>La cotización siempre es gratuita.</strong> Pedirla nunca le costará nada.",
            ("<strong>Nunca le pediremos dinero, una tarjeta ni datos bancarios.</strong> "
             "Ni en este formulario ni por teléfono. Si alguien que dice ser nosotros se los "
             "pide, no somos nosotros — cuelgue."),
            ('<strong>Nuestras llamadas vienen de un solo número — y le identificaremos '
             'la llamada del especialista antes de que llegue.</strong> Si nosotros — este '
             'servicio — lo llamamos por su solicitud, será únicamente desde el '
             '<a href="tel:+18456971794">(845) 697-1794</a>. Su especialista llamará desde '
             'su propio número comercial — le diremos su nombre y ese número primero, '
             'antes de que llame. Si una llamada sobre su solicitud viene de cualquier '
             'otro número, cuelgue y llámenos al '
             '<a href="tel:+18456971794">(845) 697-1794</a>.'),
            ("<strong>Un solo especialista.</strong> Su solicitud va a un solo "
             "especialista local — nunca a una lista de compañías — y le diremos su "
             "nombre y el número desde el que llamará antes de que lo llame, y su "
             "nombre de nuevo antes de cualquier visita."),
        ]
    else:
        heading = "Our promises — what we will never do"
        aria = "Our promises"
        items = [
            "<strong>The estimate is always free.</strong> Requesting one costs you nothing, ever.",
            ("<strong>We will never ask for money, a card, or bank details.</strong> "
             "Not on this form, and not by phone. If anyone claiming to be us asks, "
             "it is not us — hang up."),
            ('<strong>Our calls come only from one number — and we will identify the '
             'specialist\'s call before it comes.</strong> If we — this service — call you '
             'about your request, it will only ever be from '
             '<a href="tel:+18456971794">(845) 697-1794</a>. Your specialist will call '
             'from their own business number — we will tell you their name and that '
             'number first, before they call. If a call about your request comes from '
             'any other number, hang up and call us at '
             '<a href="tel:+18456971794">(845) 697-1794</a>.'),
            ("<strong>One specialist only.</strong> Your request goes to one "
             "local specialist only — never a list of companies — and we will tell you "
             "their name and their calling number before they call you, and their name "
             "again before any visit."),
        ]
    lis = "\n      ".join(f"<li>{t}</li>" for t in items)
    return f"""<section class="promises" aria-label="{aria}">
  <h2>{heading}</h2>
  <ul>
      {lis}
  </ul>
</section>"""


def form_privacy(lang):
    if lang == "es":
        text = ("Su información se usa solo para conectarlo con un contratista local de "
                "cimientos. Sin spam, sin llamadas automáticas, sin vender sus datos.")
    else:
        text = ("Your information is used only to connect you with one local foundation "
                "contractor. No spam, no robocalls, no selling your data.")
    return f'<p class="form-privacy">{ICON_LOCK}<span>{text}</span></p>'


def next_strip(lang):
    if lang == "es":
        return ('<div class="next-strip"><strong>Qué sigue:</strong> un contratista local recibe su '
                'solicitud &rarr; la revisamos y el pago del especialista se registra y se libera '
                '(1–2 días hábiles) &rarr; antes de que llame, le diremos su nombre y el número '
                'desde el que llamará — su propio número comercial; nuestras propias llamadas '
                'vienen solo del (845) 697-1794 &rarr; lo llama a usted — normalmente en 2–3 días '
                'hábiles, antes cuando es posible; los fines de semana y días festivos añaden '
                'tiempo &rarr; cotización gratuita, sin compromiso.</div>')
    return ('<div class="next-strip"><strong>What happens next:</strong> one local contractor gets '
            'your request &rarr; we review it, and the specialist\'s payment posts and clears '
            '(1–2 business days) &rarr; before they call, we tell you their name and the number '
            'they will call from — their own business number; our own calls come only from '
            '(845) 697-1794 &rarr; they call you — typically within 2–3 business days, sooner '
            'when possible; weekends and holidays add time &rarr; free estimate, no obligation.</div>')


def capacity_line(lang):
    """Weekly capacity line (I24). Rendered from WEEKLY_CAPACITY only;
    stale state degrades to a neutral line with no capacity claim.
    Closed-state link: interim mailto until the I1 waitlist capture
    (board id 26) ships; then it flips to #waitlist."""
    import datetime
    try:
        week = datetime.date.fromisoformat(WEEKLY_CAPACITY["week_of"])
        fresh = 0 <= (datetime.date.today() - week).days <= 7
    except Exception:
        fresh = False
    state = WEEKLY_CAPACITY.get("state") if fresh else None
    es = lang == "es"
    if state == "open":
        text = ("Esta semana: nuestro especialista en cimientos e "
                "impermeabilizaci\u00f3n del condado de Orange est\u00e1 aceptando "
                "nuevas solicitudes de cotizaci\u00f3n \u2014 revisamos cada "
                "solicitud nueva en un d\u00eda h\u00e1bil.") if es else (
                "This week: our Orange County foundation &amp; waterproofing "
                "specialist is taking new estimate requests \u2014 we review "
                "every new request within one business day.")
        return f'<div class="capacity-line is-open" role="note"><p>{text}</p></div>'
    if state in ("full", "paused"):
        text = ("Esta semana: la agenda de nuestro especialista del condado "
                "de Orange est\u00e1 llena, por lo que no estamos aceptando "
                "nuevas solicitudes de cotizaci\u00f3n por ahora. \u00danase a la "
                "lista de espera y le escribiremos en cuanto se abra un "
                "espacio \u2014 unirse a la lista de espera nunca env\u00eda su "
                "informaci\u00f3n a un contratista.") if es else (
                "This week: our Orange County specialist's schedule is full, "
                "so we are not taking new estimate requests right now. Join "
                "the waitlist and we will email you as soon as a slot "
                "opens \u2014 joining the waitlist never sends your information "
                "to a contractor.")
        return (f'<div class="capacity-line is-closed" role="note"><p>{text} '
                f'<a href="mailto:contact@ocfoundationconnect.com?subject=Waitlist">{"Lista de espera" if es else "Join the waitlist"}</a></p></div>')
    text = ("Solicite una cotizaci\u00f3n gratuita \u2014 revisamos las solicitudes "
            "nuevas cada d\u00eda h\u00e1bil.") if es else (
            "Request a free estimate \u2014 we review new requests every "
            "business day.")
    return f'<div class="capacity-line" role="note"><p>{text}</p></div>'


def options_html(lang, default):
    opts = PROBLEM_OPTIONS_ES if lang == "es" else PROBLEM_OPTIONS_EN
    out = []
    for val, label in opts:
        if val == "":
            # Placeholder label option: a required select must always have
            # this empty-value option first (HTML spec / W3C), even when a
            # default problem below is preselected.
            out.append(f'<option value="" disabled>{label}</option>')
            continue
        sel = " selected" if val == default else ""
        out.append(f'<option value="{val}"{sel}>{label}</option>')
    return "\n              ".join(out)


def short_form(lang, default_problem="", fid="sf"):
    es = lang == "es"
    name_l = "Nombre completo" if es else "Full name"
    phone_l = "Teléfono" if es else "Phone number"
    zip_l = "Código postal" if es else "ZIP code"
    prob_l = "¿Cuál es el problema?" if es else "What's the problem?"
    submit = "Pedir mi cotización gratuita" if es else "Request my free estimate"
    heading = "Pida una cotización gratuita" if es else "Request a free estimate"
    tcpa = TCPA_ES if es else TCPA_EN
    return f"""<form class="lead-form" method="post" action="{FORM_ACTION}" novalidate>
    <h3>{heading}</h3>
{TRUSTEDFORM_COMMENT}
{HONEYPOT}
{SOURCE_FIELDS}
    <div class="field">
      <label for="{fid}-name">{name_l}</label>
      <input type="text" id="{fid}-name" name="name" autocomplete="name" required>
    </div>
    <div class="field">
      <label for="{fid}-phone">{phone_l}</label>
      <input type="tel" id="{fid}-phone" name="phone" autocomplete="tel" required>
    </div>
    <div class="field">
      <label for="{fid}-zip">{zip_l}</label>
      <input type="text" id="{fid}-zip" name="zip" inputmode="numeric" autocomplete="postal-code" maxlength="5" required>
    </div>
    <div class="field">
      <label for="{fid}-problem">{prob_l}</label>
      <select id="{fid}-problem" name="problem" required>
              {options_html(lang, default_problem)}
      </select>
    </div>
    <div class="check">
      <input type="checkbox" id="{fid}-consent" name="consent" required>
      <label for="{fid}-consent">{tcpa}</label>
    </div>
    <button class="btn btn-accent" type="submit">{submit}</button>
    {form_privacy(lang)}
    {next_strip(lang)}
  </form>"""


def roofing_alert_block(lang, fid):
    """I41 (Dec 30, 2026): Roofing Connect pre-launch alert list.
    Consent is scoped to Connect roofing alerts ONLY. A signup is
    never a lead: it is never delivered, priced, or sold. The form
    reuses .lead-form so site.js handles it unchanged; the hidden
    _subject and data-success keep it distinct from estimate leads."""
    es = lang == "es"
    if es:
        heading = "¿Necesita ayuda con el techo? Está en camino."
        intro = ("Orange County Roofing Connect aún no abre, y las preguntas sobre "
                 "techos ya llegan a esta línea. Únase a la lista de avisos y le "
                 "avisaremos una sola vez cuando abra el servicio de techos: sin "
                 "llamadas de ventas y sin entregar su información a ningún "
                 "contratista.")
        email_l = "Correo electrónico"
        phone_l = "Teléfono (opcional, solo para el aviso de apertura)"
        town_l = "Ciudad o pueblo"
        consent = ("Acepto recibir un aviso de Orange County Foundation &amp; Basement "
                   "Connect cuando abra el servicio de techos (Orange County Roofing "
                   "Connect). Solo avisos sobre techos: mi información no se vende, "
                   "no se entrega a ningún contratista y no se usa para ningún otro "
                   "servicio. Puedo cancelar en cualquier momento respondiendo STOP "
                   "o escribiendo a contact@ocfoundationconnect.com.")
        submit = "Unirme a la lista de avisos de techos"
        privacy = ("Su información se usa solo para enviarle el aviso de apertura del "
                   "servicio de techos. Nunca se vende y nunca se entrega a un "
                   "contratista como cliente potencial.")
        success = ("Gracias: ya está en la lista de avisos de techos. Le avisaremos "
                   "una sola vez cuando abra Orange County Roofing Connect. Esto no "
                   "es una solicitud de cotización y ningún contratista recibirá su "
                   "información.")
    else:
        heading = "Roof problem? Roofing help is coming."
        intro = ("Orange County Roofing Connect isn't open yet — and roofing questions "
                 "already land on this line. Join the alert list and we'll send one "
                 "message when roofing service opens: no sales calls, and your "
                 "information is never handed to a contractor.")
        email_l = "Email address"
        phone_l = "Phone (optional — launch text only)"
        town_l = "Town"
        consent = ("I agree to be contacted by Orange County Foundation &amp; Basement "
                   "Connect when its roofing service (Orange County Roofing Connect) "
                   "opens. Roofing alerts only: my information is not sold, is not "
                   "given to any contractor, and is not used for any other service. "
                   "I can opt out any time by replying STOP or emailing "
                   "contact@ocfoundationconnect.com.")
        submit = "Join the roofing alert list"
        privacy = ("Your information is used only to send you the roofing launch "
                   "alert. It is never sold and never given to a contractor as a lead.")
        success = ("Thank you — you're on the roofing alert list. We'll send one "
                   "message when Orange County Roofing Connect opens. This is not "
                   "an estimate request, and no contractor will receive your "
                   "information.")
    return f"""<section>
  <h2>{heading}</h2>
  <p>{intro}</p>
  <form class="lead-form" method="post" action="{FORM_ACTION}" novalidate
        data-success="{success}">
    <h3>{submit}</h3>
{HONEYPOT}
    <input type="hidden" name="_subject" value="Roofing alert-list signup — ocfoundationconnect.com">
    <input type="hidden" name="list" value="roofing-alerts">
    <input type="hidden" name="utm_source" value="">
    <input type="hidden" name="utm_medium" value="">
    <input type="hidden" name="utm_campaign" value="">
    <input type="hidden" name="utm_term" value="">
    <input type="hidden" name="gclid" value="">
    <input type="hidden" name="landing_page" value="">
    <div class="field">
      <label for="{fid}-email">{email_l}</label>
      <input type="email" id="{fid}-email" name="email" autocomplete="email" required>
    </div>
    <div class="field">
      <label for="{fid}-phone">{phone_l}</label>
      <input type="tel" id="{fid}-phone" name="phone" autocomplete="tel">
    </div>
    <div class="field">
      <label for="{fid}-town">{town_l}</label>
      <input type="text" id="{fid}-town" name="town" autocomplete="address-level2">
    </div>
    <div class="check">
      <input type="checkbox" id="{fid}-consent" name="roofing_consent" required>
      <label for="{fid}-consent">{consent}</label>
    </div>
    <button class="btn btn-accent" type="submit">{submit}</button>
    <p class="form-privacy"><span>{privacy}</span></p>
  </form>
</section>
"""


def full_form(lang="en"):
    es = lang == "es"
    tcpa = TCPA_ES if es else TCPA_EN
    if es:
        name_l = "Nombre completo"
        phone_l = 'Número de teléfono <span class="hint">(el contratista llamará a este número)</span>'
        email_l = 'Correo electrónico <span class="hint">(opcional)</span>'
        zip_l = "Código postal de la casa"
        town_l = 'Pueblo o ciudad <span class="hint">(opcional)</span>'
        prob_l = "¿Cuál es el problema?"
        gloss_l = ('Si entra agua, hay humedad o problemas con la bomba de sumidero = impermeabilización. '
                   'Grietas, paredes combadas o hundimiento = reparación de cimientos. '
                   '¿No está seguro? Elija «No estoy seguro» — la mayoría de quienes llaman por primera '
                   'vez lo hace, y no cambia en nada la rapidez con la que le llamarán. '
                   '<a href="/foundation-repair-vs-basement-waterproofing/">Reparación de cimientos vs. '
                   'impermeabilización: ¿cuál necesita?</a>')
        own_l = ("Soy el propietario de esta casa, o soy el cónyuge del "
                 "propietario o una persona autorizada para tomar decisiones.")
        legend_l = "Mejor momento para llamarle"
        cb_labels = ("Por la mañana", "Por la tarde", "Al final de la tarde")
        msg_l = '¿Algo más que el especialista deba saber? <span class="hint">(opcional)</span>'
        deadline_l = "\u00bfHay una fecha l\u00edmite? <span class=\"hint\">(opcional \u2014 sobre todo si la casa est\u00e1 alquilada)</span>"
        deadline_date_l = "Fecha l\u00edmite <span class=\"hint\">(opcional)</span>"
        deadline_opts = (("tenant_notice", "El inquilino ha dado aviso por escrito"),
                         ("inspection_scheduled", "Inspecci\u00f3n municipal o de c\u00f3digo programada"),
                         ("tenant_moving", "El inquilino se muda (entra o sale)"),
                         ("none", "Sin fecha l\u00edmite"))
        deadline_ph = "Seleccione si aplica"
        submit_l = "Solicitar mi evaluación gratuita"
        service_field = ""  # K5 select is EN-only (see EN branch)
    else:
        name_l = "Full name"
        phone_l = 'Phone number <span class="hint">(the contractor will call this number)</span>'
        email_l = 'Email <span class="hint">(optional)</span>'
        zip_l = "ZIP code of the home"
        town_l = 'Town / city <span class="hint">(optional)</span>'
        prob_l = "What's the problem?"
        gloss_l = ('Water coming in, damp, sump problems = waterproofing. '
                   'Cracks, bowing, or settling = foundation repair. '
                   'Not sure? Pick Not sure — most first-time callers do, and it changes '
                   'nothing about how fast you\'re called. '
                   '<a href="/foundation-repair-vs-basement-waterproofing/">Foundation repair vs. '
                   'waterproofing — which do you need?</a>')
        own_l = ("I own the home at this address, or I am the owner's spouse "
                 "or authorized decision-maker.")
        legend_l = "Best time to call you back"
        cb_labels = ("Morning", "Afternoon", "Evening")
        msg_l = 'Anything else the specialist should know? <span class="hint">(optional)</span>'
        deadline_l = "Is there a deadline? <span class=\"hint\">(optional \u2014 especially if the home is rented out)</span>"
        deadline_date_l = "Deadline date <span class=\"hint\">(optional)</span>"
        deadline_opts = (("tenant_notice", "Tenant has given written notice"),
                         ("inspection_scheduled", "Town or code inspection scheduled"),
                         ("tenant_moving", "Tenant moving in or out"),
                         ("none", "No deadline"))
        deadline_ph = "Select if one applies"
        submit_l = "Request my free estimate"
        # K5 service select (Dec 17, 2026): live on the EN get-help form
        # since Dec 17 but only ever patched into the built HTML \u2014 a
        # rebuild dropped it (restored by hand Dec 30). It lives in the
        # generator now, byte-identical to the live block. The ES form
        # has never carried it (verified in the live tree Dec 30), so
        # service_field stays empty for ES.
        service_field = """
    <div class="field">
      <label for="gf-service">What do you need?</label>
      <select id="gf-service" name="service" required>
              <option value="" disabled>Choose one</option>
              <option value="foundation">Foundation repair</option>
              <option value="waterproofing">Basement waterproofing</option>
              <option value="not-sure">Not sure</option>
      </select>
    </div>"""
    return f"""<form class="lead-form" method="post" action="{FORM_ACTION}" novalidate>
{TRUSTEDFORM_COMMENT}
{HONEYPOT}
{SOURCE_FIELDS}
    <p class="problem-tag" hidden></p>
    <div class="field">
      <label for="gf-name">{name_l}</label>
      <input type="text" id="gf-name" name="name" autocomplete="name" required>
    </div>
    <div class="field">
      <label for="gf-phone">{phone_l}</label>
      <input type="tel" id="gf-phone" name="phone" autocomplete="tel" required>
    </div>
    <div class="field">
      <label for="gf-email">{email_l}</label>
      <input type="email" id="gf-email" name="email" autocomplete="email">
    </div>
    <div class="field">
      <label for="gf-zip">{zip_l}</label>
      <input type="text" id="gf-zip" name="zip" inputmode="numeric" autocomplete="postal-code" maxlength="5" required>
    </div>
    <div class="field">
      <label for="gf-town">{town_l}</label>
      <input type="text" id="gf-town" name="town" autocomplete="address-level2">
    </div>{service_field}
    <div class="field">
      <label for="gf-problem">{prob_l}</label>
      <select id="gf-problem" name="problem" required>
              {options_html(lang, "")}
      </select>
      <p class="hint">{gloss_l}</p>
    </div>
    <div class="check">
      <input type="checkbox" id="gf-own" name="own_home" required>
      <label for="gf-own">{own_l}</label>
    </div>
    <fieldset class="field">
      <legend>{legend_l}</legend>
      <div class="radio-row">
        <label><input type="radio" name="callback" value="morning" required> {cb_labels[0]}</label>
        <label><input type="radio" name="callback" value="afternoon" required> {cb_labels[1]}</label>
        <label><input type="radio" name="callback" value="evening" required> {cb_labels[2]}</label>
      </div>
    </fieldset>
    <div class="field">
      <label for="gf-deadline">{deadline_l}</label>
      <select id="gf-deadline" name="deadline_type">
              <option value="" selected>{deadline_ph}</option>
              {chr(10).join(f'              <option value="{v}">{t}</option>' for v, t in deadline_opts)}
      </select>
    </div>
    <div class="field">
      <label for="gf-deadline-date">{deadline_date_l}</label>
      <input type="date" id="gf-deadline-date" name="deadline_date">
    </div>
    <div class="field">
      <label for="gf-message">{msg_l}</label>
      <textarea id="gf-message" name="message"></textarea>
    </div>
    <div class="check">
      <input type="checkbox" id="gf-consent" name="consent" required>
      <label for="gf-consent">{tcpa}</label>
    </div>
    <button class="btn btn-accent" type="submit">{submit_l}</button>
    {form_privacy(lang)}
    {next_strip(lang)}
  </form>"""


def referral_form():
    """Contractor referral form (English only). Submits through the same
    .lead-form handler in site.js to the same FormSubmit endpoint as the
    homeowner forms. The hidden form_type + _subject fields mark it as a
    contractor referral, so it lands in the same inbox clearly separated
    from homeowner estimate requests; site.js fills {contractor_name} in
    the subject from the form's own field."""
    return f"""<form class="lead-form" method="post" action="{FORM_ACTION}" novalidate data-success="Thank you — your referral was sent. We'll connect the homeowner with one local foundation contractor, and your referral credit is tracked to the phone number you gave us: if we collect for this lead, you get 50%, paid when the buyer pays. Questions? Call (845) 322-6893.">
{HONEYPOT}
{SOURCE_FIELDS}
    <input type="hidden" name="form_type" value="contractor_referral">
    <input type="hidden" name="_subject" value="CONTRACTOR REFERRAL — {{contractor_name}} — ocfoundationconnect.com">
    <fieldset class="field">
      <legend>About you</legend>
      <div class="field">
        <label for="rf-contractor-name">Your name</label>
        <input type="text" id="rf-contractor-name" name="contractor_name" autocomplete="name" required>
      </div>
      <div class="field">
        <label for="rf-contractor-phone">Your phone number <span class="hint">(your referral credit is tracked to this number)</span></label>
        <input type="tel" id="rf-contractor-phone" name="contractor_phone" autocomplete="tel" required>
      </div>
      <div class="field">
        <label for="rf-contractor-company">Your company <span class="hint">(optional)</span></label>
        <input type="text" id="rf-contractor-company" name="contractor_company" autocomplete="organization">
      </div>
    </fieldset>
    <fieldset class="field">
      <legend>About the homeowner</legend>
      <div class="field">
        <label for="rf-homeowner-name">Homeowner's name</label>
        <input type="text" id="rf-homeowner-name" name="homeowner_name" required>
      </div>
      <div class="field">
        <label for="rf-homeowner-phone">Homeowner's phone number <span class="hint">(must be a real, working number)</span></label>
        <input type="tel" id="rf-homeowner-phone" name="homeowner_phone" required>
      </div>
      <div class="field">
        <label for="rf-town">Town</label>
        <input type="text" id="rf-town" name="town" autocomplete="address-level2" required>
      </div>
      <div class="field">
        <label for="rf-problem">What's the problem?</label>
        <select id="rf-problem" name="problem" required>
          <option value="" disabled selected>Choose the closest match</option>
          <option value="foundation_crack">Foundation crack</option>
          <option value="wet_basement">Wet basement</option>
          <option value="waterproofing">Basement waterproofing</option>
          <option value="other">Other</option>
        </select>
      </div>
      <div class="field">
        <label for="rf-notes">Notes <span class="hint">(optional)</span></label>
        <textarea id="rf-notes" name="notes"></textarea>
      </div>
    </fieldset>
    <button class="btn btn-accent" type="submit">Send the referral</button>
    {form_privacy("en")}
    <div class="next-strip"><strong>What happens next:</strong> we connect the homeowner with one local foundation contractor &rarr; the buyer pays us for the lead &rarr; you get 50% of what we collect, paid when the buyer pays.</div>
  </form>"""


def zip_checker(lang, cid="zc"):
    es = lang == "es"
    if es:
        h = "Revise si su casa está en la zona de servicio"
        p = ("Este servicio cubre casas en el condado de Orange, NY. Ingrese su código postal "
             "para confirmarlo antes de enviar una solicitud.")
        label, btn = "Su código postal", "Revisar mi código"
    else:
        h = "Check whether your home is in the service area"
        p = ("This service covers homes in Orange County, NY. Enter your ZIP code to confirm "
             "before you send a request.")
        label, btn = "Your ZIP code", "Check my ZIP"
    return f"""<div class="tool">
  <h2>{h}</h2>
  <p>{p}</p>
  <form class="zip-checker" novalidate>
    <div class="tool-row">
      <div class="field">
        <label for="{cid}-zip">{label}</label>
        <input type="text" id="{cid}-zip" name="zip" inputmode="numeric" autocomplete="postal-code" maxlength="5" required>
      </div>
      <button class="btn" type="submit">{btn}</button>
    </div>
  </form>
  <div class="tool-result" aria-live="polite"></div>
</div>"""


def symptom_picker(lang):
    es = lang == "es"
    items = [
        ("cracks", "Grietas en las paredes" if es else "Wall cracks"),
        ("water", "Agua en el sótano" if es else "Water in the basement"),
        ("bowing", "Paredes combadas o inclinadas" if es else "Bowing or leaning walls"),
        ("mold", "Olor a humedad o moho" if es else "Musty smell or mold"),
        ("floors", "Pisos inclinados" if es else "Sloping floors"),
    ]
    h = "¿Qué está viendo?" if es else "What are you seeing?"
    btns = "\n      ".join(
        f'<button type="button" class="picker-btn" data-symptom="{k}" aria-pressed="false">{v}</button>'
        for k, v in items)
    return f"""<div class="tool symptom-picker">
  <h2>{h}</h2>
  <div class="picker-options" role="group" aria-label="{h}">
      {btns}
  </div>
  <div class="picker-output" aria-live="polite"></div>
</div>"""


def render(lang, title, desc, toggle_href, body, hero_h1=None, hero_lede=None,
           hero_cta=False, hero_phone=False, show_capacity=False, show_promises=False, audience="homeowner"):
    hero = ""
    if hero_h1:
        cta = ""
        if hero_cta:
            cta = ('<p class="hero-cta"><a class="btn btn-accent btn-lg" href="/get-help/">'
                   'Get my free estimate</a></p>'
                   '<p class="hero-micro">Takes 30 seconds &middot; Free &middot; No obligation</p>')
        phone_line = ""
        if hero_phone:
            phone_line = ('<p class="hero-phone">¿Prefiere hablar en vez de escribir? Llame al '
                          '<a href="tel:+18456971794">(845) 697-1794</a> y tomaremos toda su solicitud '
                          'por teléfono — sin formulario y sin necesidad de correo electrónico.</p>') if lang == "es" else (
                          '<p class="hero-phone">Rather talk than type? Call '
                          '<a href="tel:+18456971794">(845) 697-1794</a> and we\'ll take your '
                          'whole request by phone — no form and no email needed.</p>')
        hero = (f'<div class="hero"><div class="wrap"><h1>{hero_h1}</h1>'
                f'<p class="lede">{hero_lede or ""}</p>{cta}{phone_line}</div></div>')
        main_open = '<main id="main"><div class="wrap">'
    else:
        main_open = '<main id="main"><div class="wrap">'
    body = trust_bar(lang, audience) + "\n" + (
        capacity_line(lang) + "\n" if show_capacity else "") + (
        promises_block(lang) + "\n" if show_promises else "") + body
    html = f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
{GTM_HEAD}<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="stylesheet" href="/assets/site.css">
<link rel="icon" type="image/png" href="data:image/png;base64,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">
</head>
<body>
{header(lang, toggle_href, audience)}
{hero}
{main_open}
{body}
</div>
</main>
{footer(lang)}
<script src="/assets/site.js"></script>
<script data-goatcounter="https://ocfoundationconnect.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
</body>
</html>
"""
    assert "GTM-KCKTBXHX" in html, (
        "GTM assert: rendered page is missing the Google tag block — "
        "the build stops rather than ship an untracked page (A8)")
    return html

# =====================================================================
# SEO LAYER (added Dec 7, 2026) — canonical, Open Graph, JSON-LD schema,
# sitemap.xml and robots.txt for every page, applied in one place so all
# pages (core + draft-built) inherit. NOTE: no meta keywords tag — Google
# has ignored it since 2009; it is deliberately omitted.
# =====================================================================

SITE_URL = "https://ocfoundationconnect.com"

ORG_SCHEMA = {
    "@context": "https://schema.org",
    "@type": "Organization",
    "name": "Orange County Foundation & Basement Connect",
    "url": SITE_URL + "/",
    "email": "contact@ocfoundationconnect.com",
    "telephone": HOMEOWNER_PHONE_SCHEMA,
    "description": ("Referral service connecting Orange County, NY homeowners with one "
                    "independent local foundation repair and basement waterproofing "
                    "specialist. Not a contractor."),
    "address": {
        "@type": "PostalAddress",
        "addressLocality": "Newburgh",
        "addressRegion": "NY",
        "postalCode": "12550",
        "addressCountry": "US",
    },
    "areaServed": "Orange County, NY",
}

HOME_FAQ_SCHEMA = {
    "@context": "https://schema.org",
    "@type": "FAQPage",
    "mainEntity": [
        {"@type": "Question", "name": "Does the estimate cost anything?",
         "acceptedAnswer": {"@type": "Answer", "text": "No. The specialists we connect you with offer free estimates. You pay nothing to this service, and nothing to the contractor unless you hire them for work."}},
        {"@type": "Question", "name": "Who will call me?",
         "acceptedAnswer": {"@type": "Answer", "text": "One independent local foundation and waterproofing contractor — the single specialist your request is sent to — will call from their own business number. This service calls only from (845) 697-1794, and before the specialist calls we will tell you their name and the number they will call from. Not a call center, and not a string of companies."}},
        {"@type": "Question", "name": "How many companies get my number?",
         "acceptedAnswer": {"@type": "Answer", "text": "One. Your request is sent to a single contractor. We do not sell your information to multiple companies."}},
        {"@type": "Question", "name": "What if nobody calls me?",
         "acceptedAnswer": {"@type": "Answer", "text": "Tell us. Email contact@ocfoundationconnect.com and we'll look into what happened with your request."}},
        {"@type": "Question", "name": "Are you the contractor?",
         "acceptedAnswer": {"@type": "Answer", "text": "No. We are a referral service based in Newburgh, NY. We don't do the work, and we don't set the contractor's prices or schedule."}},
    ],
}


def url_path_from_rel(rel):
    if rel == "index.html":
        return "/"
    return "/" + rel[: -len("/index.html")] + "/"


def seo_inject(html, url_path, audience="homeowner"):
    """Insert canonical + Open Graph + Twitter card + JSON-LD into <head>.
    Idempotent: returns html unchanged if canonical already present."""
    if 'rel="canonical"' in html:
        return html
    canonical = SITE_URL + url_path
    mt = re.search(r"<title>(.*?)</title>", html, re.S)
    md = re.search(r'<meta name="description" content="(.*?)"\s*/?>', html, re.S)
    title = mt.group(1) if mt else BIZ_PLAIN
    desc = md.group(1) if md else ""
    org_schema = ORG_SCHEMA
    if audience == "contractor":
        org_schema = {**ORG_SCHEMA, "telephone": CONTRACTOR_PHONE_SCHEMA}
    schemas = [org_schema]
    if url_path == "/":
        schemas.append(HOME_FAQ_SCHEMA)
    ld = "\n".join(
        '<script type="application/ld+json">'
        + json.dumps(s, ensure_ascii=False) + "</script>" for s in schemas)
    tags = (
        f'<link rel="canonical" href="{canonical}">\n'
        f'<meta property="og:type" content="website">\n'
        f'<meta property="og:site_name" content="{BIZ_PLAIN}">\n'
        f'<meta property="og:title" content="{title}">\n'
        f'<meta property="og:description" content="{desc}">\n'
        f'<meta property="og:url" content="{canonical}">\n'
        f'<meta name="twitter:card" content="summary">\n'
        f'<meta name="twitter:title" content="{title}">\n'
        f'<meta name="twitter:description" content="{desc}">\n'
        f"{ld}\n"
    )
    return html.replace("</head>", tags + "</head>", 1)


def write_sitemap_robots(base):
    """Scan the built tree for index.html pages and (re)write sitemap.xml
    + robots.txt covering every page on disk. Called at the end of every
    build (core and drafts) so the sitemap is always complete."""
    urls = []
    for root, dirs, files in os.walk(base):
        dirs[:] = [d for d in dirs if not d.startswith(".")]
        if "index.html" in files:
            rel = os.path.relpath(os.path.join(root, "index.html"), base)
            path = url_path_from_rel(rel.replace(os.sep, "/"))
            # /thank-you/ is a noindex conversion page — keep it out of
            # the sitemap (added Dec 12, 2026 with the hand-built SEM pages).
            if path != "/thank-you/":
                urls.append(path)
    urls.sort()
    body = "".join(f"  <url><loc>{SITE_URL}{u}</loc></url>\n" for u in urls)
    with open(os.path.join(base, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n'
                '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                + body + "</urlset>\n")
    with open(os.path.join(base, "robots.txt"), "w", encoding="utf-8") as f:
        f.write("User-agent: *\nAllow: /\n\n"
                f"Sitemap: {SITE_URL}/sitemap.xml\n")
    return urls


PAGES = []  # (path, html)

# =====================================================================
# CORE PAGES (English)
# =====================================================================

TOWNS = ["Newburgh", "Middletown", "Monroe", "New Windsor", "Warwick", "Goshen",
         "Washingtonville", "Montgomery", "Walden", "Pine Bush", "Port Jervis",
         "Chester", "Florida", "Cornwall", "Cornwall-on-Hudson", "Highland Falls",
         "Highland Mills", "Central Valley", "Harriman", "Greenwood Lake",
         "Otisville", "Maybrook", "Campbell Hall", "Circleville", "Bullville",
         "Salisbury Mills", "Rock Tavern", "Vails Gate", "Slate Hill", "Westtown",
         "Tuxedo", "Tuxedo Park", "Southfields", "Cuddebackville", "Huguenot",
         "Sparrow Bush", "Pine Island", "New Hampton", "Arden", "Bellvale"]
town_list_html = "\n        ".join(f"<li>{t}</li>" for t in TOWNS)

# Town pages (search-ranking panel move 2 / A-3, Dec 30, 2026): the
# homepage service-area list links every town that has its own page,
# with the town name as the anchor — before this, the 14 town pages
# were linked from nowhere on the site. Cornwall and New Windsor share
# one page. (Woodbury's page is linked from the county hubs' town
# sections; it has no entry in the TOWNS list above.)
TOWN_PAGE_LINKS = {
    "Newburgh": "/foundation-waterproofing-newburgh-ny/",
    "Middletown": "/foundation-waterproofing-middletown-ny/",
    "Monroe": "/foundation-waterproofing-monroe-ny/",
    "New Windsor": "/foundation-waterproofing-cornwall-new-windsor-ny/",
    "Warwick": "/foundation-waterproofing-warwick-ny/",
    "Goshen": "/foundation-waterproofing-goshen-ny/",
    "Washingtonville": "/foundation-waterproofing-washingtonville-ny/",
    "Montgomery": "/foundation-waterproofing-montgomery-ny/",
    "Walden": "/foundation-waterproofing-walden-ny/",
    "Pine Bush": "/foundation-waterproofing-pine-bush-ny/",
    "Port Jervis": "/foundation-waterproofing-port-jervis-ny/",
    "Chester": "/foundation-waterproofing-chester-ny/",
    "Florida": "/foundation-waterproofing-florida-ny/",
    "Cornwall": "/foundation-waterproofing-cornwall-new-windsor-ny/",
    "Maybrook": "/foundation-waterproofing-maybrook-ny/",
}
town_list_linked_html = "\n        ".join(
    f'<li><a href="{TOWN_PAGE_LINKS[t]}">{t}</a></li>' if t in TOWN_PAGE_LINKS
    else f"<li>{t}</li>" for t in TOWNS)

home_body = f"""
{disclosure("en")}
<section>
  <h2>Our mission</h2>
  <p>We connect Orange County homeowners facing foundation cracks and wet basements with
  one trusted local contractor — the right pro for their exact problem — fast, free for the
  homeowner, and with no runaround. One problem, one pro: your information is never sold to
  a list of companies.</p>
</section>
<section>
  <h2>Start with what you're seeing</h2>
  <p>Most people don't search for "foundation repair." They search for the thing they just
  found: a crack, a puddle, a wall that doesn't look straight anymore. Pick the closest match
  and we'll explain what it usually means.</p>
  {symptom_picker("en")}
</section>
<section>
  <h2>How this service works</h2>
  <ol class="steps">
    <li><strong>You send one request.</strong> Tell us the problem and your ZIP code. Your
    request goes to exactly one independent local specialist — never a list of companies.</li>
    <li><strong>The specialist calls you.</strong> Here is the real timing: we review and qualify your request first (that can take until the next morning); then the specialist's payment for your request has to post and clear, which takes 1–2 business days; only then is your request released and the specialist calls you. So the call typically comes within 2–3 business days — sooner when every step moves fast. If your request starts before a weekend or holiday, it takes longer: the business-day steps pause until the next business day. They'll ask a few questions and, if it's a fit, schedule a visit at a time that works for you.</li>
    <li><strong>You get a free estimate.</strong> The contractor inspects in person and quotes
    the work. No obligation — the decision is yours.</li>
  </ol>
  <p><a href="/how-it-works/">Read more about how it works</a></p>
</section>
<section>
  <h2>What we can connect you for</h2>
  <div class="cards">
    <div class="card"><h3><a href="/foundation-repair-orange-county-ny/">Foundation repair</a></h3>
    <p>Cracks, bowing walls, settling — the structural side of the house.</p></div>
    <div class="card"><h3><a href="/basement-waterproofing-orange-county-ny/">Basement waterproofing</a></h3>
    <p>Water in the basement, interior drainage, and sump pumps.</p></div>
    <div class="card"><h3><a href="/basement-water-after-rain/">Water after rain</a></h3>
    <p>The basement was dry until the storm. Here's what that usually means.</p></div>
    <div class="card"><h3><a href="/foundation-crack-repair-cost/">What does it cost?</a></h3>
    <p>Honest, typical price ranges for crack repair and waterproofing — and what moves them.</p></div>
  </div>
</section>
<section>
  <h2>Guides for what you're seeing</h2>
  <p>Our guide library walks through the problems Orange County homeowners actually
  find — water after rain, cracks in the wall, a sump pump that won't quit, a musty
  smell that won't leave — what each one usually means, what you can check yourself,
  and when it's time to have a specialist look in person.</p>
  <p><a href="/guides/">Browse the guide library</a></p>
</section>
<section>
  {zip_checker("en", "zc-home")}
</section>
<section>
  <h2>Orange County homes, Orange County problems</h2>
  <p>Orange County sits between the Hudson River and the Delaware, and its basements feel it.
  Spring thaw and snowmelt push water against foundation walls from March through May. Summer
  thunderstorms and fall nor'easters soak already-wet soil. Older homes in Newburgh, Middletown,
  and Port Jervis often sit on stone or block foundations; the post-war ranches and split-levels
  in New Windsor, Monroe, and Middletown's suburbs are mostly block or poured concrete — and
  both kinds crack, leak, and bow when the soil around them stays wet.</p>
  <h3>Towns we serve</h3>
  <ul class="town-list">
        {town_list_linked_html}
  </ul>
  <p>Don't see your town? If your home is in Orange County, NY, you're in the service area —
  use the ZIP checker above to confirm.</p>
</section>
<section>
  <h2>Common questions</h2>
  <dl class="faq">
    <dt>Does the estimate cost anything?</dt>
    <dd>No. The specialists we connect you with offer free estimates. You pay nothing to this
    service, and nothing to the contractor unless you hire them for work.</dd>
    <dt>Who will call me?</dt>
    <dd>Two calls, two numbers — both identified in advance. This service may call you
    only from (845) 697-1794. Your request then goes to one independent local foundation
    and waterproofing contractor — the single specialist, not a call center and not a
    string of companies — who will call from their own business number. Before that
    specialist calls, we will tell you their name and the number they will call from.
    If a call about your request comes from any other number, hang up and call us at
    (845) 697-1794.</dd>
    <dt>How many companies get my number?</dt>
    <dd>One. Your request is sent to a single contractor. We do not sell your information to
    multiple companies.</dd>
    <dt>What if nobody calls me?</dt>
    <dd>Tell us. Email <a href="mailto:{EMAIL}">{EMAIL}</a> and we'll look into what happened
    with your request.</dd>
    <dt>Are you the contractor?</dt>
    <dd>No. We are a referral service based in Newburgh, NY. We don't do the work, and we don't
    set the contractor's prices or schedule.</dd>
  </dl>
</section>
"""
PAGES.append(("index.html", render(
    "en",
    "Foundation Repair &amp; Basement Waterproofing Referrals in Orange County, NY | " + BIZ_PLAIN,
    "Free referral service connecting Orange County, NY homeowners with one independent local foundation repair and basement waterproofing specialist. Free estimates.",
    "/es/impermeabilizacion-de-sotanos/",
    home_body,
    hero_h1="Water in the basement? Cracks in the foundation?",
    hero_lede=("Tell us what you're seeing and we'll connect you with one trusted local "
               "specialist in Orange County, NY. Fast local response, a free estimate, and "
               "no obligation — your request goes to one contractor, not a list."),
    hero_cta=True, hero_phone=True, show_capacity=True, show_promises=True)))

how_body = f"""
{disclosure("en")}
<section>
  <h2>The short version</h2>
  <ol class="steps">
    <li><strong>You send one request.</strong> Use the form or start with the ZIP checker.
    Tell us what you're seeing at the house.</li>
    <li><strong>One local specialist gets it.</strong> Your request goes to a single
    independent foundation and waterproofing contractor who serves Orange County.</li>
    <li><strong>They call you.</strong> The contractor calls at the time you picked, asks
    about the problem, and can schedule a free in-person estimate.</li>
  </ol>
</section>
<section>
  <h2>What makes a request work</h2>
  <ul>
    <li><strong>Homeowners.</strong> This service is for the owner of the home (or a spouse or
    authorized decision-maker). If you rent, the fastest route is your landlord — and landlords
    are welcome to send a request for a property they own.</li>
    <li><strong>Orange County, NY.</strong> The home must be in Orange County. The ZIP checker
    on the <a href="/">home page</a> confirms your area instantly.</li>
    <li><strong>A real, current problem.</strong> Active water, cracks, bowing walls,
    settling, crawl-space moisture, or a failed sump pump. (General price shopping with no
    property or problem isn't something a specialist can act on.)</li>
  </ul>
</section>
<section>
  <h2>What we are — and what we aren't</h2>
  <p>We are a referral service run under the name {BIZ}, based in Newburgh, NY. We built this
  site to route Orange County homeowners to a local specialist without the usual lead-mill
  runaround: one request, one contractor, no bidding war over your phone number.</p>
  <p><strong>Our mission:</strong> We connect Orange County homeowners facing foundation
  cracks and wet basements with one trusted local contractor — the right pro for their exact
  problem — fast, free for the homeowner, and with no runaround. One problem, one pro: your
  information is never sold to a list of companies.</p>
  <p>We are <strong>not</strong> a contractor. We don't inspect homes, we don't quote prices
  for work, we don't schedule the contractor's crews, and we don't guarantee any contractor's
  work. The estimate, the contract, and the work itself are between you and the contractor.
  Before you hire anyone, check their insurance and references the way you would with any
  contractor you found on your own.</p>
</section>
<section>
  <h2>Your information</h2>
  <p>When you send a request, we record what you entered, when you sent it, and your consent
  to be contacted — and we pass the request to one contractor. Calls may be recorded so both
  sides have a record of the conversation. The full details are in our
  <a href="/privacy-policy/">privacy policy</a>.</p>
  <p><a class="btn btn-accent" href="/get-help/">Request a free estimate</a></p>
</section>
"""
PAGES.append(("how-it-works/index.html", render(
    "en", "How It Works | " + BIZ_PLAIN,
    "How the referral works: send one request, one independent local specialist receives it and calls you, free estimate with no obligation.",
    "/es/impermeabilizacion-de-sotanos/", how_body,
    hero_h1="How it works",
    hero_lede="One request. One local contractor. A free estimate. Here's the whole process, in plain language.", show_promises=True)))

contact_body = f"""
{disclosure("en")}
<section>
  <h2>Reach the service</h2>
  <p><strong>Business:</strong> {BIZ}<br>
  <strong>Based in:</strong> Newburgh, NY — serving homeowners across Orange County, NY<br>
  <strong>Email:</strong> <a href="mailto:{EMAIL}">{EMAIL}</a></p>
  <p class="phone-alt">Rather talk than type? Call <a href="tel:+18456971794">(845) 697-1794</a> and we'll take your whole request by phone — no form and no email needed.</p>
  <p>Email is the best way to reach us. We review messages during regular business hours and
  reply as soon as we can. If you're trying to reach the contractor about an estimate or a
  scheduled visit, contact them directly — they're the ones doing the work.</p>
</section>
<section>
  <h2>Want a free estimate?</h2>
  <p>The fastest route is the request form — it goes straight into the referral process:</p>
  <p><a class="btn btn-accent" href="/get-help/">Go to the request form</a></p>
</section>
<section>
  <h2>Something wrong with your request or this site?</h2>
  <p>If you sent a request and never heard back, if you want your information removed, or if
  something on this site is broken or wrong, email
  <a href="mailto:{EMAIL}">{EMAIL}</a> and tell us. We'd rather hear it from you than read it
  in a public complaint.</p>
</section>
"""
PAGES.append(("contact/index.html", render(
    "en", "Contact | " + BIZ_PLAIN,
    "Contact Orange County Foundation & Basement Connect — a referral service based in Newburgh, NY serving Orange County homeowners.",
    "/es/impermeabilizacion-de-sotanos/", contact_body,
    hero_h1="Contact us",
    hero_lede="Questions about a request, your information, or this site — here's how to reach the referral service.")))

privacy_body = f"""
{disclosure("en")}
<section>
  <p><em>Last updated: December 2026.</em></p>
  <h2>Who we are</h2>
  <p>{BIZ} is a referral service based in Newburgh, NY. We connect homeowners in Orange
  County, NY with one independent local foundation and basement waterproofing contractor.
  This policy explains what information we collect when you use this site, and what happens
  to it.</p>
  <h2>What we collect</h2>
  <ul>
    <li><strong>What you type into a request form:</strong> your name, phone number, optional
    email, the home's ZIP code, the type of problem, whether you own the home, your preferred
    callback time, and anything you add in the message box.</li>
    <li><strong>Consent records:</strong> when you submit a request, we record the date and
    time, the consent language you agreed to, and a consent certificate for the submission.</li>
    <li><strong>Call records:</strong> if you call our phone number, the call may be recorded,
    and we keep the number, time, and length of the call.</li>
    <li><strong>Basic technical data:</strong> standard server logs (such as IP address and
    browser type) needed to run and protect the site.</li>
    <li><strong>Analytics and advertising measurement:</strong> this site uses Google Tag Manager to load Google Analytics, which helps us understand how visitors use the site, and GoatCounter, a privacy-focused analytics tool, to count page views. When you submit a request, the confirmation page (/thank-you/) is also used to measure that submission in Google Ads, so we can tell whether our ads led to a request. These tools may use cookies or similar technology. If you arrived from an ad, we also record the ad source information in the link (such as utm_source and gclid) and send it with your request.</li>
  </ul>
  <h2>Who receives your information</h2>
  <p>When you send a request, your information goes to <strong>one</strong> independent local
  foundation and waterproofing contractor so they can contact you about a free estimate. We
  do not sell your request to multiple companies, and we do not share it with anyone else
  except service providers who help us operate (for example, phone and form processing), who
  may only use it to run this service. If you join the roofing alert list, your information is used only to send the single Orange County Roofing Connect launch alert you asked for; it is not sold, not shared with any contractor, and not used for any other service.</p>
  <h2>How the contractor may contact you</h2>
  <p>By submitting a request with the consent box checked, you agree to be contacted by phone
  call or text message by the contractor your request was sent to, and by us about your
  request. Calls and texts may be recorded. Consent is not a condition of receiving service.
  You can opt out of texts at any time by replying STOP, and out of calls by telling us or
  the contractor.</p>
  <h2>How long we keep it</h2>
  <p>We keep request and consent records for as long as needed to operate the service and to
  document consent — consent certificates are retained for up to five years. You can ask us
  what we hold about you, or ask us to delete it, at any time.</p>
  <h2>Your choices</h2>
  <ul>
    <li>Ask what information we hold about you.</li>
    <li>Ask us to correct or delete it.</li>
    <li>Withdraw consent to be contacted.</li>
  </ul>
  <p>For any of these, email <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
  <h2>Changes to this policy</h2>
  <p>If this policy changes, the new version will be posted on this page with a new date.
  The policy that applies to your request is the one in effect when you sent it.</p>
</section>
"""
PAGES.append(("privacy-policy/index.html", render(
    "en", "Privacy Policy | " + BIZ_PLAIN,
    "Privacy policy for Orange County Foundation & Basement Connect: what the request form collects, who receives it (one contractor), and how consent is recorded.",
    "/es/impermeabilizacion-de-sotanos/", privacy_body,
    hero_h1="Privacy policy",
    hero_lede="What we collect, who gets it (one contractor), and how to get it back or delete it.")))

terms_body = f"""
{disclosure("en")}
<section>
  <p><em>Last updated: November 2026.</em></p>
  <h2>What this service is</h2>
  <p>{BIZ} operates this website as a <strong>referral (connection) service</strong>. We
  connect homeowners in Orange County, NY with one independent local foundation and basement
  waterproofing contractor. We are not a contractor. We do not perform, supervise, price, or
  guarantee any foundation, waterproofing, or other construction work.</p>
  <h2>No affiliation</h2>
  <p>The contractor who receives your request is an independent business. Nothing on this site
  means we are partners, agents, employers, or affiliates of that contractor, and the
  contractor is not our agent. Any estimate, contract, warranty, or work is solely between
  you and the contractor.</p>
  <h2>Estimates and prices</h2>
  <p>Price ranges mentioned on this site are typical market ranges published for general
  information. They are not quotes, offers, or promises. Only the contractor can price your
  job, after seeing your home.</p>
  <h2>Eligibility</h2>
  <p>The referral service is intended for homeowners (or their spouses or authorized
  decision-makers) whose property is in Orange County, NY. Submitting a request does not
  guarantee that a contractor will contact you or offer an estimate.</p>
  <h2>Your responsibilities</h2>
  <p>Give accurate information in a request, and do your own diligence before hiring any
  contractor — including verifying insurance and references. If a situation is an emergency
  (for example, active flooding near electrical equipment), contact emergency services or a
  licensed electrician first; this site is not an emergency service.</p>
  <h2>Site content</h2>
  <p>Content on this site is general information about foundation and basement problems, not
  professional engineering or construction advice for your specific home.</p>
  <h2>Contact</h2>
  <p>Questions about these terms: <a href="mailto:{EMAIL}">{EMAIL}</a>. These terms are
  governed by the laws of the State of New York.</p>
</section>
"""
PAGES.append(("terms/index.html", render(
    "en", "Terms of Use | " + BIZ_PLAIN,
    "Terms of use for Orange County Foundation & Basement Connect: a connection service, not the contractor; no affiliation; estimates come from the contractor.",
    "/es/impermeabilizacion-de-sotanos/", terms_body,
    hero_h1="Terms of use",
    hero_lede="Plain terms for a plain service: we connect, the contractor does the work.")))

access_body = f"""
{disclosure("en")}
<section>
  <h2>Our commitment</h2>
  <p>We want every Orange County homeowner to be able to use this site, including people who
  use screen readers, keyboards, or other assistive technology. We build and check this site
  against the Web Content Accessibility Guidelines (WCAG) 2.1 at the AA level.</p>
  <h2>What we've done</h2>
  <ul>
    <li>Every form field has a visible label; the ZIP checker and symptom picker work with a
    keyboard alone and announce their results to assistive technology.</li>
    <li>Text and background colors are chosen for sufficient contrast, and links and buttons
    show a clear focus outline.</li>
    <li>Pages use semantic headings and landmarks, a skip-to-content link, and text that
    stays readable when zoomed.</li>
    <li>No information on this site is conveyed by color alone, and nothing here requires a
    mouse.</li>
  </ul>
  <h2>Tell us if something doesn't work</h2>
  <p>Accessibility is ongoing work, and this statement describes the site as it stands today.
  If any part of this site is hard for you to use, email
  <a href="mailto:{EMAIL}">{EMAIL}</a> and tell us what page and what went wrong. We'll fix
  it as quickly as we can — and if you need the information another way in the meantime, ask
  and we'll provide it.</p>
</section>
"""
PAGES.append(("accessibility/index.html", render(
    "en", "Accessibility Statement | " + BIZ_PLAIN,
    "Accessibility statement for Orange County Foundation & Basement Connect: WCAG 2.1 AA target, labeled forms, keyboard-operable tools, and how to report a barrier.",
    "/es/impermeabilizacion-de-sotanos/", access_body,
    hero_h1="Accessibility statement",
    hero_lede="How this site is built to be usable by everyone — and how to tell us when it isn't.")))

gethelp_body = f"""
{disclosure("en")}
<section>
  <h2>First — is the home in Orange County?</h2>
  {zip_checker("en", "zc-gethelp")}
</section>
<section>
  <h2>Request a free estimate</h2>
  <p>Fill this out and your request goes to one independent local foundation and waterproofing
  specialist — not a list of companies. The estimate is free and there's no obligation.</p>
  <p class="phone-alt">Rather talk than type? Call <a href="tel:+18456971794">(845) 697-1794</a> and we'll take your whole request by phone — no form and no email needed.</p>
  {full_form("en")}
  <p>This service is for homeowners. If you rent, your landlord is the person who can request
  work on the property — landlords are welcome to use this form for a home they own.</p>
</section>
"""
PAGES.append(("get-help/index.html", render(
    "en", "Request a Free Estimate | " + BIZ_PLAIN,
    "Request a free foundation or basement waterproofing estimate in Orange County, NY. One request goes to one independent local specialist.",
    "/es/impermeabilizacion-de-sotanos/", gethelp_body,
    hero_h1="Request a free estimate",
    hero_lede="One form, one local specialist, one call back. Here's exactly what we ask and why.", show_capacity=True, show_promises=True)))

referral_body = f"""
{disclosure("en")}
<section>
  <h2>Run into a foundation job that isn't yours?</h2>
  <p>If you're a contractor and you come across a cracked foundation or a wet basement that's
  not your trade — or bigger than you want to take on — don't just walk away from it. Refer it
  here instead. The homeowner still gets the work done, and you take half of what we collect
  for the lead.</p>
</section>
<section>
  <h2>How referrals work</h2>
  <ul>
    <li><strong>Send us the homeowner.</strong> Fill out the form below with your name and
    phone number, and the homeowner's name, phone number, town, and problem.</li>
    <li><strong>The homeowner goes to ONE contractor.</strong> We connect them with one
    independent local foundation and basement waterproofing specialist. Their information is
    never sold to a list of companies.</li>
    <li><strong>You get 50% of what we collect.</strong> When the buyer pays us for the lead,
    you get half of it — paid when the buyer pays. If we don't collect, nobody owes anything.</li>
    <li><strong>The number has to be real.</strong> The homeowner's phone number must be a
    real, working number for the referral to count.</li>
    <li><strong>Your phone number is your credit.</strong> We track every referral to the
    phone number you give us, so use the same number every time you refer.</li>
  </ul>
</section>
<section>
  <h2>Refer a job</h2>
  {referral_form()}
</section>
<section>
  <h2>Prefer to talk first?</h2>
  <p>Call us at <a href="tel:+18453226893">(845) 322-6893</a> or email
  <a href="mailto:{EMAIL}">{EMAIL}</a>. {BIZ} is a referral service based in
  Newburgh, NY, serving homeowners across Orange County, NY.</p>
</section>
"""
PAGES.append(("contractors-refer-a-job/index.html", render(
    "en", "Refer a Job — Contractors | " + BIZ_PLAIN,
    "Contractors: refer a foundation crack or wet basement job in Orange County, NY that is not your trade, and get 50% of what we collect for the lead.",
    "/es/impermeabilizacion-de-sotanos/", referral_body,
    hero_h1="Refer a job",
    hero_lede="Foundation work that isn't your trade? Refer it here — the homeowner gets one local specialist, and you get 50% of what we collect.", audience="contractor")))

local_pros_body = f"""
{disclosure("en")}
<section>
  <h2>Why this page exists</h2>
  <p>We connect Orange County homeowners with one local foundation and basement
  waterproofing specialist — that is all we do. But basement water rarely travels alone.
  The problem that brought you here often sits right next to a different trade's problem:
  the inspector who first flagged the crack, the septic system that gets confused with
  groundwater, the plumbing leak that was never groundwater at all, or the yard that keeps
  sending water at the house. The businesses below are local and work in those trades.</p>
</section>
<section>
  <h2>Home inspectors</h2>
  <p>An inspector is usually the first person to put "foundation crack" or "water
  intrusion" in writing — most often during a home purchase. If you are buying, our guide to
  <a href="/buying-a-home-with-foundation-issues/">buying a home with foundation issues</a>
  explains what those findings do and don't mean.</p>
  <div class="cards">
    <div class="card">
      <h3><a href="https://rocknrollhomeinspections.com" target="_blank" rel="noopener">Rock &amp; Roll Home Inspections LLC</a></h3>
      <p><strong>Trade:</strong> Home inspection<br>
      <strong>Area:</strong> Orange County and neighboring Hudson Valley counties</p>
      <p>A licensed local home inspector — the kind of inspection that surfaces foundation
      and water findings before a sale closes.</p>
    </div>
    <div class="card">
      <h3><a href="https://www.rcrinspection.com" target="_blank" rel="noopener">RCR Inspections, Inc.</a></h3>
      <p><strong>Trade:</strong> Home inspection<br>
      <strong>Area:</strong> Orange County and the wider Hudson Valley</p>
      <p>Home inspections for buyers and sellers across the region, including the
      foundation and moisture checks that start most basement conversations.</p>
    </div>
    <div class="card">
      <h3><a href="https://longsgcs.net" target="_blank" rel="noopener">Longs GCS LLC</a></h3>
      <p><strong>Trade:</strong> Home inspection<br>
      <strong>Area:</strong> Orange County, including Montgomery and Blooming Grove</p>
      <p>A licensed home inspector whose site publishes homeowner guidance alongside its
      inspection services.</p>
    </div>
  </div>
</section>
<section>
  <h2>Septic &amp; sewer</h2>
  <p>A failing septic system and plain groundwater get mistaken for each other all the
  time — and the fix for one does nothing for the other. Our
  <a href="/septic-backup-or-groundwater-basement/">septic backup or groundwater guide</a>
  walks through telling them apart.</p>
  <div class="cards">
    <div class="card">
      <h3><a href="https://digsomething.com" target="_blank" rel="noopener">Dig Something Septic</a></h3>
      <p><strong>Trade:</strong> Septic pumping, inspections, repairs, and installs<br>
      <strong>Area:</strong> Based in Goshen; serves Orange, Sullivan, and Ulster counties</p>
      <p>An owner-operated septic company — the call to make when the water problem turns
      out to be on the septic side.</p>
    </div>
    <div class="card">
      <h3><a href="https://www.busybeesepticservices.com" target="_blank" rel="noopener">Busy Bee Septic and Excavating LLC</a></h3>
      <p><strong>Trade:</strong> Septic services and excavating<br>
      <strong>Area:</strong> Based in Maybrook; serves Orange County</p>
      <p>Septic work plus the excavating side — drainage and grading around a foundation
      included.</p>
    </div>
  </div>
</section>
<section>
  <h2>Plumbing, heating &amp; cooling</h2>
  <p>Some "basement water" is a plumbing leak wearing a disguise. If water shows up with
  no rain in sight, start with our
  <a href="/water-main-leak-or-groundwater/">water main leak or groundwater guide</a> —
  then call a plumber if the sort says plumbing.</p>
  <div class="cards">
    <div class="card">
      <h3><a href="https://nebraskyplumbing.com" target="_blank" rel="noopener">Nebrasky Plumbing, Heating &amp; Cooling</a></h3>
      <p><strong>Trade:</strong> Plumbing, heating, and cooling<br>
      <strong>Area:</strong> Based in Monroe; serves all of Orange County</p>
      <p>A family-owned local company whose plumbers work in Orange County basements
      every day — sump pumps, water heaters, and leaks included.</p>
    </div>
    <div class="card">
      <h3><a href="https://jonesservices.com" target="_blank" rel="noopener">Jones Services</a></h3>
      <p><strong>Trade:</strong> Plumbing, HVAC, and electrical<br>
      <strong>Area:</strong> Based in Goshen; serves the Hudson Valley</p>
      <p>A long-running Goshen company covering the three trades that meet in a basement:
      water, heat, and power.</p>
    </div>
  </div>
</section>
<section>
  <h2>Drainage &amp; yard water</h2>
  <p>Plenty of wet basements start outside: grading that slopes the wrong way, downspouts
  dumping at the foundation, runoff with nowhere to go. Our
  <a href="/basement-water-after-rain/">basement water after rain guide</a> covers the
  inside view; these are the local pros for the yard side.</p>
  <div class="cards">
    <div class="card">
      <h3><a href="https://bernickerandsonlandscaping.com" target="_blank" rel="noopener">Bernicker &amp; Son Landscaping</a></h3>
      <p><strong>Trade:</strong> Landscaping and yard drainage — French drains, grading, downspout extensions, dry wells<br>
      <strong>Area:</strong> Newburgh</p>
      <p>A Newburgh company whose drainage work is the yard side of the same problem we
      sort from the basement side.</p>
    </div>
    <div class="card">
      <h3><a href="https://krafftslandscape.com" target="_blank" rel="noopener">Krafft's Property Services</a></h3>
      <p><strong>Trade:</strong> Landscaping and drainage — grading, drains, runoff management<br>
      <strong>Area:</strong> Based in Cornwall; serves all of Orange County</p>
      <p>Drainage work aimed at moving water away from the foundation instead of
      into it.</p>
    </div>
  </div>
</section>
<section>
  <h2>About this list — please read</h2>
  <p>These businesses are listed because they are local and work in the trades above —
  nothing more. We have <strong>no partnership or business arrangement</strong> with any
  of them, nobody pays to be listed here, and a listing is <strong>not an endorsement</strong>
  or a guarantee of anyone's work. Check any pro's license, insurance, and references the
  way you would with any business you found on your own. If we missed a local pro in one of
  these trades, email us at <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
</section>
<section>
  <h2>And if the problem IS the foundation or the waterproofing?</h2>
  <p>That's our lane. Send one request and we'll connect you with one independent local
  specialist for a free estimate — or call
  <a href="tel:+18456971794">(845) 697-1794</a>.</p>
  <p><a class="btn btn-accent" href="/get-help/">Request a free estimate</a></p>
</section>
"""
PAGES.append(("local-pros/index.html", render(
    "en", "Local Pros We Point Homeowners To | " + BIZ_PLAIN,
    "Local Orange County, NY pros for the problems around a wet basement: home inspectors, septic services, plumbers, and drainage landscapers. Listed by a local referral service; no endorsement implied.",
    "/es/impermeabilizacion-de-sotanos/", local_pros_body,
    hero_h1="Local pros we point homeowners to",
    hero_lede="Foundation and waterproofing are our lane. When the problem around your basement belongs to a different trade, these are local businesses in those trades.")))

# =====================================================================
# WAVE 1 SERVICE / PROBLEM PAGES (English)
# =====================================================================

def svc_page(path, title, desc, h1, lede, sections, default_problem, form_intro,
             toggle="/es/impermeabilizacion-de-sotanos/"):
    body = f"""
{disclosure("en")}
{sections}
<section>
  <h2>{form_intro}</h2>
  {short_form("en", default_problem, "sf-" + path.split("/")[0][:12])}
</section>
"""
    return (path + "/index.html", render("en", title, desc,
            toggle, body, hero_h1=h1, hero_lede=lede))

# --- 1. Foundation repair hub ---
s = """
<section>
  <h2>Foundation problems don't heal</h2>
  <p>A foundation crack, a bowing wall, a floor that's started to slope — these are the house
  telling you something changed underneath it. In Orange County, the usual drivers are water
  and soil: heavy spring rain and snowmelt saturate the ground, clay-heavy soils in parts of
  the county swell and push, and freeze-thaw cycles work cracks wider year after year.</p>
  <p>The housing stock here spans a wide range. Homes in Newburgh, Middletown, and Port Jervis
  often stand on stone or concrete-block foundations that are a century old. Post-war homes in
  New Windsor, Monroe, and the Middletown suburbs are block or poured concrete. The repair
  approach is different for each — which is why a real fix starts with someone looking at your
  actual foundation, not a phone quote.</p>
</section>
<section>
  <h2>Signs worth acting on</h2>
  <div class="cards">
    <div class="card"><h3><a href="/foundation-crack-repair/">Foundation cracks</a></h3>
    <p>Vertical, horizontal, and stair-step cracks — and which ones are structural.</p></div>
    <div class="card"><h3><a href="/bowing-basement-walls/">Bowing basement walls</a></h3>
    <p>A wall curving inward under soil pressure is a structural problem, not a cosmetic one.</p></div>
    <div class="card"><h3><a href="/signs-of-foundation-settling/">Settling and sloping floors</a></h3>
    <p>Sticking doors, cracked drywall, floors that slope — the classic settling checklist.</p></div>
    <div class="card"><h3><a href="/foundation-crack-repair-cost/">Crack repair costs</a></h3>
    <p>Typical ranges for crack injection, and when a crack points to a bigger job.</p></div>
  </div>
</section>
<section>
  <h2>What a foundation specialist does</h2>
  <p>Depending on what they find, a foundation contractor may seal and inject cracks, stabilize
  a bowing wall with anchors or reinforcement, or support a settling section of the house.
  The right method depends on your foundation type, the soil, and how far the problem has gone.
  That's the contractor's call after an in-person inspection — and the inspection and estimate
  are free through this service.</p>
</section>
<section>
  <h2>The repair methods, in plain terms</h2>
  <p>Foundation repair is a short list of methods matched to specific problems. Anyone
  who quotes one before seeing your foundation is guessing. The honest version of
  each:</p>
  <ul>
    <li><strong>Crack injection.</strong> For a non-structural leaking crack in poured
    concrete: the crack is sealed and filled from inside with a material that bonds
    through the wall and closes the water path. It is the right fix for a crack that
    is only a crack. If the crack is a symptom of movement, sealing it alone won't
    hold — and a straight answer at the estimate will tell you that. More:
    <a href="/foundation-crack-repair/">foundation crack repair</a>.</li>
    <li><strong>Wall anchors and reinforcement.</strong> For a wall that is bowing
    inward under soil pressure. Reinforcement can hold a wall that has barely begun
    to move; anchors tie the wall back to stable soil beyond it and can relieve the
    pressure bending it. Which one fits depends on how far the wall has moved and
    what is outside it. More: <a href="/bowing-basement-walls/">bowing basement
    walls</a>.</li>
    <li><strong>Support for settling sections.</strong> For a corner or a section of
    the house that is sinking unevenly, the fix is support carried down to soil that
    can bear the load, so the movement stops instead of continuing season by season.
    The signs that point here — sticking doors, diagonal drywall cracks, sloping
    floors — are on our <a href="/signs-of-foundation-settling/">settling
    checklist</a>.</li>
    <li><strong>Drainage, the other half.</strong> Most structural pressure starts as
    water: saturated soil is heavier, pushes harder, and swells clay. A repair plan
    that ignores the water is treating the symptom. That is why foundation work and
    <a href="/basement-waterproofing-orange-county-ny/">basement waterproofing</a>
    are one conversation here, not two sales pitches.</li>
  </ul>
</section>
<section>
  <h2>What it typically costs</h2>
  <p>Crack injection — the most common single repair — typically runs
  <strong>$400–$1,500 per crack</strong>, depending on the crack's length, whether it
  leaks, and how accessible it is. Structural foundation work — stabilizing a bowing
  wall, supporting a settling section — falls in a similar band to a full
  waterproofing system, <strong>about $5,000–$15,000</strong> for most homes. These
  are typical market ranges for this kind of work, published for general
  information — not quotes. What moves the number:</p>
  <ul>
    <li><strong>The method:</strong> sealing a crack and anchoring a wall are
    different jobs at different scales.</li>
    <li><strong>How far it has gone:</strong> a wall caught early is reinforcement;
    the same wall caught late can be anchors plus drainage plus interior
    restoration.</li>
    <li><strong>Foundation type and access:</strong> stone, block, and poured walls
    each change the labor, and finished basements cost more to open and put
    back.</li>
    <li><strong>Whether water is part of it:</strong> a structural problem with a
    drainage problem underneath it is two jobs, and doing only the visible one is
    how repairs fail.</li>
  </ul>
  <p>Only an in-person estimate can price your house — and through this service the
  estimate is free. The detailed breakdown lives at
  <a href="/foundation-crack-repair-cost/">foundation crack repair cost</a>.</p>
</section>
<section>
  <h2>Towns we serve</h2>
  <p>The service covers all of Orange County, NY. These towns have their own pages —
  most pair the structural side with the waterproofing side, because here they
  usually arrive together:</p>
  <ul class="town-list">
        <li><a href="/foundation-waterproofing-newburgh-ny/">Newburgh</a> (also: <a href="/foundation-repair-newburgh-ny/">Newburgh foundation repair</a>)</li>
        <li><a href="/foundation-waterproofing-middletown-ny/">Middletown</a></li>
        <li><a href="/foundation-waterproofing-monroe-ny/">Monroe</a></li>
        <li><a href="/foundation-waterproofing-cornwall-new-windsor-ny/">Cornwall &amp; New Windsor</a></li>
        <li><a href="/foundation-waterproofing-warwick-ny/">Warwick</a></li>
        <li><a href="/foundation-waterproofing-goshen-ny/">Goshen</a></li>
        <li><a href="/foundation-waterproofing-washingtonville-ny/">Washingtonville</a></li>
        <li><a href="/foundation-waterproofing-montgomery-ny/">Montgomery</a></li>
        <li><a href="/foundation-waterproofing-walden-ny/">Walden</a></li>
        <li><a href="/foundation-waterproofing-pine-bush-ny/">Pine Bush</a></li>
        <li><a href="/foundation-waterproofing-port-jervis-ny/">Port Jervis</a></li>
        <li><a href="/foundation-waterproofing-chester-ny/">Chester</a></li>
        <li><a href="/foundation-waterproofing-florida-ny/">Florida</a></li>
        <li><a href="/foundation-waterproofing-maybrook-ny/">Maybrook</a></li>
        <li><a href="/foundation-waterproofing-woodbury-ny/">Woodbury</a></li>
  </ul>
  <p>Don't see your town? If your home is in Orange County, you're in the service
  area — the ZIP checker on the <a href="/">homepage</a> confirms it in seconds.</p>
</section>
<section>
  <h2><h2>What the in-person assessment actually checks</h2>
  <p>A foundation assessment is measurement before opinion. The specialist maps
  the cracks — width, direction, whether the wall is offset across the crack or
  merely opened by it — because each pattern names a different movement. Doors
  and windows get opened and closed: a door that started binding in the same
  season a crack appeared is the house reporting its own shift. Floors get
  checked for slope, walls for plumb and bow, and the basement's water history
  gets read alongside, because water and movement are so often the same story
  told twice. Outside, the walk covers grading, roof-water discharge, trees
  close to the wall, and the soil itself — the county's clay and shale behave
  very differently when wet and when dry. What you should hear first is which
  kind of movement yours is — shrinkage, settlement, pressure, or heave — and
  whether it looks finished or still moving, before any method is mentioned.</p>
</section>
<section>
  <h2>Which cracks are cosmetic, and which are structural</h2>
  <p>Most hairline cracks are the concrete's autobiography: it shrank as it
  cured, and the crack has not changed since. Those are cosmetic — worth sealing
  against water, not worth fearing. The structural list is shorter and more
  specific. Stair-step cracks climbing through block joints say one part of the
  footing is moving relative to another. A horizontal crack along the middle of
  a block wall is soil pressure bending the wall inward — the wall is being
  pushed, not settling. A vertical crack that is wider at one end, or offset so
  one side sits proud of the other, says the movement is uneven and possibly
  ongoing. Cracks that arrive with company — sticking doors, sloping floors,
  gaps opening at trim and ceilings — have already told you they are not about
  the surface. The dividing line is never the crack alone; it is the crack plus
  its pattern plus its history.</p>
</section>
<section>
  <h2>The county's soils and seasons</h2>
  <p>Orange County foundations sit on glacial leftovers — clay that swells when
  wet and shrinks hard in a dry summer, shale that breaks down toward the
  surface, and pockets of ledge that hold some footings rock-still while the
  rest of the house moves. That mix is why two houses on the same street can age
  so differently, and why a crack can breathe with the seasons: clay shrinkage
  in a drought opens gaps that a wet spring closes again. Freeze and thaw work
  the shallow end of the problem, and the hillside lots add slow creep to the
  list. None of this makes movement normal to ignore — it makes the pattern the
  diagnosis. A crack that moves with the seasons asks for monitoring and soil
  moisture management; a crack that only ever grows in one direction asks for
  support.</p>
</section>
<section>
  <h2>Repair now, monitor, or leave alone</h2>
  <p>The honest answer is sometimes a pencil. For a crack that looks finished —
  hairline, stable, dry — the professional move is to mark its ends with dated
  pencil lines or a simple gauge and check it across a season; movement that
  has stopped does not need steel. Monitoring has a limit, though: a crack that
  lengthens past its marks, a wall whose bow increases, doors that go from fine
  to stuck in one season, or water arriving through a crack that used to be dry
  all graduate the problem from watch to repair. And a few things never wait —
  a wall visibly leaning, a floor dropping away from a wall, a crack you can
  see daylight or daylight's weather through. The estimate's job is to sort your
  house into one of those three buckets with evidence, and a specialist who
  cannot explain why yours landed where it did has not finished the
  assessment.</p>
</section>

<section>
  <h2>What stabilization looks like, step by step</h2>
  <p>Structural work sounds drastic from the kitchen table, so here is the
  ordinary shape of it. For a bowing wall, the crew first relieves what can be
  relieved — soil pressure managed, water dealt with — then installs anchors or
  braces at engineered spacing along the wall, each one tied back into stable
  ground or braced against the floor structure, and brings the load onto them
  gradually. Straightening, when it is possible at all, happens slowly and only
  as far as the wall safely allows; many walls are stabilized exactly where
  they stand, which is a complete and honest outcome. For a settling footing,
  piers or piles are driven or screwed down alongside it until they reach soil
  or ledge that does not move, brackets transfer the footing's load onto them,
  and the house is lifted only as much as the structure accepts without cracking
  what sits above it. Either way the visible end is modest: patched openings,
  backfilled soil, a wall or footing now reporting to something solid. The
  paperwork is part of the work — what was installed, where, and to what depth
  or torque is the record the next owner, and the next specialist, will ask
  for.</p>
</section>
<section>
  <h2>Selling a house with a foundation history</h2>
  <p>Almost every older Orange County house has some foundation history, and
  sellers worry it is a mark against the house. Buyers and their inspectors
  worry about something narrower: movement that is unexplained or unfinished.
  A crack with a dated monitoring record reads as a house that has been watched.
  A repair with its paperwork — the scope, the method, the installer's name —
  reads as a problem that was closed. An undocumented patch reads as a question
  nobody can answer, and unanswered questions are what actually cost money at a
  closing table. New York's disclosure form asks what the seller knows about
  the structure and about water in the basement; the honest, documented answer
  is both the legal position and, as it happens, the commercially better one.
  If you are buying rather than selling, the same logic runs in reverse: ask
  what has been done, ask for the paper, and have the pattern read by someone
  who does not profit from the answer.</p>
</section>

<section>
  <h2>Common questions</h2>
  <dl class="faq">
    <dt>Does the estimate cost anything?</dt>
    <dd>No. The specialists we connect you with offer free estimates. You pay nothing
    to this service, and nothing to the contractor unless you hire them for work.</dd>
    <dt>Who will call me?</dt>
    <dd>One independent local specialist — the single contractor your request is sent
    to, not a call center and not a string of companies. This service may call you
    only from (845) 697-1794, and before the specialist calls, we will tell you their
    name and the number they will call from.</dd>
    <dt>Are you the contractor?</dt>
    <dd>No. We are a referral service based in Newburgh, NY. We don't do the work, and
    we don't set the contractor's prices or schedule.</dd>
    <dt>My crack is hairline and dry. Can it wait?</dt>
    <dd>Often, yes — a dry, hairline vertical crack that hasn't changed in years is
    usually more nuisance than emergency. The cracks that deserve a prompt look are
    the ones that leak, keep growing, run horizontal, or come with a wall starting
    to bow or floors starting to slope. Watching a crack means marking its ends with
    pencil and a date, and checking whether it moves.</dd>
    <dt>Do I need an engineer instead?</dt>
    <dd>Start with the free estimate. For a straightforward repair it is the whole
    first step; if what the specialist finds needs an engineer's design, they will
    tell you. Our guide to
    <a href="/foundation-inspection-what-to-expect/">foundation inspections</a>
    explains how home inspectors, contractors, and engineers differ.</dd>
    <dt>Will the cracks come back after a repair?</dt>
    <dd>A stabilized wall or footing is expected to stay where it was left —
    that is the point of the work. What can still happen is new, unrelated
    shrinkage cracking elsewhere in the concrete, which is cosmetic. Keep the
    dated pencil marks habit for a season after any repair; it is the cheapest
    proof, either way, that the movement has stopped.</dd>
    <dt>Does a repaired foundation hurt resale?</dt>
    <dd>A documented repair usually reads better than an undocumented crack.
    Buyers and inspectors price uncertainty, not history — the scope, the
    method, and the installer's name on paper turn a worry into a closed item.
    See the selling section above for how the paperwork plays at a closing
    table.</dd>
  </dl>
</section>
"""
PAGES.append(svc_page("foundation-repair-orange-county-ny",
    "Foundation Repair in Orange County, NY | " + BIZ_PLAIN,
    "Get connected with one independent local foundation repair specialist in Orange County, NY. Cracks, bowing walls, settling — free in-person estimates.",
    "Foundation repair in Orange County, NY",
    "Cracks, bowing walls, or a house that's settling? We connect Orange County homeowners with one independent local foundation specialist for a free estimate.",
    s, "cracks", "Request a free foundation estimate",
    toggle="/es/reparacion-de-cimientos/"))

# --- 2. Waterproofing hub ---
s = """
<section>
  <h2>Why Orange County basements get wet</h2>
  <p>Most wet basements here aren't a mystery. The county gets heavy spring rain on top of
  snowmelt, summer downpours, and fall nor'easters — and a lot of that water ends up against
  foundation walls. Homes near the Wallkill River, Moodna Creek, and the low ground along the
  Hudson and Delaware corridors deal with high water tables on top of it. When the soil around
  your foundation is saturated, water finds the easiest way in: floor-wall joints, cracks,
  and porous block.</p>
</section>
<section>
  <h2>What waterproofing actually involves</h2>
  <p>Real basement waterproofing is usually an <strong>interior drainage system</strong>: a
  channel installed along the inside perimeter of the foundation that collects water before
  it spreads across the floor and routes it to a <a href="/sump-pump-installation-repair/">sump
  pump</a>, which sends it outside and away from the house. Exterior grading, gutters, and
  downspout extensions matter too — a good contractor will tell you if part of your problem
  can be solved from outside before selling you a system.</p>
  <div class="cards">
    <div class="card"><h3><a href="/basement-water-after-rain/">Water after rain</a></h3>
    <p>Dry basement, big storm, wet floor. What that pattern usually means.</p></div>
    <div class="card"><h3><a href="/sump-pump-installation-repair/">Sump pumps</a></h3>
    <p>Installation, replacement, battery backups, and what failure looks like.</p></div>
    <div class="card"><h3><a href="/wet-basement-smell-mold/">Musty smell or mold</a></h3>
    <p>The smell is a moisture symptom. The moisture is the problem.</p></div>
    <div class="card"><h3><a href="/basement-waterproofing-cost/">Waterproofing costs</a></h3>
    <p>Typical ranges for interior drainage systems and what changes the price.</p></div>
  </div>
</section>
<section>
  <h2>When to act</h2>
  <p>Water that shows up once after a freak storm is worth watching. Water that shows up every
  spring, puddles that keep coming back to the same corner, efflorescence (white crust) on the
  walls, or a sump pit that runs constantly — that's a pattern, and patterns get worse, not
  better. A free estimate costs you an hour and tells you which one you're dealing with.</p>
</section>
<section>
  <h2>The methods, compared</h2>
  <p>Waterproofing is not one product. It is a short list of methods, and the right one
  depends on where your water actually enters — which is why the diagnosis comes before
  the quote. Here is the honest version of each:</p>
  <ul>
    <li><strong>Interior drainage system.</strong> The standard fix for water coming
    through the floor or the floor-wall joint. A channel is installed along the inside
    perimeter of the foundation, below the floor line, where it collects groundwater
    before it spreads across the basement and routes it to a sump pit. It is done from
    inside, so there is no excavation around the house, and it manages the water where
    it actually arrives instead of trying to hold it back at the wall.</li>
    <li><strong>Sump pump — and a battery backup.</strong> The pump is the exit door for
    everything the drainage channel collects: it sends the water outside, away from the
    house. Pumps wear out (roughly a 7–10 year life), and they fail most often during
    storms — which is also when the power goes out. A battery backup pump keeps the
    system working through an outage. If your pit runs constantly, the backup is not
    an extra; it is the difference between a system and a hope.</li>
    <li><strong>Exterior surface fixes first.</strong> Grading that slopes away from the
    house, working gutters, and downspout extensions that discharge well away from the
    foundation move surface water before it ever becomes groundwater pressure. For
    some homes — especially where water only appears after roof runoff dumps beside
    the house — these are a real part of the fix, and they cost a fraction of a system.
    A good contractor checks them before selling you anything.</li>
    <li><strong>Full exterior excavation.</strong> Digging down to the footing from
    outside, sealing the wall, and installing exterior drainage exists, and for some
    walls it is the right call — but it is the most disruptive and expensive route:
    excavation, landscaping, porches and driveways in the way. It is not the default,
    and anyone who starts there owes you an explanation of why the interior route
    won't work.</li>
    <li><strong>Crack injection.</strong> A single leaking crack in a poured-concrete
    wall is a targeted problem with a targeted fix: the crack is sealed and filled
    from inside so the water path is closed. That is different from a drainage
    problem — see <a href="/foundation-crack-repair/">foundation crack repair</a> —
    and different again from paint or surface sealant, which groundwater pressure
    will push off the wall in time.</li>
  </ul>
</section>
<section>
  <h2>What it typically costs</h2>
  <p>A full interior basement waterproofing system — perimeter drainage channel, sump
  pit and pump, discharge line — <strong>typically runs about $5,000–$15,000</strong>
  for most homes. These are typical market ranges for this kind of work, published
  for general information — not a quote. Your price depends on your house, and only
  an in-person estimate can give it. What moves the number:</p>
  <ul>
    <li><strong>Linear feet:</strong> the system is priced largely by how much of the
    perimeter it covers — one leaking wall costs less than all four.</li>
    <li><strong>The sump setup:</strong> pump size, a second pump, and battery backup
    add to the total — and the backup is what keeps a storm outage from undoing the
    whole system.</li>
    <li><strong>Foundation type and access:</strong> stone, block, and poured walls
    each change the labor; a finished basement costs more to open and restore.</li>
    <li><strong>Water vs. structure:</strong> a drainage problem is one job; a drainage
    problem plus a bowing wall is two.</li>
  </ul>
  <p>A single leaking crack is a different scale entirely — crack injection typically
  runs <strong>$400–$1,500 per crack</strong>. The full breakdowns live on our cost
  pages: <a href="/basement-waterproofing-cost/">basement waterproofing cost</a> and
  <a href="/foundation-crack-repair-cost/">foundation crack repair cost</a>.</p>
</section>
<section>
  <h2>Towns we serve</h2>
  <p>The service covers all of Orange County, NY. These towns have their own pages,
  written for their housing stock and their water:</p>
  <ul class="town-list">
        <li><a href="/foundation-waterproofing-newburgh-ny/">Newburgh</a></li>
        <li><a href="/foundation-waterproofing-middletown-ny/">Middletown</a></li>
        <li><a href="/foundation-waterproofing-monroe-ny/">Monroe</a></li>
        <li><a href="/foundation-waterproofing-cornwall-new-windsor-ny/">Cornwall &amp; New Windsor</a></li>
        <li><a href="/foundation-waterproofing-warwick-ny/">Warwick</a></li>
        <li><a href="/foundation-waterproofing-goshen-ny/">Goshen</a></li>
        <li><a href="/foundation-waterproofing-washingtonville-ny/">Washingtonville</a></li>
        <li><a href="/foundation-waterproofing-montgomery-ny/">Montgomery</a></li>
        <li><a href="/foundation-waterproofing-walden-ny/">Walden</a></li>
        <li><a href="/foundation-waterproofing-pine-bush-ny/">Pine Bush</a></li>
        <li><a href="/foundation-waterproofing-port-jervis-ny/">Port Jervis</a></li>
        <li><a href="/foundation-waterproofing-chester-ny/">Chester</a></li>
        <li><a href="/foundation-waterproofing-florida-ny/">Florida</a></li>
        <li><a href="/foundation-waterproofing-maybrook-ny/">Maybrook</a></li>
        <li><a href="/foundation-waterproofing-woodbury-ny/">Woodbury</a></li>
  </ul>
  <p>Don't see your town? If your home is in Orange County, you're in the service
  area — the ZIP checker on the <a href="/">homepage</a> confirms it in seconds.</p>
</section>
<section>
  <h2><h2>What the in-person assessment actually checks</h2>
  <p>A waterproofing estimate is a diagnosis before it is a price. The specialist
  starts where the water starts: the cove joint, for staining and sediment lines
  that show how high water has stood; the walls, for the difference between
  seepage through the material itself and entry at a crack or a pipe penetration;
  and the floor, for cracks and heaving that say the pressure is coming from
  below. Then the existing defenses get audited — old drain tile probed where it
  can be, the sump pit opened and the pump's cycle watched, any earlier
  waterproofing paint or patch read for what it has been hiding. Outside, the
  walk covers grading, downspout discharge points, and gutter overflow marks,
  because a share of "waterproofing problems" are really roof water delivered to
  the wrong place. You should hear which kind of water yours is — surface water,
  groundwater, or a plumbing or sewer problem wearing a waterproofing costume —
  before you hear any number.</p>
</section>
<section>
  <h2>The county's wet seasons, and what each one tests</h2>
  <p>Orange County basements rarely fail the same way twice in a row, because
  each season tests a different weakness. Spring is the water table's season:
  snowmelt and thaw push groundwater up for weeks, and the cove joint and the
  sump pump carry the load. Summer belongs to the downpour — short, violent rain
  that overwhelms gutters, fills window wells, and finds the one low spot in the
  grading. Fall is quieter and sneakier: leaves clog gutters and discharge
  lines, and the first long soaking rain arrives at a house whose defenses have
  not been looked at since spring. Winter runs the freeze-thaw cycle — a sump
  discharge line frozen at the outside wall can back a whole system up, and melt
  water on frozen ground behaves like rain on pavement. A basement that stays
  dry through all four has a system. A basement that fails one season has a
  clue, and the clue is worth more than the puddle.</p>
</section>
<section>
  <h2>How the method gets chosen</h2>
  <p>The choice follows the water. Groundwater rising under the floor and in at
  the cove joint is the interior system's home ground — it collects the water at
  the point of entry and gives it a pumped exit, without digging up the yard.
  Water arriving through one defined defect — a single crack, a form-tie hole, a
  pipe penetration — is a repair, not a system. Surface water is neither: it is a
  grading, gutter, and downspout problem until those are fixed and the basement
  is still wet. Exterior excavation is the exception rather than the rule,
  reserved for problems that genuinely live outside the wall — a failed exterior
  membrane on a newer home, a wall that needs work from the soil side — because
  it costs the most and disrupts the most. Any estimate that reaches for the
  biggest method before sorting the water is selling, not diagnosing.</p>
</section>
<section>
  <h2>What to check yourself before you call</h2>
  <p>Four checks cost nothing and sharpen the conversation. Walk the gutters'
  story first: during the next rain, watch where roof water lands — it should
  leave through downspouts and end up away from the foundation, not pouring over
  a clogged gutter edge onto the soil at the wall. Check the ground's slope with
  your eyes after rain: puddles standing against the foundation are the grading
  confessing. Test the sump pump if you have one — lift the float or pour in
  water and confirm it cycles, discharges, and stops. And find your waterline:
  the faint tide mark on the wall or the efflorescence line shows how high water
  has stood, which tells the specialist more in ten seconds than a month of
  guessing. None of this replaces the in-person look; all of it makes the look
  faster and the answer more honest.</p>
</section>

<section>
  <h2>An interior system, piece by piece</h2>
  <p>Homeowners are often shown a price for "a system" without ever seeing the
  parts, so here is the whole machine. It starts with a drainage channel set
  into a trench along the inside of the footing — the lowest line of the wall,
  where the water already arrives. The channel sits in washed gravel that lets
  water move freely instead of silting shut, and it runs, slightly hungry for
  slope, to a sump basin: a sealed pit that collects what the channel gathers.
  In the basin sits the pump, with a check valve above it so discharged water
  cannot fall back in, and in most of the systems we would want for this county,
  a battery backup pump beside it — because the storm that fills the basin is
  the same storm that takes the power out. From the pump, a discharge line
  carries the water out and away from the foundation, routed so its outside end
  cannot freeze shut or dump its load back at the wall. Skip any one piece and
  the machine has a known failure: no check valve and the pump re-pumps the same
  water all night; no backup and the first outage floods the floor the system
  was bought to protect; a discharge that ends at the wall and the system waters
  the foundation it drains. When an estimate lists the parts, this is the list
  to compare it against.</p>
</section>

<section>
  <h2>Common questions</h2>
  <dl class="faq">
    <dt>Does the estimate cost anything?</dt>
    <dd>No. The specialists we connect you with offer free estimates. You pay nothing
    to this service, and nothing to the contractor unless you hire them for work.</dd>
    <dt>Who will call me?</dt>
    <dd>One independent local specialist — the single contractor your request is sent
    to, not a call center and not a string of companies. This service may call you
    only from (845) 697-1794, and before the specialist calls, we will tell you their
    name and the number they will call from.</dd>
    <dt>Are you the contractor?</dt>
    <dd>No. We are a referral service based in Newburgh, NY. We don't do the work, and
    we don't set the contractor's prices or schedule.</dd>
    <dt>Will waterproofing fix a bowing wall?</dt>
    <dd>No — a bowing wall is structural, and drainage alone won't straighten it.
    Waterproofing handles the water; a wall that is moving needs
    <a href="/foundation-repair-orange-county-ny/">foundation repair</a>. If your
    basement has both, the specialist will say so at the estimate and explain which
    problem gets handled first.</dd>
    <dt>How do I know if I need a system, or just gutter and grading work?</dt>
    <dd>That is exactly what the in-person estimate is for. Water that tracks roof
    runoff is often an outside fix; water that comes up through the floor or the
    floor-wall joint after the ground is saturated is a drainage problem. The
    specialist looks at where the water enters before recommending anything.</dd>
    <dt>Will a dehumidifier fix a wet basement?</dt>
    <dd>No — and the difference matters. A dehumidifier dries air; it does nothing
    about liquid water entering through the floor or the wall, and a basement can
    run a dehumidifier faithfully while the cove joint quietly floods twice a
    year. Manage the air after the water is managed, in that order.</dd>
    <dt>Will waterproofing end the musty smell?</dt>
    <dd>Usually, because the smell is the moisture's signature, not a separate
    problem. Stop the entry and dry the space out, and the smell loses its
    source. What waterproofing does not do is remediate mold that is already
    established — see <a href="/wet-basement-smell-mold/">the smell and mold
    page</a> for the honest division of labor.</dd>
  </dl>
</section>
"""
PAGES.append(svc_page("basement-waterproofing-orange-county-ny",
    "Basement Waterproofing in Orange County, NY | " + BIZ_PLAIN,
    "Wet basement in Orange County, NY? Get connected with one independent local waterproofing specialist. Interior drainage, sump pumps, free estimates.",
    "Basement waterproofing in Orange County, NY",
    "A basement that floods every spring isn't bad luck — it's water doing what water does. We connect you with one independent local waterproofing specialist for a free estimate.",
    s, "water", "Request a free waterproofing estimate"))

# --- 3. Foundation crack repair ---
s = """
<section>
  <h2>Not all cracks are equal</h2>
  <p><strong>Vertical cracks</strong> are the most common. Many are simple shrinkage cracks from
  the concrete curing, and a dry, hairline vertical crack that hasn't changed in years is often
  more nuisance than emergency. <strong>Horizontal cracks</strong> are different: they usually
  mean pressure from the soil outside is bending the wall — that's structural. <strong>Stair-step
  cracks</strong> through block or mortar joints often point to uneven settling.</p>
  <p>The cracks that deserve a prompt look: any crack that <strong>leaks water</strong>, is
  <strong>wider than a pencil line</strong>, is <strong>growing</strong>, runs
  <strong>horizontal</strong>, or comes with a wall that's starting to bow or floors that are
  starting to slope.</p>
</section>
<section>
  <h2>How leaking cracks are usually fixed</h2>
  <p>For a non-structural leaking crack in poured concrete, the standard repair is
  <strong>crack injection</strong> — the crack is sealed and filled from the inside with a
  material that bonds through the wall and stops the water path. It's a targeted fix for a
  targeted problem. If the crack is a symptom of movement — bowing, settling, pressure — the
  specialist will tell you that sealing it alone won't hold, and explain what will.</p>
  <p>Wondering about price first? See <a href="/foundation-crack-repair-cost/">what crack
  repair typically costs</a>.</p>
</section>
"""
PAGES.append(svc_page("foundation-crack-repair",
    "Foundation Crack Repair in Orange County, NY | " + BIZ_PLAIN,
    "Foundation crack repair referrals in Orange County, NY: leaking cracks, horizontal cracks, stair-step cracks. Free estimate from one local specialist.",
    "Foundation crack repair",
    "Some cracks are cosmetic. Some are the first sign of a wall in trouble. Get one local specialist to look at yours — free.",
    s, "cracks", "Request a free crack repair estimate"))

# --- 4. Bowing basement walls ---
s = """
<section>
  <h2>What's pushing your wall in</h2>
  <p>A basement wall bows inward when the soil outside pushes harder than the wall can resist.
  In Orange County that pressure builds when soil gets saturated — spring thaw, long wet
  stretches, poor drainage against the house — and clay-heavy soil swells as it takes on water.
  Freeze-thaw cycles add to it: water in the soil freezes, expands, and leans on the wall a
  little more each winter.</p>
</section>
<section>
  <h2>Signs a wall is bowing</h2>
  <ul>
    <li>A visible inward curve in the wall, easiest to see sighting along it</li>
    <li>Horizontal cracking, often near the middle height of the wall</li>
    <li>The top of the wall tipping in, or gaps opening where wall meets floor joists</li>
    <li>Stair-step cracks near the corners of a block wall</li>
  </ul>
  <p>A bowing wall does not straighten itself out, and it doesn't stop where it is — the same
  pressure keeps working. Left long enough, a wall can fail. This is one problem where "wait
  and see" is genuinely the expensive option.</p>
</section>
<section>
  <h2>How specialists stabilize a bowing wall</h2>
  <p>Depending on how far the wall has moved, contractors commonly stabilize it with
  <strong>wall anchors</strong> tied into stable soil outside, or <strong>reinforcement
  straps/beams</strong> that brace the wall from inside. Severe walls sometimes need partial
  rebuilding. Which one fits depends on the wall's material (block vs. poured vs. stone — all
  three are common in this county), how far it's moved, and access outside. Only an in-person
  inspection can answer that.</p>
</section>
"""
PAGES.append(svc_page("bowing-basement-walls",
    "Bowing Basement Walls in Orange County, NY | " + BIZ_PLAIN,
    "Basement wall bowing or leaning inward in Orange County, NY? Causes, warning signs, and a free estimate from one independent local specialist.",
    "Bowing basement walls",
    "A basement wall that curves inward is under pressure it can't hold forever. Get it looked at while stabilization is still an option.",
    s, "bowing", "Request a free wall inspection estimate"))

# --- 5. Crawl space encapsulation ---
s = """
<section>
  <h2>The smaller slice of Orange County homes</h2>
  <p>Most homes in Orange County sit on full basements or slabs, but plenty of older farmhouses,
  cottages around Greenwood Lake and the county's rural towns, and additions of every era are
  built over crawl spaces. A dirt-floor crawl space pulls ground moisture up into the house
  around the clock — feeding musty smells, cupping floors, and higher humidity in the rooms
  above.</p>
</section>
<section>
  <h2>What encapsulation means</h2>
  <p>Encapsulation seals the crawl space off from the ground and the outside air: a heavy
  vapor barrier over the floor and up the walls, sealed vents, and often drainage or a small
  sump and dehumidifier where conditions call for it. Done right, the space under the house
  stays dry instead of cycling with every wet Hudson Valley spring.</p>
  <p>Signs your crawl space needs a look: a musty smell that won't leave, floors that feel
  spongy or are starting to cup, visible moisture or standing water under the house, and
  insulation hanging down or soaked.</p>
</section>
"""
PAGES.append(svc_page("crawl-space-encapsulation",
    "Crawl Space Encapsulation in Orange County, NY | " + BIZ_PLAIN,
    "Crawl space moisture problems in Orange County, NY? Encapsulation referrals and free estimates from one independent local specialist.",
    "Crawl space encapsulation",
    "A damp crawl space doesn't stay under the house — it becomes the air your house breathes. Get a free estimate from one local specialist.",
    s, "crawl", "Request a free crawl space estimate"))

# --- 6. Sump pump installation & repair ---
s = """
<section>
  <h2>The hardest-working appliance in the basement</h2>
  <p>A sump pump sits in a pit at the lowest point of your basement, collects the water your
  drainage system gathers, and pumps it outside — away from the foundation. When it works,
  you never think about it. When it fails during a storm, a basement can take on water fast.</p>
</section>
<section>
  <h2>Signs a pump is on its way out</h2>
  <ul>
    <li>It runs constantly, or cycles on and off rapidly</li>
    <li>It makes grinding, rattling, or humming noises without moving water</li>
    <li>The pit fills and the pump doesn't kick on (float or switch trouble)</li>
    <li>It's more than about 7–10 years old and has never been serviced</li>
    <li>It stopped during a power outage and the basement paid for it — a
    <strong>battery backup</strong> pump is the usual answer to that one</li>
  </ul>
</section>
<section>
  <h2>Installation, replacement, and backup</h2>
  <p>A specialist can replace a failed or undersized pump, add a battery backup so a storm
  outage doesn't flood the basement, or install a pump and pit where a waterproofing system
  needs one. If your pump just failed and there's water coming in, see
  <a href="/sump-pump-failure-what-to-do/">what to do when a sump pump fails</a> first.</p>
</section>
"""
PAGES.append(svc_page("sump-pump-installation-repair",
    "Sump Pump Installation &amp; Repair in Orange County, NY | " + BIZ_PLAIN,
    "Sump pump replacement, installation, and battery backup referrals in Orange County, NY. Free estimate from one independent local specialist.",
    "Sump pump installation &amp; repair",
    "The pump you never think about is the one standing between a storm and a flooded basement. Keep it that way.",
    s, "sump", "Request a free sump pump estimate"))

# --- 7. Basement water after rain ---
s = """
<section>
  <h2>First, right now</h2>
  <ul>
    <li><strong>Stay out of standing water</strong> if it may be in contact with electrical
    outlets, appliances, or your panel. Water and electricity together are the real emergency —
    if in doubt, call an electrician or your utility first.</li>
    <li>Move what's salvageable up and off the floor; take photos for your records.</li>
    <li>Check whether your <a href="/sump-pump-installation-repair/">sump pump</a> is running,
    plugged in, and discharging outside.</li>
  </ul>
</section>
<section>
  <h2>Why a dry basement floods after a storm</h2>
  <p>The pattern is familiar across Orange County: the basement is fine for months, then a
  heavy rain — a summer thunderstorm cell, a nor'easter, the spring thaw — and there's water
  on the floor. The usual causes:</p>
  <ul>
    <li><strong>Hydrostatic pressure:</strong> saturated soil pushes groundwater up through
    the floor-wall joint and floor cracks. This is the #1 cause of "it only happens in big
    rain" basements.</li>
    <li><strong>Surface water:</strong> clogged gutters, downspouts dumping at the foundation,
    or soil graded toward the house sending roof water straight down the wall.</li>
    <li><strong>A crack or joint that's opened up</strong> — water takes the path it found
    last time, and widens it.</li>
    <li><strong>Sump pump failure or an overwhelmed pump</strong> — see
    <a href="/sump-pump-failure-what-to-do/">what to do when a sump pump fails</a>.</li>
  </ul>
  <p>Which one you have decides the fix — and the price. Surface-water problems are sometimes
  solved with gutters and grading. Hydrostatic pressure usually calls for an
  <a href="/basement-waterproofing-orange-county-ny/">interior drainage system</a>. An honest
  contractor will tell you which problem you actually have before selling you anything.</p>
</section>
"""
PAGES.append(svc_page("basement-water-after-rain",
    "Basement Water After Rain in Orange County, NY | " + BIZ_PLAIN,
    "Water in the basement after heavy rain in Orange County, NY? What causes it, what to do now, and a free estimate from one local specialist.",
    "Basement water after rain",
    "The storm passed and left water on your basement floor. Here's what that pattern usually means — and what fixes it.",
    s, "water", "Request a free estimate for your wet basement",
    toggle="/es/agua-en-el-sotano-despues-de-la-lluvia/"))

# --- 8. Foundation crack repair cost ---
s = """
<section>
  <h2>The typical range</h2>
  <p>For a standard leaking crack in a poured-concrete wall, <strong>crack injection
  typically runs about $400–$1,500 per crack</strong>. That's a typical market range
  published for this kind of work — not a quote for your house. Only a contractor who has
  seen your crack can price your job.</p>
</section>
<section>
  <h2>What moves the price</h2>
  <ul>
    <li><strong>Crack type:</strong> a single vertical shrinkage crack is the simple end.
    Horizontal or stair-step cracks suggest movement, and movement changes the job.</li>
    <li><strong>Water:</strong> a dry cosmetic crack and a crack that's actively leaking are
    different repairs.</li>
    <li><strong>Access:</strong> finished walls, stored belongings, and tight spaces add labor.</li>
    <li><strong>What's behind it:</strong> if the crack is a symptom of a bowing wall or
    settling, sealing it alone won't hold — the structural work is the real job, and
    structural and waterproofing projects typically run in the <strong>$5,000–$15,000</strong>
    range. A good specialist will tell you plainly which situation you're in.</li>
  </ul>
  <p>The estimate itself is free through this service, so the honest way to price your crack
  is to have it looked at. Read more about the repair itself on our
  <a href="/foundation-crack-repair/">foundation crack repair</a> page.</p>
</section>
"""
PAGES.append(svc_page("foundation-crack-repair-cost",
    "Foundation Crack Repair Cost in Orange County, NY | " + BIZ_PLAIN,
    "What does foundation crack repair cost? Typical crack injection range $400–$1,500 per crack, what moves the price, and when a crack means a bigger job.",
    "Foundation crack repair cost",
    "What crack repair typically costs, what changes the number, and when a cheap crack is actually a symptom of an expensive problem.",
    s, "cracks", "Get your free crack repair estimate",
    toggle="/es/costo-reparacion-de-grietas-en-cimientos/"))

# --- 9. Basement waterproofing cost ---
s = """
<section>
  <h2>The typical range</h2>
  <p>A full interior basement waterproofing system — perimeter drainage channel, sump pit
  and pump, discharge line — <strong>typically runs about $5,000–$15,000</strong> for most
  homes. Structural foundation work falls in a similar band. These are typical market ranges
  for this kind of work, published for general information — not quotes. Your price depends
  on your house, and only an in-person estimate can give it.</p>
</section>
<section>
  <h2>What moves the price</h2>
  <ul>
    <li><strong>Linear feet:</strong> waterproofing is priced largely by how much of the
    perimeter gets the drainage system — one leaking wall costs less than all four.</li>
    <li><strong>The sump setup:</strong> pump size, a second pump, and battery backup add to
    the total — and the backup is what keeps a storm outage from undoing the whole system.</li>
    <li><strong>Foundation type and access:</strong> stone, block, and poured walls each
    change the labor; finished basements cost more to open and restore.</li>
    <li><strong>How much is water, how much is structure:</strong> a drainage problem is one
    job; a drainage problem plus a bowing wall is two.</li>
  </ul>
  <p>One honest note: if a contractor quotes you a full system for a problem that gutters and
  grading would fix, that's the wrong contractor. The specialists we connect you with do free
  in-person estimates — get the diagnosis before you judge the price. More on the work itself:
  <a href="/basement-waterproofing-orange-county-ny/">basement waterproofing</a>.</p>
</section>
"""
PAGES.append(svc_page("basement-waterproofing-cost",
    "Basement Waterproofing Cost in Orange County, NY | " + BIZ_PLAIN,
    "What does basement waterproofing cost? Typical range $5,000–$15,000 for interior drainage systems, what moves the price, and free in-person estimates.",
    "Basement waterproofing cost",
    "Typical ranges for interior drainage and sump systems, the factors that move the number, and how to get a real price for your house: a free estimate.",
    s, "water", "Get your free waterproofing estimate"))

# --- 10. Wet basement smell / mold ---
s = """
<section>
  <h2>The smell is a symptom</h2>
  <p>That musty, earthy smell in a basement almost always means one thing: moisture is getting
  in — through the floor, the walls, a crack, or the air itself in a humid Hudson Valley
  summer. You don't always see standing water. Damp block, a wet floor-wall joint, or a crawl
  space breathing into the house is enough to keep the smell (and the mold growth that comes
  with it) going.</p>
</section>
<section>
  <h2>An honest note about mold itself</h2>
  <p>In New York State, mold assessment and mold remediation must be performed by professionals
  licensed for that work. We are a referral service for foundation and waterproofing — we don't
  assess or remediate mold, and neither does a waterproofing estimate. What a waterproofing
  specialist <em>can</em> do is find and stop the water that's feeding the problem, which is
  the step that keeps mold from coming back after any cleanup.</p>
</section>
<section>
  <h2>Where to start</h2>
  <p>Start with the water. If the basement smells musty, check for the usual sources: water
  stains at the floor line, white efflorescence crust on walls, a sump pit that's always wet,
  damp cardboard and stored items. Then get the moisture source diagnosed — that's the free
  estimate this service connects you with.</p>
</section>
"""
PAGES.append(svc_page("wet-basement-smell-mold",
    "Wet Basement Smell &amp; Mold in Orange County, NY | " + BIZ_PLAIN,
    "Musty basement smell in Orange County, NY? It's a moisture problem first. What causes it, the NY mold licensing rule, and a free waterproofing estimate.",
    "Wet basement smell &amp; mold",
    "A musty basement is telling you water is getting in somewhere. Find the water first — here's how that works.",
    s, "mold", "Request a free moisture diagnosis estimate"))

# --- 11. Sump pump failure ---
s = """
<section>
  <h2>While it's failing</h2>
  <ol>
    <li><strong>Mind the electricity.</strong> Don't stand in water to reach plugs or the
    panel. If water is near outlets or appliances, treat it as an electrical hazard first.</li>
    <li><strong>Check the simple things</strong> (from dry footing): is the pump plugged in?
    Did the breaker or GFCI trip? Is the float switch stuck against the pit wall or tangled?</li>
    <li><strong>Check the discharge:</strong> is the outside line blocked, frozen, or
    disconnected — pumping water right back against the house?</li>
    <li><strong>Bail or borrow time:</strong> a utility pump or a wet/dry vacuum can hold the
    line while you get help; move valuables and storage up off the floor.</li>
  </ol>
</section>
<section>
  <h2>Why pumps fail at the worst moment</h2>
  <p>Pumps fail during storms because storms are when they work hardest — and when power
  flickers. The common causes: a worn-out switch (the part that fails most), a pump at the
  end of its roughly 7–10 year life, a clogged intake, or an outage with no battery backup.
  If yours failed in the last storm, the pattern will repeat in the next one.</p>
  <p>A specialist can replace the pump, fix the discharge, and — the upgrade that prevents
  the repeat — add a <a href="/sump-pump-installation-repair/">battery backup pump</a> that
  keeps working when the power doesn't.</p>
</section>
"""
PAGES.append(svc_page("sump-pump-failure-what-to-do",
    "Sump Pump Failure: What To Do | Orange County, NY | " + BIZ_PLAIN,
    "Sump pump failed during a storm in Orange County, NY? Immediate steps, common causes, and a free estimate for replacement or battery backup.",
    "Sump pump failure: what to do",
    "The pump quit mid-storm and the water is rising. Do these things first — then fix it so the next storm goes differently.",
    s, "sump", "Request a free sump pump estimate"))

# --- 12. Signs of foundation settling ---
s = """
<section>
  <h2>The classic settling checklist</h2>
  <ul>
    <li>Doors and windows that suddenly stick, or won't latch</li>
    <li>Cracks in drywall, especially diagonal ones running from door and window corners</li>
    <li>Floors that slope, or gaps opening between the floor and the baseboards</li>
    <li>Stair-step cracks in exterior brick or block, and cracks in the foundation itself</li>
    <li>A chimney or porch pulling away from the house</li>
    <li>Nails popping and trim separating in rooms that were fine before</li>
  </ul>
</section>
<section>
  <h2>Settling vs. a house just being old</h2>
  <p>Almost every house settles a little in its first years, and old houses in Newburgh,
  Middletown, and Port Jervis have had a century to find their level — a hairline crack that
  hasn't moved in a decade is usually just history. Settling that matters is
  <strong>uneven and ongoing</strong>: one corner dropping, cracks that keep growing, doors
  that get worse season by season. The pattern to respect is change.</p>
  <p>Orange County's mix of soils — including clay that swells when wet and shrinks in dry
  spells — can move a foundation a little every year. A specialist can measure whether your
  house is still moving and, if it is, explain the support options. The inspection and
  estimate are free.</p>
</section>
"""
PAGES.append(svc_page("signs-of-foundation-settling",
    "Signs of Foundation Settling | Orange County, NY | " + BIZ_PLAIN,
    "Signs of foundation settling: sticking doors, sloping floors, stair-step cracks. What matters, what doesn't, and a free estimate in Orange County, NY.",
    "Signs of foundation settling",
    "Sticking doors, sloping floors, cracks that keep growing — how to tell normal aging from a foundation that's still moving.",
    s, "floors", "Request a free settling inspection estimate"))

# =====================================================================
# SPANISH PAGES (full translations of the corresponding English pages)
# =====================================================================

def svc_page_es(path, title, desc, h1, lede, sections, default_problem,
                form_intro, en_counterpart, show_promises=False, hero_phone=False):
    body = f"""
{disclosure("es")}
{sections}
<section>
  <h2>{form_intro}</h2>
  {short_form("es", default_problem, "sf-es-" + path.split("/")[-1][:10])}
</section>
"""
    return (path + "/index.html", render("es", title, desc, en_counterpart,
            body, hero_h1=h1, hero_lede=lede, hero_phone=hero_phone, show_promises=show_promises))

# --- ES 1. Reparación de cimientos (= foundation repair hub) ---
s = """
<section>
  <h2>Los problemas de cimientos no se curan solos</h2>
  <p>Una grieta en los cimientos, una pared que se comba, un piso que empezó a inclinarse: es la
  casa avisando que algo cambió debajo de ella. En el condado de Orange, las causas habituales son
  el agua y el suelo: la lluvia fuerte de primavera y el deshielo saturan la tierra, los suelos con
  mucha arcilla en partes del condado se hinchan y empujan, y los ciclos de hielo y deshielo abren
  las grietas un poco más cada año.</p>
  <p>Las casas aquí son muy variadas. En Newburgh, Middletown y Port Jervis muchas casas se apoyan
  en cimientos de piedra o de bloques de concreto de hace un siglo. Las casas de la posguerra en
  New Windsor, Monroe y los suburbios de Middletown son de bloques o de concreto vaciado. La
  reparación correcta es distinta en cada caso, y por eso una reparación seria empieza con alguien
  que vea sus cimientos en persona, no con un precio por teléfono.</p>
</section>
<section>
  <h2>Señales que merecen atención</h2>
  <ul>
    <li><strong>Grietas en los cimientos:</strong> verticales, horizontales o en escalera — y cuáles
    son estructurales.</li>
    <li><strong>Paredes del sótano combadas:</strong> una pared que se curva hacia adentro por la
    presión del suelo es un problema estructural, no cosmético.</li>
    <li><strong>Asentamiento y pisos inclinados:</strong> puertas que se atascan, grietas en el
    yeso, pisos que se inclinan.</li>
  </ul>
</section>
<section>
  <h2>Qué hace un especialista en cimientos</h2>
  <p>Según lo que encuentre, un contratista de cimientos puede sellar e inyectar grietas, estabilizar
  una pared combada con anclajes o refuerzos, o apoyar una sección de la casa que se está asentando.
  El método correcto depende del tipo de cimiento, del suelo y de cuánto ha avanzado el problema.
  Esa es la decisión del contratista tras una inspección en persona — y la inspección y la
  cotización son gratuitas a través de este servicio.</p>
</section>
"""
PAGES.append(svc_page_es("es/reparacion-de-cimientos",
    "Reparación de Cimientos en el Condado de Orange, NY | " + BIZ_PLAIN,
    "Conéctese con un especialista local independiente en reparación de cimientos en el condado de Orange, NY. Grietas, paredes combadas, asentamiento. Cotización gratuita.",
    "Reparación de cimientos en el condado de Orange, NY",
    "¿Grietas, paredes combadas o una casa que se está asentando? Conectamos a propietarios del condado de Orange con un especialista local independiente para una cotización gratuita.",
    s, "cracks", "Pida una cotización gratuita de cimientos",
    "/foundation-repair-orange-county-ny/"))

# --- ES 2. Impermeabilización de sótanos (= waterproofing hub / ES hub) ---
s = f"""
<section>
  <h2>Por qué se mojan los sótanos del condado de Orange</h2>
  <p>La mayoría de los sótanos mojados aquí no son un misterio. El condado recibe lluvia fuerte de
  primavera sobre el deshielo, aguaceros de verano y tormentas del noreste en otoño, y mucha de esa
  agua termina contra las paredes de los cimientos. Las casas cerca del río Wallkill, del arroyo
  Moodna y de las zonas bajas junto al Hudson y al Delaware además lidian con niveles altos de agua
  subterránea. Cuando el suelo alrededor de sus cimientos está saturado, el agua busca la entrada
  más fácil: las juntas entre el piso y la pared, las grietas y los bloques porosos.</p>
</section>
<section>
  <h2>En qué consiste la impermeabilización de verdad</h2>
  <p>La impermeabilización real de un sótano suele ser un <strong>sistema de drenaje interior</strong>:
  un canal instalado a lo largo del perímetro interior de los cimientos que recoge el agua antes de
  que se extienda por el piso y la lleva a una <strong>bomba de sumidero</strong>, que la saca fuera
  y lejos de la casa. La nivelación del terreno, las canaletas y las extensiones de los bajantes
  también importan: un buen contratista le dirá si parte de su problema se puede resolver desde
  afuera antes de venderle un sistema.</p>
</section>
<section>
  <h2>Por dónde empezar</h2>
  <div class="cards">
    <div class="card"><h3><a href="/es/agua-en-el-sotano-despues-de-la-lluvia/">Agua después de la lluvia</a></h3>
    <p>Sótano seco, tormenta grande, piso mojado. Qué suele significar ese patrón.</p></div>
    <div class="card"><h3><a href="/es/costo-de-impermeabilizacion-de-sotanos/">Costo de impermeabilización</a></h3>
    <p>Rangos de precios típicos y honestos para la impermeabilización de sótanos.</p></div>
    <div class="card"><h3><a href="/es/reparacion-de-cimientos/">Reparación de cimientos</a></h3>
    <p>Grietas, paredes combadas, asentamiento: el lado estructural de la casa.</p></div>
    <div class="card"><h3><a href="/get-help/">Pedir ayuda</a></h3>
    <p>El formulario de solicitud: una solicitud, un contratista local, una cotización gratuita.</p></div>
  </div>
</section>
<section>
  <h2>Cuándo actuar</h2>
  <p>Que entre agua una vez tras una tormenta excepcional merece observación. Que entre agua cada
  primavera, charcos que vuelven siempre a la misma esquina, eflorescencia (la costra blanca) en las
  paredes o un sumidero que trabaja sin parar: eso es un patrón, y los patrones empeoran, no mejoran.
  Una cotización gratuita le cuesta una hora y le dice a cuál de los dos casos se enfrenta.</p>
  {zip_checker("es", "zc-es-hub")}
</section>
<section>
  <h2>Guías para lo que está viendo</h2>
  <p>Nuestra biblioteca de guías en español explica los problemas que los propietarios del
  condado de Orange encuentran de verdad — agua después de la lluvia, grietas, problemas con la
  bomba de sumidero, olores a humedad — qué suele significar cada uno, qué puede revisar usted
  mismo y cuándo conviene que un especialista lo vea en persona.</p>
  <p><a href="/es/guias/">Ver todas las guías en español</a></p>
</section>
"""
PAGES.append(svc_page_es("es/impermeabilizacion-de-sotanos",
    "Impermeabilización de Sótanos en el Condado de Orange, NY | " + BIZ_PLAIN,
    "¿Sótano mojado en el condado de Orange, NY? Conéctese con un especialista local independiente en impermeabilización. Drenaje interior, bombas de sumidero, cotización gratuita.",
    "Impermeabilización de sótanos en el condado de Orange, NY",
    "Un sótano que se inunda cada primavera no es mala suerte: es el agua haciendo lo que hace el agua. Le conectamos con un especialista local independiente para una cotización gratuita.",
    s, "water", "Pida una cotización gratuita de impermeabilización",
    "/basement-waterproofing-orange-county-ny/", show_promises=True, hero_phone=True))

# --- ES 3. Agua en el sótano después de la lluvia (= basement water after rain) ---
s = """
<section>
  <h2>Primero, ahora mismo</h2>
  <ul>
    <li><strong>No se meta en agua estancada</strong> si puede estar en contacto con enchufes,
    electrodomésticos o su panel eléctrico. El agua y la electricidad juntas sí son la verdadera
    emergencia: ante la duda, llame primero a un electricista o a su compañía eléctrica.</li>
    <li>Suba lo que se pueda salvar y sáquelo del piso; tome fotos para su registro.</li>
    <li>Revise si su bomba de sumidero está funcionando, enchufada y descargando hacia afuera.</li>
  </ul>
</section>
<section>
  <h2>Por qué un sótano seco se inunda tras una tormenta</h2>
  <p>El patrón es conocido en todo el condado de Orange: el sótano está bien durante meses y, tras
  una lluvia fuerte — una tormenta de verano, una tormenta del noreste, el deshielo de primavera —
  hay agua en el piso. Las causas habituales:</p>
  <ul>
    <li><strong>Presión hidrostática:</strong> el suelo saturado empuja el agua subterránea hacia
    arriba por la junta entre el piso y la pared y por las grietas del piso. Es la causa número uno
    de los sótanos que "solo se mojan con lluvias grandes".</li>
    <li><strong>Agua de superficie:</strong> canaletas tapadas, bajantes que descargan junto a los
    cimientos o tierra nivelada hacia la casa llevan el agua del techo directo contra la pared.</li>
    <li><strong>Una grieta o junta que se abrió:</strong> el agua toma el camino que encontró la
    última vez, y lo ensancha.</li>
    <li><strong>Falla de la bomba de sumidero o una bomba sobrepasada</strong> por el volumen de agua.</li>
  </ul>
  <p>Cuál de estas causas tenga decide la solución — y el precio. Los problemas de agua de superficie
  a veces se resuelven con canaletas y nivelación. La presión hidrostática suele requerir un sistema
  de drenaje interior. Un contratista honesto le dirá qué problema tiene usted en realidad antes de
  venderle nada.</p>
</section>
"""
PAGES.append(svc_page_es("es/agua-en-el-sotano-despues-de-la-lluvia",
    "Agua en el Sótano Después de la Lluvia | Condado de Orange, NY | " + BIZ_PLAIN,
    "¿Agua en el sótano después de una lluvia fuerte en el condado de Orange, NY? Causas, qué hacer ahora y una cotización gratuita de un especialista local.",
    "Agua en el sótano después de la lluvia",
    "La tormenta pasó y dejó agua en el piso de su sótano. Esto es lo que suele significar ese patrón, y lo que lo soluciona.",
    s, "water", "Pida una cotización gratuita para su sótano mojado",
    "/basement-water-after-rain/"))

# --- ES 4. Costo reparación de grietas en cimientos (= crack repair cost) ---
s = """
<section>
  <h2>El rango típico</h2>
  <p>Para una grieta estándar que filtra agua en una pared de concreto vaciado, <strong>la inyección
  de grietas suele costar entre $400 y $1,500 por grieta</strong>. Es un rango típico de mercado
  publicado para este tipo de trabajo, no una cotización para su casa. Solo un contratista que haya
  visto su grieta puede ponerle precio a su trabajo.</p>
</section>
<section>
  <h2>Qué cambia el precio</h2>
  <ul>
    <li><strong>Tipo de grieta:</strong> una sola grieta vertical por contracción es el caso simple.
    Las grietas horizontales o en escalera sugieren movimiento, y el movimiento cambia el trabajo.</li>
    <li><strong>Agua:</strong> una grieta cosmética y seca y una grieta que filtra agua activamente
    son reparaciones distintas.</li>
    <li><strong>Acceso:</strong> paredes acabadas, cosas almacenadas y espacios estrechos añaden mano
    de obra.</li>
    <li><strong>Lo que hay detrás:</strong> si la grieta es síntoma de una pared combada o de
    asentamiento, sellarla sola no aguantará: el trabajo estructural es el trabajo real, y los
    proyectos estructurales y de impermeabilización suelen estar en el rango de
    <strong>$5,000 a $15,000</strong>. Un buen especialista le dirá con claridad en qué situación
    está usted.</li>
  </ul>
  <p>La cotización en sí es gratuita a través de este servicio, así que la manera honesta de saber el
  precio de su grieta es que alguien la vea. Lea más sobre la reparación en nuestra página de
  <a href="/es/reparacion-de-cimientos/">reparación de cimientos</a>.</p>
</section>
"""
PAGES.append(svc_page_es("es/costo-reparacion-de-grietas-en-cimientos",
    "Costo de Reparación de Grietas en Cimientos | Condado de Orange, NY | " + BIZ_PLAIN,
    "¿Cuánto cuesta reparar una grieta en los cimientos? Rango típico de inyección: $400–$1,500 por grieta. Qué cambia el precio y cuándo una grieta indica un trabajo mayor.",
    "Costo de reparación de grietas en cimientos",
    "Lo que suele costar reparar una grieta, qué cambia el número y cuándo una grieta barata es en realidad el síntoma de un problema caro.",
    s, "cracks", "Pida su cotización gratuita de reparación de grietas",
    "/foundation-crack-repair-cost/"))

# =====================================================================
# WRITE OUT
# =====================================================================

def check_audience_numbers(built_pages):
    """Build-time audience-number check (Lead-Gen Kinks Q14, Dec 29, 2026).

    The contractor page must carry the contractor number (schema form,
    display form, and a tel: link) and must NOT carry the homeowner
    tracking number in any format; every other page must NOT carry the
    contractor number in any format. Raises AssertionError on any cross,
    so a build that mixes the audiences fails instead of shipping.
    Limitation: this guards pages built by THIS builder. assets/site.js
    is a static file, not built here; it still holds the homeowner
    tracking number for .call-btn buttons, which is why the contractor
    page's header button uses .contractor-call-btn and a direct tel:
    href (see header()) and is never rewritten by that script."""
    homeowner_frags = ("697-1794", "6971794")
    contractor_frags = ("322-6893", "3226893")
    for rel, html in built_pages:
        if rel == CONTRACTOR_PAGE_REL:
            for frag in homeowner_frags:
                assert frag not in html, (
                    f"Q14 audience check: homeowner number fragment {frag!r} "
                    f"found on contractor page {rel}")
            assert CONTRACTOR_PHONE_SCHEMA in html, (
                "Q14 audience check: contractor schema telephone missing "
                f"from {rel}")
            assert CONTRACTOR_PHONE_DISPLAY in html, (
                f"Q14 audience check: contractor display number missing from {rel}")
            assert f"tel:{CONTRACTOR_PHONE_TEL}" in html, (
                f"Q14 audience check: contractor tel: link missing from {rel}")
            assert "contractor-call-btn" in html, (
                f"Q14 audience check: contractor header button missing from {rel}")
        else:
            for frag in contractor_frags:
                assert frag not in html, (
                    f"Q14 audience check: contractor number fragment {frag!r} "
                    f"found on homeowner page {rel}")
    print("AUDIENCE NUMBER CHECK: OK — contractor number only on "
          "contractors-refer-a-job, homeowner number absent there")


built_pages = []
for rel, html in PAGES:
    _audience = "contractor" if rel == CONTRACTOR_PAGE_REL else "homeowner"
    built_pages.append(
        (rel, seo_inject(html, url_path_from_rel(rel), audience=_audience)))
check_audience_numbers(built_pages)

count = 0
for rel, html in built_pages:
    dest = os.path.join(BASE, rel)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "w", encoding="utf-8") as f:
        f.write(html)
    count += 1
    print("wrote", rel)

with open(os.path.join(BASE, "CNAME"), "w", encoding="utf-8") as f:
    f.write("ocfoundationconnect.com\n")

_sitemap_urls = write_sitemap_robots(BASE)
print("SITEMAP URLS:", len(_sitemap_urls))

print("TOTAL PAGES:", count)
