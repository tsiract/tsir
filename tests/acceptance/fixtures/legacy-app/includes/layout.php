<?php
declare(strict_types=1);

function render_header(string $title, ?array $user): void
{
    $app = (require __DIR__ . '/../config.php')['app_name'];
    echo '<!doctype html><html lang="en"><head><meta charset="utf-8">';
    echo '<meta name="viewport" content="width=device-width, initial-scale=1">';
    echo '<title>' . htmlspecialchars($title) . ' - ' . htmlspecialchars($app) . '</title>';
    echo '<link rel="stylesheet" href="assets/style.css"></head><body>';
    echo '<header><strong>' . htmlspecialchars($app) . '</strong><nav>';
    echo '<a href="index.php">Services</a>';
    if ($user === null) {
        echo '<a href="login.php">Login</a><a href="register.php">Register</a>';
    } else {
        echo '<a href="book.php">Book</a><a href="my-bookings.php">My bookings</a>';
        if ($user['role'] === 'staff') {
            echo '<a href="admin.php">Staff dashboard</a>';
        }
        echo '<a href="logout.php">Logout (' . htmlspecialchars($user['name']) . ')</a>';
    }
    echo '</nav></header><main>';
}

function render_footer(): void
{
    echo '</main></body></html>';
}

function render_flash(): void
{
    start_session();
    if (!empty($_SESSION['flash'])) {
        echo '<p class="flash">' . htmlspecialchars((string) $_SESSION['flash']) . '</p>';
        unset($_SESSION['flash']);
    }
}
