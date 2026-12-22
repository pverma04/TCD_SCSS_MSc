// Range chart: spring and autumn shift for every measurable city, with likely
// ranges. Clicking a row (or a weak-season city below it) selects that city.

const R = { width: 480, rowH: 18, top: 44, left: 108, right: 12 };

function drawRange(cities, onSelect) {
  // Measurable cities, sorted by total change (autumn later + spring earlier).
  const rows = cities.filter(c => !c.weak)
    .sort((a, b) => (b.autumn.shift - b.spring.shift) - (a.autumn.shift - a.spring.shift));
  const weak = cities.filter(c => c.weak).sort((a, b) => a.range - b.range);
  const height = R.top + rows.length * R.rowH + 8;

  const svg = d3.select("#range").attr("viewBox", [0, 0, R.width, height]);
  const x = d3.scaleLinear([-36, 32], [R.left, R.width - R.right]);
  const y = (d, i) => R.top + i * R.rowH + R.rowH / 2;

  // Gridlines every 10 days, with a stronger line at zero.
  const ticks = [-30, -20, -10, 0, 10, 20, 30];
  svg.append("g").selectAll("line").data(ticks).join("line")
    .attr("x1", x).attr("x2", x).attr("y1", R.top - 4).attr("y2", height - 6)
    .attr("stroke", t => t === 0 ? "#999" : "#e7e7e7");
  svg.append("g").selectAll("text").data(ticks).join("text")
    .attr("class", "axis-label").attr("x", x).attr("y", R.top - 10).attr("text-anchor", "middle")
    .text(t => t === 0 ? "0" : Math.abs(t));
  svg.append("text").attr("class", "axis-label").attr("x", x(-1)).attr("y", 14).attr("text-anchor", "end")
    .text("← days earlier");
  svg.append("text").attr("class", "axis-label").attr("x", x(1)).attr("y", 14).text("days later →");

  const row = svg.append("g").selectAll("g").data(rows).join("g")
    .attr("class", "row").attr("transform", (d, i) => `translate(0,${y(d, i)})`)
    .attr("tabindex", 0).attr("role", "button")
    .attr("aria-label", d => `${displayName(d.city)}: spring ${days(d.spring.shift)}, autumn ${days(d.autumn.shift)}`);

  row.append("rect").attr("class", "row-bg")
    .attr("x", 0).attr("y", -R.rowH / 2).attr("width", R.width).attr("height", R.rowH);
  row.append("text").attr("class", "row-label").attr("x", R.left - 8).attr("y", 4)
    .attr("text-anchor", "end").text(d => displayName(d.city));

  // One mark per season: a faint line for the likely range, then the estimate.
  // Hollow mark = the likely range includes zero (could be no change).
  for (const [season, dy] of [["spring", -3], ["autumn", 3]]) {
    row.append("line")
      .attr("x1", d => x(d[season].lo)).attr("x2", d => x(d[season].hi)).attr("y1", dy).attr("y2", dy)
      .attr("stroke", COLOR[season]).attr("stroke-width", 2).attr("opacity", 0.4);
    const filled = d => d[season].clear ? COLOR[season] : "white";
    if (season === "spring") {
      row.append("circle").attr("cx", d => x(d.spring.shift)).attr("cy", dy).attr("r", 4.2)
        .attr("fill", filled).attr("stroke", COLOR.spring).attr("stroke-width", 1.5);
    } else {
      row.append("rect").attr("x", d => x(d.autumn.shift) - 3.6).attr("y", dy - 3.6)
        .attr("width", 7.2).attr("height", 7.2)
        .attr("fill", filled).attr("stroke", COLOR.autumn).attr("stroke-width", 1.5);
    }
  }

  const readout = d3.select("#range-readout");
  row.on("pointerenter focus", (event, d) => readout.text(
      `${displayName(d.city)}: spring ${days(d.spring.shift)} (${likely(d.spring)}), ` +
      `autumn ${days(d.autumn.shift)} (${likely(d.autumn)})`))
    .on("click", (event, d) => onSelect(d.city))
    .on("keydown", (event, d) => { if (event.key === "Enter" || event.key === " ") { event.preventDefault(); onSelect(d.city); } });

  // Weak-season cities: listed, not plotted, because "days shifted" means little there.
  d3.select("#weak-list").selectAll("button").data(weak).join("button")
    .attr("class", "chip")
    .html(d => `${displayName(d.city)} <span>${d.range.toFixed(1)} °C</span>`)
    .on("click", (event, d) => onSelect(d.city));

  // Called by main.js whenever the selection changes, from any view.
  return {
    highlight(name) {
      row.classed("selected", d => d.city === name);
      d3.selectAll("#weak-list .chip").classed("selected", d => d.city === name);
    },
  };
}
