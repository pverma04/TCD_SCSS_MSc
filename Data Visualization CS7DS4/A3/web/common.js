// Shared helpers used by every view.

const BASELINE = "1961–1990", RECENT = "1996–2025";
const COLOR = { spring: "#257de0", autumn: "#f47230" };
// Darker shades for the blocks, so they read differently from the lines in the legend.
const BLOCK = { cold: "#185FA5", heat: "#993C1D" };

// City names as they should appear on screen (the data files use plain ASCII).
const DISPLAY = { "Sao Paulo": "São Paulo", "Bogota": "Bogotá" };
const displayName = name => DISPLAY[name] || name;

// Wrap a day difference into -182..+182, so 20 Dec -> 5 Jan is +16, not -349.
const wrap = d => ((d + 182.5) % 365 + 365) % 365 - 182.5;

// Plain-English text for a shift, e.g. "10 days earlier" or "no change".
function days(v) {
  const n = Math.abs(Math.round(v));
  if (n === 0) return "no change";
  return `${n} day${n === 1 ? "" : "s"} ${v < 0 ? "earlier" : "later"}`;
}
function likely(s) {
  const lo = Math.round(s.lo), hi = Math.round(s.hi);
  if (lo < 0 && hi < 0) return `likely ${-hi} to ${-lo} days earlier`;
  if (lo > 0 && hi > 0) return `likely ${lo} to ${hi} days later`;
  return `likely between ${days(lo)} and ${days(hi)}: could be no change`;
}

