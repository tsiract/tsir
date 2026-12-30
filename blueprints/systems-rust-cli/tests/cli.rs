use std::fs;
use std::path::{Path, PathBuf};
use std::process::Command;
use std::sync::atomic::{AtomicU32, Ordering};

use tsir_dedup::{find_duplicates, remove_duplicates, DeleteMode};

static COUNTER: AtomicU32 = AtomicU32::new(0);

fn temp_root(name: &str) -> PathBuf {
    let id = COUNTER.fetch_add(1, Ordering::SeqCst);
    let root =
        std::env::temp_dir().join(format!("tsir-dedup-{}-{}-{}", name, std::process::id(), id));
    let _ = fs::remove_dir_all(&root);
    fs::create_dir_all(&root).expect("create temp root");
    root
}

fn write(path: &Path, bytes: &[u8]) {
    if let Some(parent) = path.parent() {
        fs::create_dir_all(parent).expect("create parent");
    }
    fs::write(path, bytes).expect("write file");
}

#[test]
fn finds_duplicates_across_nested_directories() {
    let root = temp_root("nested");
    write(&root.join("a.txt"), b"same content");
    write(&root.join("nested/b.txt"), b"same content");
    write(&root.join("nested/c.txt"), b"different!!!");
    write(&root.join("empty1"), b"");
    write(&root.join("empty2"), b"");

    let groups = find_duplicates(&root).expect("scan");
    assert_eq!(groups.len(), 1);
    assert_eq!(groups[0].paths.len(), 2);
    assert_eq!(groups[0].size, 12);
    let _ = fs::remove_dir_all(&root);
}

#[test]
fn same_size_different_content_is_not_a_duplicate() {
    let root = temp_root("collision");
    write(&root.join("one.txt"), b"aaaa");
    write(&root.join("two.txt"), b"bbbb");

    let groups = find_duplicates(&root).expect("scan");
    assert!(groups.is_empty());
    let _ = fs::remove_dir_all(&root);
}

#[test]
fn dry_run_removes_nothing() {
    let root = temp_root("dry");
    write(&root.join("one.txt"), b"duplicate");
    write(&root.join("two.txt"), b"duplicate");

    let groups = find_duplicates(&root).expect("scan");
    let plan = remove_duplicates(&groups, DeleteMode::DryRun).expect("dry run");
    assert!(plan.dry_run);
    assert_eq!(plan.removed.len(), 1);
    assert!(root.join("one.txt").is_file());
    assert!(root.join("two.txt").is_file());
    let _ = fs::remove_dir_all(&root);
}

#[test]
fn confirm_keeps_one_copy() {
    let root = temp_root("confirm");
    write(&root.join("one.txt"), b"duplicate");
    write(&root.join("two.txt"), b"duplicate");
    write(&root.join("three.txt"), b"duplicate");

    let groups = find_duplicates(&root).expect("scan");
    let plan = remove_duplicates(&groups, DeleteMode::Confirm).expect("confirm");
    assert!(!plan.dry_run);
    assert_eq!(plan.kept.len(), 1);
    assert_eq!(plan.removed.len(), 2);
    assert!(plan.kept[0].is_file());
    for removed in &plan.removed {
        assert!(!removed.exists());
    }
    let _ = fs::remove_dir_all(&root);
}

#[test]
fn cli_exits_zero_and_respects_dry_run_by_default() {
    let root = temp_root("cli");
    write(&root.join("one.txt"), b"duplicate");
    write(&root.join("two.txt"), b"duplicate");

    let output = Command::new(env!("CARGO_BIN_EXE_tsir-dedup"))
        .arg(&root)
        .output()
        .expect("run binary");
    assert!(output.status.success());
    let stdout = String::from_utf8_lossy(&output.stdout);
    assert!(stdout.contains("Dry run"));
    assert!(root.join("one.txt").is_file());
    assert!(root.join("two.txt").is_file());
    let _ = fs::remove_dir_all(&root);
}

#[test]
fn cli_rejects_missing_directory() {
    let output = Command::new(env!("CARGO_BIN_EXE_tsir-dedup"))
        .arg("does-not-exist-tsir")
        .output()
        .expect("run binary");
    assert!(!output.status.success());
}
