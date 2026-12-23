//! Producer-independent checks on external STEP files. No compiler linkage.
use quiddity::kernel::{Part, read_step};
use std::{fs, path::Path};
fn load(path: &Path) -> Result<Part, String> {
    let bytes = fs::read(path).map_err(|e| e.to_string())?;
    let part = read_step(&bytes).map_err(|e| format!("{e:?}"))?;
    if part.solids.is_empty() || !part.unresolved_faces().is_empty() {
        return Err("empty or unresolved geometry".into());
    }
    for i in 0..part.solids.len() {
        if !part.solid_is_geometrically_valid(i) {
            return Err(format!(
                "solid {i}: topology valid={}, bad faces {:?}",
                part.solid_is_valid(i),
                part.bad_faces(i)
            ));
        }
        let mass = part
            .solid_inertia(i)
            .ok_or_else(|| format!("solid {i}: mass unavailable"))?;
        if !mass.volume.is_finite()
            || mass.volume <= 0.
            || mass.centroid.iter().any(|x| !x.is_finite())
        {
            return Err(format!("solid {i}: invalid mass"));
        }
    }
    Ok(part)
}
fn main() -> Result<(), String> {
    let file = std::env::args_os().nth(1).ok_or("expected a STEP path")?;
    let part = load(Path::new(&file))?;
    let (mut volume, mut area) = (0., 0.);
    for i in 0..part.solids.len() {
        let (v, s) = part.solid_mass(i).ok_or("missing mass")?;
        if !v.is_finite() || v <= 0. || !s.is_finite() || s <= 0. {
            return Err(format!("invalid mass for solid {i}"));
        }
        volume += v;
        area += s;
    }
    println!("{volume} {area}");
    Ok(())
}
