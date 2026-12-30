<?php
// Synthetic legacy CRM contacts API (evaluation fixture only).
require __DIR__ . '/../lib/db.php';
header('Content-Type: application/json');
$pdo = crm_db();
$method = $_SERVER['REQUEST_METHOD'] ?? 'GET';
try {
    if ($method === 'GET') {
        $q = isset($_GET['q']) ? trim((string) $_GET['q']) : '';
        if ($q !== '') {
            $stmt = $pdo->prepare('SELECT id, name, email, company FROM contacts WHERE name LIKE ? OR company LIKE ? ORDER BY id');
            $like = '%' . $q . '%';
            $stmt->execute([$like, $like]);
        } else {
            $stmt = $pdo->query('SELECT id, name, email, company FROM contacts ORDER BY id');
        }
        echo json_encode(['contacts' => $stmt->fetchAll(PDO::FETCH_ASSOC)]);
        exit;
    }
    if ($method === 'POST') {
        $input = json_decode(file_get_contents('php://input'), true) ?: [];
        $name = trim((string) ($input['name'] ?? ''));
        $email = trim((string) ($input['email'] ?? ''));
        $company = trim((string) ($input['company'] ?? ''));
        if ($name === '' || $email === '') {
            http_response_code(422);
            echo json_encode(['error' => 'name and email are required']);
            exit;
        }
        $stmt = $pdo->prepare('INSERT INTO contacts (name, email, company) VALUES (?, ?, ?)');
        $stmt->execute([$name, $email, $company]);
        http_response_code(201);
        echo json_encode(['id' => (int) $pdo->lastInsertId()]);
        exit;
    }
    http_response_code(405);
    echo json_encode(['error' => 'method not allowed']);
} catch (Throwable $error) {
    http_response_code(500);
    echo json_encode(['error' => 'internal error']);
}
