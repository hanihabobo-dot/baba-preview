"""Baba Law Firm website: site-wide settings.

Everything a reviewer may need to change before launch lives here: the domain,
the contact details (one source, so they are identical everywhere), the map
pin, the enquiry-form endpoint and the cookie register.
"""

# ---------------------------------------------------------------- build modes
# Preview build (GitHub Pages): noindex on every page, preview notes visible.
# Production build: `python3 src/build.py --production`.
SITE_NAME = "Baba Law Firm"
DOMAIN = "https://babalawfirm.net"          # canonical domain: confirm before launch
PREVIEW_BASE_PATH = "/baba-preview/"         # GitHub Pages project path (404 page only)
# The site's languages, in the order of the language menu. English is the approved copy at the root of the site; the
# others stand in a folder of their own (/ar/, /tr/) with the same pages, built by the same templates from
# src/i18n/<code>/ (see "Languages" in src/README.md). "short" is the label of the menu's button.
LANGUAGES = [
    {"code": "en", "prefix": "", "name": "English", "short": "EN", "dir": "ltr", "og_locale": "en_GB"},
    {"code": "ar", "prefix": "ar/", "name": "العربية", "short": "ع", "dir": "rtl", "og_locale": "ar_AR"},
    {"code": "tr", "prefix": "tr/", "name": "Türkçe", "short": "TR", "dir": "ltr", "og_locale": "tr_TR"},
]
FOUNDING_YEAR = "1969"

# ---------------------------------------------------------------- contact details
EMAIL = "info@babalawfirm.net"
EMAIL_SUBJECT = "Legal Enquiry - Baba Law Firm"
EMAIL_HREF = "mailto:info@babalawfirm.net?subject=Legal%20Enquiry%20-%20Baba%20Law%20Firm"
CAREERS_EMAIL = "careers@babalawfirm.net"
WHATSAPP_DISPLAY = "+963 96 555 0000"
WHATSAPP_HREF = "https://wa.me/963965550000"          # no prefilled message
# The same number as a phone number: the Mobile lines of the Contact office box, the footer and the phone menu call it
# (Hani, 3 December 2026: "Mobile", not "WhatsApp"); the WhatsApp buttons and the header's chat icon open a chat.
MOBILE_TEL = "+" + WHATSAPP_HREF.rsplit("/", 1)[1]
PHONES = [("+963 11 666 4221", "+963116664221"), ("+963 11 666 4226", "+963116664226")]
FAX = "+963 11 666 3221"
ADDRESS_LINE = "Mazzeh Highway, Al-Iskan Building, 8th Floor, next to the Ministry of Justice, Damascus, Syria"
STREET = "Mazzeh Highway, Al-Iskan Building, 8th Floor"
PO_BOX_LINE = "P.O. Box 7777, Damascus"
PO_BOX = "7777"

# ---------------------------------------------------------------- map
# Confirmed by the firm on 19 October (the Google Maps link in the Contact and Legal Pages
# document: Baba Law Firm, Eskan Towers). That link is a directions link that also carries
# the sender's own starting point, so only the office coordinates are used here; do not
# copy the link itself into the repository.
MAP = {
    "VERIFIED": True,
    "LAT": 33.497052,
    "LNG": 36.247348,
}

# ---------------------------------------------------------------- enquiry form
# The live site's form posts to FORM_HANDLER, a PHP script on the firm's own hosting that emails each enquiry to
# EMAIL (written by src/build.py --production from src/php/enquiry.php; since 30 November 2026).
# "" = no script: the live form opens the enquiry in the visitor's own email app instead. The preview cannot send
# email (GitHub Pages runs no PHP), so its form says that nothing was sent.
FORM_HANDLER = "enquiry.php"
# An outside form service's address instead, for both builds; it takes precedence over FORM_HANDLER. "" = none.
FORM_ENDPOINT = ""

# ---------------------------------------------------------------- cookie register
# Fill in from the cookie scan of the configured live website (Dr. Baba's notes:
# "Do not publish a generic list of cookies that the website does not actually use").
# Each entry: name, provider, purpose, category ("Strictly necessary", "Analytics", "Maps", ...),
# duration. Optional categories get a toggle in Cookie Settings and switch the banner on; a row in
# the category "Maps" replaces the Google Maps note under the register (Ctx in templates.py).
# The consent record (assets/js/site.js) is listed now. Scan of 31 October 2026: the Google Maps embed
# (MAP above) was requested from the command line with an empty cookie jar, following every redirect, and
# Google set no cookie in any response, so no Maps row is listed. That scan cannot see cookies that
# Google's scripts set in the browser: a browser-based scan of the live domain (map loaded after
# consent, as an EU/UK and a Syria-region visitor) must confirm this before launch. Add a row per
# cookie it finds, and only those.
COOKIE_REGISTER = [
    {"name": "blf-consent-v2", "provider": "Baba Law Firm",
     "purpose": "Records your choices in Cookie Settings (kept in your browser’s local storage)",
     "category": "Strictly necessary", "duration": "Until you clear your browser’s storage"},
]
OPTIONAL_CATEGORIES = []   # e.g. [{"key": "analytics", "name": "Analytics", "description": "..."}]

# ---------------------------------------------------------------- The Legal 500
# A link to the firm's profile in The Legal 500 guide ("on": False hides it all; the build stops if "url" is missing),
# switched on 30 November 2026 at the client's request (25 and 29 November: "Legal 500" at the foot of the home
# photograph, opposite the tagline, and The Legal 500 on every page). "url" is the profile's About tab. Each opens the
# profile in a new tab:
#   - the home photograph: the wordmark "Legal500" at its foot, on the right;
#   - every page: the same wordmark under the logo in the footer;
#   - Our Firm: the line "firm_line" under the introduction.
# The wordmark is lettering in the site's own serif, "Legal" regular and "500" bold, in the style the client asked for
# on 30 November 2026; screen readers hear "Legal 500". The site never describes the firm as "ranked" or
# "recommended" (the client's notes of 24 November).
# "badge": a logo file that The Legal 500 supplies to the firm for its use, e.g. "assets/img/legal500/badge.svg"; it
# then replaces the wordmark on the home photograph and in the footer. "" keeps the wordmark.
LEGAL500 = {
    "on": True,
    "url": "https://www.legal500.com/firms/baba-law-firm/c-syria/about",
    "badge": "",
    "badge_alt": "The Legal 500",
    "firm_line": "Baba Law Firm in The Legal 500",
}

# ---------------------------------------------------------------- photographs
# All photographs are self-hosted in PHOTO_DIR, so the pages load nothing from third parties. To add or replace one,
# export it as AVIF, WebP and JPEG at several widths under the same name and adjust "alt" and "pos".
PHOTO_DIR = "assets/img/photos"   # {key}-{width}.avif / .webp / .jpg for each key below; the build uses the widths on disk
# ("file" names another key whose files a photograph shares, with its own alt and position)
PHOTOS = {
    # Home hero (client's photographs of 25 November 2026, replacing the Unsplash photograph of 24 November): Damascus
    # at dusk from Mount Qasioun, Adobe Stock 56856854, licensed by the firm (Standard licence). Since 2 December 2026
    # from the 2560 x 1503 file the client sent (same framing as the 1280 px copy before it), at 640-2400 px.
    "hero": {"alt": "Damascus at dusk, seen from Mount Qasioun", "pos": "50% 60%"},
    # The Visit Our Office band on Contact (client request of 30 November 2026, so that Home and Contact no longer show
    # the same photograph): the earlier home photograph, Damascus at night below Mount Qasioun, Unsplash image
    # photo-1561760041-f446e77d0885 (2400 x 1600). The Unsplash licence (https://unsplash.com/license) allows
    # commercial use without attribution. The files are the home hero's of 24 November, restored from git history.
    # The position fills the band with the lit city, its label on the dark slope at the bottom left (requests of
    # 2 December 2026); measured at 768-2560 px, the label stays above 4.5:1 over 99% of its area. Phones show nearly
    # the whole height.
    "panorama": {"alt": "Damascus at night below Mount Qasioun", "pos": "50% 90%"},
    # Received from the firm on 21 November 2026 at 800-1280 px (compressed copies): used only in the small
    # arched frames. Replace with the originals when they arrive.
    # The door is the photograph as received (854 x 1280, not cropped). "arch" is the circle fitted to the outer
    # edge of its stone arch, in pixels of the 854-wide picture: the arch's axis is at x = 398.5 (28.5 px left of
    # the picture's middle) and a least-squares fit through 13 points on the edge gives the centre height 536.3.
    # templates.arch_fit() places the picture so that this centre is the centre of the frame's round top.
    "door": {"alt": "A carved wooden door under an arch of banded stone in old Damascus", "pos": "50% 40%",
             "arch": {"w": 854, "h": 1280, "cx": 398.5, "cy": 536.3},
             # Set by hand by Hani with the alignment tool on 21 November 2026 (tool removed afterwards; it is in git
             # history, commit 92cc01f, if the door ever needs re-aligning); wins over the computed fit.
             "place": {"width": "107.15%", "left": "0.92%", "top": "-10.89%"}},
    "street": {"alt": "A lane in old Damascus spanned by a row of stone arches", "pos": "45% 50%"},
    # Arched photographs beside the page titles (client's photographs of 25 November 2026, replacing the Pexels
    # photographs of 23 November), cropped to 4:5 as in the thumbnails of the client's document. Rights, as the client
    # states them: the meeting room is the firm's own photograph; umayyad and central-bank are stills from the firm's
    # film of Damascus, used at the firm's request. hejaz is the photograph the client sent on 30 November 2026 to
    # replace the film still of the station, used at the firm's request: a street view at dusk (780 x 960 px), cropped
    # to the 460 x 575 px around the station (left 180, top 138), with the advertising banners on the lamp post in the
    # avenue retouched out (client request of 2 December 2026). Only compressed copies have arrived (sent over WhatsApp, 420-784 px wide after cropping): sharp in
    # the frame (at most 320 px wide) on ordinary screens, soft on high-density ones. Replace with the originals when
    # they arrive.
    "office": {"alt": "The meeting room of Baba Law Firm’s Damascus office, overlooking the Mazzeh Highway", "pos": "50% 50%"},
    "hejaz": {"alt": "The Hejaz Railway Station in Damascus at dusk, at the end of a wide avenue", "pos": "50% 50%"},
    "umayyad": {"alt": "Umayyad Square in Damascus at night, with the Damascene Sword monument and its fountains",
                "pos": "50% 50%"},
    "central-bank": {"alt": "The Central Bank of Syria building in Damascus at night", "pos": "50% 50%"},
    # Our People (client request of 2 December 2026, which asked for the photograph the site showed at the start):
    # "Historic Courtyard in Damascus, Syria" by Hala Hejazy, from Pexels,
    # https://www.pexels.com/photo/historic-courtyard-in-damascus-syria-34682160/ (the Pexels licence,
    # https://www.pexels.com/license/, allows commercial use without attribution). On Capabilities from 23 to
    # 25 November 2026; the files are restored from git history (cc4ece9~1), 4:3 at 480-1280 px. Framed as in the
    # screenshot sent with the request: the cypress on the left, the banded wall at the right edge.
    "courtyard": {"alt": "A Damascene courtyard with a fountain and banded stone walls", "pos": "24% 60%"},
    # Tawfeeq Baba's two certificates, shown under Our Heritage on Our Firm (client request of 23 November 2026, which
    # asked for Our People; Hani placed them on Our Firm). The firm sent one photograph of both frames on a wall
    # (24 November 2026, 1280 x 1280 px, a compressed copy). Each frame was cut out of it and straightened to a
    # square-on view (perspective correction from the frame's outer edges; the 1967 licence's round seal and the 1969
    # licence's round medallions come out round), with a light contrast and sharpening pass. About 700 px wide is all
    # the photograph holds; replace with scans or the original photograph when they arrive.
    "cert-licence": {"alt": "Framed Arabic certificate: Licence in Law awarded to Tawfeeq Baba by the University of "
                            "Aleppo, 23 September 1967.", "pos": "50% 50%"},
    "cert-bar": {"alt": "Framed Arabic certificate: Licence to Practise Law no. 164, issued to Tawfeeq Baba by the "
                        "Aleppo Bar Association on 16 November 1969, with his photograph.", "pos": "50% 50%"},
}

# The certificates under Our Heritage, in date order: (key of PHOTOS, caption).
FIRM_CERTIFICATES = [
    ("cert-licence", "Licence in Law, University of Aleppo, 1967"),
    ("cert-bar", "Licence to Practise Law, Aleppo Bar Association, 1969"),
]

# Arched photograph in a page's header, beside its title (client requests of 23 and 25 November 2026; Our Firm since
# 2 December 2026, its lane of arches moved up from Our Heritage). Keys are page addresses as in build.registry();
# values are keys of PHOTOS. Our People since 2 December 2026 as well.
PAGE_PHOTOS = {
    "our-firm": "street",
    "our-people/": "courtyard",
    "capabilities/": "hejaz",
    "industries/": "umayyad",
    "capabilities/regulatory-compliance-sanctions": "central-bank",
    "contact": "office",
}

# Portraits (received 21 November 2026): 4:5 crops at 640 and 800 px wide, AVIF/WebP/JPEG
# (the photographs were sent at 800 px; replace with larger originals when available).
PORTRAITS = {
    "mohamad-baba": {"initials": "MB", "src": "assets/img/people/mohamad-baba"},
    "tawfeeq-baba": {"initials": "TB", "src": "assets/img/people/tawfeeq-baba"},
}

# ---------------------------------------------------------------- page lists (order as supplied)
CAPABILITIES = [
    ("company-formation", "Company Formation & Corporate Structuring"),
    ("corporate-governance", "Corporate Governance & Compliance"),
    ("corporate-commercial", "Corporate & Commercial"),
    ("mergers-acquisitions", "Mergers, Acquisitions & Restructuring"),
    ("foreign-investment", "Foreign Investment & Market Entry"),
    ("market-feasibility-studies", "Market & Feasibility Studies"),
    ("banking-finance", "Banking & Finance"),
    ("regulatory-compliance-sanctions", "Regulatory Compliance & Sanctions"),
    ("arbitration-dispute-resolution", "Arbitration & Dispute Resolution"),
    ("projects-construction-infrastructure", "Projects, Construction & Infrastructure"),
    ("real-estate-development", "Real Estate & Development"),
    ("employment", "Employment"),
    ("intellectual-property-data-protection", "Intellectual Property & Data Protection"),
    ("technology-fintech", "Technology & FinTech"),
    ("tax-customs", "Tax & Customs"),
    ("government-public-procurement", "Regulatory, Government & Public Procurement"),
    ("administrative-law-council-of-state", "Administrative Law & Council of State Proceedings"),
]
# The Capabilities index groups the pages under four headings (Dr. Baba's notes of 19 October),
# with links to the groups at the top of the page.
CAPABILITY_GROUPS = [
    ("Establishing & Managing a Business",
     ["company-formation", "corporate-governance", "corporate-commercial", "employment"]),
    ("Investment, Finance & Transactions",
     ["market-feasibility-studies", "mergers-acquisitions", "foreign-investment", "banking-finance", "tax-customs"]),
    ("Regulation, Technology & Public Authorities",
     ["regulatory-compliance-sanctions", "intellectual-property-data-protection", "technology-fintech",
      "government-public-procurement"]),
    ("Projects, Property & Dispute Resolution",
     ["projects-construction-infrastructure", "real-estate-development", "arbitration-dispute-resolution",
      "administrative-law-council-of-state"]),
]
INDUSTRIES = [
    ("banking-financial-services", "Banking & Financial Services"),
    ("construction-infrastructure", "Construction & Infrastructure"),
    ("real-estate-urban-development", "Real Estate & Urban Development"),
    ("energy-power", "Energy & Power"),
    ("telecommunications", "Telecommunications"),
    ("technology-fintech", "Technology & FinTech"),
    ("aviation", "Aviation"),
    ("manufacturing-trade", "Manufacturing & Trade"),
    ("hospitality-tourism", "Hospitality & Tourism"),
    ("healthcare-life-sciences", "Healthcare & Life Sciences"),
    ("diplomatic-missions-ngos", "Diplomatic Missions, International Organisations & NGOs"),
]
PEOPLE = [
    ("mohamad-baba", "Dr. Mohamad Baba"),
    ("tawfeeq-baba", "Tawfeeq Baba"),
]

PRIMARY_NAV = [
    ("our-firm", "Our Firm"),
    ("our-people/", "Our People"),
    ("capabilities/", "Capabilities"),
    ("industries/", "Industries"),
    # A second way in to the sanctions page (client notes of 29 October); it stays in the Capabilities list.
    ("capabilities/regulatory-compliance-sanctions", "Sanctions & Compliance"),
    ("contact", "Contact"),
]
FOOTER_NAV = PRIMARY_NAV + [("careers", "Careers")]
FOOTER_LEGAL = [("privacy-policy", "Privacy Policy"), ("cookie-policy", "Cookie Policy"), ("legal-notice", "Legal Notice")]

# Old preview addresses sent to the client on 10 October: keep them working.
LEGACY_REDIRECTS = {
    "people.html": "our-people/",
    "people/tawfeeq-baba.html": "our-people/tawfeeq-baba",
    "people/mohamad-baba.html": "our-people/mohamad-baba",
    "capabilities/foreign-investment-market-entry.html": "capabilities/foreign-investment",
    "capabilities/regulatory-government-public-procurement.html": "capabilities/government-public-procurement",
}
# No stub file for these: GitHub Pages would serve capabilities.html for /capabilities, the address of
# the Capabilities index itself. Without it, /capabilities answers 301 to /capabilities/, and the
# preview 404 page sends the old .html addresses on.
LEGACY_404_REDIRECTS = {
    "capabilities.html": "capabilities/",
    "industries.html": "industries/",
}
# The firm's earlier website at this domain: its page addresses (from its sitemap, 3 December 2026) as patterns of the
# path, with the new page each one leads to and the redirect's status, so old links and search results don't end on
# "Page Not Found". /services/ was an alias of /services-2/. The earlier Arabic addresses lead to the new Arabic pages.
# Production only (.htaccess).
OLD_SITE_REDIRECTS = {
    r"about-us/?": ("our-firm", 301),
    r"services(-2)?/?": ("capabilities/", 301),
    r"news/?": ("", 301),
    r"ar/(about-us|من-نحن)/?": ("ar/our-firm", 301),
    r"ar/services(-2)?/?": ("ar/capabilities/", 301),
    r"ar/news/?": ("ar/", 301),
}
