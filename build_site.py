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

HONEYPOT = """    <div class="hp" aria-hidden="true">
      <label>Company website <input type="text" name="company_website" tabindex="-1" autocomplete="off"></label>
    </div>"""


def header(lang, toggle_href):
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
      <a class="btn btn-ghost call-btn" href="/get-help/">{call_text}</a>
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


def trust_bar(lang):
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
            (ICON_PHONE, 'A real local person answers: <a href="tel:+18456971794">(845) 697-1794</a>'),
        ]
    lis = "\n        ".join(
        f'<li class="trust-item">{icon}<span>{text}</span></li>' for icon, text in items)
    return f"""<div class="trust-bar" role="note">
      <ul>
        {lis}
      </ul>
    </div>"""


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
                'solicitud &rarr; lo llama a usted &rarr; cotización gratuita, sin compromiso.</div>')
    return ('<div class="next-strip"><strong>What happens next:</strong> one local contractor gets '
            'your request &rarr; they call you &rarr; free estimate, no obligation.</div>')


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
        own_l = ("Soy el propietario de esta casa, o soy el cónyuge del "
                 "propietario o una persona autorizada para tomar decisiones.")
        legend_l = "Mejor momento para llamarle"
        cb_labels = ("Mañana", "Tarde", "Noche")
        msg_l = '¿Algo más que el especialista deba saber? <span class="hint">(opcional)</span>'
        submit_l = "Solicitar mi evaluación gratuita"
    else:
        name_l = "Full name"
        phone_l = 'Phone number <span class="hint">(the contractor will call this number)</span>'
        email_l = 'Email <span class="hint">(optional)</span>'
        zip_l = "ZIP code of the home"
        town_l = 'Town / city <span class="hint">(optional)</span>'
        prob_l = "What's the problem?"
        own_l = ("I own the home at this address, or I am the owner's spouse "
                 "or authorized decision-maker.")
        legend_l = "Best time to call you back"
        cb_labels = ("Morning", "Afternoon", "Evening")
        msg_l = 'Anything else the specialist should know? <span class="hint">(optional)</span>'
        submit_l = "Request my free estimate"
    return f"""<form class="lead-form" method="post" action="{FORM_ACTION}" novalidate>
{TRUSTEDFORM_COMMENT}
{HONEYPOT}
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
    </div>
    <div class="field">
      <label for="gf-problem">{prob_l}</label>
      <select id="gf-problem" name="problem" required>
              {options_html(lang, "")}
      </select>
    </div>
    <div class="check">
      <input type="checkbox" id="gf-own" name="own_home" required>
      <label for="gf-own">{own_l}</label>
    </div>
    <fieldset class="field">
      <legend>{legend_l}</legend>
      <div class="radio-row">
        <label><input type="radio" name="callback" value="morning"> {cb_labels[0]}</label>
        <label><input type="radio" name="callback" value="afternoon"> {cb_labels[1]}</label>
        <label><input type="radio" name="callback" value="evening"> {cb_labels[2]}</label>
      </div>
    </fieldset>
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
    return f"""<form class="lead-form" method="post" action="{FORM_ACTION}" novalidate data-success="Thank you — your referral was sent. We'll connect the homeowner with one local foundation contractor, and your referral credit is tracked to the phone number you gave us: if we collect for this lead, you get 50%, paid when the buyer pays. Questions? Call (845) 697-1794.">
{HONEYPOT}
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
           hero_cta=False):
    hero = ""
    if hero_h1:
        cta = ""
        if hero_cta:
            cta = ('<p class="hero-cta"><a class="btn btn-accent btn-lg" href="/get-help/">'
                   'Get my free estimate</a></p>'
                   '<p class="hero-micro">Takes 30 seconds &middot; Free &middot; No obligation</p>')
        hero = (f'<div class="hero"><div class="wrap"><h1>{hero_h1}</h1>'
                f'<p class="lede">{hero_lede or ""}</p>{cta}</div></div>')
        main_open = '<main id="main"><div class="wrap">'
    else:
        main_open = '<main id="main"><div class="wrap">'
    body = trust_bar(lang) + "\n" + body
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="stylesheet" href="/assets/site.css">
<link rel="icon" type="image/png" href="data:image/png;base64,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">
</head>
<body>
{header(lang, toggle_href)}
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
    "telephone": "+1-845-697-1794",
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
         "acceptedAnswer": {"@type": "Answer", "text": "One independent local foundation and waterproofing contractor — the single specialist your request is sent to. Not a call center, and not a string of companies."}},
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


def seo_inject(html, url_path):
    """Insert canonical + Open Graph + Twitter card + JSON-LD into <head>.
    Idempotent: returns html unchanged if canonical already present."""
    if 'rel="canonical"' in html:
        return html
    canonical = SITE_URL + url_path
    mt = re.search(r"<title>(.*?)</title>", html, re.S)
    md = re.search(r'<meta name="description" content="(.*?)"\s*/?>', html, re.S)
    title = mt.group(1) if mt else BIZ_PLAIN
    desc = md.group(1) if md else ""
    schemas = [ORG_SCHEMA]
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
    <li><strong>The specialist calls you.</strong> They'll ask a few questions and, if it's a
    fit, schedule a visit at a time that works for you.</li>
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
        {town_list_html}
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
    <dd>One independent local foundation and waterproofing contractor — the single specialist
    your request is sent to. Not a call center, and not a string of companies.</dd>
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
    hero_cta=True)))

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
    hero_lede="One request. One local contractor. A free estimate. Here's the whole process, in plain language.")))

contact_body = f"""
{disclosure("en")}
<section>
  <h2>Reach the service</h2>
  <p><strong>Business:</strong> {BIZ}<br>
  <strong>Based in:</strong> Newburgh, NY — serving homeowners across Orange County, NY<br>
  <strong>Email:</strong> <a href="mailto:{EMAIL}">{EMAIL}</a></p>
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
  <p><em>Last updated: November 2026.</em></p>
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
    browser type) needed to run and protect the site. This site does not use advertising
    trackers.</li>
  </ul>
  <h2>Who receives your information</h2>
  <p>When you send a request, your information goes to <strong>one</strong> independent local
  foundation and waterproofing contractor so they can contact you about a free estimate. We
  do not sell your request to multiple companies, and we do not share it with anyone else
  except service providers who help us operate (for example, phone and form processing), who
  may only use it to run this service.</p>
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
    hero_lede="One form, one local specialist, one call back. Here's exactly what we ask and why.")))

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
  <p>Call us at <a href="tel:+18456971794">(845) 697-1794</a> or email
  <a href="mailto:{EMAIL}">{EMAIL}</a>. {BIZ} is a referral service based in
  Newburgh, NY, serving homeowners across Orange County, NY.</p>
</section>
"""
PAGES.append(("contractors-refer-a-job/index.html", render(
    "en", "Refer a Job — Contractors | " + BIZ_PLAIN,
    "Contractors: refer a foundation crack or wet basement job in Orange County, NY that is not your trade, and get 50% of what we collect for the lead.",
    "/es/impermeabilizacion-de-sotanos/", referral_body,
    hero_h1="Refer a job",
    hero_lede="Foundation work that isn't your trade? Refer it here — the homeowner gets one local specialist, and you get 50% of what we collect.")))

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
                form_intro, en_counterpart):
    body = f"""
{disclosure("es")}
{sections}
<section>
  <h2>{form_intro}</h2>
  {short_form("es", default_problem, "sf-es-" + path.split("/")[-1][:10])}
</section>
"""
    return (path + "/index.html", render("es", title, desc, en_counterpart,
            body, hero_h1=h1, hero_lede=lede))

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
    <div class="card"><h3><a href="/es/costo-reparacion-de-grietas-en-cimientos/">Costo de reparar grietas</a></h3>
    <p>Rangos de precios típicos y honestos para la reparación de grietas.</p></div>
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
"""
PAGES.append(svc_page_es("es/impermeabilizacion-de-sotanos",
    "Impermeabilización de Sótanos en el Condado de Orange, NY | " + BIZ_PLAIN,
    "¿Sótano mojado en el condado de Orange, NY? Conéctese con un especialista local independiente en impermeabilización. Drenaje interior, bombas de sumidero, cotización gratuita.",
    "Impermeabilización de sótanos en el condado de Orange, NY",
    "Un sótano que se inunda cada primavera no es mala suerte: es el agua haciendo lo que hace el agua. Le conectamos con un especialista local independiente para una cotización gratuita.",
    s, "water", "Pida una cotización gratuita de impermeabilización",
    "/basement-waterproofing-orange-county-ny/"))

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

count = 0
for rel, html in PAGES:
    html = seo_inject(html, url_path_from_rel(rel))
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
