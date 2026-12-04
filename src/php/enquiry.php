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
 * method, another website, too large, missing or invalid fields, too many enquiries); 500 if sending failed; 503 if
 * the enquiry counts cannot be kept (then nothing is sent). An enquiry kept back by the limit for all visitors also
 * gets {"ok": true}: it is sent with the next combined email. The form's script (assets/js/site.js) asks for JSON
 * and shows its "Thank you" only on {"ok": true}; a browser without JavaScript gets a short page instead. Opening the address itself leads to the Contact page.
 */
declare(strict_types=1);

const TO = '{{TO}}';
const SITE = '{{SITE}}';
const HOST = '{{HOST}}';
const PHONE = '{{PHONE}}';
const RATE_LIMIT = 5;        // enquiries sent from one visitor address (an IPv6 address counts by its /48 network) ...
const RATE_TOTAL = 20;       // ... and from all visitors together ...
const RATE_WINDOW = 3600;    // ... within this many seconds; past the limit for all visitors, enquiries are kept ...
const HOLD_EVERY = 1800;     // ... and sent together in one email at most this often (seconds) ...
const HOLD_FULL_EVERY = 300; // ... or this often while the queue is nine tenths full ...
const HOLD_MAX = 100;        // ... up to this many at a time ...
const HOLD_BYTES = 2000000;  // ... and this much text ...
const HOLD_PER_VISITOR = 2;  // ... and up to this many from one visitor address
const MAX_VISITORS = 2000;   // visitor addresses counted one by one per hour; beyond that the new ones share a count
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
 * The folder for counting enquiries, made on first use (mode 0700): beside the web root, in the hosting account's
 * own home folder, where it can be; else inside the web root (the .htaccess refuses it to visitors, and so does one
 * of its own). Both lie in the
 * account's own folders, so no other account on the server can make it first. Null when neither can be used: then
 * nothing is sent (the limits never switch off), and the error log says why.
 */
function count_dir(): ?string
{
    // A site in a folder of another site's web root (an addon domain in public_html/<domain>, at any depth) keeps the
    // folder in its own web root, where its own .htaccess refuses it, and not in the other site's.
    $parents = [dirname(__DIR__), __DIR__];
    for ($up = dirname(__DIR__); $up !== dirname($up); $up = dirname($up)) {
        if (in_array(strtolower(basename($up)), ['public_html', 'www', 'htdocs', 'html', 'httpdocs'], true)) {
            $parents = [__DIR__];
            break;
        }
    }
    foreach ($parents as $parent) {
        $dir = rtrim($parent, '/') . '/.blf-enquiry';
        if (!@is_dir($dir)) {
            @mkdir($dir, 0700);
        }
        if (@is_dir($dir) && !@is_link($dir) && !@is_file($dir . '/.htaccess')
            && @file_put_contents($dir . '/.htaccess', "Require all denied\n") !== false) {
            @chmod($dir . '/.htaccess', 0644);
        }
        clearstatcache();
        if (!@is_link($dir) && @is_dir($dir) && @is_writable($dir)) {
            return $dir;
        }
    }
    error_log('enquiry.php: no folder for counting enquiries beside or inside ' . __DIR__ . ', so nothing is sent');
    return null;
}

/** The visitor's address as counted: an IPv6 address by its /48 network, the most one customer usually holds. */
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
    return bin2hex(substr($bin, 0, 6)) . '::/48';
}

/**
 * Opens a JSON file under a lock and lets $change edit its decoded value (an array; [] for a new file), then saves
 * it (only if changed) by writing a new file and renaming it over the old one, so a failed write (a full disk, say)
 * leaves the old content whole. A file that another request removed or replaced while this one waited for the lock
 * is opened again, so no count is lost (each save sends every request waiting on the old file back to open it
 * again, hence the many tries). With $wait false, a file locked by another request is left alone (null).
 * $before_save runs with the new value just before it is saved, under the lock: another request sees the new file
 * only once it is renamed into place, so what $before_save writes never lags behind a later save. Returns
 * ['ok' => what $change returns], or null when the file cannot be opened, locked or saved.
 */
function with_file(string $file, callable $change, bool $wait = true, ?callable $before_save = null): ?array
{
    for ($try = 0; $try < 50; $try++) {
        $fh = @fopen($file, 'c+');
        if ($fh === false) {
            return null;
        }
        @chmod($file, 0600);                                     // for this account only (they hold enquiries)
        if (!flock($fh, $wait ? LOCK_EX : LOCK_EX | LOCK_NB)) {
            fclose($fh);
            return null;
        }
        clearstatcache(true, $file);
        $open = fstat($fh);
        $there = @stat($file);
        if (!is_array($open) || !is_array($there) || $open['ino'] !== $there['ino'] || $open['dev'] !== $there['dev']) {
            flock($fh, LOCK_UN);                                 // removed or replaced meanwhile: open it again
            fclose($fh);
            continue;
        }
        $raw = (string) stream_get_contents($fh);
        $data = json_decode($raw, true);
        $data = is_array($data) ? $data : [];
        $result = $change($data);
        if ($before_save !== null) {
            $before_save($data);
        }
        $json = (string) json_encode($data, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
        $saved = $json === $raw || replace_file($file, $json);
        flock($fh, LOCK_UN);
        fclose($fh);
        return $saved ? ['ok' => $result] : null;
    }
    return null;
}

/**
 * Writes $file anew (mode 0600) through a temporary file renamed over it; false, with $file unchanged, on failure.
 * The temporary file has a name of its own, so one left behind by a request that stopped halfway (which clean_up
 * removes) is never reused.
 */
function replace_file(string $file, string $content): bool
{
    $tmp = $file . '.' . getmypid() . '-' . bin2hex(pack('N', mt_rand())) . '.new';
    $fh = @fopen($tmp, 'w');
    if ($fh === false) {
        return false;
    }
    @chmod($tmp, 0600);
    $ok = fwrite($fh, $content) === strlen($content) && fflush($fh);
    fclose($fh);
    if ($ok && @rename($tmp, $file)) {
        return true;
    }
    @unlink($tmp);
    return false;
}

/**
 * Takes one of the $max places of a count (a list of enquiry times; those older than RATE_WINDOW drop out) for this
 * enquiry. True when taken, false when all are taken, null when the count cannot be kept.
 */
function take(string $file, int $max, int $now): ?bool
{
    $r = with_file($file, function (array &$times) use ($max, $now): bool {
        $times = array_values(array_filter($times, function ($t) use ($now): bool {
            return is_int($t) && $t > $now - RATE_WINDOW;
        }));
        if (count($times) >= $max) {
            return false;
        }
        $times[] = $now;
        return true;
    });
    return $r === null ? null : (bool) $r['ok'];
}

/** Gives back the place this enquiry took (it was not sent). */
function give_back(string $file, int $now): void
{
    with_file($file, function (array &$times) use ($now): void {
        $i = array_search($now, $times, true);
        if ($i !== false) {
            array_splice($times, (int) $i, 1);
        }
    });
}

/**
 * Removes the visitors' counts with nothing in the last hour, each under its own lock, and temporary files that a
 * request left behind when it stopped halfway.
 */
function clean_up(string $dir, int $now): void
{
    foreach (@glob($dir . '/v-*.json') ?: [] as $old) {
        if ((int) @filemtime($old) >= $now - RATE_WINDOW) {
            continue;
        }
        $fh = @fopen($old, 'r');
        if ($fh === false) {
            continue;
        }
        if (flock($fh, LOCK_EX | LOCK_NB)) {                     // a count in use right now is left alone
            // A save renames a new file into place, so the name must still be this (locked, old) file: else it is
            // a count just saved by another request, which stays.
            clearstatcache(true, $old);
            $open = fstat($fh);
            $there = @stat($old);
            if (is_array($open) && is_array($there) && $open['ino'] === $there['ino']
                && $open['dev'] === $there['dev'] && $open['mtime'] < $now - RATE_WINDOW) {
                @unlink($old);
            }
            flock($fh, LOCK_UN);
        }
        fclose($fh);
    }
    foreach (@glob($dir . '/*.new') ?: [] as $tmp) {
        $made = @filemtime($tmp);                                // false once renamed into place meanwhile
        if ($made !== false && $made < $now - RATE_WINDOW) {
            @unlink($tmp);
        }
    }
}

/** Emails $body to TO; true once the mail system has accepted it. */
function send(string $subject, string $body, ?string $reply_to): bool
{
    $body = quoted_printable_encode(str_replace("\n", "\r\n", $body) . "\r\n");
    $subject = encode_header($subject);
    $headers = [
        'From' => '"' . SITE . ' website" <' . TO . '>',
        'MIME-Version' => '1.0',
        'Content-Type' => 'text/plain; charset=UTF-8',
        'Content-Transfer-Encoding' => 'quoted-printable',
    ];
    if ($reply_to !== null) {
        $headers['Reply-To'] = $reply_to;
    }
    // The envelope sender is the firm's own address, so a bounce comes back to it; a host that refuses to set it
    // gets a second try that leaves it to the server.
    return mail(TO, $subject, $body, $headers, '-f' . TO) || mail(TO, $subject, $body, $headers);
}

/** The size of kept enquiries as they are written: the bytes (UTF-8) of each address and text. */
function held_bytes(array $items): int
{
    $n = 0;
    foreach ($items as $item) {
        $n += strlen((string) ($item['email'] ?? '')) + strlen((string) ($item['text'] ?? ''));
    }
    return $n;
}

/** When the kept enquiries were last tried to be sent (the small file "sending"; 0 for never). */
function last_try(string $dir): int
{
    return (int) @file_get_contents($dir . '/sending');
}

/**
 * Sends the kept enquiries (and notes the ones dropped) in one email; on success the queue is emptied. Each try is
 * first noted in the small file "sending", outside the queue's own file: if the queue cannot be saved afterwards (a
 * full disk, say), the same email is not sent again before HOLD_FULL_EVERY has passed. No note, no email.
 */
function send_held(array &$held, int $now, string $dir): void
{
    if (@file_put_contents($dir . '/sending', (string) $now) === false) {
        error_log('enquiry.php: cannot write ' . $dir . '/sending, so the kept enquiries are not sent yet');
        return;
    }
    @chmod($dir . '/sending', 0600);
    $n = count($held['items']);
    $parts = ['The hourly limit of the Contact page was reached, so the enquiries below (' . $n . ') were kept and'
        . ' are sent together. Each one names the address to answer.', ''];
    foreach ($held['items'] as $i => $item) {
        $parts[] = '==================== Enquiry ' . ($i + 1) . ' of ' . $n . ', received '
            . gmdate('j M Y, H:i', (int) ($item['at'] ?? 0)) . ' UTC';
        $parts[] = 'Answer to: ' . (string) ($item['email'] ?? '');
        // Each line of the enquiry is indented, so no text in it can pass for the next "Answer to:" line.
        $parts[] = '    ' . str_replace("\n", "\n    ", (string) ($item['text'] ?? ''));
        $parts[] = '';
    }
    if ($held['dropped'] !== []) {
        $parts[] = '==================== Not kept, for lack of room (the queue was full): enquiries from';
        foreach ($held['dropped'] as $d) {
            $parts[] = '    ' . (string) ($d['email'] ?? '') . ', received ' . gmdate('j M Y, H:i', (int) ($d['at'] ?? 0))
                . ' UTC';
        }
    }
    if (send('Website enquiries kept back by the hourly limit (' . $n . ')', implode("\n", $parts), null)) {
        $held['items'] = [];
        $held['dropped'] = [];
        $held['last'] = $now;
    } else {                                                     // tried again HOLD_FULL_EVERY later
        error_log('enquiry.php: mail() did not accept the email with the kept enquiries');
    }
}

/**
 * Enquiries that arrive while the hourly limit for all visitors is reached are not refused but kept (held.json: at
 * most HOLD_MAX enquiries and HOLD_BYTES of text, at most HOLD_PER_VISITOR from one visitor address), and sent
 * together in one email at most every HOLD_EVERY seconds, or every HOLD_FULL_EVERY seconds while the queue is nine
 * tenths full, so the number of emails per hour stays small. When the queue is full, a new enquiry takes the place
 * of the newest one from the visitor address with the most kept, as long as that address has more than one;
 * otherwise, over the byte limit, of the largest one kept, and over the count limit only (or when it is the largest
 * itself) it is refused. The address of an enquiry dropped this way is named in the next combined email. $add is
 * an enquiry to keep (with its visitor key under 'who'), or null. Returns false when it could not be kept. The time
 * the next combined email is due (0 when nothing is kept) goes into the small file "due", so the Contact page's
 * request (send_if_due) need not open the queue; $wait false leaves a queue in use by another request alone. Two
 * tries to send are always at least HOLD_FULL_EVERY apart (send_held).
 */
function hold_and_flush(string $dir, ?array $add, int $now, bool $wait = true): bool
{
    $r = with_file($dir . '/held.json', function (array &$held) use ($dir, $add, $now): bool {
        $held += ['last' => 0, 'items' => [], 'dropped' => []];
        unset($held['tried']);                                // kept here by an earlier version; now in "sending"
        $held['items'] = is_array($held['items']) ? array_values($held['items']) : [];
        $held['dropped'] = is_array($held['dropped']) ? array_slice(array_values($held['dropped']), -HOLD_MAX) : [];
        // Nearly full (nine tenths of either limit) counts as full, so a queue kept just under a limit still goes out
        // every HOLD_FULL_EVERY seconds.
        $full = function () use (&$held): bool {
            return count($held['items']) * 10 >= HOLD_MAX * 9 || held_bytes($held['items']) * 10 >= HOLD_BYTES * 9;
        };
        $due = function () use (&$held, $now, $full, $dir): bool {
            $wait = $full() ? HOLD_FULL_EVERY : HOLD_EVERY;
            return $held['items'] !== [] && $now - (int) $held['last'] >= $wait
                && $now - last_try($dir) >= HOLD_FULL_EVERY;
        };
        if ($due()) {
            send_held($held, $now, $dir);
        }
        $kept = true;
        if ($add !== null) {
            $per = [];                                        // kept enquiries per visitor key
            foreach ($held['items'] as $item) {
                $k = (string) ($item['who'] ?? '');
                $per[$k] = ($per[$k] ?? 0) + 1;
            }
            $who = (string) ($add['who'] ?? '');
            if (($per[$who] ?? 0) >= HOLD_PER_VISITOR) {
                $kept = false;
            } else {
                $held['items'][] = $add;
                $per[$who] = ($per[$who] ?? 0) + 1;
                $over = function () use (&$held): bool {
                    return count($held['items']) > HOLD_MAX || held_bytes($held['items']) > HOLD_BYTES;
                };
                $new_in = true;                               // the new enquiry is still the last item
                while ($over()) {
                    // Over a limit: drop the newest older enquiry of the address with the most kept. When every
                    // address has one: over the byte limit, drop the largest enquiry (the new one is refused if it
                    // is the largest); over the count limit only, refuse the new one.
                    arsort($per);
                    $top = (string) key($per);
                    $last = $new_in ? count($held['items']) - 1 : -1;
                    $i = -1;
                    if ($per[$top] > 1) {
                        for ($j = count($held['items']) - ($new_in ? 2 : 1); $j >= 0 && $i < 0; $j--) {
                            if ((string) ($held['items'][$j]['who'] ?? '') === $top) {
                                $i = $j;
                            }
                        }
                    } elseif (held_bytes($held['items']) <= HOLD_BYTES && $new_in) {
                        $i = $last;
                    } else {
                        $size = -1;
                        foreach ($held['items'] as $j => $item) {
                            $b = held_bytes([$item]);
                            if ($b > $size || ($b === $size && $j === $last)) {
                                $size = $b;
                                $i = $j;
                            }
                        }
                    }
                    $gone = array_splice($held['items'], $i, 1)[0];
                    $per[(string) ($gone['who'] ?? '')]--;
                    if ($i === $last) {
                        $kept = false;                        // the new enquiry itself
                        $new_in = false;
                    } else {
                        $held['dropped'][] = ['at' => (int) ($gone['at'] ?? 0),
                            'email' => (string) ($gone['email'] ?? '')];
                    }
                }
            }
        }
        if ($due()) {                                         // the first enquiry after a quiet spell goes out at once
            send_held($held, $now, $dir);
        }
        return $kept;
    }, $wait, function (array $held) use ($dir): void {
        // Just before the queue is saved, under its lock: when the next combined email is due (the soonest time the
        // checks above allow), or 0 when nothing is kept.
        $next = 0;
        if ($held['items'] !== []) {
            $wait = count($held['items']) * 10 >= HOLD_MAX * 9 || held_bytes($held['items']) * 10 >= HOLD_BYTES * 9
                ? HOLD_FULL_EVERY : HOLD_EVERY;
            $next = max((int) $held['last'] + $wait, last_try($dir) + HOLD_FULL_EVERY, 1);
        }
        if (@file_put_contents($dir . '/due', (string) $next) === false) {
            @unlink($dir . '/due');                           // a missing file counts as due
            error_log('enquiry.php: cannot write ' . $dir . '/due');
        }
        @chmod($dir . '/due', 0600);
    });
    return $r !== null && $r['ok'];
}

/**
 * For the Contact page's request: sends the kept enquiries if they are due, reading only the small file "due"
 * otherwise, so a flood of such requests costs little and never waits for the queue.
 */
function send_if_due(string $dir, int $now): void
{
    if ($now - last_try($dir) < HOLD_FULL_EVERY) {
        return;                                                  // tried a moment ago
    }
    $due = @file_get_contents($dir . '/due');
    // A missing file (before the first enquiry is kept, or after a failed write) counts as due; an empty one (read
    // while it was being written) does not.
    if ($due === false ? @is_file($dir . '/held.json') : ((int) $due > 0 && $now >= (int) $due)) {
        hold_and_flush($dir, null, $now, false);
    }
}

// ---------------------------------------------------------------- the request

$method = (string) ($_SERVER['REQUEST_METHOD'] ?? '');
if ($method === 'GET' || $method === 'HEAD') {
    // The Contact page asks for this address (HEAD) each time it is opened, so kept enquiries go out once due even
    // when no new enquiry comes in.
    $dir = count_dir();
    if ($dir !== null) {
        send_if_due($dir, time());
    }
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


// ---------------------------------------------------------------- the email

$lines = [];
foreach (FIELDS as $name => $spec) {
    if ($name !== 'message' && $values[$name] !== '') {
        $lines[] = $spec[0] . ': ' . $values[$name];
    }
}
$lines[] = 'Privacy acknowledgement: yes';
$lines[] = '';
$lines[] = 'Message:';
$lines[] = $values['message'];
$text = implode("\n", $lines);

// ---------------------------------------------------------------- the limits, then sending

$now = time();
$dir = count_dir();
if ($dir === null) {
    finish(503, false, 'not-sent');
}
clean_up($dir, $now);
$overflow = $dir . '/v-overflow.json';
$mine = $dir . '/v-' . hash('sha256', HOST . '|' . visitor()) . '.json';
if (!@is_file($mine) && count(@glob($dir . '/v-*.json') ?: []) >= MAX_VISITORS) {
    $mine = $overflow;                         // very many addresses this hour: the new ones share one count
}
$took = take($mine, $mine === $overflow ? RATE_TOTAL : RATE_LIMIT, $now);
if ($took === null) {
    error_log('enquiry.php: the counts in ' . $dir . ' cannot be kept, so nothing is sent');
    finish(503, false, 'not-sent');
}
if (!$took) {
    finish(429, false, 'too-many');
}
$all = $dir . '/all.json';
$room = take($all, RATE_TOTAL, $now);
if ($room === null) {
    give_back($mine, $now);
    error_log('enquiry.php: the counts in ' . $dir . ' cannot be kept, so nothing is sent');
    finish(503, false, 'not-sent');
}
if (!$room) {
    // The limit for all visitors is reached: keep the enquiry for the next combined email instead of refusing it.
    $kept = ['at' => $now, 'who' => basename($mine), 'email' => $values['email'], 'text' => $text];
    if (!hold_and_flush($dir, $kept, $now)) {
        finish(429, false, 'too-many');                // the visitor's place stays used, so refusals cost them too
    }
    finish(200, true, 'ok');
}
hold_and_flush($dir, null, $now);                // sends what was kept earlier, once it is due

$body = 'New enquiry from the Contact page of ' . HOST . "\n\n" . $text . "\n\n-- \n"
    . 'Reply to this email to answer ' . $values['name'] . '.';
if (!send('Website enquiry: ' . $values['subject'], $body, $values['email'])) {
    give_back($mine, $now);
    give_back($all, $now);
    error_log('enquiry.php: mail() did not accept the message');
    finish(500, false, 'not-sent');
}
finish(200, true, 'ok');
