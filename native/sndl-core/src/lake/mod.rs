//! The durable lake (plan section 11, engine component "lake"). L1 step 1 ships [`binlog`], the
//! `brain_lake.bin` frame scanner; `rewrite`/compaction stay in Python until a later L1 row.
pub mod binlog;
