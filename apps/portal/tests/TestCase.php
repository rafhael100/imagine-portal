<?php

namespace Tests;

use Illuminate\Database\DatabaseManager;
use Illuminate\Foundation\Testing\TestCase as BaseTestCase;

abstract class TestCase extends BaseTestCase
{
    /** Reject database access while allowing cleanup of an empty manager. */
    protected function forbidDatabaseConnections(): void
    {
        $database = $this->createPartialMock(DatabaseManager::class, ['connection']);
        $database->expects($this->never())->method('connection');
        $this->app->instance('db', $database);
    }
}
