<?php
declare(strict_types=1);
require_once __DIR__ . '/../includes/auth.php';
require_once __DIR__ . '/../includes/layout.php';

$user = require_login();
$error = '';

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    verify_csrf();
    $appointmentId = (int) ($_POST['appointment_id'] ?? 0);
    $stmt = db()->prepare('SELECT id, starts_at, status FROM appointments WHERE id = ? AND user_id = ?');
    $stmt->execute([$appointmentId, $user['id']]);
    $appointment = $stmt->fetch();
    $start = $appointment ? new DateTimeImmutable($appointment['starts_at']) : null;
    $now = new DateTimeImmutable('now');
    if (!$appointment || $appointment['status'] !== 'pending' && $appointment['status'] !== 'confirmed') {
        $error = 'That booking cannot be cancelled.';
    } elseif ($start === null || $start->getTimestamp() - $now->getTimestamp() < 86400) {
        $error = 'Bookings can only be cancelled more than 24 hours before the start time.';
    } else {
        $update = db()->prepare("UPDATE appointments SET status = 'cancelled', updated_at = datetime('now') WHERE id = ?");
        $update->execute([$appointmentId]);
        start_session();
        $_SESSION['flash'] = 'Booking cancelled.';
        header('Location: my-bookings.php');
        exit;
    }
}

$stmt = db()->prepare(
    'SELECT a.id, a.public_id, a.starts_at, a.ends_at, a.status, a.notes, s.name AS service_name, st.name AS staff_name
     FROM appointments a
     JOIN services s ON s.id = a.service_id
     JOIN staff st ON st.id = a.staff_id
     WHERE a.user_id = ?
     ORDER BY a.starts_at DESC'
);
$stmt->execute([$user['id']]);
$bookings = $stmt->fetchAll();

render_header('My bookings', $user);
render_flash();
if ($error !== '') {
    echo '<p class="error">' . htmlspecialchars($error) . '</p>';
}
?>
<h1>My bookings</h1>
<?php if (!$bookings): ?>
    <p>No bookings yet. <a href="book.php">Book an appointment</a>.</p>
<?php else: ?>
    <ul class="cards">
    <?php foreach ($bookings as $booking): ?>
        <li class="card">
            <h2><?= htmlspecialchars($booking['service_name']) ?> with <?= htmlspecialchars($booking['staff_name']) ?></h2>
            <p><?= htmlspecialchars($booking['starts_at']) ?> to <?= htmlspecialchars($booking['ends_at']) ?></p>
            <p>Status: <strong><?= htmlspecialchars($booking['status']) ?></strong></p>
            <?php if (in_array($booking['status'], ['pending', 'confirmed'], true)): ?>
                <form method="post">
                    <input type="hidden" name="csrf_token" value="<?= htmlspecialchars(csrf_token()) ?>">
                    <input type="hidden" name="appointment_id" value="<?= (int) $booking['id'] ?>">
                    <button type="submit">Cancel booking</button>
                </form>
            <?php endif; ?>
        </li>
    <?php endforeach; ?>
    </ul>
<?php endif; ?>
<?php render_footer();
