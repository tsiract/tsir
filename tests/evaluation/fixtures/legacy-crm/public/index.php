<?php
// Synthetic legacy CRM dashboard page (evaluation fixture only).
require __DIR__ . '/../lib/db.php';
$pdo = crm_db();
$contacts = (int) $pdo->query('SELECT COUNT(*) FROM contacts')->fetchColumn();
$deals = (int) $pdo->query('SELECT COUNT(*) FROM deals')->fetchColumn();
$open = (int) $pdo->query("SELECT COUNT(*) FROM deals WHERE stage NOT IN ('won', 'lost')")->fetchColumn();
?>
<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><title>Legacy CRM Dashboard</title></head>
<body>
  <h1>Legacy CRM</h1>
  <nav>
    <a href="/index.php">Dashboard</a>
    <a href="/contacts.php">Contacts</a>
    <a href="/deals.php">Deals</a>
  </nav>
  <ul>
    <li>Contacts: <?= $contacts ?></li>
    <li>Deals: <?= $deals ?></li>
    <li>Open deals: <?= $open ?></li>
  </ul>
</body>
</html>
