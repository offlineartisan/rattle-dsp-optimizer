// Driver compiling directly against upstream cycfi/q q_lib/include/q/fx/envelope.hpp.
#include <q/fx/envelope.hpp>

#include <cmath>
#include <cstdio>
#include <cstring>

int main(int argc, char **argv) {
    using namespace cycfi::q;
    using namespace cycfi::q::literals;

    bool expect_bug = (argc == 2 && std::strcmp(argv[1], "--expect-bug") == 0);
    bool expect_fixed = (argc == 2 && std::strcmp(argv[1], "--expect-fixed") == 0);
    bool samples = (argc == 2 && std::strcmp(argv[1], "--samples") == 0);
    if (!expect_bug && !expect_fixed && !samples) {
        std::fprintf(stderr, "Usage: %s --expect-bug|--expect-fixed|--samples\n", argv[0]);
        return 2;
    }

    const float sps = 48000.0f;

    // Case 1: short attack (10 us), normal release (10 ms) on 0.5 step
    ar_envelope_follower ar_step(10_us, 10_ms, sps);
    float ar_y0 = ar_step(0.5f);

    // Case 2: short release (10 us) on peak_envelope_follower after 1.0 then 0.0
    peak_envelope_follower peak_env(10_us, sps);
    peak_env(1.0f);
    float peak_y1 = peak_env(0.0f);

    // Case 3: short attack and release (10 us / 10 us) on constant 0.5 step
    ar_envelope_follower ar_fast(10_us, 10_us, sps);
    int non_finite_at = -1;
    float non_finite_val = 0.0f;
    float max_abs = 0.0f;
    float min_val = 1.0f;
    for (int i = 0; i < 60; ++i) {
        float y = ar_fast(0.5f);
        if (samples) std::printf("%.9f\n", y);
        if (!std::isfinite(y)) {
            if (non_finite_at < 0) {
                non_finite_at = i;
                non_finite_val = y;
            }
        } else {
            if (std::fabs(y) > max_abs) max_abs = std::fabs(y);
            if (y < min_val) min_val = y;
        }
    }

    if (samples) return 0;

    if (expect_bug) {
        std::printf("  ar(10us,10ms) sample 0   = %.6f (expected <= 0.500000; 7.54x overshoot)\n", ar_y0);
        std::printf("  peak(10us) sample 1      = %.6f (expected >= 0.000000; negative envelope)\n", peak_y1);
        std::printf("  ar(10us,10us) non-finite = sample %d (%g)\n", non_finite_at, non_finite_val);
        if (!(ar_y0 > 3.7f && peak_y1 < -6.5f && non_finite_at >= 0 && non_finite_at < 60 && !std::isfinite(non_finite_val))) {
            std::fprintf(stderr, "ERROR: expected cycfi/q fast_exp3 blow-up did not reproduce\n");
            return 1;
        }
        return 0;
    }

    // Fixed mode: also verify zero and negative durations stay finite and in range.
    ar_envelope_follower ar_zero(0_us, 0_us, sps);
    float zero_y = ar_zero(0.5f);
    peak_envelope_follower peak_zero(0_us, sps);
    peak_zero(1.0f);
    float peak_zero_y = peak_zero(0.0f);

    std::printf("  ar(10us,10ms) sample 0   = %.6f (finite, in [0, 0.5])\n", ar_y0);
    std::printf("  peak(10us) sample 1      = %.6f (finite, in [0, 1.0])\n", peak_y1);
    std::printf("  ar(10us,10us) 60 samples = finite, range [%.6f, %.6f]\n", min_val, max_abs);

    bool ok = std::isfinite(ar_y0) && ar_y0 >= 0.0f && ar_y0 <= 0.5f
           && std::isfinite(peak_y1) && peak_y1 >= 0.0f && peak_y1 <= 1.0f
           && non_finite_at < 0 && min_val >= 0.0f && max_abs <= 0.500001f
           && std::isfinite(zero_y) && zero_y >= 0.0f && zero_y <= 0.500001f
           && std::isfinite(peak_zero_y) && peak_zero_y >= 0.0f && peak_zero_y <= 1.0f;
    if (!ok) {
        std::fprintf(stderr, "ERROR: patched cycfi/q envelope check failed\n");
        return 1;
    }
    return 0;
}
