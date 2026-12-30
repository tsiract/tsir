//! Command-line entry point for the duplicate-file tool.
use std::env;
use std::path::PathBuf;
use std::process::ExitCode;

use tsir_dedup::{find_duplicates, format_groups, remove_duplicates, DeleteMode};

const USAGE: &str = "Usage: tsir-dedup <directory> [--dry-run | --confirm-delete]";

fn parse_args(args: &[String]) -> Result<(PathBuf, DeleteMode), String> {
    let mut root: Option<PathBuf> = None;
    let mut mode: Option<DeleteMode> = None;
    for arg in args {
        match arg.as_str() {
            "--dry-run" => {
                if mode.is_some() {
                    return Err("choose one of --dry-run or --confirm-delete".to_string());
                }
                mode = Some(DeleteMode::DryRun);
            }
            "--confirm-delete" => {
                if mode.is_some() {
                    return Err("choose one of --dry-run or --confirm-delete".to_string());
                }
                mode = Some(DeleteMode::Confirm);
            }
            "--help" | "-h" => return Err(USAGE.to_string()),
            other if other.starts_with('-') => return Err(format!("unknown option: {other}")),
            other => {
                if root.is_some() {
                    return Err("only one directory may be given".to_string());
                }
                root = Some(PathBuf::from(other));
            }
        }
    }
    let root = root.ok_or_else(|| USAGE.to_string())?;
    Ok((root, mode.unwrap_or(DeleteMode::DryRun)))
}

fn run() -> Result<u8, String> {
    let args: Vec<String> = env::args().skip(1).collect();
    let (root, mode) = parse_args(&args)?;
    if !root.is_dir() {
        return Err(format!("not a directory: {}", root.display()));
    }
    let groups = find_duplicates(&root).map_err(|error| format!("scan failed: {error}"))?;
    if groups.is_empty() {
        println!("No duplicate files found.");
        return Ok(0);
    }
    println!("{}", format_groups(&groups));
    let plan =
        remove_duplicates(&groups, mode).map_err(|error| format!("delete failed: {error}"))?;
    if plan.dry_run {
        println!(
            "Dry run: would remove {} duplicate file(s) and keep {} original(s).",
            plan.removed.len(),
            plan.kept.len()
        );
    } else {
        println!(
            "Removed {} duplicate file(s) and kept {} original(s).",
            plan.removed.len(),
            plan.kept.len()
        );
    }
    Ok(0)
}

fn main() -> ExitCode {
    match run() {
        Ok(code) => ExitCode::from(code),
        Err(message) => {
            eprintln!("error: {message}");
            ExitCode::from(2)
        }
    }
}
