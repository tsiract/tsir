<?php
declare(strict_types=1);
require_once __DIR__ . '/../includes/auth.php';
require_once __DIR__ . '/../includes/layout.php';

$error = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    verify_csrf();
    $email = trim((string) ($_POST['email'] ?? ''));
    $password = (string) ($_POST['password'] ?? '');
    $stmt = db()->prepare('SELECT id, password_hash FROM users WHERE email = ?');
    $stmt->execute([$email]);
    $row = $stmt->fetch();
    if ($row && password_verify($password, $row['password_hash'])) {
        start_session();
        session_regenerate_id(true);
        $_SESSION['user_id'] = (int) $row['id'];
        header('Location: index.php');
        exit;
    }
    $error = 'Email or password is not correct.';
}

render_header('Login', null);
if ($error !== '') {
    echo '<p class="error">' . htmlspecialchars($error) . '</p>';
}
?>
<h1>Login</h1>
<form method="post">
    <input type="hidden" name="csrf_token" value="<?= htmlspecialchars(csrf_token()) ?>">
    <label>Email <input type="email" name="email" required></label>
    <label>Password <input type="password" name="password" required></label>
    <button type="submit">Login</button>
</form>
<?php render_footer();
