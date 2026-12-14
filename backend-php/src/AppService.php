<?php

declare(strict_types=1);

namespace App;

/**
 * Core PHP application service handling user/session workflows,
 * audit record catalog management, and orchestration with the Python ML service.
 */
final class AppService
{
    private string $storageDir;
    private string $mlServiceUrl;

    public function __construct(?string $storageDir = null, ?string $mlServiceUrl = null)
    {
        $this->storageDir = $storageDir ?? sys_get_temp_dir() . '/devopslab_php_store';
        if (!is_dir($this->storageDir)) {
            mkdir($this->storageDir, 0775, true);
        }

        $envUrl = getenv('ML_SERVICE_URL');
        $defaultUrl = is_string($envUrl) && $envUrl !== '' ? $envUrl : 'http://ml-service:5000';
        $this->mlServiceUrl = rtrim($mlServiceUrl ?? $defaultUrl, '/');
    }

    /**
     * @return array<string, mixed>
     */
    public function health(): array
    {
        return [
            'status' => 'healthy',
            'service' => 'DevOpsLab PHP Orchestration Gateway',
            'phpVersion' => PHP_VERSION,
            'mlServiceUrl' => $this->mlServiceUrl,
        ];
    }

    /**
     * @param array<string, mixed> $payload
     * @return array{status: int, body: array<string, mixed>}
     */
    public function registerUser(array $payload): array
    {
        $username = trim((string) ($payload['username'] ?? ''));
        $password = (string) ($payload['password'] ?? '');

        if ($username === '' || strlen($password) < 4) {
            return [
                'status' => 400,
                'body' => ['error' => 'Username is required and password must be at least 4 characters.'],
            ];
        }

        $users = $this->readJsonFile('users.json');
        foreach ($users as $user) {
            if (($user['username'] ?? '') === $username) {
                return [
                    'status' => 409,
                    'body' => ['error' => 'Username already registered.'],
                ];
            }
        }

        $users[] = [
            'id' => count($users) + 1,
            'username' => $username,
            'passwordHash' => password_hash($password, PASSWORD_DEFAULT),
            'createdAt' => gmdate('c'),
        ];
        $this->writeJsonFile('users.json', $users);

        return [
            'status' => 201,
            'body' => [
                'message' => 'User registered successfully.',
                'username' => $username,
            ],
        ];
    }

    /**
     * @param array<string, mixed> $payload
     * @return array{status: int, body: array<string, mixed>}
     */
    public function loginUser(array $payload): array
    {
        $username = trim((string) ($payload['username'] ?? ''));
        $password = (string) ($payload['password'] ?? '');

        $users = $this->readJsonFile('users.json');
        foreach ($users as $user) {
            if (($user['username'] ?? '') === $username && password_verify($password, (string) ($user['passwordHash'] ?? ''))) {
                $token = bin2hex(random_bytes(16));
                return [
                    'status' => 200,
                    'body' => [
                        'message' => 'Login successful.',
                        'username' => $username,
                        'token' => $token,
                    ],
                ];
            }
        }

        return [
            'status' => 401,
            'body' => ['error' => 'Invalid username or password.'],
        ];
    }

    /**
     * @return array<int, array<string, mixed>>
     */
    public function listRecords(): array
    {
        $records = $this->readJsonFile('records.json');
        if ($records === []) {
            $records = $this->seedDefaultRecords();
            $this->writeJsonFile('records.json', $records);
        }
        return $records;
    }

    /**
     * @return array<string, mixed>|null
     */
    public function getRecord(int $id): ?array
    {
        foreach ($this->listRecords() as $record) {
            if ((int) ($record['id'] ?? 0) === $id) {
                return $record;
            }
        }
        return null;
    }

    /**
     * @param array<string, mixed> $payload
     * @return array{status: int, body: array<string, mixed>}
     */
    public function createRecord(array $payload): array
    {
        $title = trim((string) ($payload['title'] ?? ''));
        $language = trim((string) ($payload['language'] ?? 'python'));
        $verdict = trim((string) ($payload['verdict'] ?? 'PENDING'));
        $probability = (float) ($payload['probability'] ?? 0.0);

        if ($title === '') {
            return [
                'status' => 400,
                'body' => ['error' => 'Record title is required.'],
            ];
        }

        $records = $this->listRecords();
        $nextId = 1;
        foreach ($records as $r) {
            $nextId = max($nextId, ((int) ($r['id'] ?? 0)) + 1);
        }

        $newRecord = [
            'id' => $nextId,
            'title' => $title,
            'language' => $language,
            'source' => (string) ($payload['source'] ?? 'ai'),
            'verdict' => $verdict,
            'probability' => $probability,
            'createdAt' => gmdate('c'),
        ];
        $records[] = $newRecord;
        $this->writeJsonFile('records.json', $records);

        return [
            'status' => 201,
            'body' => $newRecord,
        ];
    }

    /**
     * Forward request to internal Python/Flask ML microservice over Docker network.
     *
     * @param array<string, mixed>|null $payload
     * @return array{status: int, body: mixed}
     */
    public function proxyToMl(string $method, string $path, ?array $payload = null): array
    {
        $url = $this->mlServiceUrl . $path;
        $ch = curl_init($url);
        if ($ch === false) {
            return ['status' => 500, 'body' => ['error' => 'Failed to initialize cURL client.']];
        }

        curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
        curl_setopt($ch, CURLOPT_TIMEOUT, 15);
        curl_setopt($ch, CURLOPT_CUSTOMREQUEST, $method);

        if ($method === 'POST') {
            $json = json_encode($payload ?? []);
            curl_setopt($ch, CURLOPT_POSTFIELDS, $json === false ? '{}' : $json);
            curl_setopt($ch, CURLOPT_HTTPHEADER, ['Content-Type: application/json']);
        }

        $raw = curl_exec($ch);
        $status = (int) curl_getinfo($ch, CURLINFO_HTTP_CODE);
        $err = curl_error($ch);
        curl_close($ch);

        if (!is_string($raw) || $status === 0) {
            return [
                'status' => 502,
                'body' => ['error' => 'ML microservice unreachable: ' . $err],
            ];
        }

        $decoded = json_decode($raw, true);
        if ($decoded === null && json_last_error() !== JSON_ERROR_NONE) {
            return [
                'status' => 502,
                'body' => ['error' => 'Invalid JSON received from ML microservice.'],
            ];
        }

        if ($path === '/api/analyze' && $status === 200 && is_array($decoded)) {
            $this->createRecord([
                'title' => sprintf('Analysis (%s / %s)', (string) ($decoded['language'] ?? 'python'), (string) ($decoded['source'] ?? 'ai')),
                'language' => (string) ($decoded['language'] ?? 'python'),
                'source' => (string) ($decoded['source'] ?? 'ai'),
                'verdict' => (string) ($decoded['verdict'] ?? 'UNKNOWN'),
                'probability' => (float) ($decoded['probability'] ?? 0.0),
            ]);
        }

        return ['status' => $status, 'body' => $decoded];
    }

    /**
     * @return array<int, array<string, mixed>>
     */
    private function seedDefaultRecords(): array
    {
        return [
            [
                'id' => 1,
                'title' => 'Seed Audit: SQL Injection (CWE-89)',
                'language' => 'python',
                'source' => 'ai',
                'verdict' => 'CRITICAL_VULNERABILITY',
                'probability' => 0.9965,
                'createdAt' => '2026-12-01T00:00:00Z',
            ],
            [
                'id' => 2,
                'title' => 'Seed Audit: Parameterized Query (Human)',
                'language' => 'python',
                'source' => 'human',
                'verdict' => 'BENIGN',
                'probability' => 0.0124,
                'createdAt' => '2026-12-01T00:05:00Z',
            ],
        ];
    }

    /**
     * @return array<int, array<string, mixed>>
     */
    private function readJsonFile(string $filename): array
    {
        $path = $this->storageDir . '/' . $filename;
        if (!file_exists($path)) {
            return [];
        }
        $content = file_get_contents($path);
        if (!is_string($content) || $content === '') {
            return [];
        }
        $data = json_decode($content, true);
        return is_array($data) ? $data : [];
    }

    /**
     * @param array<int, array<string, mixed>> $data
     */
    private function writeJsonFile(string $filename, array $data): void
    {
        $path = $this->storageDir . '/' . $filename;
        $json = json_encode($data, JSON_PRETTY_PRINT);
        if (is_string($json)) {
            file_put_contents($path, $json);
        }
    }
}
