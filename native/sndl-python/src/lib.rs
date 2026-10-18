//! sndl-python: the ONE thin PyO3 binding over `sndl-core` (plan section 9, polars' `crates/polars-python`
//! shape). No logic lives here: a `#[pyfunction]` converts its arguments, runs the core inside [`enter`] and
//! converts the result. Built as `snn_data_lake._native` by `tools/native_build.py`.
use pyo3::exceptions::PyRuntimeError;
use pyo3::prelude::*;
use pyo3::types::{PyBytes, PyList};
use sndl_core::lake::binlog;
use std::panic::{AssertUnwindSafe, catch_unwind};
use std::path::PathBuf;

/// polars' `enter_polars` shape: run `f` detached from the interpreter, catch a panic, and map both a panic
/// and an `Err` to `RuntimeError`. LOAD-BEARING (Phase 0 item 8b): an uncaught panic is `PanicException`, a
/// `BaseException` that walks through `except Exception` and ends the daemon's tick loop. It only works under
/// `panic = "unwind"` (the workspace release profile); `tests/test_native_binding.py` asserts the behaviour.
fn enter<T, F>(py: Python<'_>, f: F) -> PyResult<T>
where
    T: Send,
    F: FnOnce() -> Result<T, String> + Send,
{
    settle(py.detach(|| catch_unwind(AssertUnwindSafe(f))))
}

/// [`enter`] without the detach, for a call that builds Python objects while it runs (an attached
/// thread is required to allocate them); the same panic and error mapping.
fn guard<T>(f: impl FnOnce() -> Result<T, String>) -> PyResult<T> {
    settle(catch_unwind(AssertUnwindSafe(f)))
}

fn settle<T>(r: std::thread::Result<Result<T, String>>) -> PyResult<T> {
    match r {
        Ok(Ok(v)) => Ok(v),
        Ok(Err(e)) => Err(PyRuntimeError::new_err(e)),
        Err(p) => {
            let msg = p
                .downcast_ref::<String>()
                .cloned()
                .or_else(|| p.downcast_ref::<&str>().map(|s| s.to_string()))
                .unwrap_or_else(|| "unknown panic".into());
            Err(PyRuntimeError::new_err(format!("rust panic: {msg}")))
        }
    }
}

/// `BinLog.replay()`'s disk pass: every payload of the log at `path` in append order, as `bytes`,
/// kept iff its first byte is in `tags` (`None` keeps all). Stops cleanly at a torn or zero-length
/// frame; a missing or wrong magic gives `[]`; a missing file is an error (the caller checks first).
/// Attached on purpose: each payload becomes a `bytes` straight from the walker's buffer (one copy).
#[pyfunction]
#[pyo3(signature = (path, tags=None))]
fn scan<'py>(py: Python<'py>, path: PathBuf, tags: Option<&[u8]>) -> PyResult<Bound<'py, PyList>> {
    let out = PyList::empty(py);
    let mut first_err = None;
    guard(|| {
        let (r, len) = binlog::open(&path).map_err(|e| e.to_string())?;
        binlog::walk(r, len, binlog::keep(tags), |p| {
            if first_err.is_none() {
                first_err = out.append(PyBytes::new(py, p)).err();
            }
        })
        .map_err(|e| e.to_string())
    })?;
    match first_err {
        Some(e) => Err(e),
        None => Ok(out),
    }
}

/// `BinLog._repair_torn_tail()`'s pass: the offset just past the last complete frame (0 without the
/// magic), copying no payload. The caller truncates the file to it.
#[pyfunction]
fn valid_end(py: Python<'_>, path: PathBuf) -> PyResult<u64> {
    enter(py, || binlog::valid_end(&path).map_err(|e| e.to_string()))
}

/// Item 8b probe, the one entry point that panics on purpose: `x < 0` panics inside [`enter`], and the caller
/// must see `RuntimeError`, never a dead process. `x >= 0` returns `2 * x`.
#[pyfunction]
fn panic_probe(py: Python<'_>, x: i64) -> PyResult<i64> {
    enter(py, || {
        assert!(x >= 0, "negative input {x}");
        Ok(2 * x)
    })
}

#[pymodule(gil_used = false)]
mod _native {
    #[pymodule_export]
    use super::{panic_probe, scan, valid_end};
}
