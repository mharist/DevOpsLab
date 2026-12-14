<?php

declare(strict_types=1);

namespace Tests;

use App\AppService;
use PHPUnit\Framework\TestCase;

final class AppServiceTest extends TestCase
{
    private string $tempDir;
    private AppService $service;

    protected function setUp(): void
    {
        $this->tempDir = sys_get_temp_dir() . '/devopslab_test_' . uniqid('', true);
        $this->service = new AppService($this->tempDir, 'http://ml-service:5000');
    }

    protected function tearDown(): void
    {
        if (is_dir($this->tempDir)) {
            foreach (glob($this->tempDir . '/*') ?: [] as $file) {
                if (is_file($file)) {
                    unlink($file);
                }
            }
            rmdir($this->tempDir);
        }
    }

    public function testHealthReturnsExpectedStructure(): void
    {
        $health = $this->service->health();
        $this->assertSame('healthy', $health['status']);
        $this->assertArrayHasKey('phpVersion', $health);
        $this->assertSame('http://ml-service:5000', $health['mlServiceUrl']);
    }

    public function testUserRegistrationAndLoginFlow(): void
    {
        $reg = $this->service->registerUser(['username' => 'haris', 'password' => 'pass1234']);
        $this->assertSame(201, $reg['status']);

        $dup = $this->service->registerUser(['username' => 'haris', 'password' => 'pass1234']);
        $this->assertSame(409, $dup['status']);

        $login = $this->service->loginUser(['username' => 'haris', 'password' => 'pass1234']);
        $this->assertSame(200, $login['status']);
        $this->assertArrayHasKey('token', $login['body']);

        $badLogin = $this->service->loginUser(['username' => 'haris', 'password' => 'wrong']);
        $this->assertSame(401, $badLogin['status']);
    }

    public function testRecordCatalogCrud(): void
    {
        $initial = $this->service->listRecords();
        $this->assertCount(2, $initial);

        $created = $this->service->createRecord([
            'title' => 'Unit Test Audit',
            'language' => 'python',
            'verdict' => 'BENIGN',
            'probability' => 0.05,
        ]);
        $this->assertSame(201, $created['status']);
        $id = (int) $created['body']['id'];

        $fetched = $this->service->getRecord($id);
        $this->assertNotNull($fetched);
        $this->assertSame('Unit Test Audit', $fetched['title']);
    }
}
