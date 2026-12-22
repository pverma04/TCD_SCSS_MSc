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

  function select(name) {
    drawWarp(byName(name), curves);
    range.highlight(name);
    map.highlight(name);
  }

  const range = drawRange(cities, select);
  const map = drawMap(cities, world, select);
  select("Dublin");
});
