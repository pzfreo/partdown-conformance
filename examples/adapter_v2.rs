//! Independent compiler controls for the Partdown 2 adapter evidence in PROVENANCE.md.
//! PARTUP=/path/to/partup cargo run --locked --release --example adapter_v2 -- NEW_DIRECTORY
//! These checks are independent of the Springcraft score. All geometry is inferred.
use quiddity::kernel::{classify::{Classifier, State}, read_step};
use std::{env, f64::consts::PI, fs, path::PathBuf, process::Command};

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let root = PathBuf::from(env::args_os().nth(1).ok_or("supply a fresh output directory")?);
    let cli = env::var_os("PARTUP").ok_or("set PARTUP to the compiler executable")?;
    fs::create_dir(&root)?;
    let stock = "  sketch plan on xy { outline = rect(12, 8) }\n  stock = extrude(plan, 6)\n";
    let bored = "  sketch plan on xy { outline = rect(12, 8) - circle(r: 1) }\n  stock = extrude(plan, 6)\n";
    let neutral = "  frame datum = place(origin: [0,0,0], z: [0,0,1], x: [1,0,0])\n";
    let mut failures = 0;
    let mut check = |name: &str, body: &str, edit: &str, volume: [f64; 2], on: &[[f64; 3]]|
        -> Result<(), Box<dyn std::error::Error>> {
        let source = root.join(format!("{name}.part"));
        let step = root.join(format!("{name}.step"));
        let edit = if edit.is_empty() { String::new() } else { format!("  result = {edit}\n") };
        fs::write(&source, format!("partdown 2\npart \"Control\" {{\n{body}{edit}}}\n"))?;
        let output = Command::new(&cli).arg("build").arg(&source).arg("-o").arg(&step).output()?;
        let fail = if !output.status.success() {
            Some(String::from_utf8_lossy(&output.stderr).trim().to_owned())
        } else {
            let bytes = fs::read(&step)?;
            match read_step(&bytes) {
                Ok(p) if p.solids.len() == 1 && p.unresolved_faces().is_empty()
                    && p.solid_is_valid(0) && p.solid_is_geometrically_valid(0) => {
                    let c = Classifier::new(&p);
                    match p.solid_mass(0) {
                        Some((v, _)) if v >= volume[0] - 1e-7 && v <= volume[1] + 1e-7 =>
                            on.iter().find(|&&pt| c.classify(pt) != State::On)
                                .map(|pt| format!("expected boundary at {pt:?}")),
                        other => Some(format!("expected volume {volume:?}, measured {other:?}")),
                    }
                }
                _ => Some("expected one valid readable solid".to_owned()),
            }
        };
        if let Some(reason) = fail {
            failures += 1;
            println!("FAIL {name} {reason}");
        } else {
            println!("PASS {name}");
        }
        Ok(())
    };
    check("stock", stock, "", [576.; 2], &[[6.,0.,3.]])?;
    check("bored", bored, "", [576.-6.*PI; 2], &[[1.,0.,3.]])?;
    for (name, edit) in [
        ("offset", "offset(stock.near([6,0,3]), by: 2)"),
        ("move", "move(stock.near([6,0,3]), by: [2,0,0])"),
    ] {
        check(name, stock, edit, [672.; 2], &[[8.,0.,3.]])?;
    }
    check("delete", bored, "delete(stock.near([1,0,3]))", [576.; 2], &[[0.,0.,6.]])?;
    check("fillet", stock, "fillet(edges(near: [0,4,6]), 2)",
        [576.-12.*(4.-PI); 2], &[[0.,2.,6.],[0.,4.,4.]])?;
    // The pick is deliberately off-centre. Contact points at x = -3 and +3
    // distinguish the two radius orders. Constant endpoint radii bound volume.
    // Inferred linear sections. A point 45 degrees around each quarter circle
    // detects both excess and insufficient material, unlike a tangent point.
    let arc = |x, r| {
        let inset = r * (1. - std::f64::consts::FRAC_1_SQRT_2);
        [x, 4. - inset, 6. - inset]
    };
    check("variable", stock, "fillet(edges(near: [2,4,6]), [1,2], at: [[-6,4,6],[6,4,6]])",
        [576.-12.*(4.-PI),576.-3.*(4.-PI)], &[arc(-3., 1.25), arc(3., 1.75)])?;
    check("full", stock, "fillet(between: [stock.near([0,-4,3]), stock.near([0,4,3])], full: stock.near([0,0,6]))",
        [12.*(16.+8.*PI); 2], &[[0.,0.,6.],[0.,4.,2.],[0.,2.4,5.2]])?;
    for (name, edit) in [
        ("chamfer", "chamfer(edges(near: [0,4,6]), [3,2], along: stock.near([0,0,6]))"),
        ("angle", "chamfer(edges(near: [0,4,6]), 3, angle: atan(2 / 3), along: stock.near([0,0,6]))"),
    ] {
        check(name, stock, edit, [540.; 2], &[[0.,1.,6.],[0.,4.,4.],[0.,2.5,5.]])?;
    }
    // Springcraft's positive angle narrows towards +z.
    check("draft", &format!("{stock}{neutral}"), "draft(stock.near([6,0,3]), angle: atan(0.25), from: datum)",
        [540.; 2], &[[6.,0.,0.],[4.5,0.,6.]])?;
    check("shell", stock, "shell(wall: 1)", [576.-10.*6.*4.; 2], &[[5.,0.,3.]])?;
    check("scale", "", "import(\"stock.part\", origin: [0,0,0], scale: [2,3,0.5])",
        [1728.; 2], &[[12.,0.,1.5],[0.,12.,1.5],[0.,0.,3.]])?;
    if failures > 0 { return Err(format!("{failures} unmet compiler controls").into()); }
    Ok(())
}
