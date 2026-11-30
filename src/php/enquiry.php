<?php
/*
 * The enquiry form on the Contact page posts here, on the live site only (GitHub Pages runs no PHP, so the preview
 * sends nothing). Each enquiry is emailed to {{TO}} and to no other address; the visitor's address goes in
 * Reply-To, so answering the email answers the visitor. Nothing outside the firm's own hosting is involved.
 *
 * Written by src/build.py --production from src/php/enquiry.php: edit that file, not the copy in the site.
 * Runs on PHP 7.2 or later with the standard mail() function (on cPanel hosting, the server's own mail system).
 *
 * Answers: 200 with {"ok": true} once the mail system has accepted the message; 4xx for a request it refuses (wrong
 * method, another website, too large, missing or invalid fields, too many enquiries); 500 if sending failed. The
 * form's script (assets/js/site.js) asks for JSON and shows its "Thank you" only on {"ok": true}; a browser without
 * JavaScript gets a short page instead. Opening the address itself leads to the Contact page.
 */
declare(strict_types=1);

const TO = '{{TO}}';
const SITE = '{{SITE}}';
const HOST = '{{HOST}}';
const PHONE = '{{PHONE}}';
const RATE_LIMIT = 5;        // enquiries sent from one visitor address (an IPv6 address counts by its /64 network) ...
const RATE_TOTAL = 20;       // ... and from all visitors together ...
const RATE_WINDOW = 3600;    // ... within this many seconds
const MAX_BYTES = 131072;    // a whole request larger than this is refused
const TRAP = 'extra';        // the hidden field people never see (enquiry_form in src/templates.py)

// Field name => [label in the email, longest length in characters, required, several lines]. The lengths match
// the maxlength of the form's fields (enquiry_form in src/templates.py).
const FIELDS = [
    'name'         => ['Name', 200, true, false],
    'organisation' => ['Organisation', 200, false, false],
    'email'        => ['Email', 254, true, false],
    'telephone'    => ['Telephone', 40, false, false],
    'area'         => ['Area of enquiry', 120, false, false],
    'language'     => ['Preferred language', 40, false, false],
    'subject'      => ['Subject', 200, true, false],
    'message'      => ['Message', 8000, true, true],
];

// A PHP warning printed into the answer would hide its status code; warnings go to the server's error log only.
if (function_exists('ini_set')) {
    @ini_set('display_errors', '0');
}
header('Cache-Control: no-store');
header('X-Robots-Tag: noindex, nofollow');
header('X-Content-Type-Options: nosniff');

function h(string $s): string
{
    return htmlspecialchars($s, ENT_QUOTES | ENT_HTML5, 'UTF-8');
}

/** Ends the request: JSON for the form's script, else a short page with a way back. */
function finish(int $status, bool $ok, string $code): void
{
    http_response_code($status);
    if (stripos($_SERVER['HTTP_ACCEPT'] ?? '', 'application/json') !== false) {
        header('Content-Type: application/json; charset=utf-8');
        echo json_encode(['ok' => $ok, 'code' => $code]);
        exit;
    }
    header('Content-Type: text/html; charset=utf-8');
    if ($ok) {
        $title = 'Thank you.';
        $text = h('We will review your message and contact you to discuss how we may assist.');
    } elseif (strpos($code, 'invalid') === 0) {
        $title = 'Please complete the form.';
        $text = h('Go back and fill in your name, a valid email address, a subject and your message, and tick the'
            . ' privacy acknowledgement.');
    } else {
        $title = 'Your enquiry could not be sent.';
        $text = 'Please email <a href="mailto:' . h(TO) . '">' . h(TO) . '</a> or call ' . h(PHONE) . '.';
    }
    echo '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        . '<meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex">'
        . '<title>' . h($title . ' | ' . SITE) . '</title><style>'
        . 'body{margin:0;background:#f5f2ec;color:#101c2c;font:1.125rem/1.6 Georgia,"Times New Roman",serif}'
        . 'main{max-width:36em;margin:15vh auto;padding:0 24px}h1{margin:0 0 .5em;font-size:2rem;font-weight:500}'
        . 'a{color:#101c2c}</style></head><body><main><h1>' . h($title) . '</h1><p>' . $text . '</p>'
        . '<p><a href="/contact">Back to the Contact page</a></p></main></body></html>';
    exit;
}

/** True when $url is a page of this site: https, no port, the domain with or without www. */
function same_site(string $url): bool
{
    $parts = parse_url($url);
    if (!is_array($parts) || strtolower($parts['scheme'] ?? '') !== 'https' || isset($parts['port'])) {
        return false;
    }
    $host = rtrim(strtolower($parts['host'] ?? ''), '.');
    return $host === HOST || $host === 'www.' . HOST;
}

function length(string $s): int
{
    return function_exists('mb_strlen') ? mb_strlen($s, 'UTF-8') : (int) preg_match_all('/./us', $s);
}

/** A posted text field, cleaned: null when it is not text (an array, or not UTF-8). */
function posted(string $name, bool $multiline): ?string
{
    $v = $_POST[$name] ?? '';
    if (!is_string($v) || preg_match('//u', $v) !== 1) {
        return null;
    }
    if ($multiline) {
        $v = str_replace(["\r\n", "\r"], "\n", $v);
        $v = (string) preg_replace('/[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]/', '', $v);   // control characters out
    } else {
        // One line, always; any kind of space (a pasted no-break space, say) becomes a plain one.
        $v = (string) preg_replace('/[\x00-\x1F\x7F\x{00A0}\x{1680}\x{2000}-\x{200A}\x{2028}\x{2029}\x{202F}\x{205F}'
            . '\x{3000}]+/u', ' ', $v);
        $v = (string) preg_replace('/ {2,}/', ' ', $v);
    }
    return trim($v);
}

/** RFC 2047: a header value with anything beyond plain ASCII, as UTF-8 encoded words, one per (folded) line. */
function encode_header(string $s): string
{
    if (preg_match('/[^\x20-\x7E]/', $s) !== 1) {
        return $s;
    }
    $words = [];
    $chunk = '';
    foreach (preg_split('//u', $s, -1, PREG_SPLIT_NO_EMPTY) as $ch) {
        if (strlen($chunk . $ch) > 42) {
            $words[] = $chunk;
            $chunk = '';
        }
        $chunk .= $ch;
    }
    $words[] = $chunk;
    return implode("\r\n ", array_map(function (string $w): string {
        return '=?UTF-8?B?' . base64_encode($w) . '?=';
    }, $words));
}

// ---------------------------------------------------------------- the limits

/**
 * The folder for counting enquiries: a folder of this account's own (mode 0700) in the server's temporary folder,
 * made on first use, so that no other account on the server can read or plant files in it. Null when it cannot be
 * made or is not this account's own: then there is no limit, and the error log says so.
 */
function count_dir(): ?string
{
    $dir = rtrim(sys_get_temp_dir(), '/') . '/blf-enquiry-' . substr(hash('sha256', HOST . '|' . __DIR__), 0, 16);
    if (!@is_dir($dir)) {
        @mkdir($dir, 0700);
    }
    clearstatcache();
    if (@is_link($dir) || !@is_dir($dir) || @fileowner($dir) !== @fileowner(__FILE__)
        || ((int) @fileperms($dir) & 0077) !== 0) {
        error_log('enquiry.php: no private folder for counting enquiries in ' . sys_get_temp_dir() . ', so no limit');
        return null;
    }
    return $dir;
}

/** The visitor's address as counted: an IPv6 address by its /64 network, which one connection usually holds. */
function visitor(): string
{
    $ip = (string) ($_SERVER['REMOTE_ADDR'] ?? '');
    $bin = @inet_pton($ip);
    if (!is_string($bin) || strlen($bin) !== 16) {
        return $ip;
    }
    if (substr($bin, 0, 12) === str_repeat("\0", 10) . "\xff\xff") {     // an IPv4 address written as IPv6
        return (string) inet_ntop(substr($bin, 12));
    }
    return bin2hex(substr($bin, 0, 8)) . '::/64';
}

/**
 * Opens a count file under a lock and lets $change edit its list of enquiry times (only times, the ones older
 * than RATE_WINDOW already dropped), then saves the list. Returns what $change returns, or null without the file.
 */
function with_times(string $file, int $now, callable $change)
{
    $fh = @fopen($file, 'c+');
    if ($fh === false) {
        return null;
    }
    flock($fh, LOCK_EX);
    $times = json_decode((string) stream_get_contents($fh), true);
    $times = array_values(array_filter(is_array($times) ? $times : [], function ($t) use ($now): bool {
        return is_int($t) && $t > $now - RATE_WINDOW;
    }));
    $result = $change($times);
    ftruncate($fh, 0);
    rewind($fh);
    fwrite($fh, (string) json_encode(array_values($times)));
    fflush($fh);
    flock($fh, LOCK_UN);
    fclose($fh);
    return $result;
}

/** Takes one of the $max places of a count for this enquiry; false when all are taken. */
function take(string $file, int $max, int $now): bool
{
    return with_times($file, $now, function (array &$times) use ($max, $now): bool {
        if (count($times) >= $max) {
            return false;
        }
        $times[] = $now;
        return true;
    }) !== false;
}

/** Gives back the place this enquiry took (it was not sent). */
function give_back(string $file, int $now): void
{
    with_times($file, $now, function (array &$times) use ($now): void {
        $i = array_search($now, $times, true);
        if ($i !== false) {
            array_splice($times, (int) $i, 1);
        }
    });
}

// ---------------------------------------------------------------- the request

$method = (string) ($_SERVER['REQUEST_METHOD'] ?? '');
if ($method === 'GET' || $method === 'HEAD') {
    header('Location: /contact', true, 303);
    exit;
}
if ($method !== 'POST') {
    header('Allow: POST');
    finish(405, false, 'method');
}
// Only this site's own Contact page may post here. Browsers send Origin with every POST (Referer as a fallback in
// older ones); a request with neither is let through to the checks below.
$origin = (string) ($_SERVER['HTTP_ORIGIN'] ?? '');
$referer = (string) ($_SERVER['HTTP_REFERER'] ?? '');
if ($origin !== '' ? !same_site($origin) : ($referer !== '' && !same_site($referer))) {
    finish(403, false, 'origin');
}
if ((int) ($_SERVER['CONTENT_LENGTH'] ?? 0) > MAX_BYTES) {
    finish(413, false, 'too-large');
}
// A robot that fills in the hidden field is told "sent", and nothing is sent.
$trap = $_POST[TRAP] ?? '';
if (!is_string($trap) || trim($trap) !== '') {
    finish(200, true, 'ok');
}

$values = [];
foreach (FIELDS as $name => $spec) {
    list(, $max, $required, $multiline) = $spec;
    $v = posted($name, $multiline);
    if ($v === null || length($v) > $max || ($required && $v === '')) {
        finish(422, false, 'invalid');
    }
    $values[$name] = $v;
}
if (($values['telephone'] !== '' && preg_match('/^[+()\d\s.\-]{6,}$/', $values['telephone']) !== 1)
    || ($_POST['privacy'] ?? '') !== 'yes') {
    finish(422, false, 'invalid');
}
// Stricter than the form's own check (no accented letters, no ".." or a dot before the @): the form's script then
// marks the address field.
if (filter_var($values['email'], FILTER_VALIDATE_EMAIL) === false) {
    finish(422, false, 'invalid-email');
}
if (!function_exists('mail')) {
    error_log('enquiry.php: the mail() function is not available on this server');
    finish(500, false, 'not-sent');
}

$now = time();
$dir = count_dir();
$mine = $all = null;
if ($dir !== null) {
    foreach (@glob($dir . '/*.json') ?: [] as $old) {           // counts with nothing in the last hour go
        if ((int) @filemtime($old) < $now - RATE_WINDOW) {
            @unlink($old);
        }
    }
    $mine = $dir . '/' . hash('sha256', HOST . '|' . visitor()) . '.json';
    $all = $dir . '/all.json';
    if (!take($mine, RATE_LIMIT, $now)) {
        finish(429, false, 'too-many');
    }
    if (!take($all, RATE_TOTAL, $now)) {
        give_back($mine, $now);
        finish(429, false, 'too-many');
    }
}

// ---------------------------------------------------------------- the email

$lines = ['New enquiry from the Contact page of ' . HOST, ''];
foreach (FIELDS as $name => $spec) {
    if ($name !== 'message' && $values[$name] !== '') {
        $lines[] = $spec[0] . ': ' . $values[$name];
    }
}
$lines[] = 'Privacy acknowledgement: yes';
$lines[] = '';
$lines[] = 'Message:';
$lines[] = $values['message'];
$lines[] = '';
$lines[] = '-- ';
$lines[] = 'Reply to this email to answer ' . $values['name'] . '.';
$body = quoted_printable_encode(str_replace("\n", "\r\n", implode("\n", $lines)) . "\r\n");

$subject = encode_header('Website enquiry: ' . $values['subject']);
$headers = [
    'From' => '"' . SITE . ' website" <' . TO . '>',
    'Reply-To' => $values['email'],
    'MIME-Version' => '1.0',
    'Content-Type' => 'text/plain; charset=UTF-8',
    'Content-Transfer-Encoding' => 'quoted-printable',
];
// The envelope sender is the firm's own address, so a bounce comes back to it; a host that refuses to set it gets a
// second try that leaves it to the server.
$sent = mail(TO, $subject, $body, $headers, '-f' . TO) || mail(TO, $subject, $body, $headers);
if (!$sent) {
    if ($mine !== null && $all !== null) {
        give_back($mine, $now);
        give_back($all, $now);
    }
    error_log('enquiry.php: mail() did not accept the message');
    finish(500, false, 'not-sent');
}
finish(200, true, 'ok');
