// Driver compiling directly against upstream RustAudio/dasp dasp_ring_buffer/src/lib.rs.
#[path = "dasp_ring_buffer/src/lib.rs"]
mod dasp_ring_buffer;

fn main() {
    let arg = std::env::args().nth(1).unwrap_or_default();
    let expect_bug = arg == "--expect-bug";
    let expect_fixed = arg == "--expect-fixed";
    if !expect_bug && !expect_fixed {
        eprintln!("Usage: repro_dasp_ring --expect-bug|--expect-fixed");
        std::process::exit(2);
    }

    let mut rb = dasp_ring_buffer::Bounded::from_full([10i32, 20, 30, 40]);
    rb.push(50); // wrapped: start=1, len=4, logical=[20, 30, 40, 50]
    let logical: Vec<i32> = rb.iter().copied().collect();
    let via_get: Vec<i32> = (0..rb.len()).map(|i| *rb.get(i).unwrap()).collect();

    let mut rb2 = dasp_ring_buffer::Bounded::from_full([10i32, 20, 30, 40]);
    let popped = rb2.pop(); // removes 10: start=1, len=3, logical=[20, 30, 40]
    let logical2: Vec<i32> = rb2.iter().copied().collect();
    let via_get2: Vec<i32> = (0..rb2.len()).map(|i| *rb2.get(i).unwrap()).collect();

    if expect_bug {
        println!("  after push(50): iter()={:?}, get()={:?}", logical, via_get);
        println!("  after pop()={:?}: iter()={:?}, get()={:?}", popped, logical2, via_get2);
        if logical != vec![20, 30, 40, 50]
            || via_get != vec![50, 20, 30, 40]
            || popped != Some(10)
            || logical2 != vec![20, 30, 40]
            || via_get2 != vec![10, 20, 30]
        {
            eprintln!("ERROR: expected dasp Bounded::get bug did not reproduce");
            std::process::exit(1);
        }
        return;
    }

    *rb.get_mut(0).unwrap() = 200;
    let after_mut: Vec<i32> = rb.iter().copied().collect();
    println!("  after push(50): get()==iter()=={:?}; get_mut(0)=200 -> {:?}", via_get, after_mut);
    println!("  after pop()={:?}: get()==iter()=={:?}, get(3)=={:?}", popped, via_get2, rb2.get(3));

    if logical != vec![20, 30, 40, 50]
        || via_get != logical
        || after_mut != vec![200, 30, 40, 50]
        || popped != Some(10)
        || logical2 != vec![20, 30, 40]
        || via_get2 != logical2
        || rb2.get(3).is_some()
    {
        eprintln!("ERROR: patched dasp Bounded::get/get_mut check failed");
        std::process::exit(1);
    }
}
