<?php
declare(strict_types=1);
require_once __DIR__ . '/../includes/auth.php';

$method = $_SERVER['REQUEST_METHOD'];

if ($method === 'GET') {
    $user = require_api_login();
    if ($user['role'] === 'staff') {
        $stmt = db()->query(
            'SELECT id, public_id, user_id, staff_id, service_id, starts_at, ends_at, status, notes
             FROM appointments ORDER BY starts_at DESC'
        );
        $rows = $stmt->fetchAll();
    } else {
        $stmt = db()->prepare(
            'SELECT id, public_id, user_id, staff_id, service_id, starts_at, ends_at, status, notes
             FROM appointments WHERE user_id = ? ORDER BY starts_at DESC'
        );
        $stmt->execute([$user['id']]);
        $rows = $stmt->fetchAll();
    }
    json_response(['bookings' => $rows]);
}

if ($method === 'POST') {
    $user = require_api_login();
    $input = json_decode((string) file_get_contents('php://input'), true);
    if (!is_array($input)) {
        json_response(['error' => 'Invalid JSON body'], 400);
    }
    $serviceId = (int) ($input['service_id'] ?? 0);
    $staffId = (int) ($input['staff_id'] ?? 0);
    $startsAt = (string) ($input['starts_at'] ?? '');
    $notes = substr(trim((string) ($input['notes'] ?? '')), 0, 500);

    $serviceStmt = db()->prepare('SELECT id, duration_minutes FROM services WHERE id = ? AND active = 1');
    $serviceStmt->execute([$serviceId]);
    $service = $serviceStmt->fetch();
    $qualified = db()->prepare('SELECT 1 FROM staff_services WHERE staff_id = ? AND service_id = ?');
    $qualified->execute([$staffId, $serviceId]);
    $start = DateTimeImmutable::createFromFormat('Y-m-d\TH:i:s\Z', $startsAt, new DateTimeZone('UTC'));

    if (!$service || !$qualified->fetchColumn() || $start === false) {
        json_response(['error' => 'Invalid service, staff, or start time'], 400);
    }
    if ($start <= new DateTimeImmutable('now', new DateTimeZone('UTC'))) {
        json_response(['error' => 'Start time must be in the future'], 400);
    }

    $end = $start->modify('+' . (int) $service['duration_minutes'] . ' minutes');
    $startsIso = $start->format('Y-m-d\TH:i:s\Z');
    $endsIso = $end->format('Y-m-d\TH:i:s\Z');
    $conflict = db()->prepare(
        "SELECT COUNT(*) FROM appointments
         WHERE staff_id = ? AND status IN ('pending', 'confirmed')
           AND starts_at < ? AND ends_at > ?"
    );
    $conflict->execute([$staffId, $endsIso, $startsIso]);
    if ((int) $conflict->fetchColumn() > 0) {
        json_response(['error' => 'Time slot is not available'], 409);
    }

    $publicId = bin2hex(random_bytes(8));
    $stmt = db()->prepare(
        'INSERT INTO appointments (public_id, user_id, staff_id, service_id, starts_at, ends_at, status, notes)
         VALUES (?, ?, ?, ?, ?, ?, ?, ?)'
    );
    $stmt->execute([$publicId, $user['id'], $staffId, $serviceId, $startsIso, $endsIso, 'pending', $notes]);
    json_response(['booking' => [
        'id' => (int) db()->lastInsertId(),
        'public_id' => $publicId,
        'status' => 'pending',
        'starts_at' => $startsIso,
        'ends_at' => $endsIso,
    ]], 201);
}

if ($method === 'PATCH') {
    $user = require_api_login();
    $input = json_decode((string) file_get_contents('php://input'), true);
    if (!is_array($input)) {
        json_response(['error' => 'Invalid JSON body'], 400);
    }
    $appointmentId = (int) ($input['id'] ?? 0);
    $status = (string) ($input['status'] ?? '');
    $stmt = db()->prepare('SELECT * FROM appointments WHERE id = ?');
    $stmt->execute([$appointmentId]);
    $appointment = $stmt->fetch();
    if (!$appointment) {
        json_response(['error' => 'Booking not found'], 404);
    }

    if ($user['role'] === 'staff') {
        if (!in_array($status, ['confirmed', 'declined'], true) || $appointment['status'] !== 'pending') {
            json_response(['error' => 'Staff can only confirm or decline pending bookings'], 400);
        }
    } else {
        if ((int) $appointment['user_id'] !== (int) $user['id']) {
            json_response(['error' => 'Booking not found'], 404);
        }
        if ($status !== 'cancelled') {
            json_response(['error' => 'Customers can only cancel a booking'], 400);
        }
        $start = new DateTimeImmutable($appointment['starts_at']);
        if ($start->getTimestamp() - time() < 86400) {
            json_response(['error' => 'Bookings can only be cancelled more than 24 hours before start'], 400);
        }
        if (!in_array($appointment['status'], ['pending', 'confirmed'], true)) {
            json_response(['error' => 'Booking cannot be cancelled'], 400);
        }
    }

    $update = db()->prepare("UPDATE appointments SET status = ?, updated_at = datetime('now') WHERE id = ?");
    $update->execute([$status, $appointmentId]);
    json_response(['booking' => ['id' => $appointmentId, 'status' => $status]]);
}

json_response(['error' => 'Method not allowed'], 405);
