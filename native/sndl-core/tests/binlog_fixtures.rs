//! Phase 1b fixture parity (sndl-rust-port-phase0-report-2026-10-17.md section 4 "Phase 1b"): the real
//! walker matches all 8 constructed stop fixtures (payloads AND stop offsets); the two `red_1b.py`
//! mutants, re-implemented here as test-only twins, fail EXACTLY the pre-registered fixture sets; a
//! last-byte tag-filter twin fails the tag check. The fixture copy must be Phase 0's bytes (sha256
//! asserted with CRLF folded to LF, either checkout line ending).
use sha2::{Digest, Sha256};
use sndl_core::lake::binlog::{keep, walk};
use std::io::Cursor;

const FIX: &str = include_str!("fixtures_1b.json");
/// sha256 of `D:\AI-project\lanes\p0-measure-1017\fixtures\fixtures_1b.json` as written (CRLF) and
/// with CRLF folded to LF (the form a checkout with `autocrlf` input normalisation yields).
const FIX_SHA_CRLF: &str = "7cb38806335596fabb17b8a45f6fc2cdad5df4461171e811f7449cb9bec000b8";
const FIX_SHA_LF: &str = "f78e20b732e13a4097e5baf887f67df01f1606ecb2268f6b5fd3b1c5724f48db";

fn hex(b: &[u8]) -> String {
    b.iter().map(|x| format!("{x:02x}")).collect()
}

fn unhex(s: &str) -> Vec<u8> {
    (0..s.len())
        .step_by(2)
        .map(|i| u8::from_str_radix(&s[i..i + 2], 16).expect("fixture hex"))
        .collect()
}

fn cases() -> Vec<(String, Vec<u8>, Vec<String>, u64)> {
    let v: serde_json::Value = serde_json::from_str(FIX).expect("fixture json");
    let mut out: Vec<_> = v["cases"]
        .as_object()
        .expect("cases")
        .iter()
        .map(|(name, c)| {
            let want = c["replay_payloads_hex"]
                .as_array()
                .expect("payloads")
                .iter()
                .map(|p| p.as_str().expect("hex").to_string())
                .collect();
            let stop = c["replay_stop_offset"].as_u64().expect("stop");
            (
                name.clone(),
                unhex(c["hex"].as_str().expect("hex")),
                want,
                stop,
            )
        })
        .collect();
    out.sort();
    out
}

/// The real walker over in-memory bytes: (payload hex list, stop offset).
fn real(data: &[u8], tags: Option<&[u8]>) -> (Vec<String>, u64) {
    let mut got = Vec::new();
    let end = walk(Cursor::new(data), data.len() as u64, keep(tags), |p| {
        got.push(hex(p))
    })
    .expect("cursor io");
    (got, end)
}

/// red_1b mutant (a): a zero length is an empty record, and the walk continues.
fn mutant_zero_is_empty(data: &[u8]) -> Vec<String> {
    if data.len() < 8 || &data[..8] != b"SNDLBIN1" {
        return vec![];
    }
    let (mut i, mut out) = (8usize, Vec::new());
    while i + 4 <= data.len() {
        let n = u32::from_le_bytes([data[i], data[i + 1], data[i + 2], data[i + 3]]) as usize;
        if i + 4 + n > data.len() {
            break;
        }
        out.push(hex(&data[i + 4..i + 4 + n]));
        i += 4 + n;
    }
    out
}

/// red_1b mutant (b): the first frame is skipped.
fn mutant_skip_first(data: &[u8]) -> Vec<String> {
    real(data, None).0.into_iter().skip(1).collect()
}

/// Names of the fixtures a payload-list function gets wrong (the comparator every arm shares).
fn mismatches(f: impl Fn(&[u8]) -> Vec<String>) -> Vec<String> {
    cases()
        .into_iter()
        .filter(|(_, data, want, _)| &f(data) != want)
        .map(|(name, ..)| name)
        .collect()
}

#[test]
fn fixture_copy_is_phase0_bytes() {
    let lf: Vec<u8> = FIX.bytes().filter(|&b| b != b'\r').collect();
    let (raw, folded) = (hex(&Sha256::digest(FIX)), hex(&Sha256::digest(&lf)));
    assert!(
        raw == FIX_SHA_CRLF || folded == FIX_SHA_LF,
        "fixtures_1b.json drifted from Phase 0's: {raw} / {folded}"
    );
    assert_eq!(cases().len(), 8);
}

#[test]
fn real_walker_matches_all_eight_fixtures_payloads_and_stop_offsets() {
    for (name, data, want, stop) in cases() {
        let (got, end) = real(&data, None);
        assert_eq!(got, want, "{name}: payloads");
        assert_eq!(end, stop, "{name}: stop offset");
    }
    assert!(mismatches(|d| real(d, None).0).is_empty());
}

#[test]
fn mutant_twins_fail_exactly_the_preregistered_fixtures() {
    assert_eq!(
        mismatches(mutant_zero_is_empty),
        ["zero_len_at_start", "zero_len_mid"]
    );
    assert_eq!(
        mismatches(mutant_skip_first),
        ["clean_5", "torn_header", "torn_payload", "zero_len_mid"]
    );
}

#[test]
fn tag_filter_is_the_first_byte_in_order() {
    let clean = cases()
        .into_iter()
        .find(|c| c.0 == "clean_5")
        .expect("clean_5")
        .1;
    assert_eq!(real(&clean, Some(b"\x01")).0.len(), 5);
    assert_eq!(real(&clean, Some(b"\x02")).0.len(), 0);
    assert_eq!(real(&clean, Some(b"")).0.len(), 0);
    let recs: [&[u8]; 5] = [b"\x01a", b"\x07s", b"\x01b", b"\x0ac", b"\x07t\x01"];
    let mut file = b"SNDLBIN1".to_vec();
    for r in recs {
        file.extend_from_slice(&(r.len() as u32).to_le_bytes());
        file.extend_from_slice(r);
    }
    let (got, end) = real(&file, Some(b"\x07\x0a"));
    assert_eq!(got, [hex(b"\x07s"), hex(b"\x0ac"), hex(b"\x07t\x01")]);
    assert_eq!(end, file.len() as u64);
    // last-byte twin (R-B3): judged by its LAST byte, the 0x07 record ending in 0x01 is misfiled
    let last_byte: Vec<String> = recs
        .iter()
        .filter(|r| r[r.len() - 1] == 7)
        .map(|r| hex(r))
        .collect();
    assert_ne!(last_byte, real(&file, Some(b"\x07")).0);
}
