<?php
// Synthetic legacy CRM deals page (evaluation fixture only).
require __DIR__ . '/../lib/db.php';
$pdo = crm_db();
$sql = 'SELECT d.id, d.title, d.stage, d.value_cents, c.name AS contact_name
        FROM deals d JOIN contacts c ON c.id = d.contact_id
        ORDER BY d.id';
$rows = $pdo->query($sql)->fetchAll(PDO::FETCH_ASSOC);
if (isset($_GET['export'])) {
    header('Content-Type: text/csv; charset=utf-8');
    header('Content-Disposition: attachment; filename="deals-summary.csv"');
    echo "id,title,stage,value_cents,contact\n";
    foreach ($rows as $row) {
        echo implode(',', [$row['id'], $row['title'], $row['stage'], $row['value_cents'], $row['contact_name']]) . "\n";
    }
    exit;
}
?>
<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><title>Deals - Legacy CRM</title></head>
<body>
  <h1>Deals</h1>
  <p><a href="deals.php?export=1">Export summary</a></p>
  <table>
    <tr><th>Title</th><th>Contact</th><th>Stage</th><th>Value (cents)</th></tr>
    <?php foreach ($rows as $row): ?>
    <tr>
      <td><?= htmlspecialchars($row['title']) ?></td>
      <td><?= htmlspecialchars($row['contact_name']) ?></td>
      <td><?= htmlspecialchars($row['stage']) ?></td>
      <td><?= (int) $row['value_cents'] ?></td>
    </tr>
    <?php endforeach; ?>
  </table>
</body>
</html>
