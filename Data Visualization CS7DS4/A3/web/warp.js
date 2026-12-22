// Calendar warp: links each recent date to the baseline date with the same
// average temperature. Reads data/cities.json and data/warp.json, which come
// from analysis/compute_shifts.py.

const W = 900, H = 304;
const M = { top: 46, right: 16, bottom: 52, left: 16 };
const STRIP = 22;                       // height of each calendar strip
const Y_OLD = M.top;                    // top strip: baseline period
const Y_NEW = H - M.bottom - STRIP;     // bottom strip: recent period
const FADED = 0.18; // opacity of unreliable links

// The calendar shows one extra month at each end (December before January,
// January after December), so links that cross New Year are drawn in one piece.
const PAD = 31;
const x = d3.scaleLinear([-PAD, 365 + PAD], [M.left, W - M.right]);
const dayDate = d => new Date(Date.UTC(2023, 0, 1 + Math.round(d)));
const fmtDate = d3.utcFormat("%-d %B");

function drawWarp(city, curves) {
  const svg = d3.select("#warp").attr("viewBox", [0, 0, W, H]);
  svg.selectAll("*").remove();
  d3.select("#warp-title").text(`${displayName(city.city)}, ${city.country}`);
  d3.select("#warp-readout").text("");

  if (city.weak) {
    d3.select("#warp-summary").text(
      `Seasons too weak to measure: the average temperature only varies by ${city.range} °C over the year.`);
    d3.select("#warp-legend").html("");
    return; // a small yearly-curve chart goes here in a later step
  }

  d3.select("#warp-summary").html(
    `Spring warmth: ${days(city.spring.shift)} (${likely(city.spring)}).<br>` +
    `Autumn warmth: ${days(city.autumn.shift)} (${likely(city.autumn)}).`);

  const { old, new: now, links } = curves[city.city];

  // Clip so links that wrap past 1 January don't spill outside the strips.
  svg.append("clipPath").attr("id", "warp-clip")
    .append("rect").attr("x", x(-PAD)).attr("y", 0).attr("width", x(365 + PAD) - x(-PAD)).attr("height", H);

  // Month labels above the top strip and below the bottom strip.
  // Month labels; the repeated December and January are labelled in a lighter grey.
  const months = d3.utcMonths(dayDate(-PAD), dayDate(365 + PAD));
  const offset = m => d3.utcDay.count(dayDate(0), m);
  const repeat = m => offset(m) < 0 || offset(m) >= 365;
  for (const y of [Y_OLD - 8, Y_NEW + STRIP + 18]) {
    svg.append("g").selectAll("text").data(months).join("text")
      .attr("class", "axis-label").attr("x", m => x(offset(m) + 15)).attr("y", y)
      .attr("text-anchor", "middle").attr("opacity", m => repeat(m) ? 0.5 : 1)
      .text(d3.utcFormat("%b"));
  }
  svg.append("text").attr("class", "period-label").attr("x", M.left).attr("y", 14).text(`Then: ${BASELINE}`);
  svg.append("text").attr("class", "period-label").attr("x", M.left).attr("y", H - 6).text(`Now: ${RECENT}`);

  // Grey calendar strips: the main year, plus lighter repeated months at each end.
  for (const y of [Y_OLD, Y_NEW]) {
    svg.append("rect").attr("x", x(-PAD)).attr("y", y).attr("width", x(365 + PAD) - x(-PAD))
      .attr("height", STRIP).attr("fill", "var(--strip)");
    svg.append("rect").attr("x", x(0)).attr("y", y).attr("width", x(365) - x(0)).attr("height", STRIP)
      .attr("fill", "var(--strip)");
  }

  // Coloured blocks: days with no match in the other period.
  // Top: baseline days colder than anything now. Bottom: recent days warmer than anything then.
  function blocks(test, y, color, text) {
    const runs = [];
    let start = null;
    for (let d = -PAD; d <= 365 + PAD; d++) {
      const hit = d < 365 + PAD && test((d + 365) % 365);
      if (hit && start === null) start = d;
      if (!hit && start !== null) { runs.push([start, d]); start = null; }
    }
    svg.append("g").selectAll("rect").data(runs).join("rect")
      .attr("x", r => x(r[0])).attr("width", r => x(r[1]) - x(r[0]))
      .attr("y", y).attr("height", STRIP).attr("fill", color);
    // Lighten the parts that fall in the repeated months.
    svg.append("rect").attr("x", x(-PAD)).attr("width", x(0) - x(-PAD)).attr("y", y).attr("height", STRIP)
      .attr("fill", "white").attr("opacity", 0.55);
    svg.append("rect").attr("x", x(365)).attr("width", x(365 + PAD) - x(365)).attr("y", y).attr("height", STRIP)
      .attr("fill", "white").attr("opacity", 0.55);

    // Label the widest block inside the main year: inside it if the text fits,
    // otherwise just beside it on the grey strip.
    const main = runs.map(([a, b]) => [Math.max(a, 0), Math.min(b, 365)]).filter(([a, b]) => b > a);
    if (!main.length) return;
    const [a, b] = main.reduce((best, r) => (r[1] - r[0] > best[1] - best[0] ? r : best));
    const label = svg.append("text").attr("class", "block-label").attr("y", y + STRIP / 2 + 4).text(text);
    const width = label.node().getComputedTextLength();
    if (x(b) - x(a) >= width + 12) {
      label.attr("x", (x(a) + x(b)) / 2).attr("text-anchor", "middle").attr("fill", "white");
    } else if (x(b) + width + 8 < x(365)) {
      label.attr("x", x(b) + 6).attr("fill", color);
    } else {
      label.attr("x", x(a) - 6).attr("text-anchor", "end").attr("fill", color);
    }
  }
  blocks(d => old[d] < d3.min(now), Y_OLD, BLOCK.cold, "No longer this cold");
  blocks(d => now[d] > d3.max(old), Y_NEW, BLOCK.heat, "Never this warm before");

  // Which half of the year is warming? From the recent curve's coldest to warmest day.
  const lo = d3.minIndex(now), hi = d3.maxIndex(now);
  const warming = d => (d - lo + 365) % 365 < (hi - lo + 365) % 365;

  // Links: [recent day, matching baseline day, temperature, reliable 0/1].
  const data = links.map(([day, match, temp, reliable]) => ({
    day, match, temp, reliable, top: day + wrap(match - day),
    season: warming(day) ? "spring" : "autumn",
  }));
  // A link that crosses New Year may also fit whole a year later or earlier,
  // inside the repeated months; draw every copy that fits completely.
  const fits = v => v >= -PAD && v <= 365 + PAD;
  for (const d of [...data]) {
    for (const k of [-365, 365]) {
      if (fits(d.top + k) && fits(d.day + k)) data.push({ ...d, top: d.top + k, day: d.day + k });
    }
  }
  // Thinner lines when links are dense (spacing is set in compute_shifts.py).
  const spacing = links.length > 1 ? links[1][0] - links[0][0] : 5;
  const width = spacing >= 4 ? 2 : 1;
  const g = svg.append("g").attr("clip-path", "url(#warp-clip)");
  const lines = g.selectAll("line.link").data(data).join("line").attr("class", "link")
    .attr("x1", d => x(d.top)).attr("y1", Y_OLD + STRIP + 2)
    .attr("x2", d => x(d.day)).attr("y2", Y_NEW - 2)
    .attr("stroke", d => COLOR[d.season]).attr("stroke-width", width)
    .attr("stroke-linecap", "round").attr("opacity", d => d.reliable ? 1 : FADED);

  // Wide invisible lines on top make hovering easy.
  const readout = d3.select("#warp-readout");
  g.selectAll("line.hit").data(data).join("line").attr("class", "hit")
    .attr("x1", d => x(d.top)).attr("y1", Y_OLD + STRIP)
    .attr("x2", d => x(d.day)).attr("y2", Y_NEW)
    .attr("stroke", "transparent").attr("stroke-width", 10)
    .on("pointerenter click", (event, d) => {
      lines.attr("stroke-width", l => l.match === d.match && l.temp === d.temp ? width + 2 : width);
      const shift = wrap(d.match - d.day);
      readout.text(
        `${fmtDate(dayDate(d.day))} now averages ${d.temp.toFixed(1)} °C. ` +
        `In ${BASELINE} that came on ${fmtDate(dayDate(d.match))}: ` +
        `${days(-shift).replace("earlier", "earlier now").replace("later", "later now")}` +
        (d.reliable ? "." : ". Flat part of the year, so treat with caution."));
    })
    .on("pointerleave", () => lines.attr("stroke-width", width));

  d3.select("#warp-legend").html(`
    <span><i class="swatch" style="background:${COLOR.spring}"></i>Spring link</span>
    <span><i class="swatch" style="background:${COLOR.autumn}"></i>Autumn link</span>
    <span><i class="swatch" style="background:${COLOR.spring};opacity:${FADED}"></i>Faded: flat part of the year, unreliable</span>
    <span>Dark blocks: temperatures with no match in the other period</span>`);
}
