//! `brain_lake.bin` frame scanner (plan Phase 1b, Rust #1): bytes to frames, a reader only. Format v1
//! (`substrate/binlog.py`): `[b"SNDLBIN1"][u32 LE len][payload]...`. The semantics are the deleted
//! Python loops' (`BinLog.replay`, `BinLog._repair_torn_tail`), byte for byte: a short header, a ZERO
//! length (how this format spells a torn frame; `pack_fact` never emits 0 bytes) or a short payload
//! STOPS the walk cleanly at the start of that frame; a missing or wrong magic yields nothing with
//! stop offset 0. The tag filter keeps a payload iff its FIRST byte is in `tags` (`substrate/home.py`:
//! the record tag is the first payload byte). Judged by `tests/binlog_fixtures.rs` (the 8 Phase 0
//! stop fixtures + two mutant twins) and, at lake scale, by the lane's `criteria_1b.py`.
use std::fs::File;
use std::io::{self, BufReader, ErrorKind, Read, Seek};
use std::path::Path;

/// 8-byte file magic: a raw-binary knowledge log, format v1.
pub const MAGIC: &[u8; 8] = b"SNDLBIN1";
/// Read-ahead for the file walker. A skipped payload that stays inside it costs no syscall.
const BUF: usize = 1 << 20;

/// `true` for payloads whose first byte is in `tags`; `None` keeps everything.
pub fn keep(tags: Option<&[u8]>) -> impl Fn(u8) -> bool + '_ {
    move |b| tags.is_none_or(|t| t.contains(&b))
}

/// `Ok(false)` on a clean end-of-file inside the read (a torn frame under a concurrent truncation),
/// so the walk stops where Python's short read stopped instead of raising.
fn fill<R: Read>(r: &mut R, buf: &mut [u8]) -> io::Result<bool> {
    match r.read_exact(buf) {
        Ok(()) => Ok(true),
        Err(e) if e.kind() == ErrorKind::UnexpectedEof => Ok(false),
        Err(e) => Err(e),
    }
}

/// Walk every complete frame of `r` (`len` bytes long, positioned at 0). `on_payload` sees each payload
/// whose first byte passes `keep`, in file order, as a slice of one reused buffer. Returns the stop
/// offset: 0 without the magic, else 8 plus the bytes of every complete frame before the first torn or
/// zero-length one -- the position Python's `replay()` ended at and `_repair_torn_tail()`'s `valid`.
pub fn walk<R: Read + Seek>(
    mut r: R,
    len: u64,
    keep: impl Fn(u8) -> bool,
    mut on_payload: impl FnMut(&[u8]),
) -> io::Result<u64> {
    let mut magic = [0u8; 8];
    if len < 8 || !fill(&mut r, &mut magic)? || &magic != MAGIC {
        return Ok(0);
    }
    let (mut off, mut head, mut buf) = (8u64, [0u8; 4], Vec::new());
    while off + 4 <= len && fill(&mut r, &mut head)? {
        let n = u64::from(u32::from_le_bytes(head));
        if n == 0 || off + 4 + n > len || !fill(&mut r, &mut head[..1])? {
            break;
        }
        if keep(head[0]) {
            buf.resize(n as usize, 0);
            buf[0] = head[0];
            if !fill(&mut r, &mut buf[1..])? {
                break;
            }
            on_payload(&buf);
        } else {
            r.seek_relative((n - 1) as i64)?; // inside BufReader's read-ahead this is a pointer move
        }
        off += 4 + n;
    }
    Ok(off)
}

/// Open `path` for walking: a 1 MiB read-ahead reader and the file length the walk is bounded by.
pub fn open(path: &Path) -> io::Result<(BufReader<File>, u64)> {
    let f = File::open(path)?;
    let len = f.metadata()?.len();
    Ok((BufReader::with_capacity(BUF, f), len))
}

/// The stop offset alone (no payload is copied): what `_repair_torn_tail` truncates to.
pub fn valid_end(path: &Path) -> io::Result<u64> {
    let (r, len) = open(path)?;
    walk(r, len, |_| false, |_| {})
}
