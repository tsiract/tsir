//! Find and remove duplicate files by content.
//!
//! Pure library logic: directory walking, hashing, duplicate grouping, and
//! deletion planning. The CLI is a thin wrapper around this API.
#![forbid(unsafe_code)]

use std::collections::BTreeMap;
use std::fs::{self, File};
use std::io::{self, Read};
use std::path::{Path, PathBuf};

/// A group of files with identical size and content.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct DuplicateGroup {
    pub size: u64,
    pub hash: u64,
    /// Sorted paths. The first path is kept; the rest are removal candidates.
    pub paths: Vec<PathBuf>,
}

/// How a removal run treats duplicate files.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum DeleteMode {
    /// Report only. Never removes files.
    DryRun,
    /// Remove duplicate copies, keeping the first path in each group.
    Confirm,
}

/// Result of a removal run.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct DeletePlan {
    pub dry_run: bool,
    pub kept: Vec<PathBuf>,
    pub removed: Vec<PathBuf>,
}

/// Recursively collect regular files under `root` in a stable order.
/// Symbolic links are skipped so the tool cannot follow a cycle or leave `root`.
pub fn walk_files(root: &Path) -> io::Result<Vec<PathBuf>> {
    let mut files = Vec::new();
    let mut stack = vec![root.to_path_buf()];
    while let Some(dir) = stack.pop() {
        let mut entries: Vec<PathBuf> = fs::read_dir(&dir)?
            .map(|entry| entry.map(|item| item.path()))
            .collect::<io::Result<Vec<_>>>()?;
        entries.sort();
        for path in entries.into_iter().rev() {
            let metadata = fs::symlink_metadata(&path)?;
            let file_type = metadata.file_type();
            if file_type.is_symlink() {
                continue;
            }
            if file_type.is_dir() {
                stack.push(path);
            } else if file_type.is_file() {
                files.push(path);
            }
        }
    }
    files.sort();
    Ok(files)
}

/// Stream a file and return `(size, fnv1a64)`. Memory use stays constant.
pub fn hash_file(path: &Path) -> io::Result<(u64, u64)> {
    let mut file = File::open(path)?;
    let mut buffer = [0u8; 8192];
    let mut size = 0u64;
    let mut hash = 0xcbf2_9ce4_8422_2325u64;
    loop {
        let read = file.read(&mut buffer)?;
        if read == 0 {
            break;
        }
        size += read as u64;
        for byte in &buffer[..read] {
            hash ^= u64::from(*byte);
            hash = hash.wrapping_mul(0x0000_0100_0000_01b3);
        }
    }
    Ok((size, hash))
}

fn files_equal(first: &Path, second: &Path) -> io::Result<bool> {
    let mut left = File::open(first)?;
    let mut right = File::open(second)?;
    let mut left_buffer = [0u8; 8192];
    let mut right_buffer = [0u8; 8192];
    loop {
        let left_read = left.read(&mut left_buffer)?;
        let right_read = right.read(&mut right_buffer)?;
        if left_read != right_read {
            return Ok(false);
        }
        if left_read == 0 {
            return Ok(true);
        }
        if left_buffer[..left_read] != right_buffer[..right_read] {
            return Ok(false);
        }
    }
}

/// Find duplicate files by content. Size filters first, then a 64-bit hash,
/// then a byte-for-byte check so a hash collision never causes a wrong match.
pub fn find_duplicates(root: &Path) -> io::Result<Vec<DuplicateGroup>> {
    let files = walk_files(root)?;
    let mut by_size: BTreeMap<u64, Vec<PathBuf>> = BTreeMap::new();
    for path in files {
        let metadata = fs::metadata(&path)?;
        if metadata.len() == 0 {
            continue;
        }
        by_size.entry(metadata.len()).or_default().push(path);
    }

    let mut groups = Vec::new();
    for (size, candidates) in by_size {
        if candidates.len() < 2 {
            continue;
        }
        let mut by_hash: BTreeMap<u64, Vec<PathBuf>> = BTreeMap::new();
        for path in candidates {
            let (_, hash) = hash_file(&path)?;
            by_hash.entry(hash).or_default().push(path);
        }
        for (hash, same_hash) in by_hash {
            if same_hash.len() < 2 {
                continue;
            }
            let mut clusters: Vec<Vec<PathBuf>> = Vec::new();
            'next_file: for path in same_hash {
                for cluster in &mut clusters {
                    if files_equal(&cluster[0], &path)? {
                        cluster.push(path);
                        continue 'next_file;
                    }
                }
                clusters.push(vec![path]);
            }
            for mut cluster in clusters {
                if cluster.len() < 2 {
                    continue;
                }
                cluster.sort();
                groups.push(DuplicateGroup {
                    size,
                    hash,
                    paths: cluster,
                });
            }
        }
    }
    groups.sort_by(|left, right| left.paths.cmp(&right.paths));
    Ok(groups)
}

/// Remove duplicates only in `Confirm` mode. Keeps the first path in each group.
pub fn remove_duplicates(groups: &[DuplicateGroup], mode: DeleteMode) -> io::Result<DeletePlan> {
    let mut plan = DeletePlan {
        dry_run: mode == DeleteMode::DryRun,
        kept: Vec::new(),
        removed: Vec::new(),
    };
    for group in groups {
        let Some((kept, duplicates)) = group.paths.split_first() else {
            continue;
        };
        plan.kept.push(kept.clone());
        for path in duplicates {
            if mode == DeleteMode::Confirm {
                fs::remove_file(path)?;
            }
            plan.removed.push(path.clone());
        }
    }
    Ok(plan)
}

/// Format groups as a stable, human-readable report.
pub fn format_groups(groups: &[DuplicateGroup]) -> String {
    let mut lines = Vec::new();
    let mut reclaimable = 0u64;
    for group in groups {
        let extra = (group.paths.len().saturating_sub(1)) as u64;
        reclaimable += group.size * extra;
        lines.push(format!(
            "{} bytes, {} files, hash {:016x}",
            group.size,
            group.paths.len(),
            group.hash
        ));
        for path in &group.paths {
            lines.push(format!("  {}", path.display()));
        }
    }
    lines.push(format!(
        "{} duplicate group(s), {} byte(s) reclaimable",
        groups.len(),
        reclaimable
    ));
    lines.join("\n")
}
