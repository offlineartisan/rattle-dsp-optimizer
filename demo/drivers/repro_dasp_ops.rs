// Driver compiling directly against upstream RustAudio/dasp dasp_sample/src/ops.rs (no_std path).
#[path = "dasp_sample/src/ops.rs"]
mod ops;

fn main() {
    let arg = std::env::args().nth(1).unwrap_or_default();
    let expect_bug = arg == "--expect-bug";
    let expect_fixed = arg == "--expect-fixed";
    if !expect_bug && !expect_fixed {
        eprintln!("Usage: repro_dasp_ops --expect-bug|--expect-fixed");
        std::process::exit(2);
    }

    let s32 = ops::f32::sqrt(f32::INFINITY);
    let s64 = ops::f64::sqrt(f64::INFINITY);

    if expect_bug {
        println!("  no_std sqrt(+inf): f32={}, f64={}", s32, s64);
        if !s32.is_nan() || !s64.is_nan() {
            eprintln!("ERROR: expected no_std sqrt(+inf) == NaN bug did not reproduce");
            std::process::exit(1);
        }
        return;
    }

    let ok = s32.is_infinite()
        && s32.is_sign_positive()
        && ops::f32::sqrt(f32::NAN).is_nan()
        && ops::f32::sqrt(-1.0).is_nan()
        && ops::f32::sqrt(0.0).to_bits() == 0.0f32.to_bits()
        && ops::f32::sqrt(-0.0).to_bits() == (-0.0f32).to_bits()
        && (ops::f32::sqrt(4.0) - 2.0).abs() < 1e-5
        && s64.is_infinite()
        && s64.is_sign_positive()
        && ops::f64::sqrt(f64::NAN).is_nan()
        && ops::f64::sqrt(-1.0).is_nan()
        && ops::f64::sqrt(0.0).to_bits() == 0.0f64.to_bits()
        && ops::f64::sqrt(-0.0).to_bits() == (-0.0f64).to_bits()
        && (ops::f64::sqrt(4.0) - 2.0).abs() < 1e-12;

    println!("  no_std sqrt(+inf): f32={}, f64={} (NaN/neg/zero/4.0 checks pass)", s32, s64);
    if !ok {
        eprintln!("ERROR: patched dasp no_std sqrt check failed");
        std::process::exit(1);
    }
}
