#!/usr/bin/env bash
# Upload the production site to the firm's hosting over FTP with TLS (explicit FTPS), with lftp.
#
#   python3 src/package_production.py --dir /tmp/site
#   FTP_HOST=... FTP_USERNAME=... LFTP_PASSWORD=... FTP_REMOTE_DIR=/public_html/ src/upload_production.sh /tmp/site [--dry-run]
#
# The GitHub workflow .github/workflows/upload-production.yml runs both, with the values from the repository's
# secrets and variables. FTP_HOST is the server name, with ":port" when the port is not 21. FTP_REMOTE_DIR is the
# folder that babalawfirm.net shows, as the FTP account sees it ("/" when the account opens straight in it).
#
# - The password never travels in clear: no TLS, no login. The server's certificate is checked as a browser would.
#   If it names another host (common on shared hosting: the server's own name, not ftp.<domain>), set FTP_HOST to
#   the name on the certificate. FTP_VERIFY_CERTIFICATE=no skips the check, but then anyone on the way can pose as
#   the server and take the password: a last resort, set back to yes after the upload.
# - Files are added or replaced, never deleted: whatever else is on the server (old files, mail, certificates) stays.
# - Every file is sent each time (the site is about 6 MB): with a fresh checkout, dates say nothing about changes.
#   A file is overwritten in place, so it is never missing while its new version arrives.
# - Everything except the pages goes first, then the pages, and .htaccess last. A new page asks for
#   site.css?v=<new version>; if that came before the new stylesheet, a browser would keep the old stylesheet under
#   the new address for a year. The new .htaccess (DirectoryIndex index.html) is what switches the front page from
#   the old site's index.php to the new index.html, so it goes once everything else is in place.
# - After each part, the size of every file on the server is checked; one that did not arrive whole is sent again.
# - --dry-run logs in and lists what would be uploaded, without changing anything.
set -euo pipefail
shopt -s inherit_errexit

site="${1:?usage: upload_production.sh SITE_DIR [--dry-run]}"
dry_run="${2:-}"
# A value pasted into a GitHub secret often ends with a line break or a space. Those are dropped here (from the
# password only line breaks, which FTP cannot send). lftp reads its commands line by line, so a line break or other
# control character left inside a value is refused rather than passed on.
trim() { local s="$1"; s="${s#"${s%%[![:space:]]*}"}"; printf '%s' "${s%"${s##*[![:space:]]}"}"; }
FTP_HOST="$(trim "${FTP_HOST:-}")"
FTP_USERNAME="$(trim "${FTP_USERNAME:-}")"
FTP_REMOTE_DIR="$(trim "${FTP_REMOTE_DIR:-}")"
LFTP_PASSWORD="${LFTP_PASSWORD:-}"
while [[ "$LFTP_PASSWORD" == *$'\n' || "$LFTP_PASSWORD" == *$'\r' ]]; do LFTP_PASSWORD="${LFTP_PASSWORD%?}"; done
export LFTP_PASSWORD
: "${FTP_HOST:?FTP_HOST is not set}" "${FTP_USERNAME:?FTP_USERNAME is not set}"
: "${LFTP_PASSWORD:?LFTP_PASSWORD (the FTP password) is not set}" "${FTP_REMOTE_DIR:?FTP_REMOTE_DIR is not set}"
for name in FTP_HOST FTP_USERNAME FTP_REMOTE_DIR; do
  if [[ "${!name}" == *[[:cntrl:]]* ]]; then
    echo "upload_production: $name holds a line break or another control character; save it again without one" >&2
    exit 1
  fi
done
if [[ "$LFTP_PASSWORD" == *$'\n'* || "$LFTP_PASSWORD" == *$'\r'* ]]; then
  echo "upload_production: the FTP password holds a line break; save it again without one" >&2
  exit 1
fi
if [[ "$FTP_HOST" == *://* ]]; then
  echo "upload_production: FTP_HOST is the server's name alone (with :port if needed), without ftp:// or ftps://" >&2
  exit 1
fi
# On GitHub the log may be public, and lftp's own messages (a failed name lookup, a certificate for another name)
# print the server's name. GitHub hides each secret's exact value, but not the name inside "name:port" or a value
# trimmed above, so those are hidden too.
if [[ "${GITHUB_ACTIONS:-}" == true ]]; then
  for value in "$FTP_HOST" "${FTP_HOST%:*}" "$FTP_USERNAME"; do
    echo "::add-mask::$value"
  done
fi
if [[ ! -f "$site/index.html" || ! -f "$site/.htaccess" ]]; then
  echo "upload_production: $site is not the production site (no index.html or .htaccess)" >&2
  exit 1
fi
if [[ -n "$dry_run" && "$dry_run" != "--dry-run" ]]; then
  echo "upload_production: unknown option $dry_run" >&2
  exit 1
fi
case "${FTP_VERIFY_CERTIFICATE:-yes}" in
  yes) verify=yes ;;
  no) verify=no; echo "upload_production: the server's certificate is not checked (FTP_VERIFY_CERTIFICATE=no)" ;;
  *) echo "upload_production: FTP_VERIFY_CERTIFICATE must be yes or no" >&2; exit 1 ;;
esac
remote="/${FTP_REMOTE_DIR#/}"
remote="${remote%/}/"

# lftp reads its commands as text: quote each value ("..." with \ and " escaped) so no value can add a command.
q() { local s="${1//\\/\\\\}"; s="${s//\"/\\\"}"; printf '"%s"' "$s"; }
mirror="mirror --reverse --overwrite --no-perms --parallel=3"
tls12='set ssl:priority "NORMAL:-VERS-TLS1.3"'
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

# One login with the settings below (and any in $2), then the lftp commands in $1. The log may be public (GitHub):
# the command lines, which name the account, and the server's address are left out of it.
session() {
  lftp 2>&1 <<EOF | sed -E '/^(get|put|mkdir|rm|chmod|mv) /d; s#ftp://[^/[:space:]]*#ftp://(server)#g'
set cmd:fail-exit yes
set net:timeout 30
set net:max-retries 3
set net:reconnect-interval-base 5
set net:reconnect-interval-max 30
set ftp:ssl-force yes
set ftp:ssl-protect-data yes
set ftp:ssl-protect-list yes
set ftp:passive-mode yes
set ssl:verify-certificate $verify
${2:-}
open --user $(q "$FTP_USERNAME") --env-password $(q "ftp://$FTP_HOST")
cd $(q "$remote")
$1
EOF
}

# How many files of one part of the site ($1: lftp's option that picks it) are missing on the server or differ there
# in size: mirror only writes down what it would send (--script; a reverse mirror writes "get -O <server dir> <file>"),
# and nothing is sent.
differing() {
  rm -f "$work/plan"
  session "$mirror --ignore-time --script=$(q "$work/plan") $1 $(q "$site/") ." >&2
  grep -cE '^(get|put) ' "$work/plan" || true
}

# Sends one part of the site ($1), every file, then checks the size of each on the server. A file that did not arrive
# whole is sent again, up to three times, before the upload stops with an error: some servers cut files short over
# TLS 1.3 while the transfer still reports success, so the further tries use TLS 1.2 ($tls12). $2 holds settings for
# the first try.
send() {
  session "$mirror --transfer-all --verbose=1${dry_run:+ --dry-run} $1 $(q "$site/") ." "${2:-}"
  if [[ -n "$dry_run" ]]; then
    return 0
  fi
  local left
  for try in 1 2 3; do
    left="$(differing "$1")"
    if [[ "$left" == 0 ]]; then
      return 0
    fi
    echo "upload_production: $left file(s) did not arrive whole; sending them again over TLS 1.2 ($try of 3)"
    session "$mirror --ignore-time --verbose=1 $1 $(q "$site/") ." "$tls12"
  done
  left="$(differing "$1")"
  if [[ "$left" != 0 ]]; then
    echo "upload_production: $left file(s) still differ on the server; run the upload again" >&2
    exit 1
  fi
}

send '--exclude-glob "*.html" --exclude-glob .htaccess'
send '--include-glob "*.html"'
# .htaccess goes over TLS 1.2 from the first try: one cut short would break every page until it is sent again.
send '--include-glob .htaccess' "$tls12"
echo "upload_production: ${dry_run:+(dry run) }$(find "$site" -type f | wc -l) files to $remote on the server"
