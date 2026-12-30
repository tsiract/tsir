<?php
// Synthetic legacy CRM database helper (evaluation fixture only).
function crm_db(): PDO
{
    $path = getenv('CRM_DB_PATH') ?: (__DIR__ . '/../db/crm.sqlite');
    $pdo = new PDO('sqlite:' . $path);
    $pdo->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);
    return $pdo;
}
