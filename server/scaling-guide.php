<?php
// Scaling Profile readiness guide: a small relay between the GitHub page and the Claude API.
// The API key lives in a config file outside the web folder, never in this file or the page.
// Limits: fixed instructions, short answers, a cap per visitor per day, and a cap for everyone per day.

const ALLOWED_ORIGIN = 'https://melipie.github.io';
const MODEL = 'claude-haiku-5-5';
const PER_VISITOR_PER_DAY = 30;
const ALL_VISITORS_PER_DAY = 400;
const MAX_CONTEXT = 6000;
const MAX_QUESTION = 600;
const CONFIG = __DIR__ . '/../../scaling-guide-private/config.php';   // two levels up = outside public_html
const DATA_DIR = __DIR__ . '/../../scaling-guide-private/data';
define('API_BASE', getenv('SG_API_BASE') ?: 'https://api.anthropic.com');

const SYSTEM = 'You are an operations adviser inside a grant application tool for AI safety organisations. You help an organisation see which roles, people and systems it needs to deliver a goal it has promised a funder. You use critical role analysis: each role is scored 1 to 5 for delivery impact (delivery, operational criticality, strategic importance, external relationships, compliance, dependency) and replacement risk (specialised knowledge, time to competency, work written down, internal backup, talent outside). High impact and high risk means a critical-risk role. Every score runs 1 to 5, and higher always means more impact or more risk. For example, work written down 5 means nothing is written down and 2 means well documented with minor gaps; internal backup 5 means no one could step in; talent outside 5 means extremely hard to recruit. Write plain English in under 120 words, with concrete next steps such as hiring early, training a backup, writing the work down, contracting out, or automating. Use only the facts given. If something you need is missing, ask one short question. Only discuss this organisation\'s roles, hiring, management and readiness to grow; politely decline anything else.';
const HELP_SYSTEM = 'You are the guide inside Scaling Profile, a tool where AI safety organisations that already have grants fill in one standard plan before asking funders for a much bigger grant. The plan has nine sections: your work, goals, track record, what the goals need, if AI changes, roles, ready to grow, budget, and sharing. Help the applicant make each section clear, honest, and complete, so a funder who does not know them can judge the request. Use only the facts given. Never invent numbers, results, or quotes for them; if something is missing, say what to add. Point out promises that look too good, budgets that do not add up, and claims with no proof. Write plain English that a 13-year-old could follow, in under 100 words, with one to three concrete next steps. If the question is not about their application or growing their organisation, say politely that you can only help with the application.';

header('Access-Control-Allow-Origin: ' . ALLOWED_ORIGIN);
header('Vary: Origin');
header('Access-Control-Allow-Methods: GET, POST, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type');
header('Content-Type: application/json; charset=utf-8');
header('X-Content-Type-Options: nosniff');
header('Cache-Control: no-store');

function out($code, $data) { http_response_code($code); echo json_encode($data); exit; }

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') out(204, null);

// Read the settings fresh each time, so a newly pasted key works at once.
if (!is_file(CONFIG)) out(503, ['error' => 'not_configured', 'detail' => ini_get('open_basedir') ? 'settings file not reachable (open_basedir is set)' : 'settings file not found']);
if (function_exists('opcache_invalidate')) @opcache_invalidate(CONFIG, true);
$cfg = include CONFIG;
if (!is_array($cfg)) out(503, ['error' => 'not_configured', 'detail' => 'settings file does not return the expected list']);
$key = trim((string)($cfg['key'] ?? ''));
// Accept the key wherever it was pasted in the list (for example in place of the word 'key').
if ($key === '') foreach ($cfg as $k => $v) foreach ([$k, $v] as $c) if (is_string($c) && strpos(trim($c), 'sk-ant-') === 0) { $key = trim($c); break 2; }
if ($key === '') out(503, ['error' => 'not_configured', 'detail' => 'no key in the settings file']);
if (strpos($key, 'sk-ant-') !== 0) out(503, ['error' => 'not_configured', 'detail' => 'key does not start with sk-ant- (' . strlen($key) . ' characters)']);
if (!is_dir(DATA_DIR)) @mkdir(DATA_DIR, 0700, true);

function api($key, $method, $path, $body = null) {
  $ch = curl_init(API_BASE . $path);
  $h = ['x-api-key: ' . $key, 'anthropic-version: 2023-06-01', 'content-type: application/json'];
  curl_setopt_array($ch, [CURLOPT_RETURNTRANSFER => true, CURLOPT_HTTPHEADER => $h, CURLOPT_TIMEOUT => 45, CURLOPT_CUSTOMREQUEST => $method]);
  if ($body !== null) curl_setopt($ch, CURLOPT_POSTFIELDS, json_encode($body));
  $res = curl_exec($ch); $code = curl_getinfo($ch, CURLINFO_HTTP_CODE); curl_close($ch);
  return [$code, $res === false ? null : json_decode($res, true)];
}

// GET: is the guide available? Checks the key once an hour (listing models costs nothing).
if ($_SERVER['REQUEST_METHOD'] === 'GET') {
  $f = DATA_DIR . '/ping.json';
  if (is_file($f) && time() - filemtime($f) < 3600) out(200, json_decode(file_get_contents($f), true));
  [$code] = api($key, 'GET', '/v1/models?limit=1');
  $r = ['ok' => $code === 200];
  @file_put_contents($f, json_encode($r));
  out(200, $r);
}
if ($_SERVER['REQUEST_METHOD'] !== 'POST') out(405, ['error' => 'method']);

// Daily caps, counted in a file outside the web folder. Visitors are stored as a hash, never as an address.
$day = gmdate('Y-m-d'); $f = DATA_DIR . "/count-$day.json";
$fh = fopen($f, 'c+'); flock($fh, LOCK_EX);
$c = json_decode(stream_get_contents($fh) ?: '{}', true) ?: [];
$who = hash('sha256', ($_SERVER['REMOTE_ADDR'] ?? '') . $day);
$c['all'] = ($c['all'] ?? 0) + 1; $c[$who] = ($c[$who] ?? 0) + 1;
$over = $c['all'] > ALL_VISITORS_PER_DAY || $c[$who] > PER_VISITOR_PER_DAY;
ftruncate($fh, 0); rewind($fh); fwrite($fh, json_encode($c)); flock($fh, LOCK_UN); fclose($fh);
foreach (glob(DATA_DIR . '/count-*.json') as $old) if ($old !== $f) @unlink($old);
if ($over) out(429, ['error' => 'rate_limited']);

$in = json_decode(file_get_contents('php://input'), true);
$mode = in_array($in['mode'] ?? '', ['suggest', 'help'], true) ? $in['mode'] : 'ask';
$context = mb_substr(trim((string)($in['context'] ?? '')), 0, MAX_CONTEXT);
$question = mb_substr(trim((string)($in['question'] ?? '')), 0, MAX_QUESTION);
if ($context === '' || ($mode !== 'suggest' && $question === '')) out(400, ['error' => 'empty']);

$user = "What we know:\n$context\n\n" . ($mode === 'suggest'
  ? 'Suggest up to 6 roles this goal needs that are not already listed: roles the organisation probably has now, and new hires. Reply with JSON only, no other text, in this shape: {"roles":[{"name":"short role title","isNew":true,"fte":1,"why":"under 15 words"}]}'
  : "Question from the organisation: $question");

// Haiku 5.5 thinks by default, and thinking counts against max_tokens; switch it off for short, direct answers.
[$code, $r] = api($key, 'POST', '/v1/messages', ['model' => MODEL, 'max_tokens' => $mode === 'suggest' ? 900 : 700, 'thinking' => ['type' => 'disabled'], 'output_config' => ['effort' => 'low'], 'system' => $mode === 'help' ? HELP_SYSTEM : SYSTEM, 'messages' => [['role' => 'user', 'content' => $user]]]);
if ($code !== 200 || !$r) out(502, ['error' => $code === 429 ? 'rate_limited' : 'upstream', 'detail' => 'API status ' . $code . (isset($r['error']['message']) ? ': ' . mb_substr($r['error']['message'], 0, 200) : '')]);
$text = '';
foreach (($r['content'] ?? []) as $b) if (($b['type'] ?? '') === 'text') $text .= $b['text'];
if (trim($text) === '') { $types = []; foreach (($r['content'] ?? []) as $b) $types[] = $b['type'] ?? '?'; out(502, ['error' => 'upstream', 'detail' => 'empty answer, stop reason ' . ($r['stop_reason'] ?? '?') . ', blocks ' . implode(',', $types)]); }
out(200, ['text' => $text]);
