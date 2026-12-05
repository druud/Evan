// Core of the field model (B125): pressure of baffled-piston elements at points, direct plus reflected on the rigid glass, multithreaded.
// Built by make_model.py as libfieldcore.so (g++ -O3 -fopenmp -shared -fPIC); same physics as green() and field() there.
#include <cmath>
#include <complex>

typedef std::complex<double> cd;

static inline double j1_over_x(double x) {   // J1(x)/x, Abramowitz and Stegun 9.4.4 and 9.4.6
    double ax = std::fabs(x);
    if (ax <= 3.0) {
        double y = (ax / 3.0) * (ax / 3.0);
        return 0.5 + y * (-0.56249985 + y * (0.21093573 + y * (-0.03954289 + y * (0.00443319 + y * (-0.00031761 + y * 0.00001109)))));
    }
    double t = 3.0 / ax;
    double f1 = 0.79788456 + t * (0.00000156 + t * (0.01659667 + t * (0.00017105 + t * (-0.00249511 + t * (0.00113653 - t * 0.00020033)))));
    double th = ax - 2.35619449 + t * (0.12499612 + t * (0.00005650 + t * (-0.00637879 + t * (0.00074348 + t * (0.00079824 - t * 0.00029166)))));
    return f1 * std::cos(th) / std::sqrt(ax) / ax;
}

static inline cd elem(const double* p, const double* e, const double* a, const double* n,
                      double k, double alpha, double amp, double ka, double refl) {
    double d0 = p[0] - e[0], d1 = p[1] - e[1], d2 = p[2] - e[2];
    if (n && -(d0 * n[0] + d1 * n[1] + d2 * n[2]) <= 0.0) return cd(0.0, 0.0);   // element below the tangent plane at the point
    double r = std::sqrt(d0 * d0 + d1 * d1 + d2 * d2);
    double c = (d0 * a[0] + d1 * a[1] + d2 * a[2]) / r;
    if (c <= 0.0) return cd(0.0, 0.0);
    double s = std::sqrt(std::fmax(1.0 - c * c, 0.0));
    double x = ka * s;
    double dir = x < 1e-6 ? 1.0 : 2.0 * j1_over_x(x);
    double m = amp * dir * std::exp(-alpha * r) / r * (n ? 1.0 + refl : 1.0);
    return cd(m * std::cos(k * r), m * std::sin(k * r));
}

extern "C" {

// out[np][ne]: pressure per unit drive; nrm: normals at the points, or null for free field
void green_c(int np_, const double* pts, int ne, const double* ep, const double* ea, const double* nrm,
             double k, double alpha, double amp, double ka, double refl, double* out) {
    cd* o = reinterpret_cast<cd*>(out);
    #pragma omp parallel for schedule(static)
    for (int i = 0; i < np_; ++i)
        for (int j = 0; j < ne; ++j)
            o[(long)i * ne + j] = elem(pts + 3 * i, ep + 3 * j, ea + 3 * j, nrm ? nrm + 3 * i : nullptr, k, alpha, amp, ka, refl);
}

// out[np]: pressure for the complex drive w[ne]
void field_c(int np_, const double* pts, int ne, const double* ep, const double* ea, const double* nrm,
             double k, double alpha, double amp, double ka, double refl, const double* w, double* out) {
    const cd* wc = reinterpret_cast<const cd*>(w);
    cd* o = reinterpret_cast<cd*>(out);
    #pragma omp parallel for schedule(static)
    for (int i = 0; i < np_; ++i) {
        cd acc(0.0, 0.0);
        for (int j = 0; j < ne; ++j)
            if (wc[j] != cd(0.0, 0.0))
                acc += elem(pts + 3 * i, ep + 3 * j, ea + 3 * j, nrm ? nrm + 3 * i : nullptr, k, alpha, amp, ka, refl) * wc[j];
        o[i] = acc;
    }
}

}
