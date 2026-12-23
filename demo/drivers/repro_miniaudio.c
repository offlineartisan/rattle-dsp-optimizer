/* Driver compiling directly against upstream mackron/miniaudio miniaudio.h (x86-64 SSE2). */
#define MINIAUDIO_IMPLEMENTATION
#define MA_NO_DEVICE_IO
#define MA_NO_THREADING
#define MA_NO_DECODING
#define MA_NO_ENCODING
#define MA_NO_GENERATION
#define MA_NO_ENGINE
#define MA_NO_NODE_GRAPH
#define MA_NO_RESOURCE_MANAGER
#include "miniaudio.h"

#include <math.h>
#include <stdalign.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

static int16_t safe_ref(float x) {
    if (isnan(x)) return 0;
    if (x < -1.0f) x = -1.0f;
    if (x >  1.0f) x =  1.0f;
    return (int16_t)(x * 32767.0f);
}

int main(int argc, char **argv) {
    int expect_bug = (argc == 2 && strcmp(argv[1], "--expect-bug") == 0);
    int expect_fixed = (argc == 2 && strcmp(argv[1], "--expect-fixed") == 0);
    if (!expect_bug && !expect_fixed) {
        fprintf(stderr, "Usage: %s --expect-bug|--expect-fixed\n", argv[0]);
        return 2;
    }

    alignas(16) float input[16] = {
        -2.0f, -1.0f, 0.0f, 1.0f, 2.0f, 65538.0f, 1.0e9f, INFINITY,
        NAN, -INFINITY, 65538.0f, 1.0e9f, INFINITY, NAN, 0.5f, -0.5f
    };
    alignas(16) int16_t out[16] = {0};

    ma_pcm_f32_to_s16(out, input, 16, ma_dither_mode_none);

    int mismatches = 0;
    for (int i = 0; i < 16; ++i) {
        if (out[i] != safe_ref(input[i])) {
            mismatches++;
        }
    }

    if (expect_bug) {
        printf("  miniaudio %s SSE2: +65538->%d, +1e9->%d, +inf->%d, NaN->%d (%d/16 diverge)\n",
               ma_version_string(), out[5], out[6], out[7], out[8], mismatches);
        if (out[5] != -32768 || out[6] != -32768 || out[7] != -32768 || out[8] != -32768 || mismatches < 10) {
            fprintf(stderr, "ERROR: expected SSE2 sign inversion (-32768) did not reproduce\n");
            return 1;
        }
        return 0;
    }

    printf("  miniaudio %s SSE2: +65538->%d, +1e9->%d, +inf->%d, NaN->%d (%d/16 match clipped spec)\n",
           ma_version_string(), out[5], out[6], out[7], out[8], 16 - mismatches);
    if (mismatches != 0) {
        for (int i = 0; i < 16; ++i) {
            int16_t ref = safe_ref(input[i]);
            if (out[i] != ref) {
                fprintf(stderr, "ERROR: idx=%d input=%g got=%d expected=%d\n", i, input[i], out[i], ref);
            }
        }
        return 1;
    }
    return 0;
}
