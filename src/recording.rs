//! Archived worker configuration and call locations shared by the runner and worker.
use std::{
    fs,
    path::{Path, PathBuf},
};

#[derive(serde::Serialize, serde::Deserialize)]
pub struct Recording {
    pub metadata: String,
    pub cases: std::collections::BTreeMap<usize, PathBuf>,
}

impl Recording {
    // Raw profile handling changes the source a worker may emit, but it
    // isn't a Springcraft capability and doesn't appear in 'unsupported'.
    pub fn raw_profiles(&self) -> Result<bool, String> {
        let mut lines = self.metadata.lines();
        if lines.next().is_none_or(str::is_empty)
            || !lines.next().is_some_and(|s| s.starts_with("Quiddity "))
            || !matches!(
                lines.next(),
                Some("STEP input enabled: true" | "STEP input enabled: false")
            )
        {
            return Err("expected primary Quiddity recording metadata".into());
        }
        // Ordinary region mode has no marker, including in older recordings.
        let mut raw = false;
        for line in lines.filter(|s| s.trim_start().starts_with("Raw profiles")) {
            if raw || line != "Raw profiles: true" {
                return Err("invalid raw profile setting in recording".into());
            }
            raw = true;
        }
        Ok(raw)
    }

    pub fn check_profile_mode(&self, requested: bool) -> Result<(), String> {
        if self.raw_profiles()? != requested {
            return Err("replay setting for --raw-profiles differs from the recording".into());
        }
        Ok(())
    }

    pub fn open(session: &Path) -> std::io::Result<Self> {
        let mut metadata = None;
        let mut cases = std::collections::BTreeMap::new();
        for worker in fs::read_dir(session)? {
            let root = worker?.path();
            let version = fs::read_to_string(root.join("version.txt"))?;
            if metadata.get_or_insert_with(|| version.clone()) != &version {
                return Err(std::io::Error::other("mixed recording configurations"));
            }
            for entry in fs::read_dir(root)? {
                let entry = entry?;
                if !entry.file_type()?.is_dir() {
                    continue;
                }
                let index = entry
                    .file_name()
                    .to_string_lossy()
                    .parse::<usize>()
                    .map_err(|_| std::io::Error::other("unexpected case folder"))?;
                if cases.insert(index, entry.path()).is_some() {
                    return Err(std::io::Error::other("ambiguous recorded case index"));
                }
            }
        }
        Ok(Self {
            metadata: metadata.ok_or_else(|| std::io::Error::other("empty recording"))?,
            cases,
        })
    }
}
