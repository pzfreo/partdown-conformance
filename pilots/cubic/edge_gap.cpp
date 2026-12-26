// Secondary read-only measurement of point-to-edge distances on STEP stock.
#include <STEPControl_Reader.hxx>
#include <BRep_Tool.hxx>
#include <TopoDS.hxx>
#include <TopExp_Explorer.hxx>
#include <GeomAPI_ProjectPointOnCurve.hxx>
#include <iostream>
#include <iomanip>
#include <cmath>
#include <limits>

int main(){
    std::string path;
    double x,y,z;
    while (std::cin >> path >> x >> y >> z) {
        STEPControl_Reader reader;
        if (reader.ReadFile(path.c_str()) != IFSelect_RetDone || !reader.TransferRoots()) return 1;
        const gp_Pnt point(x,y,z);
        const auto stock = reader.OneShape();
        double best = std::numeric_limits<double>::infinity();
        for (TopExp_Explorer it(stock,TopAbs_EDGE); it.More(); it.Next()) {
            double a,b;
            auto curve = BRep_Tool::Curve(TopoDS::Edge(it.Current()),a,b);
            if (curve.IsNull()) continue;
            GeomAPI_ProjectPointOnCurve projection(point,curve,a,b);
            if (projection.NbPoints()) best = std::min(best,projection.LowerDistance());
            for (auto t : {a,b}) best = std::min(best,point.Distance(curve->Value(t)));
        }
        if (!std::isfinite(best)) return 2;
        std::cout << std::setprecision(17) << best << '\n';
    }
}
