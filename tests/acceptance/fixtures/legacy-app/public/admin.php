<?php
declare(strict_types=1);
require_once __DIR__ . '/../includes/auth.php';
require_once __DIR__ . '/../includes/layout.php';

$user = require_staff();

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    verify_csrf();
    $appointmentId = (int) ($_POST['appointment_id'] ?? 0);
    $action = (string) ($_POST['action'] ?? '');
    if (!in_array($action, ['confirmed', 'declined'], true)) {
        http_response_code(400);
        exit('Invalid action.');
    }
    $stmt = db()->prepare("UPDATE appointments SET status = ?, updated_at = datetime('now') WHERE id = ? AND status = 'pending'");
    $stmt->execute([$action, $appointmentId]);
    start_session();
    $_SESSION['flash'] = $action === 'confirmed' ? 'Booking confirmed.' : 'Booking declined.';
    header('Location: admin.php');
    exit;
}

$bookings = db()->query(
    'SELECT a.id, a.starts_at, a.ends_at, a.status, a.notes, s.name AS service_name, st.name AS staff_name, u.name AS customer_name, u.email
     FROM appointments a
     JOIN services s ON s.id = a.service_id
     JOIN staff st ON st.id = a.staff_id
     JOIN users u ON u.id = a.user_id
     WHERE a.status = \'pending\'
     ORDER BY a.starts_at'
)->fetchAll();

render_header('Staff dashboard', $user);
render_flash();
?>
<h1>Pending bookings</h1>
<?php if (!$bookings): ?>
    <p>No pending bookings.</p>
<?php else: ?>
    <ul class="cards">
    <?php foreach ($bookings as $booking): ?>
        <li class="card">
            <h2><?= htmlspecialchars($booking['service_name']) ?> - <?= htmlspecialchars($booking['customer_name']) ?> (<?= htmlspecialchars($booking['email']) ?>)</h2>
            <p>Staff: <?= htmlspecialchars($booking['staff_name']) ?></p>
            <p><?= htmlspecialchars($booking['starts_at']) ?> to <?= htmlspecialchars($booking['ends_at']) ?></p>
            <?php if ($booking['notes'] !== ''): ?>
                <p>Notes: <?= htmlspecialchars($booking['notes']) ?></p>
            <?php endif; ?>
            <form method="post">
                <input type="hidden" name="csrf_token" value="<?= htmlspecialchars(csrf_token()) ?>">
                <input type="hidden" name="appointment_id" value="<?= (int) $booking['id'] ?>">
                <button type="submit" name="action" value="confirmed">Confirm</button>
                <button type="submit" name="action" value="declined">Decline</button>
            </form>
        </li>
    <?php endforeach; ?>
    </ul>
<?php endif; ?>
<?php render_footer();
