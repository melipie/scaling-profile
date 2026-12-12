// How often do AI safety grants grow, and by how much?
//
// Reads every public grant listed on grantmaking.ai (CC BY-SA) and measures:
//   1. renewals: each grant compared with the same funder's previous grant to the same recipient
//   2. follow-ons: each grant compared with the largest earlier grant the recipient had from any funder
//   3. scaling grants: follow-ons at or above a size floor and a multiple of that largest earlier grant,
//      and how many came from a funder with no earlier grant to the recipient
//
// Run with Node 18 or later:   node analysis/scaling-grants.mjs
// Or paste into the browser console on https://app.grantmaking.ai (the API blocks other sites).
// Node writes grants-snapshot.json and results.json next to this file.

const BASE = 'https://app.grantmaking.ai/api/v1';
const FLOORS = [250_000, 500_000, 1_000_000, 2_000_000];
const CUTOFFS = [2, 3, 4, 5, 8, 10];
const MAIN = { floor: 1_000_000, cutoff: 4 };
// Universities take grants for many separate labs, and some funders list a catch-all recipient,
// so a jump in what they receive says nothing about one organisation growing. Leave them out.
const EXCLUDE = /universit|college|institute of technology|various individuals/i;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function fetchAllGrants() {
  const rows = [];
  for (let offset = 0; ; offset += 100) {
    const res = await fetch(`${BASE}/grants?limit=100&offset=${offset}`);
    if (res.status === 429) { await sleep(1000 * Number(res.headers.get('Retry-After') || 10)); offset -= 100; continue; }
    if (!res.ok) throw new Error(`HTTP ${res.status} at offset ${offset}`);
    const { data, meta } = await res.json();
    rows.push(...data);
    if (!data.length || rows.length >= meta.total) break;
  }
  return rows;
}

const quantile = (xs, q) => {
  const s = [...xs].sort((a, b) => a - b);
  const i = (s.length - 1) * q, lo = Math.floor(i), hi = Math.ceil(i);
  return s[lo] + (s[hi] - s[lo]) * (i - lo);
};
const round = (x, d = 2) => Math.round(x * 10 ** d) / 10 ** d;

function analyse(all) {
  // Keep grants with a visible USD amount above zero and an award date.
  // Some grants only carry a year or a month; the API dates those to its first day.
  const usable = all.filter((g) => !g.amountHidden && g.amount != null && Number(g.amount) > 0 && g.dateAwarded && (g.currency || 'USD') === 'USD');
  const excluded = usable.filter((g) => EXCLUDE.test(g.recipient?.name ?? ''));
  const grants = usable
    .filter((g) => !EXCLUDE.test(g.recipient?.name ?? ''))
    .map((g) => ({
      id: g.id, amount: Number(g.amount), date: g.dateAwarded,
      funder: g.funder?.id ?? `name:${g.funder?.name}`, funderName: g.funder?.name ?? '',
      recipient: g.recipient?.id ?? `name:${g.recipient?.name}`, recipientName: g.recipient?.name ?? '',
    }))
    .sort((a, b) => a.date.localeCompare(b.date));

  const byRecipient = new Map();
  for (const g of grants) {
    if (!byRecipient.has(g.recipient)) byRecipient.set(g.recipient, []);
    byRecipient.get(g.recipient).push(g);
  }

  const renewals = [];  // new grant / same funder's previous grant
  const followOns = []; // grant / largest earlier grant from any funder
  for (const list of byRecipient.values()) {
    for (const g of list) {
      const earlier = list.filter((e) => e.date < g.date); // strictly earlier award date
      if (!earlier.length) continue;
      const sameFunder = earlier.filter((e) => e.funder === g.funder);
      if (sameFunder.length) renewals.push(g.amount / sameFunder[sameFunder.length - 1].amount);
      const largest = Math.max(...earlier.map((e) => e.amount));
      followOns.push({ ...g, largest, ratio: g.amount / largest, newFunder: !sameFunder.length });
    }
  }

  const isCG = (g) => /coefficient giving|open philanthropy/i.test(g.funderName);
  const sensitivity = [];
  for (const floor of FLOORS) for (const cutoff of CUTOFFS) {
    const hits = followOns.filter((f) => f.amount >= floor && f.ratio >= cutoff);
    sensitivity.push({ floor, cutoff, n: hits.length, newFunder: hits.filter((h) => h.newFunder).length, coefficientGiving: hits.filter(isCG).length });
  }
  const main = followOns.filter((f) => f.amount >= MAIN.floor && f.ratio >= MAIN.cutoff);
  const big = followOns.filter((f) => f.amount >= 1_000_000).map((f) => f.ratio);
  const bands = [[0, 1], [1, 2], [2, 4], [4, 8], [8, 16], [16, Infinity]];

  return {
    pulled: new Date().toISOString().slice(0, 10),
    grantsListed: all.length,
    grantsWithAmountAndDate: usable.length,
    excludedUniversitiesAndCatchAll: { grants: excluded.length, recipients: new Set(excluded.map((g) => g.recipient?.id)).size },
    grantsUsed: grants.length,
    recipients: byRecipient.size,
    renewals: { n: renewals.length, median: round(quantile(renewals, 0.5)), shareHalfToDouble: round(renewals.filter((r) => r >= 0.5 && r <= 2).length / renewals.length) },
    followOns: {
      n: followOns.length,
      p50: round(quantile(followOns.map((f) => f.ratio), 0.5)), p75: round(quantile(followOns.map((f) => f.ratio), 0.75)),
      p90: round(quantile(followOns.map((f) => f.ratio), 0.9)), p95: round(quantile(followOns.map((f) => f.ratio), 0.95)),
    },
    grantsOver1MByRatio: Object.fromEntries(bands.map(([a, b]) => [`${a}-${b === Infinity ? 'up' : b}x`, big.filter((r) => r >= a && r < b).length])),
    scalingGrants: {
      definition: `at least $${MAIN.floor.toLocaleString('en-US')} and at least ${MAIN.cutoff}x the recipient's largest earlier grant`,
      n: main.length, newFunder: main.filter((m) => m.newFunder).length, coefficientGiving: main.filter(isCG).length,
      list: main.map((m) => ({ recipient: m.recipientName, funder: m.funderName, date: m.date, amount: m.amount, largestEarlier: m.largest, ratio: round(m.ratio, 1), newFunder: m.newFunder })),
    },
    sensitivity,
  };
}

const all = globalThis.__grants ?? await fetchAllGrants();
globalThis.__grants = all;
const results = analyse(all);

if (typeof process !== 'undefined' && process.versions?.node) {
  const { writeFileSync } = await import('node:fs');
  const { dirname, join } = await import('node:path');
  const dir = dirname(process.argv[1]);
  writeFileSync(join(dir, 'grants-snapshot.json'), JSON.stringify(all));
  writeFileSync(join(dir, 'results.json'), JSON.stringify(results, null, 2));
  console.log(JSON.stringify({ ...results, scalingGrants: { ...results.scalingGrants, list: `${results.scalingGrants.list.length} rows in results.json` } }, null, 2));
}
results;
