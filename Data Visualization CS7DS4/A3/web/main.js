// Loads the data and links the views: selecting a city in one view updates all.

// The page is designed at 1400 x 990 (about A4 landscape). Scale it to fit the
// window like a slide, so the whole visualization is always on one screen.
const PAGE = { width: 1400, height: 990 };
function fitPage() {
  const page = document.getElementById("page");
  const scale = Math.min(window.innerWidth / PAGE.width, window.innerHeight / PAGE.height);
  page.style.transform = `scale(${scale})`;
  page.style.left = `${Math.max(0, (window.innerWidth - PAGE.width * scale) / 2)}px`;
}
window.addEventListener("resize", fitPage);
fitPage();

Promise.all([
  d3.json("data/cities.json"),
  d3.json("data/warp.json"),
  d3.json("data/countries-110m.json"),
]).then(([cities, curves, world]) => {
  const byName = name => cities.find(c => c.city === name);

  // Hover text belongs to whatever was hovered last; clear it when the selection changes.
  const hints = {
    "#map-readout": "Hover over a dot for its numbers; click to open its calendar.",
    "#range-readout": "Hover over a city for its numbers; click to open its calendar.",
  };

  function select(name) {
    for (const [id, text] of Object.entries(hints)) d3.select(id).text(text);
    drawWarp(byName(name), curves);
    range.highlight(name);
    map.highlight(name);
  }

  // Headline finding, worked out from the data so it always matches the charts.
  const measured = cities.filter(c => !c.weak);
  const both = measured.filter(c => c.spring.clear && c.spring.shift < 0 && c.autumn.clear && c.autumn.shift > 0).length;
  const median = season => d3.median(measured, c => c[season].shift);
  d3.select("#headline").text(
    `In ${both} of ${measured.length} cities with clear seasons, spring warmth now comes earlier and autumn warmth lasts longer: ` +
    `typically ${Math.round(-median("spring"))} days earlier and ${Math.round(median("autumn"))} days later.`);

  const range = drawRange(cities, select);
  const map = drawMap(cities, world, select);
  select("Dublin");
}).catch(error => {
  // If a data file fails to load, say so on the page instead of showing a blank screen.
  console.error(error);
  d3.select("main").html(
    `<p class="load-error">The data could not be loaded (${error.message}). ` +
    `Check that the files in web/data/ are present, and that the page is opened ` +
    `through a web server (Live Server, or the published site), not by double-clicking.</p>`);
});
