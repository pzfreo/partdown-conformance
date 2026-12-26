//! Group reviewed B cases by the first incomplete operation and source coverage.
use std::{
    collections::{BTreeMap, BTreeSet},
    fs,
};
fn main() {
    let cases = fs::read_to_string("results/cases.csv").unwrap();
    if std::env::args().nth(1).as_deref() == Some("--families") {
        return family_review(&cases);
    }
    let mut families = BTreeSet::new();
    let mut gaps = BTreeMap::new();
    let mut total = [0usize; 4];
    for line in cases.lines().skip(1) {
        let fields: Vec<_> = line.split(',').collect();
        let [
            _,
            _,
            _,
            judge,
            review,
            _,
            _,
            probe,
            family,
            _,
            programs,
            reason,
        ] = fields[..]
        else {
            panic!("{line}")
        };
        if !review.starts_with("B - ") {
            continue;
        }
        families.insert(family);
        let (label, col) = match (reason, programs, judge) {
            ("", "0", _) => panic!("{line}"),
            ("", _, "fail") if family == "lofts-smooth" => {
                ("[Loft continuity](pilot44/README.md)", 2)
            }
            ("", _, "unsupported")
                if matches!(
                    family,
                    "blend-on-a-self-touching-edge" | "blend-beside-a-self-touching-edge"
                ) =>
            {
                ("[Point contact in outline](pilot82/README.md)", 2)
            }
            (_, "0", "unsupported") => (reason, 0),
            (_, _, "unsupported") if !reason.is_empty() => (reason, 1),
            _ => panic!("{line}"),
        };
        let counts = gaps.entry(label).or_insert([0usize; 4]);
        for target in [counts, &mut total] {
            target[col] += 1;
            target[3] += usize::from(!probe.is_empty());
        }
    }
    let mut rows: Vec<_> = gaps.into_iter().collect();
    rows.sort_by_key(|(_, n)| std::cmp::Reverse(n[..3].iter().sum::<usize>()));
    println!("# Cases awaiting public language evidence\n");
    println!(
        "{} IDs across {} families remain in B. The public evidence leaves a faithful translation unresolved. This is an open question about each request. A missing mapping in the [inventory](../suite/inventory.csv) alone cannot establish a language restriction.\n",
        total[..3].iter().sum::<usize>(),
        families.len()
    );
    println!(
        "The first three counts partition the [case index](cases.csv) by source availability. Partial cases have some programs, such as stock before a requested edit. A full program can still leave a question about its meaning. The [Partdown 3 probes](../pilots/v3/README.md) overlap those primary IDs and add no passes. A case may need more operations after the first gap is resolved.\n"
    );
    println!(
        "| First inventory gap or review question | None | Partial | Full | Total | Also tried v3 |\n|---|---:|---:|---:|---:|---:|"
    );
    for (label, [a, b, c, d]) in std::iter::once(("**All B**", total)).chain(rows) {
        println!("| {label} | {a} | {b} | {c} | {} | {d} |", a + b + c);
    }
}

// Classify the first unmet requirement, even when the final request
// names a different operation (for example chamfering a spline prism).
fn area(gap: &str) -> &'static str {
    match gap {
        "periodic control spline"
        | "rational conic"
        | "raw multi-loop constructor input"
        | "arc sweep cannot be preserved"
        | "Gn curve"
        | "" => "Profiles and curves",
        "no direct slab constructor" => "Height-field slabs",
        "shell without a selector" | "no direct offset mapping" | "no direct thicken mapping" => {
            "Solid offsets, shells and thickening"
        }
        "no direct offset_faces mapping"
        | "no direct delete_faces mapping"
        | "no direct move_faces mapping"
        | "no direct draft mapping" => "Face edits and draft",
        "no direct sweep_path constructor" | "sweep needs separate bend radii" => "Sweeps",
        "no direct difference_all mapping" | "no direct union_all mapping" => "Batch Booleans",
        "no direct transform mapping"
        | "no direct affine mapping"
        | "STEP placement requires a proper rigid motion" => "Transforms",
        "no direct sew mapping" => "STEP face sewing",
        "no direct box constructor"
        | "no direct cone constructor"
        | "no direct sphere constructor"
        | "no direct torus constructor" => "Direct primitives",
        "no direct full_round mapping" => "Fillets and chamfers",
        other
            if other.starts_with("no direct fillet_")
                || other.starts_with("no direct chamfer_") =>
        {
            "Fillets and chamfers"
        }
        _ => panic!("Unclassified gap {gap}"),
    }
}

fn family_review(cases: &str) {
    let mut all = BTreeMap::new();
    let mut families = BTreeMap::new();
    let mut areas = BTreeMap::new();
    let mut requests = BTreeMap::new();
    let mut ids = BTreeSet::new();
    for line in cases.lines().skip(1) {
        let fields: Vec<_> = line.split(',').collect();
        let [id, _, _, _, review, _, _, _, family, request, programs, gap] = fields[..] else {
            panic!("{line}")
        };
        assert!(ids.insert(id));
        *all.entry(family).or_insert(0usize) += 1;
        if !review.starts_with("B - ") {
            continue;
        }
        let group = area(gap);
        let key = if gap.is_empty() {
            "point contact in outline"
        } else {
            gap
        };
        *requests
            .entry(request)
            .or_insert_with(BTreeMap::new)
            .entry(key)
            .or_insert(0usize) += 1;
        let status = if gap.is_empty() {
            assert_ne!(programs, "0");
            2
        } else if programs == "0" {
            0
        } else {
            1
        };
        let row = families
            .entry(family)
            .or_insert(([0usize; 3], BTreeMap::new()));
        row.0[status] += 1;
        *row.1.entry(key).or_insert(0usize) += 1;
        let area_row = areas.entry(group).or_insert(([0usize; 3], BTreeSet::new()));
        area_row.0[status] += 1;
        area_row.1.insert(family);
    }
    let sum = |a: &[usize; 3]| a.iter().sum::<usize>();
    let mut ranked: Vec<_> = areas.into_iter().collect();
    ranked.sort_by_key(|(_, v)| std::cmp::Reverse(sum(&v.0)));
    let total: usize = ranked.iter().map(|(_, v)| sum(&v.0)).sum();
    let mut rows: Vec<_> = families.into_iter().collect();
    rows.sort_by_key(|(_, v)| std::cmp::Reverse(sum(&v.0)));
    assert_eq!(total, rows.iter().map(|(_, v)| sum(&v.0)).sum::<usize>());
    let whole = rows.iter().filter(|(f, v)| all[f] == sum(&v.0)).count();
    println!("# Open evidence questions by Springcraft family\n");
    println!(
        "{} of {} IDs are in B. They cover all cases in {} families and part of another {}. Public evidence has yet to establish a faithful expression or exclude one. See the [case records](cases.csv) and [individual gaps](evidence-gaps.md).\n",
        total,
        ids.len(),
        whole,
        rows.len() - whole
    );
    println!(
        "Each case counts once at its first missing operation. Families can span several rows. None, partial and full describe the availability of standalone programs. A full source can still depend on an unresolved interpretation.\n"
    );
    println!(
        "| First obstacle | Cases | Share | Families touched | None | Partial | Full |\n|---|---:|---:|---:|---:|---:|---:|"
    );
    for (name, (n, fs)) in ranked {
        println!(
            "| {name} | {} | {:.1}% | {} | {} | {} | {} |",
            sum(&n),
            100. * sum(&n) as f64 / total as f64,
            fs.len(),
            n[0],
            n[1],
            n[2]
        );
    }
    println!("\n## Where the same request encounters different obstacles\n");
    println!(
        "These are the same IDs grouped by requested operation. For example, a two-distance chamfer (chamfer_two) can also depend on a spline, slab or sweep. Count each case once in the first table.\n"
    );
    println!("| Request | Open | First obstacles and counts |\n|---|---:|---|");
    for (request, gaps) in requests {
        if gaps.len() > 1 {
            let count = gaps.values().sum::<usize>();
            let detail = describe(&gaps);
            println!("| {request} | {count} | {detail} |");
        }
    }
    println!();
    println!(
        "## Springcraft families by number of open cases\n\n| Family | Open | Family total | First obstacles and counts |\n|---|---:|---:|---|"
    );
    for (name, (n, gaps)) in rows {
        let detail = describe(&gaps);
        println!("| {name} | {} | {} | {detail} |", sum(&n), all[name]);
    }
}

fn describe(gaps: &BTreeMap<&str, usize>) -> String {
    gaps.iter()
        .map(|(gap, n)| {
            let name = gap
                .trim_start_matches("no direct ")
                .trim_end_matches(" mapping");
            format!("{name} ({n})")
        })
        .collect::<Vec<_>>()
        .join(", ")
}
