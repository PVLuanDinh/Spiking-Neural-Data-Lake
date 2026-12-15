# A throwaway replica of the join's draw law (2026-12-10)

What it is: a plain JavaScript replay of the LAW that `KernelLsmPool.draw_join` implements on main (excerpt B2 in
`EXCERPTS-join-picking-1210.md`), written to check the hand arithmetic in the connection-picking note. It was run
once with Node on one core. It is kept as markdown so the branch stays docs only.

What it is not: it is not project code, it imports nothing from the project, it uses its own random stream (so no
number here can match a project seed), and it models the weight table only: no spiking host, no gain, no encoder,
no feed. Its eigenvalue is a power-iteration estimate of the largest modulus of the plain weight matrix, the same
quantity the project's test computes with a dense solver (excerpt B5). Nothing here is a project measurement.

How to read the output: each value is the mean over 16 runs, plus or minus its standard error. "law" is the
closed-form value for the same sign pattern, evaluated exactly. Sixty comparisons of a mean with its law are
printed. Fifty-three are within 2.4 standard errors (the largest is positive-weight entries at N = 512 under the
8 to 1 mix), which is within what that many comparisons produce by chance. The other seven are all "|mean weight|"
at settings where the law is about 0. That value is the absolute value of each run's mean, as in the project's
test, so it has a noise floor of about 0.002 there, and those seven sit 3 to 6 standard errors above the law.
(Corrected 2026-12-10 after debate round 1: this paragraph first said that all sixty were within 2.4.)

## The script

````js
// Scratch check of the join draw LAW (not project code, no task, no brain, plain Node, one core).
// It replays recurrent_pool.py::draw_join's law as read on origin/main (row N first: k x (randrange(N+1),
// U(-w, w)), Dale-forced for a signed source; then one coin of 2/(N+1) per sign-matched existing entry) on a
// born pool drawn by _lsm_draw's law, and compares a few statistics with the closed-form law.
// It does NOT reproduce the project's random streams, the spiking host or any project seed.
// usage: node coin-law-check-v2.js [seeds]
function rng32(a) { return function () { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

const N0 = 256, K = 8, W = 0.25, MARKS = [257, 512, 1024, 2048, 4096], NMAX = 4096;
const BULK = Math.sqrt(K * W * W / 3);
const MODES = [
  { name: 'COL mix, 8 E then 1 I (the test file\'s _col_sign)', sign: j => (j % 9 === 8 ? -1 : 1) },
  { name: 'alternating E / I', sign: j => (j % 2 ? -1 : 1) },
  { name: 'all E', sign: () => 1 },
];

// top |eigenvalue| by power iteration (growth rate of |J v|), plus the Rayleigh value of the last step
function top(pre, wt, n, rnd) {
  let v = new Float64Array(n), u = new Float64Array(n), acc = 0, cnt = 0, ray = 0;
  for (let i = 0; i < n; i++) v[i] = rnd() * 2 - 1;
  const T = 1400, BURN = 600;
  for (let t = 0; t < T; t++) {
    let norm = 0, dot = 0;
    for (let i = 0; i < n; i++) { let s = 0; const b = i * K; for (let c = 0; c < K; c++) s += wt[b + c] * v[pre[b + c]]; u[i] = s; norm += s * s; dot += s * v[i]; }
    norm = Math.sqrt(norm); if (norm === 0) return { top: 0, ray: 0 };
    if (t >= BURN) { acc += Math.log(norm); cnt++; }
    ray = dot;
    for (let i = 0; i < n; i++) v[i] = u[i] / norm;
  }
  return { top: Math.exp(acc / cnt), ray };
}

function grow(seed, mode) {
  const rnd = rng32(seed), pre = new Int32Array(NMAX * K), wt = new Float64Array(NMAX * K), sgn = new Int8Array(NMAX);
  for (let e = 0; e < N0 * K; e++) { pre[e] = Math.floor(rnd() * N0); wt[e] = (rnd() * 2 - 1) * W; }
  const orig = pre.slice(0, N0 * K);
  let coin = 0, moved = 0; const out = {};
  for (let n = N0; n < NMAX; n++) {
    const s = mode.sign(n - N0); sgn[n] = s;
    const b = n * K;
    for (let c = 0; c < K; c++) { const q = Math.floor(rnd() * (n + 1)), u = (rnd() * 2 - 1) * W; pre[b + c] = q; wt[b + c] = sgn[q] === 0 ? u : sgn[q] * Math.abs(u); }
    const chance = 2 / (n + 1);
    for (let e = 0; e < b; e++) if ((wt[e] > 0 ? 1 : wt[e] < 0 ? -1 : 0) === s) { coin++; if (rnd() < chance) { pre[e] = n; moved++; } }
    const N = n + 1;
    if (MARKS.includes(N)) {
      let pos = 0, posKept = 0, neg = 0, negKept = 0, sum = 0, onJoined = 0;
      for (let e = 0; e < N0 * K; e++) { const same = pre[e] === orig[e]; if (wt[e] > 0) { pos++; if (same) posKept++; } else { neg++; if (same) negKept++; } }
      for (let e = 0; e < N * K; e++) { sum += wt[e]; if (pre[e] >= N0) onJoined++; }
      const t = top(pre, wt, N, rnd);
      out[N] = { kept: (posKept + negKept) / (N0 * K), keptPos: posKept / pos, keptNeg: negKept / neg, meanJ: Math.abs(sum / (N * K)), top: t.top,
        realPos: t.ray > 0.9 * t.top ? 1 : 0, realNeg: t.ray < -0.9 * t.top ? 1 : 0, coin, movedPerJoin: moved / (N - N0), onJoined: onJoined / (N * K) };
    }
  }
  return out;
}

// the closed-form law for the same sign pattern (hand arithmetic, evaluated exactly)
function law(mode, N) {
  let keepPos = 1, keepNeg = 1, S = 0, acc = 0;
  for (let n = N0; n < N; n++) { const s = mode.sign(n - N0); if (s > 0) keepPos *= 1 - 2 / (n + 1); else keepNeg *= 1 - 2 / (n + 1); S += s; acc += S / (n + 1) * W / 2; }
  return { keptPos: keepPos, keptNeg: keepNeg, kept: (keepPos + keepNeg) / 2, meanJ: Math.abs(acc / N) };
}

function skipLawCheck() { // geometric-skip sampler against one coin per entry: same law, far fewer draws
  const rnd = rng32(7), M = 2000, p = 2 / 501, trials = 20000; let a = 0, b = 0, a2 = 0, b2 = 0, fa = 0, fb = 0, da = 0, db = 0;
  for (let t = 0; t < trials; t++) {
    let hits = 0, first = -1;
    for (let i = 0; i < M; i++) { da++; if (rnd() < p) { hits++; if (first < 0) first = i; } }
    a += hits; a2 += hits * hits; fa += first < 0 ? M : first;
    hits = 0; first = -1; let i = -1;
    for (;;) { db++; i += 1 + Math.floor(Math.log(1 - rnd()) / Math.log(1 - p)); if (i >= M) break; hits++; if (first < 0) first = i; }
    b += hits; b2 += hits * hits; fb += first < 0 ? M : first;
  }
  const m = x => (x / trials).toFixed(3), v = (s, s2) => (s2 / trials - (s / trials) ** 2).toFixed(3);
  console.log(`skip sampler over M = ${M} matched entries, p = 2/501 (law: mean ${(M * p).toFixed(3)}, variance ${(M * p * (1 - p)).toFixed(3)}):`);
  console.log(`  hits mean: coin ${m(a)}, skip ${m(b)} | variance: coin ${v(a, a2)}, skip ${v(b, b2)} | first hit index mean: coin ${m(fa)}, skip ${m(fb)} | draws per join: coin ${m(da)}, skip ${m(db)}`);
}

const seeds = Number(process.argv[2] || 16), ms = (xs) => { const m = xs.reduce((s, x) => s + x, 0) / xs.length; const se = Math.sqrt(xs.reduce((s, x) => s + (x - m) ** 2, 0) / (xs.length - 1) / xs.length); return [m, se]; };
const f = (p, d = 4) => `${p[0].toFixed(d)} +- ${p[1].toFixed(d)}`;
console.log(`born pool N0 = ${N0}, k = ${K}, w = ${W}; predicted bulk ${BULK.toFixed(4)}; the ruled outlier line 1.5 x bulk = ${(1.5 * BULK).toFixed(4)}; mean-drift line 0.0510; ${seeds} seeds; value +- standard error`);
for (const mode of MODES) {
  const runs = []; for (let sd = 1; sd <= seeds; sd++) runs.push(grow(sd * 7919, mode));
  console.log(`\n${mode.name}`);
  for (const N of MARKS) {
    const col = key => ms(runs.map(r => r[N][key])), L = law(mode, N);
    console.log(`  N ${String(N).padStart(4)} | born entries still on their original source ${f(col('kept'))} (law ${L.kept.toFixed(4)}); positive-weight ${f(col('keptPos'))} (law ${L.keptPos.toFixed(4)}); negative-weight ${f(col('keptNeg'))} (law ${L.keptNeg.toFixed(4)})`);
    console.log(`         | |mean weight| ${f(col('meanJ'))} (law ${L.meanJ.toFixed(4)}) | top |eigenvalue| ${f(col('top'), 3)}; seeds whose top mode is real positive ${col('realPos')[0].toFixed(2)}, real negative ${col('realNeg')[0].toFixed(2)} | share of all entries whose source is a joined unit ${f(col('onJoined'), 3)}`);
    console.log(`         | re-pointed per join ${f(col('movedPerJoin'), 2)} | coin draws so far ${Math.round(col('coin')[0]).toLocaleString('en-US')} (row draws so far ${((N - N0) * 2 * K).toLocaleString('en-US')})`);
  }
}
console.log(''); skipLawCheck();
````

## Its output (node coin-law-check-v2.js 16)

````text
born pool N0 = 256, k = 8, w = 0.25; predicted bulk 0.4082; the ruled outlier line 1.5 x bulk = 0.6124; mean-drift line 0.0510; 16 seeds; value +- standard error

COL mix, 8 E then 1 I (the test file's _col_sign)
  N  257 | born entries still on their original source 0.9963 +- 0.0003 (law 0.9961); positive-weight 0.9926 +- 0.0007 (law 0.9922); negative-weight 1.0000 +- 0.0000 (law 1.0000)
         | |mean weight| 0.0019 +- 0.0003 (law 0.0000) | top |eigenvalue| 0.421 +- 0.002; seeds whose top mode is real positive 0.25, real negative 0.13 | share of all entries whose source is a joined unit 0.004 +- 0.000
         | re-pointed per join 7.56 +- 0.68 | coin draws so far 1,018 (row draws so far 16)
  N  512 | born entries still on their original source 0.5751 +- 0.0033 (law 0.5751); positive-weight 0.2828 +- 0.0031 (law 0.2901); negative-weight 0.8639 +- 0.0030 (law 0.8600)
         | |mean weight| 0.0147 +- 0.0005 (law 0.0151) | top |eigenvalue| 0.425 +- 0.002; seeds whose top mode is real positive 0.63, real negative 0.06 | share of all entries whose source is a joined unit 0.452 +- 0.002
         | re-pointed per join 8.25 +- 0.05 | coin draws so far 410,412 (row draws so far 4,096)
  N 1024 | born entries still on their original source 0.4128 +- 0.0025 (law 0.4108); positive-weight 0.0813 +- 0.0021 (law 0.0846); negative-weight 0.7404 +- 0.0033 (law 0.7370)
         | |mean weight| 0.0393 +- 0.0004 (law 0.0394) | top |eigenvalue| 0.500 +- 0.008; seeds whose top mode is real positive 1.00, real negative 0.00 | share of all entries whose source is a joined unit 0.683 +- 0.001
         | re-pointed per join 9.06 +- 0.04 | coin draws so far 2,272,827 (row draws so far 12,288)
  N 2048 | born entries still on their original source 0.3313 +- 0.0024 (law 0.3282); positive-weight 0.0223 +- 0.0013 (law 0.0247); negative-weight 0.6365 +- 0.0033 (law 0.6317)
         | |mean weight| 0.0597 +- 0.0003 (law 0.0599) | top |eigenvalue| 0.624 +- 0.003; seeds whose top mode is real positive 1.00, real negative 0.00 | share of all entries whose source is a joined unit 0.821 +- 0.001
         | re-pointed per join 9.93 +- 0.03 | coin draws so far 10,603,433 (row draws so far 28,672)
  N 4096 | born entries still on their original source 0.2787 +- 0.0024 (law 0.2745); positive-weight 0.0064 +- 0.0006 (law 0.0072); negative-weight 0.5476 +- 0.0037 (law 0.5417)
         | |mean weight| 0.0742 +- 0.0002 (law 0.0744) | top |eigenvalue| 0.691 +- 0.002; seeds whose top mode is real positive 1.00, real negative 0.00 | share of all entries whose source is a joined unit 0.900 +- 0.000
         | re-pointed per join 10.72 +- 0.01 | coin draws so far 46,575,275 (row draws so far 61,440)

alternating E / I
  N  257 | born entries still on their original source 0.9963 +- 0.0003 (law 0.9961); positive-weight 0.9926 +- 0.0007 (law 0.9922); negative-weight 1.0000 +- 0.0000 (law 1.0000)
         | |mean weight| 0.0019 +- 0.0003 (law 0.0000) | top |eigenvalue| 0.421 +- 0.002; seeds whose top mode is real positive 0.25, real negative 0.13 | share of all entries whose source is a joined unit 0.004 +- 0.000
         | re-pointed per join 7.56 +- 0.68 | coin draws so far 1,018 (row draws so far 16)
  N  512 | born entries still on their original source 0.5020 +- 0.0024 (law 0.4995); positive-weight 0.5028 +- 0.0043 (law 0.4990); negative-weight 0.5012 +- 0.0031 (law 0.5000)
         | |mean weight| 0.0013 +- 0.0002 (law 0.0001) | top |eigenvalue| 0.427 +- 0.003; seeds whose top mode is real positive 0.25, real negative 0.31 | share of all entries whose source is a joined unit 0.500 +- 0.002
         | re-pointed per join 7.95 +- 0.04 | coin draws so far 392,705 (row draws so far 4,096)
  N 1024 | born entries still on their original source 0.2495 +- 0.0025 (law 0.2496); positive-weight 0.2479 +- 0.0034 (law 0.2493); negative-weight 0.2510 +- 0.0031 (law 0.2500)
         | |mean weight| 0.0011 +- 0.0002 (law 0.0001) | top |eigenvalue| 0.418 +- 0.001; seeds whose top mode is real positive 0.13, real negative 0.13 | share of all entries whose source is a joined unit 0.750 +- 0.001
         | re-pointed per join 8.02 +- 0.03 | coin draws so far 1,964,548 (row draws so far 12,288)
  N 2048 | born entries still on their original source 0.1238 +- 0.0017 (law 0.1248); positive-weight 0.1223 +- 0.0026 (law 0.1246); negative-weight 0.1252 +- 0.0019 (law 0.1250)
         | |mean weight| 0.0007 +- 0.0002 (law 0.0001) | top |eigenvalue| 0.415 +- 0.001; seeds whose top mode is real positive 0.13, real negative 0.06 | share of all entries whose source is a joined unit 0.875 +- 0.001
         | re-pointed per join 8.02 +- 0.02 | coin draws so far 8,253,967 (row draws so far 28,672)
  N 4096 | born entries still on their original source 0.0636 +- 0.0012 (law 0.0624); positive-weight 0.0615 +- 0.0019 (law 0.0623); negative-weight 0.0656 +- 0.0016 (law 0.0625)
         | |mean weight| 0.0007 +- 0.0002 (law 0.0000) | top |eigenvalue| 0.414 +- 0.001; seeds whose top mode is real positive 0.19, real negative 0.25 | share of all entries whose source is a joined unit 0.938 +- 0.000
         | re-pointed per join 8.02 +- 0.01 | coin draws so far 33,415,708 (row draws so far 61,440)

all E
  N  257 | born entries still on their original source 0.9963 +- 0.0003 (law 0.9961); positive-weight 0.9926 +- 0.0007 (law 0.9922); negative-weight 1.0000 +- 0.0000 (law 1.0000)
         | |mean weight| 0.0019 +- 0.0003 (law 0.0000) | top |eigenvalue| 0.421 +- 0.002; seeds whose top mode is real positive 0.25, real negative 0.13 | share of all entries whose source is a joined unit 0.004 +- 0.000
         | re-pointed per join 7.56 +- 0.68 | coin draws so far 1,018 (row draws so far 16)
  N  512 | born entries still on their original source 0.6272 +- 0.0018 (law 0.6248); positive-weight 0.2498 +- 0.0022 (law 0.2495); negative-weight 1.0000 +- 0.0000 (law 1.0000)
         | |mean weight| 0.0193 +- 0.0004 (law 0.0192) | top |eigenvalue| 0.434 +- 0.003; seeds whose top mode is real positive 0.56, real negative 0.25 | share of all entries whose source is a joined unit 0.420 +- 0.002
         | re-pointed per join 8.45 +- 0.05 | coin draws so far 421,526 (row draws so far 4,096)
  N 1024 | born entries still on their original source 0.5339 +- 0.0020 (law 0.5312); positive-weight 0.0622 +- 0.0018 (law 0.0623); negative-weight 1.0000 +- 0.0000 (law 1.0000)
         | |mean weight| 0.0503 +- 0.0004 (law 0.0505) | top |eigenvalue| 0.650 +- 0.004; seeds whose top mode is real positive 1.00, real negative 0.00 | share of all entries whose source is a joined unit 0.635 +- 0.001
         | re-pointed per join 9.76 +- 0.04 | coin draws so far 2,476,383 (row draws so far 12,288)
  N 2048 | born entries still on their original source 0.5112 +- 0.0022 (law 0.5078); positive-weight 0.0164 +- 0.0010 (law 0.0156); negative-weight 1.0000 +- 0.0000 (law 1.0000)
         | |mean weight| 0.0767 +- 0.0002 (law 0.0769) | top |eigenvalue| 0.798 +- 0.002; seeds whose top mode is real positive 1.00, real negative 0.00 | share of all entries whose source is a joined unit 0.776 +- 0.001
         | re-pointed per join 11.18 +- 0.03 | coin draws so far 12,147,781 (row draws so far 28,672)
  N 4096 | born entries still on their original source 0.5054 +- 0.0021 (law 0.5019); positive-weight 0.0048 +- 0.0007 (law 0.0039); negative-weight 1.0000 +- 0.0000 (law 1.0000)
         | |mean weight| 0.0955 +- 0.0002 (law 0.0955) | top |eigenvalue| 0.886 +- 0.001; seeds whose top mode is real positive 1.00, real negative 0.00 | share of all entries whose source is a joined unit 0.867 +- 0.000
         | re-pointed per join 12.50 +- 0.02 | coin draws so far 55,207,725 (row draws so far 61,440)

skip sampler over M = 2000 matched entries, p = 2/501 (law: mean 7.984, variance 7.952):
  hits mean: coin 7.998, skip 8.021 | variance: coin 7.857, skip 7.929 | first hit index mean: coin 248.694, skip 247.233 | draws per join: coin 2000.000, skip 9.021
````

## Second run: the coin switched off (node coin-off-check.js 16)

Added 2026-12-10 after debate round 1, for finding D6 of the note. The script is the one above with one line
changed: `const chance = 2 / (n + 1);` became `const chance = 0; // COIN OFF: no existing entry is re-pointed`.

How to read this run:

- Everything else is the same, the random numbers included. The coin's random numbers are still drawn and thrown
  away, so both runs draw the same rows and the same weights. "coin draws so far" therefore counts random draws
  consumed. None of them re-points an entry: "re-pointed per join" is 0.00 everywhere.
- The "law" printed beside "born entries still on their original source" is still the law of the coin as built.
  With the coin off every born entry stays where it was (1.0000), so those columns are expected to differ from
  their law. They are not failed checks.
- "|mean weight|" is the same as in the first run, digit for digit, because no weight differs between the runs.
- What to compare with the first run: "top |eigenvalue|" and "share of all entries whose source is a joined unit".
  Here the top eigenvalue is 0.421 at every size and for every sign mix. In the first run it rises to 0.691 under
  the 8 to 1 mix and to 0.886 with only excitatory joiners.
- Why it does not rise here: when no old row is changed, each joiner listens only to earlier units and to itself.
  In order of joining the matrix is block lower-triangular, so its eigenvalues are those of the born block plus
  each joiner's summed weight onto itself.
- The limits of the first run apply unchanged. Nothing here is a project measurement.

````text
born pool N0 = 256, k = 8, w = 0.25; predicted bulk 0.4082; the ruled outlier line 1.5 x bulk = 0.6124; mean-drift line 0.0510; 16 seeds; value +- standard error

COL mix, 8 E then 1 I (the test file's _col_sign)
  N  257 | born entries still on their original source 1.0000 +- 0.0000 (law 0.9961); positive-weight 1.0000 +- 0.0000 (law 0.9922); negative-weight 1.0000 +- 0.0000 (law 1.0000)
         | |mean weight| 0.0019 +- 0.0003 (law 0.0000) | top |eigenvalue| 0.421 +- 0.003; seeds whose top mode is real positive 0.31, real negative 0.06 | share of all entries whose source is a joined unit 0.000 +- 0.000
         | re-pointed per join 0.00 +- 0.00 | coin draws so far 1,018 (row draws so far 16)
  N  512 | born entries still on their original source 1.0000 +- 0.0000 (law 0.5751); positive-weight 1.0000 +- 0.0000 (law 0.2901); negative-weight 1.0000 +- 0.0000 (law 0.8600)
         | |mean weight| 0.0147 +- 0.0005 (law 0.0151) | top |eigenvalue| 0.421 +- 0.002; seeds whose top mode is real positive 0.31, real negative 0.06 | share of all entries whose source is a joined unit 0.154 +- 0.001
         | re-pointed per join 0.00 +- 0.00 | coin draws so far 410,412 (row draws so far 4,096)
  N 1024 | born entries still on their original source 1.0000 +- 0.0000 (law 0.4108); positive-weight 1.0000 +- 0.0000 (law 0.0846); negative-weight 1.0000 +- 0.0000 (law 0.7370)
         | |mean weight| 0.0393 +- 0.0004 (law 0.0394) | top |eigenvalue| 0.421 +- 0.002; seeds whose top mode is real positive 0.31, real negative 0.06 | share of all entries whose source is a joined unit 0.403 +- 0.001
         | re-pointed per join 0.00 +- 0.00 | coin draws so far 2,272,827 (row draws so far 12,288)
  N 2048 | born entries still on their original source 1.0000 +- 0.0000 (law 0.3282); positive-weight 1.0000 +- 0.0000 (law 0.0247); negative-weight 1.0000 +- 0.0000 (law 0.6317)
         | |mean weight| 0.0597 +- 0.0003 (law 0.0599) | top |eigenvalue| 0.421 +- 0.002; seeds whose top mode is real positive 0.31, real negative 0.06 | share of all entries whose source is a joined unit 0.615 +- 0.001
         | re-pointed per join 0.00 +- 0.00 | coin draws so far 10,603,433 (row draws so far 28,672)
  N 4096 | born entries still on their original source 1.0000 +- 0.0000 (law 0.2745); positive-weight 1.0000 +- 0.0000 (law 0.0072); negative-weight 1.0000 +- 0.0000 (law 0.5417)
         | |mean weight| 0.0742 +- 0.0002 (law 0.0744) | top |eigenvalue| 0.421 +- 0.002; seeds whose top mode is real positive 0.31, real negative 0.06 | share of all entries whose source is a joined unit 0.764 +- 0.000
         | re-pointed per join 0.00 +- 0.00 | coin draws so far 46,575,275 (row draws so far 61,440)

alternating E / I
  N  257 | born entries still on their original source 1.0000 +- 0.0000 (law 0.9961); positive-weight 1.0000 +- 0.0000 (law 0.9922); negative-weight 1.0000 +- 0.0000 (law 1.0000)
         | |mean weight| 0.0019 +- 0.0003 (law 0.0000) | top |eigenvalue| 0.421 +- 0.003; seeds whose top mode is real positive 0.31, real negative 0.06 | share of all entries whose source is a joined unit 0.000 +- 0.000
         | re-pointed per join 0.00 +- 0.00 | coin draws so far 1,018 (row draws so far 16)
  N  512 | born entries still on their original source 1.0000 +- 0.0000 (law 0.4995); positive-weight 1.0000 +- 0.0000 (law 0.4990); negative-weight 1.0000 +- 0.0000 (law 0.5000)
         | |mean weight| 0.0013 +- 0.0002 (law 0.0001) | top |eigenvalue| 0.421 +- 0.002; seeds whose top mode is real positive 0.31, real negative 0.06 | share of all entries whose source is a joined unit 0.155 +- 0.001
         | re-pointed per join 0.00 +- 0.00 | coin draws so far 392,705 (row draws so far 4,096)
  N 1024 | born entries still on their original source 1.0000 +- 0.0000 (law 0.2496); positive-weight 1.0000 +- 0.0000 (law 0.2493); negative-weight 1.0000 +- 0.0000 (law 0.2500)
         | |mean weight| 0.0011 +- 0.0002 (law 0.0001) | top |eigenvalue| 0.421 +- 0.002; seeds whose top mode is real positive 0.31, real negative 0.06 | share of all entries whose source is a joined unit 0.403 +- 0.001
         | re-pointed per join 0.00 +- 0.00 | coin draws so far 1,964,548 (row draws so far 12,288)
  N 2048 | born entries still on their original source 1.0000 +- 0.0000 (law 0.1248); positive-weight 1.0000 +- 0.0000 (law 0.1246); negative-weight 1.0000 +- 0.0000 (law 0.1250)
         | |mean weight| 0.0007 +- 0.0002 (law 0.0001) | top |eigenvalue| 0.421 +- 0.002; seeds whose top mode is real positive 0.31, real negative 0.06 | share of all entries whose source is a joined unit 0.615 +- 0.001
         | re-pointed per join 0.00 +- 0.00 | coin draws so far 8,253,967 (row draws so far 28,672)
  N 4096 | born entries still on their original source 1.0000 +- 0.0000 (law 0.0624); positive-weight 1.0000 +- 0.0000 (law 0.0623); negative-weight 1.0000 +- 0.0000 (law 0.0625)
         | |mean weight| 0.0007 +- 0.0002 (law 0.0000) | top |eigenvalue| 0.421 +- 0.003; seeds whose top mode is real positive 0.31, real negative 0.06 | share of all entries whose source is a joined unit 0.764 +- 0.001
         | re-pointed per join 0.00 +- 0.00 | coin draws so far 33,415,708 (row draws so far 61,440)

all E
  N  257 | born entries still on their original source 1.0000 +- 0.0000 (law 0.9961); positive-weight 1.0000 +- 0.0000 (law 0.9922); negative-weight 1.0000 +- 0.0000 (law 1.0000)
         | |mean weight| 0.0019 +- 0.0003 (law 0.0000) | top |eigenvalue| 0.421 +- 0.003; seeds whose top mode is real positive 0.31, real negative 0.06 | share of all entries whose source is a joined unit 0.000 +- 0.000
         | re-pointed per join 0.00 +- 0.00 | coin draws so far 1,018 (row draws so far 16)
  N  512 | born entries still on their original source 1.0000 +- 0.0000 (law 0.6248); positive-weight 1.0000 +- 0.0000 (law 0.2495); negative-weight 1.0000 +- 0.0000 (law 1.0000)
         | |mean weight| 0.0193 +- 0.0004 (law 0.0192) | top |eigenvalue| 0.421 +- 0.002; seeds whose top mode is real positive 0.31, real negative 0.06 | share of all entries whose source is a joined unit 0.153 +- 0.001
         | re-pointed per join 0.00 +- 0.00 | coin draws so far 421,526 (row draws so far 4,096)
  N 1024 | born entries still on their original source 1.0000 +- 0.0000 (law 0.5312); positive-weight 1.0000 +- 0.0000 (law 0.0623); negative-weight 1.0000 +- 0.0000 (law 1.0000)
         | |mean weight| 0.0503 +- 0.0004 (law 0.0505) | top |eigenvalue| 0.421 +- 0.002; seeds whose top mode is real positive 0.31, real negative 0.06 | share of all entries whose source is a joined unit 0.402 +- 0.001
         | re-pointed per join 0.00 +- 0.00 | coin draws so far 2,476,383 (row draws so far 12,288)
  N 2048 | born entries still on their original source 1.0000 +- 0.0000 (law 0.5078); positive-weight 1.0000 +- 0.0000 (law 0.0156); negative-weight 1.0000 +- 0.0000 (law 1.0000)
         | |mean weight| 0.0767 +- 0.0002 (law 0.0769) | top |eigenvalue| 0.421 +- 0.002; seeds whose top mode is real positive 0.31, real negative 0.06 | share of all entries whose source is a joined unit 0.614 +- 0.001
         | re-pointed per join 0.00 +- 0.00 | coin draws so far 12,147,781 (row draws so far 28,672)
  N 4096 | born entries still on their original source 1.0000 +- 0.0000 (law 0.5019); positive-weight 1.0000 +- 0.0000 (law 0.0039); negative-weight 1.0000 +- 0.0000 (law 1.0000)
         | |mean weight| 0.0955 +- 0.0002 (law 0.0955) | top |eigenvalue| 0.421 +- 0.002; seeds whose top mode is real positive 0.31, real negative 0.06 | share of all entries whose source is a joined unit 0.764 +- 0.000
         | re-pointed per join 0.00 +- 0.00 | coin draws so far 55,207,725 (row draws so far 61,440)

skip sampler over M = 2000 matched entries, p = 2/501 (law: mean 7.984, variance 7.952):
  hits mean: coin 7.998, skip 8.021 | variance: coin 7.857, skip 7.929 | first hit index mean: coin 248.694, skip 247.233 | draws per join: coin 2000.000, skip 9.021
````
