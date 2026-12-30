<?php
declare(strict_types=1);
require_once __DIR__ . '/../includes/auth.php';
require_once __DIR__ . '/../includes/layout.php';

$user = require_login();
$services = db()->query('SELECT id, name, duration_minutes, price_cents FROM services WHERE active = 1 ORDER BY name')->fetchAll();
$staff = db()->query('SELECT s.id, s.name, GROUP_CONCAT(sv.service_id) AS service_ids FROM staff s LEFT JOIN staff_services sv ON sv.staff_id = s.id WHERE s.active = 1 GROUP BY s.id ORDER BY s.name')->fetchAll();
$error = '';

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    verify_csrf();
    $serviceId = (int) ($_POST['service_id'] ?? 0);
    $staffId = (int) ($_POST['staff_id'] ?? 0);
    $startsAt = trim((string) ($_POST['starts_at'] ?? ''));
    $notes = trim((string) ($_POST['notes'] ?? ''));

    $service = db()->prepare('SELECT id, duration_minutes FROM services WHERE id = ? AND active = 1');
    $service->execute([$serviceId]);
    $serviceRow = $service->fetch();
    $qualified = db()->prepare('SELECT 1 FROM staff_services WHERE staff_id = ? AND service_id = ?');
    $qualified->execute([$staffId, $serviceId]);

    $start = DateTimeImmutable::createFromFormat('Y-m-d\TH:i', $startsAt, new DateTimeZone('UTC'));
    if (!$serviceRow || !$qualified->fetchColumn() || $start === false) {
        $error = 'Choose a valid service, staff member, and start time.';
    } elseif ($start <= new DateTimeImmutable('now', new DateTimeZone('UTC'))) {
        $error = 'Choose a time in the future.';
    } else {
        $end = $start->modify('+' . (int) $serviceRow['duration_minutes'] . ' minutes');
        $startsIso = $start->format('Y-m-d\TH:i:s\Z');
        $endsIso = $end->format('Y-m-d\TH:i:s\Z');

        $conflict = db()->prepare(
            "SELECT COUNT(*) FROM appointments
             WHERE staff_id = ? AND status IN ('pending', 'confirmed')
               AND starts_at < ? AND ends_at > ?"
        );
        $conflict->execute([$staffId, $endsIso, $startsIso]);
        if ((int) $conflict->fetchColumn() > 0) {
            $error = 'That staff member is already booked at that time.';
        } else {
            $stmt = db()->prepare(
                'INSERT INTO appointments (public_id, user_id, staff_id, service_id, starts_at, ends_at, status, notes)
                 VALUES (?, ?, ?, ?, ?, ?, ?, ?)'
            );
            $stmt->execute([bin2hex(random_bytes(8)), $user['id'], $staffId, $serviceId, $startsIso, $endsIso, 'pending', $notes]);
            start_session();
            $_SESSION['flash'] = 'Booking requested. Staff will confirm it.';
            header('Location: my-bookings.php');
            exit;
        }
    }
}

render_header('Book', $user);
render_flash();
if ($error !== '') {
    echo '<p class="error">' . htmlspecialchars($error) . '</p>';
}
?>
<h1>Book an appointment</h1>
<form method="post">
    <input type="hidden" name="csrf_token" value="<?= htmlspecialchars(csrf_token()) ?>">
    <label>Service
        <select name="service_id" required>
            <?php foreach ($services as $service): ?>
                <option value="<?= (int) $service['id'] ?>"><?= htmlspecialchars($service['name']) ?> (<?= (int) $service['duration_minutes'] ?> min)</option>
            <?php endforeach; ?>
        </select>
    </label>
    <label>Staff member
        <select name="staff_id" required>
            <?php foreach ($staff as $member): ?>
                <option value="<?= (int) $member['id'] ?>"><?= htmlspecialchars($member['name']) ?> (services <?= htmlspecialchars((string) $member['service_ids']) ?>)</option>
            <?php endforeach; ?>
        </select>
    </label>
    <label>Start time (UTC) <input type="datetime-local" name="starts_at" required></label>
    <label>Notes <textarea name="notes" maxlength="500"></textarea></label>
    <button type="submit">Request booking</button>
</form>
<?php render_footer();
