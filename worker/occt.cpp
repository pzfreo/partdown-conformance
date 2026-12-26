// Optional read-only OCCT measurement process. Receives only exported STEP
// filenames and measurement queries. No source, expected values or case IDs.
#include <BRepAdaptor_Surface.hxx>
#include <BRepTopAdaptor_TopolTool.hxx>
#include <Geom_Plane.hxx>
#include <GeomInt_LineConstructor.hxx>
#include <IntPatch_Intersection.hxx>
#include <IntPatch_GLine.hxx>
#include <ElCLib.hxx>
#include <HLRBRep_Algo.hxx>
#include <HLRBRep_Data.hxx>
#include <HLRAlgo_EdgeIterator.hxx>
#include <cmath>
#include <BRepBndLib.hxx>
#include <BRepClass_FaceClassifier.hxx>
#include <BRep_Tool.hxx>
#include <GeomAPI_ProjectPointOnSurf.hxx>
#include <GeomAPI_ProjectPointOnCurve.hxx>
#include <limits>
#include <GeomLProp_SLProps.hxx>
#include <TopoDS.hxx>
#include <BRepCheck_Analyzer.hxx>
#include <BRepCheck.hxx>
#include <BRepCheck_Result.hxx>
#include <BRepClass3d_SolidClassifier.hxx>
#include <BRepGProp.hxx>
#include <Bnd_Box.hxx>
#include <GProp_GProps.hxx>
#include <IntCurvesFace_ShapeIntersector.hxx>
#include <STEPControl_Reader.hxx>
#include <Standard_Version.hxx>
#include <TopExp_Explorer.hxx>
#include <gp_Lin.hxx>
#include <iostream>
#include <iomanip>
#include <memory>
#include <sstream>
#include <string>
#include <vector>
#ifdef __linux__
#include <sys/prctl.h>
#include <csignal>
#endif

static constexpr double integration = 1e-10;

static void require(bool ok) {
    if (!ok) throw std::runtime_error("OCCT measurement unavailable");
}

static TopoDS_Shape read_export(const std::string& path) {
    STEPControl_Reader reader;
    require(reader.ReadFile(path.c_str()) == IFSelect_RetDone);
    const auto roots = reader.NbRootsForTransfer();
    require(roots > 0 && reader.TransferRoots() == roots);
    auto shape = reader.OneShape();
    require(!shape.IsNull() && TopExp_Explorer(shape, TopAbs_SOLID).More());
    return shape;
}

static gp_Pnt point(std::istream& in) {
    double x,y,z;
    require(bool(in >> x >> y >> z));
    return gp_Pnt(x,y,z);
}

// Query each trimmed face against an unbounded measurement plane. Keep the
// reader's intervals verbatim. No section solid, wire or edge is constructed.
static void section(const TopoDS_Shape& s, std::istream& in, std::ostream& out) {
    const auto origin = point(in);
    const gp_Dir normal(point(in).XYZ());
    double tolerance, chord;
    require(bool(in >> tolerance >> chord) && tolerance > 0 && chord > 0);
    Handle(GeomAdaptor_Surface) plane = new GeomAdaptor_Surface(new Geom_Plane(origin, normal));
    Handle(Adaptor3d_TopolTool) domain = new Adaptor3d_TopolTool(plane);
    out << '[';
    bool first = true;
    for (TopExp_Explorer it(s, TopAbs_FACE); it.More(); it.Next()) {
        auto face = TopoDS::Face(it.Current());
        Handle(BRepAdaptor_Surface) surface = new BRepAdaptor_Surface(face);
        Handle(BRepTopAdaptor_TopolTool) bounds = new BRepTopAdaptor_TopolTool(surface);
        Handle(GeomAdaptor_Surface) support = new GeomAdaptor_Surface(BRep_Tool::Surface(face));
        IntPatch_Intersection cuts;
        cuts.Perform(surface, bounds, plane, domain, tolerance, tolerance);
        require(cuts.IsDone());
        GeomInt_LineConstructor intervals;
        intervals.Load(bounds, domain, support, plane);
        for (int j = 1; j <= cuts.NbLines(); ++j) {
            const auto line = Handle(IntPatch_GLine)::DownCast(cuts.Line(j));
            require(!line.IsNull());
            intervals.Perform(line);
            require(intervals.IsDone());
            double radius = 0;
            switch (line->ArcType()) {
                case IntPatch_Lin: break;
                case IntPatch_Circle: radius = line->Circle().Radius(); break;
                case IntPatch_Ellipse: radius = line->Ellipse().MajorRadius(); break;
                default: throw std::runtime_error("unsupported section curve");
            }
            for (int k = 1; k <= intervals.NbParts(); ++k) {
                double a,b;
                intervals.Part(k,a,b);
                // Intersecting two support planes can yield a whole line
                // outside a bounded planar trim. Check the face domain.
                if (line->ArcType() == IntPatch_Lin && Precision::IsInfinite(a) &&
                    Precision::IsInfinite(b) && surface->GetType() == GeomAbs_Plane) {
                    const BRepClass_FaceClassifier test(face,line->Line().Location(),tolerance);
                    if (test.State()==TopAbs_OUT) continue;
                }
                require(!Precision::IsInfinite(a) && !Precision::IsInfinite(b));
                // A ledge meeting the plane can give a line *inside* the
                // section. The closed solid occupies both sides there.
                // Classify within the query plane without moving endpoints.
                if (line->ArcType() == IntPatch_Lin) {
                    const auto axis = line->Line();
                    const auto mid = ElCLib::Value((a+b)/2, axis);
                    const auto across = normal.Crossed(axis.Direction());
                    auto occupied = [&](double offset) {
                        auto probe = mid.Translated(gp_Vec(across) * offset);
                        for (TopExp_Explorer solid(s, TopAbs_SOLID); solid.More(); solid.Next()) {
                            BRepClass3d_SolidClassifier test(solid.Current(), probe, tolerance);
                            require(test.State() != TopAbs_UNKNOWN);
                            if (test.State() == TopAbs_IN || test.State() == TopAbs_ON) return true;
                        }
                        return false;
                    };
                    const double delta = 32 * tolerance;
                    if (occupied(delta) && occupied(-delta) &&
                        occupied(2*delta) && occupied(-2*delta)) continue;
                }
                const double count = std::ceil(std::abs(b-a)*std::sqrt(radius/(8*chord)));
                require(count <= 1000000);
                const int n = std::max(radius > 0 ? 4 : 1, int(count));
                if (!first) out << ',';
                first = false;
                out << '[';
                for (int l = 0; l <= n; ++l) {
                    const double u = a + (b-a)*l/n;
                    const auto p = line->ArcType() == IntPatch_Lin ? ElCLib::Value(u,line->Line())
                        : line->ArcType() == IntPatch_Circle ? ElCLib::Value(u,line->Circle())
                        : ElCLib::Value(u,line->Ellipse());
                    if (l) out << ',';
                    out << '[' << p.X() << ',' << p.Y() << ',' << p.Z() << ']';
                }
                out << ']';
            }
        }
    }
    out << ']';
}

// Read the visibility intervals directly. No projected B-rep is built.
static void drawing(const TopoDS_Shape& s, std::istream& in, std::ostream& out) {
    const gp_Dir toward(point(in).XYZ());
    const gp_Dir across(point(in).XYZ());
    double tolerance;
    require(bool(in >> tolerance) && tolerance > 0);
    const HLRAlgo_Projector view(gp_Ax2(gp::Origin(), toward, across));
    Handle(HLRBRep_Algo) algo = new HLRBRep_Algo;
    algo->Projector(view);
    algo->Add(s);
    algo->Update();
    algo->Hide();
    const auto data = algo->DataStructure();
    out << '[';
    for (bool visible : {true, false}) {
        if (!visible) out << ',';
        out << '[';
        bool first = true;
        for (int i = 1; i <= data->NbEdges(); ++i) {
            auto& edge = data->EDataArray()(i);
            if (edge.Vertical() || edge.RgNLine()) continue;
            const auto& curve = edge.Geometry().GetCurve();
            HLRAlgo_EdgeIterator it;
            if (visible) it.InitVisible(edge.Status());
            else it.InitHidden(edge.Status());
            while (visible ? it.MoreVisible() : it.MoreHidden()) {
                double a, b;
                float ta, tb;
                if (visible) {
                    it.Visible(a, ta, b, tb);
                    it.NextVisible();
                } else {
                    it.Hidden(a, ta, b, tb);
                    it.NextHidden();
                }
                // Orthographic projection cannot increase chordal error.
                // For a conic bound |C''| by the larger radius.
                double radius = 0;
                switch (curve.GetType()) {
                    case GeomAbs_Line: break;
                    case GeomAbs_Circle: radius = curve.Circle().Radius(); break;
                    case GeomAbs_Ellipse: radius = curve.Ellipse().MajorRadius(); break;
                    default: throw std::runtime_error("unsupported drawing curve");
                }
                const double count = std::ceil(std::abs(b-a)*std::sqrt(radius/(8*tolerance)));
                require(count <= 1000000);
                const int n = std::max(1, int(count));
                if (!first) out << ',';
                first = false;
                out << '[';
                for (int j = 0; j <= n; ++j) {
                    gp_Pnt2d p;
                    view.Project(curve.Value(a + (b-a)*j/n), p);
                    if (j) out << ',';
                    out << '[' << p.X() << ',' << p.Y() << ']';
                }
                out << ']';
            }
        }
        out << ']';
    }
    out << ']';
}

static void measure(const TopoDS_Shape& s, std::istream& in, std::ostream& out) {
    std::string op;
    in >> op;
    if (op == "section") {
        section(s, in, out);
    } else if (op == "project") {
        drawing(s, in, out);
    } else if (op == "load_trace") {
        // Diagnostic handshake after read_export, before validity or mass queries.
        out << "true";
    } else if (op == "check") {
        out << (BRepCheck_Analyzer(s, true).IsValid() ? "[]" : "[\"OCCT invalid B-rep\"]");
    } else if (op == "wire_trace") {
        // Diagnostic only. Report wire errors in the context of their parent face.
        BRepCheck_Analyzer analyzer(s, true);
        int face = 0;
        bool first = true;
        out << "[";
        for (TopExp_Explorer f(s, TopAbs_FACE); f.More(); f.Next()) {
            ++face;
            int wire = 0;
            for (TopExp_Explorer w(f.Current(), TopAbs_WIRE); w.More(); w.Next()) {
                ++wire;
                const auto& result = analyzer.Result(w.Current());
                require(!result.IsNull());
                for (result->InitContextIterator(); result->MoreShapeInContext();
                     result->NextShapeInContext()) {
                    if (!result->ContextualShape().IsSame(f.Current())) continue;
                    for (auto code : result->StatusOnShape()) {
                        if (code == BRepCheck_NoError) continue;
                        if (!first) out << ',';
                        first = false;
                        std::ostringstream name;
                        BRepCheck::Print(code, name);
                        std::string status;
                        std::istringstream(name.str()) >> status;
                        out << R"({"face":)" << face << R"(,"wire":)" << wire
                            << R"(,"status":")" << status << R"("})";
                    }
                }
            }
        }
        out << "]";
    } else if (op == "mass_trace") {
        // Read-only diagnostic, never requested by the scoring worker.
        // Preserve signed and zero values rejected by the normal mass query.
        GProp_GProps volume;
        double error = BRepGProp::VolumePropertiesGK(s, volume, integration, true, true, true, true);
        out << R"({"integration_return":)" << error << R"(,"signed_volume":)"
            << volume.Mass() << R"(,"faces":[)";
        bool first = true;
        for (TopExp_Explorer ex(s, TopAbs_FACE); ex.More(); ex.Next()) {
            GProp_GProps area;
            BRepGProp::SurfaceProperties(ex.Current(), area, integration);
            auto surface = BRep_Tool::Surface(TopoDS::Face(ex.Current()));
            require(!surface.IsNull());
            if (!first) out << ',';
            first = false;
            out << R"({"surface":")" << surface->DynamicType()->Name()
                << R"(","area":)" << area.Mass() << '}';
        }
        out << "]}";
    } else if (op == "mass") {
        GProp_GProps volume, area;
        require(BRepGProp::VolumePropertiesGK(s, volume, integration, true, true, true, true) >= 0);
        BRepGProp::SurfaceProperties(s, area, integration);
        require(volume.Mass() > 0 && area.Mass() > 0);
        auto c = volume.CentreOfMass();
        auto m = volume.MatrixOfInertia();
        out << '[' << volume.Mass() << ',' << area.Mass() << ",[" << c.X() << ',' << c.Y() << ',' << c.Z() << "],[";
        for (int i=1; i<=3; ++i) {
            if (i>1) out << ',';
            out << '[' << m(i,1) << ',' << m(i,2) << ',' << m(i,3) << ']';
        }
        out << "]]";
    } else if (op == "bounds") {
        Bnd_Box b;
        BRepBndLib::AddOptimal(s,b,false,false);
        double x,y,z,X,Y,Z;
        b.Get(x,y,z,X,Y,Z);
        out << "[[" << x << ',' << y << ',' << z << "],[" << X << ',' << Y << ',' << Z << "]]";
    } else {
        double tolerance;
        size_t n;
        require(bool(in >> tolerance >> n) && tolerance > 0);
        out << '[';
        if (op == "closest" || op == "curvature") {
            for (size_t i=0; i<n; ++i) {
                const auto p = point(in);
                gp_Pnt best;
                double distance = std::numeric_limits<double>::infinity();
                auto consider = [&](const gp_Pnt& q) {
                    const double d = p.Distance(q);
                    if (d < distance) { best = q; distance = d; }
                };
                if (op == "closest") {
                    for (TopExp_Explorer ex(s, TopAbs_SOLID); ex.More(); ex.Next()) {
                        BRepClass3d_SolidClassifier classifier(ex.Current(), p, tolerance);
                        require(classifier.State() != TopAbs_UNKNOWN);
                        if (classifier.State() != TopAbs_OUT) consider(p);
                    }
                }
                for (TopExp_Explorer ex(s, TopAbs_FACE); ex.More(); ex.Next()) {
                    const auto face = TopoDS::Face(ex.Current());
                    GeomAPI_ProjectPointOnSurf projection(p, BRep_Tool::Surface(face));
                    for (int j=1; j<=projection.NbPoints(); ++j) {
                        double u, v;
                        projection.Parameters(j,u,v);
                        BRepClass_FaceClassifier test(face, gp_Pnt2d(u,v), tolerance);
                        if (test.State() == TopAbs_IN || test.State() == TopAbs_ON)
                            consider(projection.Point(j));
                    }
                }
                for (TopExp_Explorer ex(s, TopAbs_EDGE); ex.More(); ex.Next()) {
                    double a,b;
                    auto curve = BRep_Tool::Curve(TopoDS::Edge(ex.Current()),a,b);
                    if (curve.IsNull()) continue;
                    GeomAPI_ProjectPointOnCurve projection(p,curve,a,b);
                    if (projection.NbPoints()) consider(projection.NearestPoint());
                }
                for (TopExp_Explorer ex(s, TopAbs_VERTEX); ex.More(); ex.Next())
                    consider(BRep_Tool::Pnt(TopoDS::Vertex(ex.Current())));
                require(std::isfinite(distance));
                if (i) out << ',';
                if (op == "curvature") {
                    gp_Dir normal;
                    bool found = false, unique = true;
                    double high = 0, low = 0;
                    for (TopExp_Explorer ex(s, TopAbs_FACE); ex.More(); ex.Next()) {
                        const auto face = TopoDS::Face(ex.Current());
                        const auto surface = BRep_Tool::Surface(face);
                        GeomAPI_ProjectPointOnSurf projection(best, surface);
                        if (!projection.NbPoints() || projection.LowerDistance() > tolerance) continue;
                        double u, v;
                        projection.LowerDistanceParameters(u, v);
                        BRepClass_FaceClassifier test(face, gp_Pnt2d(u,v), tolerance);
                        if (test.State() != TopAbs_IN && test.State() != TopAbs_ON) continue;
                        GeomLProp_SLProps props(surface, u, v, 2, Precision::Confusion());
                        if (!props.IsNormalDefined() || !props.IsCurvatureDefined()) { unique = false; break; }
                        auto next = props.Normal();
                        const bool reversed = face.Orientation() == TopAbs_REVERSED;
                        if (reversed) next.Reverse();
                        if (found && (next.XYZ() - normal.XYZ()).Modulus() > tolerance) {
                            unique = false;
                            break;
                        }
                        // OCCT uses the negative of the outward normal derivative.
                        high = reversed ? props.MaxCurvature() : -props.MinCurvature();
                        low = reversed ? props.MinCurvature() : -props.MaxCurvature();
                        normal = next;
                        found = true;
                    }
                    if (found && unique) out << '[' << high << ',' << low << ']';
                    else out << "null";
                    continue;
                }
                out << '[' << best.X() << ',' << best.Y() << ',' << best.Z() << ']';
            }
        } else if (op == "normal") {
            for (size_t i=0; i<n; ++i) {
                const auto p = point(in);
                gp_Dir normal;
                bool found = false, unique = true;
                for (TopExp_Explorer ex(s, TopAbs_FACE); ex.More(); ex.Next()) {
                    const auto face = TopoDS::Face(ex.Current());
                    const auto surface = BRep_Tool::Surface(face);
                    GeomAPI_ProjectPointOnSurf projection(p, surface);
                    if (!projection.NbPoints() || projection.LowerDistance() > tolerance) continue;
                    double u, v;
                    projection.LowerDistanceParameters(u, v);
                    BRepClass_FaceClassifier test(face, gp_Pnt2d(u,v), tolerance);
                    if (test.State() != TopAbs_IN && test.State() != TopAbs_ON) continue;
                    GeomLProp_SLProps props(surface, u, v, 1, Precision::Confusion());
                    if (!props.IsNormalDefined()) { unique = false; break; }
                    auto next = props.Normal();
                    if (face.Orientation() == TopAbs_REVERSED) next.Reverse();
                    if (found && (next.XYZ() - normal.XYZ()).Modulus() > tolerance) {
                        unique = false;
                        break;
                    }
                    normal = next;
                    found = true;
                }
                if (i) out << ',';
                if (found && unique)
                    out << '[' << normal.X() << ',' << normal.Y() << ',' << normal.Z() << ']';
                else out << "null";
            }
        } else if (op == "classify") {
            std::vector<std::unique_ptr<BRepClass3d_SolidClassifier>> tests;
            for (TopExp_Explorer ex(s, TopAbs_SOLID); ex.More(); ex.Next())
                tests.emplace_back(std::make_unique<BRepClass3d_SolidClassifier>(ex.Current()));
            for (size_t i=0; i<n; ++i) {
                const auto p = point(in);
                auto state = TopAbs_OUT;
                for (auto& test : tests) {
                    test->Perform(p,tolerance);
                    require(test->State() != TopAbs_UNKNOWN);
                    if (test->State() == TopAbs_IN) { state = TopAbs_IN; break; }
                    if (test->State() == TopAbs_ON) state = TopAbs_ON;
                }
                if (i) out << ',';
                out << (state == TopAbs_IN ? 1 : state == TopAbs_ON ? 0 : -1);
            }
        } else {
            require(op == "hits");
            IntCurvesFace_ShapeIntersector query;
            query.Load(s,tolerance);
            for (size_t i=0; i<n; ++i) {
                const auto p = point(in);
                const gp_Dir d(point(in).XYZ());
                query.Perform(gp_Lin(p,d),0,RealLast());
                require(query.IsDone());
                if (i) out << ',';
                out << '[';
                for (int j=1; j<=query.NbPnt(); ++j) {
                    if (j>1) out << ',';
                    out << query.WParameter(j);
                }
                out << ']';
            }
        }
        out << ']';
    }
}

int main() {
#ifdef __linux__
    // Remote may kill a worker at its call deadline. End its reader too.
    if (prctl(PR_SET_PDEATHSIG, SIGTERM) != 0) return 1;
#endif
    // Keep reader diagnostics off the response channel.
    std::ostream reply(std::cout.rdbuf());
    std::cout.rdbuf(std::cerr.rdbuf());
    reply << "OCCT " OCC_VERSION_COMPLETE << std::endl;
    std::string path, query, previous;
    TopoDS_Shape shape;
    while (std::getline(std::cin,path) && std::getline(std::cin,query)) {
        try {
            if (previous != path) {
                shape = read_export(path);
                previous = path;
            }
            std::istringstream in(query);
            std::ostringstream out;
            out << std::setprecision(17);
            measure(shape,in,out);
            reply << out.str() << std::endl;
        } catch (const Standard_Failure& e) {
            std::cerr << e.GetMessageString() << '\n';
            reply << "null" << std::endl;
        } catch (const std::exception& e) {
            std::cerr << e.what() << '\n';
            reply << "null" << std::endl;
        }
    }
}
