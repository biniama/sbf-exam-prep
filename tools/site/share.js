// Draws the pictures shown when the page is shared, from the page itself.
// Needs Playwright and the site running locally: node tools/site/share.js http://localhost:8787
const { chromium } = require("playwright");
const path = require("path");

(async () => {
  const browser = await chromium.launch();
  for (const [lang, page] of [["de", "/"], ["en", "/en"]]) {
    const tab = await browser.newPage({ viewport: { width: 1200, height: 630 }, colorScheme: "light", reducedMotion: "reduce" });
    await tab.goto(process.argv[2] + page, { waitUntil: "networkidle" });
    await tab.addStyleTag({ content: "nav, .lang, .row, .free, .legend, .pitch .lead { display: none !important } .hero { --water: 290px } .pitch { min-height: 268px; padding-block: 12px 0 } .coast { width: 510px }" });
    await tab.screenshot({ path: path.join(__dirname, "../../sbf-hosting/site/img", `share-${lang}.png`) });
  }
  await browser.close();
})();
