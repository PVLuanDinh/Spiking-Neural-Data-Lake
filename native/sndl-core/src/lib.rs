//! sndl-core: the Rust home of SNDL engine components (plan section 11: lake, brain, reservoir,
//! plasticity, readout, sleep, rng). R0.4 shipped `rng`; L1 step 1 ships `lake::binlog`. No PyO3 here:
//! the binding crate `sndl-python` (module `snn_data_lake._native`) wraps what Python calls.
#![forbid(unsafe_code)]

pub mod lake;
pub mod rng;
