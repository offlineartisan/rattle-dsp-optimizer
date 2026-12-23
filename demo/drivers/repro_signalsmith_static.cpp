// Driver compiling directly against upstream Signalsmith-Audio/dsp mix.h.
// Before patch: compiles and demonstrates 50% silent energy loss in Hadamard<float, 3>.
// After patch: rejected at compile time by static_assert("Hadamard size must be a power of 2").
#include <cmath>
#include <cstdio>

#include "mix.h"

static double energy(const float *x, int n) {
    double e = 0.0;
    for (int i = 0; i < n; ++i) e += (double)x[i] * (double)x[i];
    return e;
}

int main() {
    float v[3] = {1.0f, 0.0f, 1.0f};
    double e_in = energy(v, 3);
    signalsmith::mix::Hadamard<float, 3>::inPlace(v);
    double e_out = energy(v, 3);
    std::printf("  static Hadamard<float, 3>: energy %.6f -> %.6f (%.1f%% lost)\n",
                e_in, e_out, 100.0 * (e_in - e_out) / e_in);
    if (std::fabs(e_in - 2.0) > 1e-6 || std::fabs(e_out - 1.0) > 1e-4) {
        std::fprintf(stderr, "ERROR: expected 50%% energy drop in unpatched static Hadamard<3>\n");
        return 1;
    }
    return 0;
}
