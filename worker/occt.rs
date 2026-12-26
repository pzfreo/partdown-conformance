//! One process per worker. The helper can access only measurement requests
//! and paths to compiler exports through this protocol.
use super::{Matrix, Point, R, TOLERANCE};
use brep_protocol::{Refusal, model::Side};
use std::{
    cell::{OnceCell, RefCell},
    fmt::Write as _,
    io::{BufRead, BufReader, Write},
    path::PathBuf,
    process::{Child, ChildStdout, Command, Stdio},
    rc::Rc,
};

pub struct Reader {
    child: Child,
    output: BufReader<ChildStdout>,
    pub version: String,
}

impl Drop for Reader {
    fn drop(&mut self) {
        drop(self.child.stdin.take());
        let _ = self.child.wait();
    }
}

impl Reader {
    pub fn start() -> std::io::Result<Self> {
        let mut child = Command::new(std::env::current_exe()?.with_file_name("occt-measure"))
            .stdin(Stdio::piped())
            .stdout(Stdio::piped())
            .spawn()?;
        let mut output = BufReader::new(child.stdout.take().unwrap());
        let mut version = String::new();
        output.read_line(&mut version)?;
        if !version.starts_with("OCCT ") {
            let _ = child.kill();
            let _ = child.wait();
            return Err(std::io::Error::other("invalid OCCT helper version"));
        }
        Ok(Self {
            child,
            output,
            version: version.trim().to_owned(),
        })
    }
}

type Properties = (f64, f64, Point, Matrix);
pub struct File {
    pub path: PathBuf,
    pub reader: Rc<RefCell<Reader>>,
    pub props: OnceCell<R<Properties>>,
}

impl File {
    pub fn query<T: serde::de::DeserializeOwned>(&self, line: &str) -> R<T> {
        let mut helper = self.reader.borrow_mut();
        let path = self.path.to_str().expect("export path must be UTF-8");
        assert!(!path.contains(['\n', '\r']));
        writeln!(helper.child.stdin.as_mut().unwrap(), "{path}\n{line}")
            .expect("OCCT helper stopped");
        let mut response = String::new();
        helper
            .output
            .read_line(&mut response)
            .expect("reading OCCT response");
        assert!(!response.is_empty(), "OCCT helper exited");
        serde_json::from_str(&response).map_err(|_| {
            Refusal::failed(format!(
                "OCCT {} unavailable",
                line.split_whitespace().next().unwrap()
            ))
        })
    }

    pub fn mass(&self) -> R<(f64, f64)> {
        self.props
            .get_or_init(|| self.query("mass"))
            .clone()
            .map(|(v, a, _, _)| (v, a))
    }
    pub fn moments(&self) -> R<(Option<Point>, Matrix)> {
        let (_, _, center, m) = self.props.get_or_init(|| self.query("mass")).clone()?;
        if (0..3).any(|i| m[i][i] < 0.) {
            return Err(Refusal::failed("OCCT reported negative diagonal inertia"));
        }
        Ok((Some(center), m))
    }
    pub fn closest(&self, points: &[Point]) -> R<Vec<Point>> {
        let mut line = format!("closest {TOLERANCE} {}", points.len());
        for [x, y, z] in points {
            write!(line, " {x} {y} {z}").unwrap();
        }
        let values: Vec<Point> = self.query(&line)?;
        assert_eq!(values.len(), points.len());
        Ok(values)
    }
    pub fn curvature(&self, points: &[Point]) -> R<Vec<Option<[f64; 2]>>> {
        let mut line = format!("curvature {TOLERANCE} {}", points.len());
        for [x, y, z] in points {
            write!(line, " {x} {y} {z}").unwrap();
        }
        let values: Vec<Option<[f64; 2]>> = self.query(&line)?;
        assert_eq!(values.len(), points.len());
        Ok(values)
    }
    pub fn normal(&self, points: &[Point]) -> R<Vec<Option<Point>>> {
        let mut line = format!("normal {TOLERANCE} {}", points.len());
        for [x, y, z] in points {
            write!(line, " {x} {y} {z}").unwrap();
        }
        let values: Vec<Option<Point>> = self.query(&line)?;
        assert_eq!(values.len(), points.len());
        Ok(values)
    }
    pub fn classify(&self, points: &[Point]) -> R<Vec<Side>> {
        let mut line = format!("classify {TOLERANCE} {}", points.len());
        for [x, y, z] in points {
            write!(line, " {x} {y} {z}").unwrap();
        }
        let values: Vec<i8> = self.query(&line)?;
        assert_eq!(values.len(), points.len());
        values
            .into_iter()
            .map(|v| match v {
                1 => Ok(Side::In),
                0 => Ok(Side::On),
                -1 => Ok(Side::Out),
                _ => Err(Refusal::failed("unknown OCCT classification")),
            })
            .collect()
    }
    pub fn hits(&self, rays: &[(Point, Point)]) -> R<Vec<Vec<f64>>> {
        let mut line = format!("hits {TOLERANCE} {}", rays.len());
        for ([x, y, z], [a, b, c]) in rays {
            write!(line, " {x} {y} {z} {a} {b} {c}").unwrap();
        }
        let hits: Vec<Vec<f64>> = self.query(&line)?;
        assert_eq!(hits.len(), rays.len());
        Ok(hits)
    }
}
