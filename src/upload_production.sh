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
# - Everything except the pages goes first, the pages last. A new page asks for site.css?v=<new version>; if that
#   came before the new stylesheet, a browser would keep the old stylesheet under the new address for a year.
# - --dry-run logs in and lists what would be uploaded, without changing anything.
set -euo pipefail

site="${1:?usage: upload_production.sh SITE_DIR [--dry-run]}"
dry_run="${2:-}"
: "${FTP_HOST:?FTP_HOST is not set}" "${FTP_USERNAME:?FTP_USERNAME is not set}"
: "${LFTP_PASSWORD:?LFTP_PASSWORD (the FTP password) is not set}" "${FTP_REMOTE_DIR:?FTP_REMOTE_DIR is not set}"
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
mirror="mirror --reverse --transfer-all --overwrite --no-perms --parallel=3 --verbose=1${dry_run:+ --dry-run}"

# The log may be public (GitHub): the dry run's command lines, which name the account, are left out of it.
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
open --user $(q "$FTP_USERNAME") --env-password $(q "ftp://$FTP_HOST")
cd $(q "$remote")
$mirror --exclude-glob "*.html" $(q "$site/") .
$mirror --include-glob "*.html" $(q "$site/") .
EOF
echo "upload_production: ${dry_run:+(dry run) }$(find "$site" -type f | wc -l) files to $remote on the server"
