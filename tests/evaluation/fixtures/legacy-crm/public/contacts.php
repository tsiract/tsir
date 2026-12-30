<?php
// Synthetic legacy CRM contacts page (evaluation fixture only).
require __DIR__ . '/../lib/db.php';
$pdo = crm_db();
$q = isset($_GET['q']) ? trim((string) $_GET['q']) : '';
if ($q !== '') {
    $stmt = $pdo->prepare('SELECT id, name, email, company FROM contacts WHERE name LIKE ? OR company LIKE ? ORDER BY id');
    $like = '%' . $q . '%';
    $stmt->execute([$like, $like]);
} else {
    $stmt = $pdo->query('SELECT id, name, email, company FROM contacts ORDER BY id');
}
$rows = $stmt->fetchAll(PDO::FETCH_ASSOC);
?>
<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><title>Contacts - Legacy CRM</title></head>
<body>
  <h1>Contacts</h1>
  <form method="get" action="contacts.php">
    <label>Search <input name="q" value="<?= htmlspecialchars($q) ?>"></label>
    <button type="submit">Search</button>
  </form>
  <table>
    <tr><th>Name</th><th>Email</th><th>Company</th></tr>
    <?php foreach ($rows as $row): ?>
    <tr>
      <td><?= htmlspecialchars($row['name']) ?></td>
      <td><?= htmlspecialchars($row['email']) ?></td>
      <td><?= htmlspecialchars((string) $row['company']) ?></td>
    </tr>
    <?php endforeach; ?>
  </table>
</body>
</html>
