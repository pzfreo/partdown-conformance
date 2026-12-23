use springrep::{
    boolean::difference,
    math::{Frame, Vec3},
    primitive::{block, cylinder},
    step,
};
fn main() {
    let f = Frame::new(
        Vec3::new(2.9708912518729447, -1.1729508507945585, -2.124661913178053),
        Vec3::new(0.73872415694921, -0.3468749134806844, 0.5778965429360577),
        Vec3::new(0.4477572252162675, 0.8934261413260833, -0.03609982357040381),
    )
    .unwrap();
    let g = Frame::new(
        Vec3::new(6.552454976524743, -0.5496228070254445, 2.32324359797091),
        Vec3::new(-0.5037857552633934, 0.2854251642601845, 0.8153112218047406),
        Vec3::new(0.8638286362431453, 0.16646025139125065, 0.47549034891685166),
    )
    .unwrap();
    let stock = block(&f, Vec3::new(10., 10., 10.), "stock").unwrap();
    for (name, shift) in [("touch", 0.), ("inward", 0.001), ("outward", -0.001)] {
        let tool = Frame::new(g.origin + f.x * shift, g.z, g.x).unwrap();
        let cut = cylinder(&tool, 2., 6.000000000000001, "tool").unwrap();
        let solid = difference(&stock, &cut).unwrap();
        std::fs::write(format!("{name}.step"), step::write(&solid, name).unwrap()).unwrap();
    }
}
