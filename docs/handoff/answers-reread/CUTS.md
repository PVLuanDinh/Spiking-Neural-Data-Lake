# Harness kills during the answers re-read run (seeds 48745-48752, PR 48 9ca30081, tree 8d7c3636)
Rule (C+D 23:00Z): a cut-off unit is re-run once with a dated note; a second cut of the same unit voids it.
- 2026-12-05 ~21:26-21:32Z: environment restart killed all 4 processes. Cut unit on each of 48745-48748:
  aii-b<seed>-l0-K2-intact (re-run once at the 21:33Z relaunch, file 21:33:56-57).
- 2026-12-05 ~21:39-22:18Z: session idle, background processes stopped. Cut unit on each of 48745-48748:
  aii-b<seed>-l1-K2-intact (re-run once at the 22:18Z relaunch, file 22:20:01-05).
- From 22:18Z the launches are detached (setsid/nohup) and the session is held with foreground waits.
- 2026-12-05 22:59Z: unit-level solve/epoch counts (counts only, no answer rows) were seen mid-run,
  before the read; nothing changed because of them (C+D 23:00Z).
- 2026-12-06 ~00:10-00:19Z: session worker restart killed all 4 processes. Cut units: ac1d-b48745-l0-K2,
  ac1d-b48748-l0-K2, ac1d-b48746-l0-K1, ac1d-b48747-l0-K1 (intact), each re-run once at the 00:19:33Z
  relaunch. No unit cut twice so far.
- 2026-12-06 02:14:33Z: the launch's own 6,900 s cap (timeout, kept under the 2 h cloud limit) ended all 4
  processes (00:19:33 + 6,900 s). Cut units (the unit after each seed's last file): i.S1C0-b48745-l1-R1,
  i.S0C0-b48746-l3-R2, i.S1C0-b48747-l0-K2, i.S1C0-b48748-l1-R1 (intact), each re-run once at the 02:20:30Z
  relaunch. No unit cut twice so far. (Expected again every ~1 h 55 min.)
- 2026-12-06 04:15:30Z: the launch's 6,900 s cap (02:20:30 + 6,900 s) ended all 4 processes. Cut units (the
  unit after each seed's last file): U-b48745-l0-R1, i.S1C1-b48746-l2-R1, i.S1C1-b48747-l3-K1,
  U-b48748-l0-R2 (intact), each re-run once at the 04:17:19Z relaunch. No unit cut twice so far.
- 2026-12-06 07:34:47Z / 07:36:47Z: the launches' 6,900 s caps (05:39:26 / 05:41:38 + 6,900 s) ended 48749 and
  48750. Cut units (the unit after each seed's last file): c1d-b48749-l2-K1, c1d-b48750-l2-K1 (intact), each
  re-run once at the relaunch the same minute. No unit cut twice so far.
- 2026-12-06 07:42:02Z: the launch's 6,900 s cap (05:46:39 + 6,900 s) ended 48751. Cut unit: c1d-b48751-l2-K1
  (intact), re-run once at the 07:42:02Z relaunch. No unit cut twice so far. (A session worker restart at
  ~07:46Z did not touch the detached processes; all 4 still running.)
- 2026-12-06 07:57:35Z: the launch's 6,900 s cap (06:02:05 + 6,900 s) ended 48752. Cut unit: c1d-b48752-l2-R2
  (intact), re-run once at the 07:57:35Z relaunch. No unit cut twice so far.
- 2026-12-06 09:29:59Z / 09:31:59Z: 6,900 s caps (07:34:47 / 07:36:47 + 6,900 s) ended 48749 and 48750. Cut
  units: ac1d-b48749-l3-K1, i.S0C0-b48750-l0-K1 (intact), each re-run once at the relaunch the same minute.
  No unit cut twice so far.
- 2026-12-06 09:37:16Z: 6,900 s cap (07:42:02 + 6,900 s) ended 48751. Cut unit: ac1d-b48751-l3-K1 (intact),
  re-run once at the 09:37:16Z relaunch. No unit cut twice so far.
- 2026-12-06 09:53:04Z: 6,900 s cap (07:57:35 + 6,900 s) ended 48752. Cut unit: ac1d-b48752-l3-K1 (intact),
  re-run once at the 09:53:04Z relaunch. No unit cut twice so far.
- 2026-12-06 11:25:21Z / 11:27:22Z: 6,900 s caps (09:29:59 / 09:31:59 + 6,900 s) ended 48749 and 48750. Cut
  units: i.S0C1-b48749-l1-K2, i.S0C1-b48750-l3-R1 (intact), each re-run once at the relaunch the same minute.
  No unit cut twice so far. (A second session worker restart ~11:29Z left the detached processes running.)
- 2026-12-06 11:32:40Z: 6,900 s cap (09:37:16 + 6,900 s) ended 48751. Cut unit: i.S0C1-b48751-l1-K2 (intact),
  re-run once at the 11:32:40Z relaunch. No unit cut twice so far.
- 2026-12-06 11:48:21Z: 6,900 s cap (09:53:04 + 6,900 s) ended 48752. Cut unit: i.S0C1-b48752-l1-K2 (intact),
  re-run once at the 11:48:21Z relaunch. No unit cut twice so far.
- 2026-12-06 13:20:34Z / 13:22:35Z: 6,900 s caps (11:25:21 / 11:27:22 + 6,900 s) ended 48749 and 48750. Cut
  units: U-b48749-l3-K2 (intact), U_S-b48750-l0-R1 (ENC0), each re-run once at the relaunch the same minute.
  No unit cut twice so far.
- 2026-12-06 13:27:46Z: 6,900 s cap (11:32:40 + 6,900 s) ended 48751. Cut unit: U-b48751-l3-K2 (intact),
  re-run once at the 13:27:46Z relaunch. No unit cut twice so far.
- 2026-12-06 13:43:27Z: 6,900 s cap (11:48:21 + 6,900 s) ended 48752. Cut unit: U-b48752-l3-K2 (intact),
  re-run once at the 13:43:27Z relaunch. No unit cut twice so far.

# Stage 2 (--stage 2 --only K1,K2), launched 2026-12-06 14:35Z, keeper /tmp/rl/check3.sh
- 2026-12-06 16:25:00Z: 6,900 s caps of the first stage-2 launch ended 48745-48748. Cut unit on each:
  c1d-b<seed>-l2-K1-intact-shuf, re-run once at the 16:25:00Z relaunch. No unit cut twice so far.
- 2026-12-06 18:20:29Z: 6,900 s caps (16:25:00 + 6,900 s) ended 48745-48748. Cut units: ac1d-b48745-l3-K2-ZERO,
  ac1d-b48746-l3-K2-ZERO, ac1d-b48747-l3-K1-intact-shuf, ac1d-b48748-l3-K2-ZERO, each re-run once at the
  18:20:29Z relaunch. No unit cut twice so far.
- 2026-12-06 20:15:32-33Z: 6,900 s caps (18:20:29 + 6,900 s) ended 48745-48748. Cut units:
  i.S0C1-b48745-l2-K1-intact-shuf, i.S0C1-b48746-l2-K2-ZERO, i.S1C1-b48747-l0-K1-ZERO,
  i.S0C1-b48748-l2-K1-intact-shuf, each re-run once at the 20:15:32-33Z relaunch. No unit cut twice so far.
- 2026-12-06 22:10:36Z: 6,900 s caps (20:15:32-33 + 6,900 s) ended 48745-48748. Cut units:
  U_S-b48745-l2-K2-ZERO, U_S-b48746-l2-K1-ZERO, U_S-b48747-l3-K2-intact-shuf, U_S-b48748-l2-K2-ZERO, each
  re-run once at the 22:10:36Z relaunch. No unit cut twice so far. 48749 started 22:13:07Z.
- 2026-12-07 00:08:18Z: 6,900 s cap (22:13:07 + 6,900 s) ended 48749. Cut unit: c1d-b48749-l3-K1-ZERO, re-run
  once at the 00:08:18Z relaunch. No unit cut twice so far.
- 2026-12-07 00:22:07Z / 00:24:08Z: 6,900 s caps (22:26:57 / 22:28:57 + 6,900 s) ended 48750-48752. Cut unit on
  each: c1d-b<seed>-l3-K1-ZERO, re-run once at the relaunch the same minute. No unit cut twice so far.
- 2026-12-07 02:03:21Z: 6,900 s cap (00:08:18 + 6,900 s) ended 48749. Cut unit: i.S0C0-b48749-l0-K1-intact-shuf,
  re-run once at the 02:03:21Z relaunch. No unit cut twice so far.
- 2026-12-07 02:17:33Z: 6,900 s caps (00:22:07 + 6,900 s) ended 48750 and 48751. Cut unit on each:
  i.S0C0-b<seed>-l0-K1-intact-shuf, re-run once at the 02:17:33Z relaunch. No unit cut twice so far.
- 2026-12-07 02:19:21Z: 6,900 s cap (00:24:08 + 6,900 s) ended 48752. Cut unit: i.S0C0-b48752-l0-K1-intact-shuf,
  re-run once at the 02:19:21Z relaunch. No unit cut twice so far.
- 2026-12-07 03:58:37Z: 6,900 s cap (02:03:21 + 6,900 s) ended 48749. Cut unit: i.S1C1-b48749-l1-K2-ZERO, re-run
  once at the 03:58:37Z relaunch. No unit cut twice so far.
- 2026-12-07 04:12:56Z: 6,900 s caps (02:17:33 + 6,900 s) ended 48750 and 48751. Cut units: i.S1C1-b48750-l1-K1-ZERO,
  i.S1C1-b48751-l1-K2-ZERO, each re-run once at the 04:12:56Z relaunch. No unit cut twice so far.
- 2026-12-07 04:14:34Z: 6,900 s cap (02:19:21 + 6,900 s) ended 48752. Cut unit: i.S1C1-b48752-l1-K2-ZERO, re-run
  once at the 04:14:34Z relaunch. No unit cut twice so far.
