<?php
declare(strict_types=1);
require_once __DIR__ . '/../includes/auth.php';

if ($_SERVER['REQUEST_METHOD'] !== 'GET') {
    json_response(['error' => 'Method not allowed'], 405);
}

$serviceId = (int) ($_GET['service_id'] ?? 0);
$staffId = (int) ($_GET['staff_id'] ?? 0);
$date = (string) ($_GET['date'] ?? '');

$serviceStmt = db()->prepare('SELECT id, duration_minutes FROM services WHERE id = ? AND active = 1');
$serviceStmt->execute([$serviceId]);
$service = $serviceStmt->fetch();
$qualified = db()->prepare('SELECT 1 FROM staff_services WHERE staff_id = ? AND service_id = ?');
$qualified->execute([$staffId, $serviceId]);

if (!$service || !$qualified->fetchColumn() || !preg_match('/^\d{4}-\d{2}-\d{2}$/', $date)) {
    json_response(['error' => 'Invalid service, staff, or date'], 400);
}

$duration = (int) $service['duration_minutes'];
$tz = new DateTimeZone('UTC');
$dayStart = DateTimeImmutable::createFromFormat('Y-m-d H:i:s', $date . ' 09:00:00', $tz);
$dayEnd = DateTimeImmutable::createFromFormat('Y-m-d H:i:s', $date . ' 17:00:00', $tz);
if ($dayStart === false || $dayEnd === false) {
    json_response(['error' => 'Invalid date'], 400);
}

$stmt = db()->prepare(
    "SELECT starts_at, ends_at FROM appointments
     WHERE staff_id = ? AND status IN ('pending', 'confirmed')
       AND starts_at < ? AND ends_at > ?
     ORDER BY starts_at"
);
$stmt->execute([$staffId, $dayEnd->format('Y-m-d\TH:i:s\Z'), $dayStart->format('Y-m-d\TH:i:s\Z')]);
$busy = $stmt->fetchAll();

$slots = [];
$cursor = $dayStart;
while ($cursor->modify('+' . $duration . ' minutes') <= $dayEnd) {
    $slotEnd = $cursor->modify('+' . $duration . ' minutes');
    $overlap = false;
    foreach ($busy as $appointment) {
        $busyStart = new DateTimeImmutable($appointment['starts_at']);
        $busyEnd = new DateTimeImmutable($appointment['ends_at']);
        if ($cursor < $busyEnd && $slotEnd > $busyStart) {
            $overlap = true;
            break;
        }
    }
    if (!$overlap) {
        $slots[] = $cursor->format('Y-m-d\TH:i:s\Z');
    }
    $cursor = $cursor->modify('+30 minutes');
}

json_response(['date' => $date, 'staff_id' => $staffId, 'service_id' => $serviceId, 'slots' => $slots]);
