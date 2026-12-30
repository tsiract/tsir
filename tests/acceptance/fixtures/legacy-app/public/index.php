<?php
declare(strict_types=1);
require_once __DIR__ . '/../includes/auth.php';
require_once __DIR__ . '/../includes/layout.php';

$user = current_user();
$services = db()->query('SELECT id, name, duration_minutes, price_cents FROM services WHERE active = 1 ORDER BY name')->fetchAll();
$staff = db()->query('SELECT s.id, s.name, GROUP_CONCAT(sv.service_id) AS service_ids FROM staff s LEFT JOIN staff_services sv ON sv.staff_id = s.id WHERE s.active = 1 GROUP BY s.id ORDER BY s.name')->fetchAll();

render_header('Services', $user);
render_flash();
echo '<h1>Our services</h1><ul class="cards">';
foreach ($services as $service) {
    $price = number_format($service['price_cents'] / 100, 2);
    echo '<li class="card"><h2>' . htmlspecialchars($service['name']) . '</h2>';
    echo '<p>' . (int) $service['duration_minutes'] . ' minutes - PHP ' . $price . '</p></li>';
}
echo '</ul>';
echo '<h2>Our staff</h2><ul>';
foreach ($staff as $member) {
    echo '<li>' . htmlspecialchars($member['name']) . '</li>';
}
echo '</ul>';
if ($user === null) {
    echo '<p><a href="login.php">Log in</a> or <a href="register.php">register</a> to book.</p>';
} else {
    echo '<p><a href="book.php">Book an appointment</a></p>';
}
render_footer();
