<?php

declare(strict_types=1);

require_once __DIR__ . '/../vendor/autoload.php';

use App\AppService;

header('Content-Type: application/json');
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: GET, POST, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type, Authorization');

if (($_SERVER['REQUEST_METHOD'] ?? 'GET') === 'OPTIONS') {
    http_response_code(204);
    exit;
}

$service = new AppService();
$method = $_SERVER['REQUEST_METHOD'] ?? 'GET';
$uri = parse_url($_SERVER['REQUEST_URI'] ?? '/', PHP_URL_PATH);
$path = is_string($uri) ? $uri : '/';

$rawBody = file_get_contents('php://input');
$payload = is_string($rawBody) && $rawBody !== '' ? json_decode($rawBody, true) : [];
if (!is_array($payload)) {
    $payload = [];
}

$respond = static function (int $status, mixed $body): void {
    http_response_code($status);
    echo json_encode($body);
    exit;
};

if ($method === 'GET' && ($path === '/' || $path === '/api/health')) {
    $respond(200, $service->health());
}

if ($method === 'POST' && $path === '/api/auth/register') {
    $res = $service->registerUser($payload);
    $respond($res['status'], $res['body']);
}

if ($method === 'POST' && $path === '/api/auth/login') {
    $res = $service->loginUser($payload);
    $respond($res['status'], $res['body']);
}

if ($method === 'GET' && $path === '/api/records') {
    $respond(200, $service->listRecords());
}

if ($method === 'GET' && preg_match('#^/api/records/(\d+)$#', $path, $matches) === 1) {
    $record = $service->getRecord((int) $matches[1]);
    if ($record === null) {
        $respond(404, ['error' => 'Record not found.']);
    }
    $respond(200, $record);
}

if ($method === 'POST' && $path === '/api/records') {
    $res = $service->createRecord($payload);
    $respond($res['status'], $res['body']);
}

if ($method === 'GET' && $path === '/api/samples') {
    $res = $service->proxyToMl('GET', '/api/samples');
    $respond($res['status'], $res['body']);
}

if ($method === 'GET' && $path === '/api/benchmark') {
    $res = $service->proxyToMl('GET', '/api/benchmark');
    $respond($res['status'], $res['body']);
}

if ($method === 'POST' && $path === '/api/analyze') {
    if (trim((string) ($payload['code'] ?? '')) === '') {
        $respond(400, ['error' => 'Code snippet is required']);
    }
    $res = $service->proxyToMl('POST', '/api/analyze', $payload);
    $respond($res['status'], $res['body']);
}

$respond(404, ['error' => 'Endpoint not found', 'path' => $path]);
