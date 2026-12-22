// World map: one dot per city, coloured by how much longer the warm season
// lasts now (spring warmth earlier + autumn warmth later). Click to select.

const MAP = { width: 844, height: 230, dot: 5.5 };
// Single-hue sequential scale; clamped so Mexico City (45 days) doesn't wash out the rest.
const LONGER_MAX = 35;
const longerColor = d3.scaleSequential([0, LONGER_MAX], d3.interpolateRgb("#a3d9c5", "#0b4a3b")).clamp(true);
const WEAK_COLOR = "#b3b3b3";

function drawMap(cities, world, onSelect) {
  const svg = d3.select("#map").attr("viewBox", [0, 0, MAP.width, MAP.height]);

  // Countries from Natural Earth (via world-atlas), without Antarctica to save space.
  const land = topojson.feature(world, world.objects.countries);
  land.features = land.features.filter(f => f.properties.name !== "Antarctica");
  const projection = d3.geoEqualEarth().fitExtent([[2, 2], [MAP.width - 2, MAP.height - 2]], land);
  svg.append("g").selectAll("path").data(land.features).join("path")
    .attr("d", d3.geoPath(projection)).attr("fill", "#ececec").attr("stroke", "white").attr("stroke-width", 0.5);

  // Nearby cities (London/Paris/Dublin, Beijing/Seoul) would overlap, so nudge the
  // dots apart with a short force simulation and draw a thin line to the true location.
  const nodes = cities.map(c => {
    const [px, py] = projection([c.lon, c.lat]);
    return { c, px, py, x: px, y: py, longer: c.weak ? null : c.autumn.shift - c.spring.shift };
  });
  const sim = d3.forceSimulation(nodes)
    .force("x", d3.forceX(d => d.px).strength(0.4))
    .force("y", d3.forceY(d => d.py).strength(0.4))
    .force("collide", d3.forceCollide(MAP.dot + 1.2))
    .stop();
  for (let i = 0; i < 300; i++) sim.tick();

  svg.append("g").selectAll("line").data(nodes.filter(d => Math.hypot(d.x - d.px, d.y - d.py) > 2)).join("line")
    .attr("x1", d => d.px).attr("y1", d => d.py).attr("x2", d => d.x).attr("y2", d => d.y)
    .attr("stroke", "#888").attr("stroke-width", 0.8);

  const ring = svg.append("circle").attr("r", MAP.dot + 4).attr("fill", "none")
    .attr("stroke", "#1a1a1a").attr("stroke-width", 1.5).attr("display", "none");

  const dots = svg.append("g").selectAll("circle").data(nodes).join("circle")
    .attr("cx", d => d.x).attr("cy", d => d.y).attr("r", MAP.dot)
    .attr("fill", d => d.c.weak ? WEAK_COLOR : longerColor(d.longer))
    .attr("stroke", "white").attr("stroke-width", 1.5).style("cursor", "pointer")
    .attr("tabindex", 0).attr("role", "button").attr("aria-label", d => displayName(d.c.city));

  const label = svg.append("text").attr("class", "map-label").attr("display", "none");

  const readout = d3.select("#map-readout");
  dots.on("pointerenter", (event, d) => readout.text(d.c.weak
      ? `${displayName(d.c.city)}: seasons too weak to measure (${d.c.range.toFixed(1)} °C yearly range)`
      : `${displayName(d.c.city)}: warm season ${Math.round(d.longer)} days longer ` +
        `(spring ${days(d.c.spring.shift)}, autumn ${days(d.c.autumn.shift)})`))
    .on("click", (event, d) => onSelect(d.c.city))
    .on("keydown", (event, d) => { if (event.key === "Enter" || event.key === " ") { event.preventDefault(); onSelect(d.c.city); } });

  // Colour legend: a gradient bar built from the same scale.
  const stops = d3.range(0, 1.001, 0.1).map(t => `${longerColor(t * LONGER_MAX)} ${t * 100}%`).join(",");
  d3.select("#map-legend").html(`
    <span>Warm season longer by</span>
    <span class="ramp"><i style="background:linear-gradient(90deg,${stops})"></i><b>0</b><b>${LONGER_MAX}+ days</b></span>
    <span><svg width="12" height="12"><circle cx="6" cy="6" r="5" fill="${WEAK_COLOR}"/></svg>Seasons too weak to measure</span>`);

  return {
    highlight(name) {
      const d = nodes.find(n => n.c.city === name);
      ring.attr("display", null).attr("cx", d.x).attr("cy", d.y);
      const right = d.x > MAP.width - 120;
      label.attr("display", null).attr("x", d.x + (right ? -12 : 12)).attr("y", d.y + 4)
        .attr("text-anchor", right ? "end" : "start").text(displayName(name));
      dots.filter(n => n === d).raise();
    },
  };
}
