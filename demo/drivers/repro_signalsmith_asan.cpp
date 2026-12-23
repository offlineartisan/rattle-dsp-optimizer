// Driver compiling directly against upstream Signalsmith-Audio/dsp mix.h with AddressSanitizer.
#include <cmath>
#include <cstdio>
#include <cstring>
#include <vector>

#include "mix.h"

static double energy(const float *x, int n) {
    double e = 0.0;
    for (int i = 0; i < n; ++i) e += (double)x[i] * (double)x[i];
    return e;
}

int main(int argc, char **argv) {
    bool trigger_oob = (argc == 2 && std::strcmp(argv[1], "--trigger-oob") == 0);
    bool verify_fixed = (argc == 2 && std::strcmp(argv[1], "--verify-fixed") == 0);
    if (!trigger_oob && !verify_fixed) {
        std::fprintf(stderr, "Usage: %s --trigger-oob|--verify-fixed\n", argv[0]);
        return 2;
    }

    if (trigger_oob) {
        // Exact 3-element heap buffer: ASan catches heap-buffer-overflow at mix.h:90.
        std::vector<float> exact3 = {1.0f, 2.0f, 3.0f};
        signalsmith::mix::Hadamard<float> h3(3);
        h3.inPlace(exact3);
        std::fprintf(stderr, "ERROR: ASan did not trap OOB on dynamic Hadamard(3) (out[0]=%.3f)\n", exact3[0]);
        return 0;
    }

    // Power-of-2 static and dynamic Hadamard must remain orthogonal (energy-preserving).
    float s4[4] = {1.0f, 2.0f, -1.0f, 0.5f};
    double e_s4_in = energy(s4, 4);
    signalsmith::mix::Hadamard<float, 4>::inPlace(s4);
    double e_s4_out = energy(s4, 4);

    std::vector<float> d4 = {1.0f, 2.0f, -1.0f, 0.5f};
    double e_d4_in = energy(d4.data(), 4);
    signalsmith::mix::Hadamard<float> h4(4);
    h4.inPlace(d4);
    double e_d4_out = energy(d4.data(), 4);

    // Non-power-of-2 dynamic Hadamard(3) and Hadamard(5) must not read/write OOB under ASan.
    std::vector<float> exact3 = {1.0f, 2.0f, 3.0f};
    signalsmith::mix::Hadamard<float> h3(3);
    h3.inPlace(exact3);

    std::vector<float> exact5 = {1.0f, 2.0f, 3.0f, 4.0f, 5.0f};
    signalsmith::mix::Hadamard<float> h5(5);
    h5.inPlace(exact5);

    std::printf("  dynamic Hadamard(3,5) under ASan: 0 OOB errors\n");
    std::printf("  pow2 Hadamard(4) energy: static %.4f->%.4f, dynamic %.4f->%.4f\n",
                e_s4_in, e_s4_out, e_d4_in, e_d4_out);

    if (std::fabs(e_s4_in - e_s4_out) > 1e-4 || std::fabs(e_d4_in - e_d4_out) > 1e-4) {
        std::fprintf(stderr, "ERROR: pow2 Hadamard(4) energy check failed\n");
        return 1;
    }
    return 0;
}
