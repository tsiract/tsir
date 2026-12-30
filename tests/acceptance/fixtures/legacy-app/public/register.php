<?php
declare(strict_types=1);
require_once __DIR__ . '/../includes/auth.php';
require_once __DIR__ . '/../includes/layout.php';

$error = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    verify_csrf();
    $name = trim((string) ($_POST['name'] ?? ''));
    $email = trim((string) ($_POST['email'] ?? ''));
    $password = (string) ($_POST['password'] ?? '');
    if ($name === '' || !filter_var($email, FILTER_VALIDATE_EMAIL) || strlen($password) < 8) {
        $error = 'Enter a name, a valid email, and a password of at least 8 characters.';
    } else {
        try {
            $stmt = db()->prepare('INSERT INTO users (name, email, password_hash, role) VALUES (?, ?, ?, ?)');
            $stmt->execute([$name, $email, password_hash($password, PASSWORD_DEFAULT), 'customer']);
            start_session();
            $_SESSION['user_id'] = (int) db()->lastInsertId();
            $_SESSION['flash'] = 'Account created.';
            header('Location: index.php');
            exit;
        } catch (PDOException $e) {
            $error = 'That email is already registered.';
        }
    }
}

render_header('Register', null);
render_flash();
if ($error !== '') {
    echo '<p class="error">' . htmlspecialchars($error) . '</p>';
}
?>
<h1>Create a customer account</h1>
<form method="post">
    <input type="hidden" name="csrf_token" value="<?= htmlspecialchars(csrf_token()) ?>">
    <label>Name <input name="name" required></label>
    <label>Email <input type="email" name="email" required></label>
    <label>Password <input type="password" name="password" minlength="8" required></label>
    <button type="submit">Register</button>
</form>
<?php render_footer();
