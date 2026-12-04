# Baba Law Firm website — source

The pages in the repository root are generated. Edit the files in `src/` and rebuild:

```
python3 src/build.py               # preview build (what GitHub Pages serves): noindex, preview notes
python3 src/build.py --production  # launch build: indexable, robots.txt lists the sitemap, no preview notes, no login
python3 src/build.py --set-password  # set or change the preview password, then build the preview
```

The production build also writes `.htaccess` for Apache / cPanel hosting (`production_htaccess()` in `build.py`):
HTTPS and the bare domain, extensionless addresses, the 404 page, a refusal (403) of every PHP file except the
Contact form's `enquiry.php`, copies such as `x.php.bak` and files in folders with rewrite rules of their own
included, and of hidden files, backup copies, database dumps, archives, logs and scripts (the upload never deletes
files, so what an earlier website left could otherwise still run or be read; a download offered as `.zip` or in
another of those formats would need that rule changed), the earlier website's page addresses (`OLD_SITE_REDIRECTS`
in `site_config.py`: 301 to the new pages; its Arabic pages 302 to the home page, a temporary redirect, until the
site has Arabic pages of its own), security headers (HSTS, nosniff, Referrer-Policy, frame protection,
Permissions-Policy), cache rules, MIME types and compression, and `enquiry.php`, the Contact form's mail script
(from `src/php/enquiry.php`, see "Enquiry form" below). `src/package_production.py` makes the upload ZIP from a
production build without touching the preview (`--dir DIR` writes the same files into a folder instead).

Uploading: `.github/workflows/upload-production.yml` builds that folder and uploads it to the firm's hosting with
`src/upload_production.sh` (FTP with TLS, through lftp). It runs by hand from the Actions tab (a dry run unless the
box is cleared) and after every push to `main` once the repository variable `AUTO_UPLOAD` is `on`; the comments at
its top list the secrets and variables it needs. It adds and replaces files and never deletes any.

Python 3.9+ only; no other dependencies (uploading from a PC also needs lftp).

## Where things live

| What | File |
|---|---|
| Approved copy, one file per page | `src/content/**/*.txt` |
| Titles and meta descriptions (Dr. Baba's tables) | `src/seo.json` |
| Contact details, map pin, form endpoint, cookie register, Legal 500 switch, photographs, portraits, capability groups | `src/site_config.py` |
| Page layouts | `src/templates.py` |
| The live Contact form's mail script (PHP) | `src/php/enquiry.php` |
| Styles (concatenated into `assets/css/site.css`) | `src/css/*.css` |
| Behaviour (menu, consent, form, map, WhatsApp button above the cookie banner) | `assets/js/site.js` |

### Content files

The wording is the approved copy of 19 October 2026 ("Website Content – Reviewed Final Versions" and
"Contact and Legal Pages"), word for word. The format mirrors the client's document:

```
# Page title
~ Tagline (the italic line under a title or section heading)
## Section heading
### Sub-heading
- List item (service lists: **Name** — description)
-> Button or link →
Plain lines are paragraphs. **bold**, *italic*, and " \\ " for a line break.
```

The Capabilities and Industries index pages read their tagline, introduction and closing Contact block from
`capabilities/index.txt` and `industries/index.txt` (client's texts of 24 and 25 November 2026); the lists come from
`CAPABILITIES`, `CAPABILITY_GROUPS` and `INDUSTRIES` in `site_config.py`. The Capabilities introduction gives the
number of practice areas in words ("seventeen"): the build stops if it no longer matches `CAPABILITIES`.

`contact.txt` keeps the order of the client's document, and the page follows it (client request of
21 November, replacing the form-first order of 29 October): Get in Touch, Contact Details, Send an Enquiry,
What Happens Next, Visit Our Office. The two introductory paragraphs stand in the heading, beside the arched
photograph. Since the client's request of 23 November, Get in Touch has two buttons
without the address or the number on them, Contact Details run name, address, P.O. Box, Telephone, Mobile (the
WhatsApp number as a phone number, since 3 December), Fax, and there is no contact line above the form. The
Get in Touch caution is shown beneath the form. The Quick Contact
QR code beside the map is `assets/img/qr/email-qr.svg`, made by `src/make_email_qr.py` (see that file).

The picture shown when a link is shared, `assets/img/og-image.png` (1200 × 630), carries the home tagline and
"Damascus · Since" `FOUNDING_YEAR`. After changing either, run `python3 src/make_og_image.py` (needs Node.js with
Playwright) and rebuild; the pages link it with `?v=` and a hash of the file, so apps fetch the new picture.

Two formatting slips in the supplied PDF were normalised, without changing any words:
the Energy & Power lead-in "Oil and gas exploration, production and refining." is bold like
its siblings (the developer notes ask for every Key Legal Issues lead-in in bold), and the three
"Key Considerations for Foreign Investors" items are all sub-headings (only the first was italic).

## URLs

As in Dr. Baba's table: lowercase, no extensions. Canonical tags, structured data and
`sitemap.xml` use the production form (`https://babalawfirm.net/our-firm`). The three section pages
are directory indexes (`/capabilities/`, `/industries/`, `/our-people/`): a static host answers the form
without the slash with a redirect, so their links, canonical tags and sitemap entries all use the
trailing slash, and nothing points at a redirect. The old preview addresses sent on 10 October redirect
to the new pages (`LEGACY_REDIRECTS` in `site_config.py`). `capabilities.html` and `industries.html` must
not exist as files, because GitHub Pages would serve them for `/capabilities` and `/industries`; the
preview 404 page sends those two old addresses on instead (`LEGACY_404_REDIRECTS`).

## Before launch (from the client's implementation notes)

- **Domain**: confirm `babalawfirm.net` (`DOMAIN` in `site_config.py`); HTTPS only, with http:// and
  www/non-www redirected (301) to the canonical form.
- **Section addresses**: the host must answer `/capabilities`, `/industries` and `/our-people` with the
  directory index (or a 301 to `/capabilities/` etc.), and must not keep files named `capabilities.html`
  or `industries.html` from an earlier upload.
- **Staging**: the preview asks for a password (`login.html`; only a salted PBKDF2 hash is stored, in
  `src/preview-login.json`). It keeps casual visitors out, but it is a browser-side check, not access
  control: GitHub Pages cannot require a login, so the files stay public to anyone who requests them
  directly, and the repository is public. For real authentication until launch, as the notes ask,
  make the repository private and host the preview behind a login (e.g. Cloudflare Pages with
  Cloudflare Access).
- **Enquiry form**: on the live site the form posts to `enquiry.php` (`FORM_HANDLER` in `site_config.py`), a
  PHP script on the firm's own hosting that emails each enquiry to info@babalawfirm.net with PHP's `mail()`
  (the server's own mail system) and to no other address; the visitor's address goes in Reply-To. The build
  writes it from `src/php/enquiry.php` with the address, name, domain and telephone filled in. It refuses
  posts from other websites, oversized or incomplete enquiries, and more than 5 enquiries an hour from one
  visitor address (an IPv6 address by its /48 network). It sends at most 20 enquiries an hour from all
  visitors together, which keeps a flood from filling the mailbox or using up the hosting's hourly email
  allowance; enquiries beyond that are not refused but kept (up to 100 and 2 MB, at most 2 from one visitor
  address; the 2 MB counts the bytes of the addresses and texts) and sent together in one email: the first
  at once, then at most every 30 minutes, or every 5 minutes while the queue is nine tenths full, each time
  an enquiry arrives or someone opens the Contact page (it asks the script, which sends what is due).
  When a new enquiry would take the queue over a limit, it takes the place of one from
  the address with the most kept; if every address has one, it takes the place of the largest one kept when
  the 2 MB is exceeded (unless it is the largest itself), and is refused when only the 100 is. The next
  combined email names the address of each enquiry dropped that way. So a flood from a few addresses cannot keep others out; only one from about
  a hundred addresses every five minutes can (a challenge such as a CAPTCHA would be the next step).
  The counts are small files holding only times, named by a hash of the address, in `.blf-enquiry` (mode
  0700): beside the web root, in the hosting account's home folder, where it can be made, else inside the
  web root (the main `.htaccess` and one inside the folder each refuse it to visitors). Its files are
  readable by the account only (0600). Kept enquiries wait there in `held.json` until they are sent, and
  stay there if sending fails. A visitor's count goes an hour after its last enquiry; beyond 2,000 addresses an hour, new
  ones share one count. If the counts cannot be kept, nothing is sent (the answer is 503 and the error
  log says why), so the limits never switch off silently. It drops what fills the
  hidden spam-trap field (`extra`), and answers the form's script with JSON (a short page without
  JavaScript). The "Thank you" shows only on `{"ok": true}`, once the mail system has accepted the message;
  otherwise the form stays and a note gives the email address and telephone numbers, and an address that
  the server's stricter check refuses is marked at its field. The field lengths it accepts match the form's
  `maxlength` values. Needs PHP 7.2 or later. After the first upload, send one test enquiry and check that it
  arrives at info@ (and not in spam). The preview (GitHub Pages runs no PHP) shows the confirmation and sends
  nothing. `FORM_ENDPOINT` can name an outside form service instead (it takes precedence; it must answer
  `{"ok": true}` as Formspree does); with neither, the live form puts the enquiry into a new email in the
  visitor's own email app.
- **Map**: done. The firm confirmed the location on 19 October; `MAP` in `site_config.py` holds the
  office coordinates. The map loads only on request or with consent, with a "Get Directions" link.
  Because Google Maps is an optional technology, the consent banner is now shown, and the cookie scan
  must cover what Google Maps sets once loaded.
- **Cookies**: `COOKIE_REGISTER` (name, provider, purpose, category, duration) lists the consent record
  (`blf-consent-v2`, local storage) and must list only what the site really sets. A scan on 31 October 2026
  requested the Google Maps embed from the command line (empty cookie jar, every redirect followed) and
  saw Google set no cookie, so there is no Maps row yet and Cookie Settings still shows a one-line Google
  Maps note (our wording, for the client to approve). A command-line scan cannot see cookies that Google's
  scripts set in the browser, so a browser-based scan of the live domain (map loaded after consent, as an
  EU/UK and a Syria-region visitor) must confirm this before launch: add one row per cookie it finds,
  with the category exactly "Maps" (the note then disappears). Do not state on the Cookie Policy that
  Google sets no cookies. Add optional categories to `OPTIONAL_CATEGORIES`; the banner (Reject / Accept /
  Settings) appears automatically when there is at least one.
- **Analytics and Search Console**: install a privacy-respecting analytics tool and submit
  `/sitemap.xml` in Google Search Console.
- **Policies**: record the launch date internally as the effective date of the Privacy and Cookie
  Policies; show "Last updated" only when a policy is later amended.
- **Photographs and portraits**: all photographs (`PHOTOS` in `site_config.py`) are self-hosted in
  `assets/img/photos/` as `{key}-{width}.avif/.webp/.jpg`, so the pages load nothing from third parties. Replace each
  with its original when it arrives, under the same name, in the same three formats (the build uses the widths it finds
  on disk), and adjust `alt` and `pos`. Most are compressed copies sent over WhatsApp:
  - `hero` (home): Damascus at dusk from Mount Qasioun, Adobe Stock 56856854, licensed by the firm. From the
    2560 px file the client sent on 2 December 2026 (same framing as the 1280 px copy before it), at 640-2400 px.
  - `panorama` (Visit Our Office band on Contact, since 30 November 2026): Damascus at night below Mount Qasioun, the
    Unsplash photograph that was the home hero until 25 November (2400 px, Unsplash licence), so Home and Contact no
    longer show the same photograph. Positioned at `50% 90%` (2 December), so the lit city fills the band and its
    label stands on the dark slope at the bottom left.
  - The arched photographs beside the page titles, placed by `PAGE_PHOTOS`: `office` (Contact, the firm's own
    photograph), `hejaz` (Capabilities), `umayyad` (Industries) and `central-bank` (Regulatory Compliance & Sanctions),
    cropped to 4:5 as in the client's document of 25 November 2026, and `street` (Our Firm, moved up from Our
    Heritage on 2 December at the client's request) and `courtyard` (Our People, since 2 December: the Pexels
    photograph of a Damascene courtyard the site showed on Capabilities until 25 November, 4:3, restored from git). `umayyad` and `central-bank` are stills from the
    firm's film of Damascus, used at the firm's request; `hejaz` is the street view of the station the client sent on
    30 November, cropped around the station, used at the firm's request, with the advertising banners on the lamp post
    in the avenue retouched out (2 December; the retouched full picture is kept outside the repository). 420-784 px
    wide after cropping.
  - `door` (Home), `street` (21 November) and Tawfeeq Baba's two certificates under Our Heritage on Our Firm (`cert-licence`,
    `cert-bar`, captions in `FIRM_CERTIFICATES`; straightened out of one photograph of both frames, about 700 px wide
    each; each picture opens its largest JPEG for reading). Replace the certificates with scans when they arrive.
  Portraits: `PORTRAITS[...]["src"]`, served as AVIF/WebP with a JPEG fallback at 640 and 800 px.
- **The Legal 500**: `LEGAL500` in `site_config.py` links to the firm's profile in the guide (on since 30 November
  2026, at the client's request): the home photograph shows the wordmark "Legal500" at its foot on the right, on the
  line of the tagline's last line (the site's serif, "Legal" regular and "500" bold, as the client asked on
  30 November; lowered on 2 December, when phones also got a smaller tagline and mark), the footer of every page the
  same wordmark under the logo, and Our Firm a line linking to the profile. Check before launch that `url` (the
  profile's About tab) still opens. The client's notes of 24 November ask never to describe the firm as "ranked" or
  "recommended"; set `badge` only to a logo file that The Legal 500 supplies for the firm's use.
- **careers@babalawfirm.net**: confirm it is active and monitored.

## Dated information (review every three months)

Some passages state facts that go out of date. A named person at the firm should own a review every three
months (record the name and the date of the last review here once agreed), check each place below against
current sources and send any change to be made in the content files:

- Energy & Power (Industries): "The Energy Sector in Syria", the paragraphs on the November 2025
  agreements and on transit (April and July 2026).
- Telecommunications (Industries): "The Telecommunications Sector in Syria", third paragraph (June 2026).
- Aviation (Industries): "The Aviation Sector in Syria".
- Technology & FinTech (Capabilities): "Financial Technology and Electronic Payments" (August and
  September 2026).
- Regulatory Compliance & Sanctions (Capabilities): "International Sanctions", the list of measures
  lifting the sanctions.
