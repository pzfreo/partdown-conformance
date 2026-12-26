//! Report disjoint latest assessments and the build-only fallback subset.
use std::{
    collections::{BTreeMap, BTreeSet},
    fs,
};

fn main() {
    let index = fs::read_to_string("results/cases.csv").unwrap();
    let mut ids = BTreeSet::new();
    let mut groups = BTreeMap::new();
    let mut probes = BTreeMap::new();
    for row in index.lines().skip(1) {
        let fields: Vec<_> = row.split(',').collect();
        let [
            id,
            language,
            worker,
            judge,
            review,
            record,
            _,
            probe,
            family,
            ..,
        ] = fields[..]
        else {
            panic!("{row}")
        };
        assert!(ids.insert(id));
        let selection = if matches!(
            record,
            "pilot24/retest/record.json"
                | "round24/retest/record.json"
                | "pilot44/retest/record.json"
                | "round44/retest/record.json"
        ) {
            "normal queries enabled"
        } else if record.contains("/main1ce7/") {
            "crowned bar fillets"
        } else if record.contains("/assembly/") {
            "interference enabled"
        } else if record.contains("/tube-repeat/") {
            "translated cylinder pattern"
        } else if record.contains("/translated/") {
            "translated extrusion pattern"
        } else if record.contains("/polygon/") {
            "polygon with repeated vertex"
        } else if record.contains("/closing/") {
            "inward offset flush with shelf"
        } else if record.contains("/closed-rim/") {
            "equal radii on a closed rim"
        } else if record.contains("/one-wall/") {
            "setback with one selected wall"
        } else if record.contains("/single/") {
            "one radius for one chain"
        } else if record.contains("/side/") {
            "inward side offsets"
        } else if record.contains("/left/") {
            "left-handed axial twist"
        } else if record.contains("/plane/") {
            "split in plane coordinates"
        } else if record.contains("/rigid/") {
            "standalone matrix placement"
        } else if record.contains("/parabolic/") {
            "symmetric parabolic segments"
        } else if record.contains("/tube/mixed/") {
            "native off-axis fillets and random chains"
        } else if record.contains("/tube/pins/") {
            "native fitted pins"
        } else if record.contains("/tube/voids/") {
            "native pins and horn crossings"
        } else if record.contains("/tube/junctions/") {
            "native cylinder junction fillets"
        } else if record.contains("/tube/clearance/") {
            "native cutters and clearance pairs"
        } else if record.contains("/tube/bounds/") {
            "native cylinder bounds and identities"
        } else if record.contains("/tube/queries/") {
            "native cylinder queries"
        } else if record.contains("/tube/ends/") {
            "native cylinder end treatments"
        } else if record.contains("/tube/rods/") {
            "native rods"
        } else if record.contains("/tube/crossings/") {
            "native crossing cylinders"
        } else if record.contains("/tube/rims/") {
            "direct cylinders before rim finishes"
        } else if record.contains("/tube/fillets/") {
            "direct cylinders before filleting"
        } else if record.contains("/tube/chains/") {
            "direct cylinders in Boolean chains"
        } else if record.contains("/tube/") {
            "direct cylinder pairs"
        } else if record.contains("/center/") {
            "common arc centre"
        } else if record.contains("/main2e65/") {
            "terminal bends and crossings"
        } else if record.contains("/main30aa/") {
            "post-release issue retest"
        } else if record.contains("/axis/") {
            "elliptical axis crossing"
        } else if record.contains("/clipped/") {
            "clipped ellipse profiles"
        } else if record.contains("/residual/") || record.contains("/residual-extra/") {
            "boundary measurements"
        } else if record.contains("/membership/") {
            "oriented membership"
        } else if record.contains("/spindle/") {
            "spindle membership"
        } else if record.contains("/point-retest/") {
            "pole quadrature and membership"
        } else if record.contains("/pole/") {
            "pole quadrature"
        } else if record.contains("/visibility/") {
            "rim visibility measured"
        } else if record.contains("/straight/") {
            "straight section intervals"
        } else if record.contains("/radial/") {
            "trimmed ray sections"
        } else if record.contains("/sections/") || record.contains("/curved/") {
            "section enabled"
        } else if record.contains("117/spheres/") {
            "display deviation checked"
        } else if record.contains("117/retest/") {
            "display enabled"
        } else if record.contains("116/retest/") {
            "projection enabled"
        } else if record.contains("118/retest/") || record.contains("86/retest/") {
            "placement enabled"
        } else if record.contains("/retest/") {
            "retest"
        } else {
            "initial"
        };
        for scope in ["All families", family] {
            let counts = groups
                .entry((scope, language, worker, selection))
                .or_insert([0usize; 11]);
            counts[match judge {
                "pass" => 0,
                "fail" => 1,
                "refused" => 2,
                "unsupported" => 3,
                "timeout" => 4,
                _ => panic!("{row}"),
            }] += 1;
            counts[match review {
                "Pass" => 5,
                "PartUp issue" => 6,
                "B - No public evidence either way" => 7,
                "Under review" => 8,
                "Harness measurement pending" => 9,
                _ => panic!("{row}"),
            }] += 1;
            if !probe.is_empty() {
                counts[10] += 1;
                *probes.entry((scope, probe)).or_insert(0usize) += 1;
            }
        }
    }
    assert_eq!(ids.len(), 5217);
    println!("# Latest assessments by language and worker\n");
    println!(
        "Each [case](cases.csv) contributes once to the first table. Retests replace earlier marks. The selections differ, so the rows cannot measure relative release performance. The last column counts overlapping IDs with a separate Partdown 3 build attempt.\n"
    );
    for aggregate in [true, false] {
        if !aggregate {
            println!("\n## Breakdown of the same selections by family\n");
        }
        println!(
            "| Family | Partdown | Worker | Selection | IDs | Raw pass | Fail | Refused | Unsupported | Timeout | Reviewed pass | PartUp issue | B | Pending | Harness | Also tried v3 |"
        );
        println!("|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|");
        for (&(scope, language, worker, selection), counts) in &groups {
            if (scope == "All families") != aggregate {
                continue;
            }
            let total: usize = counts[..5].iter().sum();
            assert_eq!(total, counts[5..10].iter().sum::<usize>());
            print!("| {scope} | {language} | {worker} | {selection} | {total} |");
            for n in counts {
                print!(" {n} |")
            }
            println!();
        }
        if aggregate {
            println!(
                "\nB means the public evidence leaves the question open. The [review](README.md) explains the loft failures held in B and the compiler issues with raw unsupported marks.\n"
            );
            println!(
                "## Latest Partdown 3 diagnostics\n\nThe [32 fallback probes](../pilots/v3/README.md) include 27 [original attempts](../pilots/v3/outcomes.csv) retested on 2e65acf4 and five additional shells. The 14 measured shells cover canonical stock only. The 18 selector diagnostics record build rejections. None has a Springcraft judge mark. Family rows break down the same totals.\n"
            );
            println!("| Family | Latest PartUp diagnostic | IDs |\n|---|---|---:|");
            for ((scope, probe), n) in &probes {
                println!("| {scope} | {probe} | {n} |")
            }
        }
    }
}
