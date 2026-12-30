<?php
// Synthetic legacy CRM deals API (evaluation fixture only).
require __DIR__ . '/../lib/db.php';
header('Content-Type: application/json');
$pdo = crm_db();
$method = $_SERVER['REQUEST_METHOD'] ?? 'GET';
$stages = ['lead', 'qualified', 'proposal', 'won', 'lost'];
try {
    if ($method === 'GET') {
        $sql = 'SELECT d.id, d.title, d.stage, d.value_cents, d.contact_id, c.name AS contact_name
                FROM deals d JOIN contacts c ON c.id = d.contact_id ORDER BY d.id';
        echo json_encode(['deals' => $pdo->query($sql)->fetchAll(PDO::FETCH_ASSOC)]);
        exit;
    }
    if ($method === 'POST') {
        $input = json_decode(file_get_contents('php://input'), true) ?: [];
        $contactId = (int) ($input['contact_id'] ?? 0);
        $title = trim((string) ($input['title'] ?? ''));
        $stage = (string) ($input['stage'] ?? 'lead');
        if ($contactId <= 0 || $title === '' || !in_array($stage, $stages, true)) {
            http_response_code(422);
            echo json_encode(['error' => 'contact_id, title, and a valid stage are required']);
            exit;
        }
        $stmt = $pdo->prepare('INSERT INTO deals (contact_id, title, stage, value_cents) VALUES (?, ?, ?, ?)');
        $stmt->execute([$contactId, $title, $stage, (int) ($input['value_cents'] ?? 0)]);
        http_response_code(201);
        echo json_encode(['id' => (int) $pdo->lastInsertId()]);
        exit;
    }
    if ($method === 'PATCH') {
        $input = json_decode(file_get_contents('php://input'), true) ?: [];
        $id = (int) ($input['id'] ?? 0);
        $stage = (string) ($input['stage'] ?? '');
        if ($id <= 0 || !in_array($stage, $stages, true)) {
            http_response_code(422);
            echo json_encode(['error' => 'id and a valid stage are required']);
            exit;
        }
        $stmt = $pdo->prepare('UPDATE deals SET stage = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?');
        $stmt->execute([$stage, $id]);
        echo json_encode(['updated' => $stmt->rowCount()]);
        exit;
    }
    http_response_code(405);
    echo json_encode(['error' => 'method not allowed']);
} catch (Throwable $error) {
    http_response_code(500);
    echo json_encode(['error' => 'internal error']);
}
