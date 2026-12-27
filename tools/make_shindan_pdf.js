/* 経理のAI簡易診断の結果のPDF（180通り）を作り直す。メールから直接開くファイルで、公開先は /ai/keiri-shindan/3122.pdf の形。
   src/shindan.js・build.py の SD_SHEETS・sd_letter・site.css の .sdp を直したら、必ず動かしてからコミットする。
     python3 src/build.py && node tools/make_shindan_pdf.js
   一部だけ作り直すときは番号の形を渡す（例：税理士に任せている方の60通りは '^.3'）。2つ目に書き出し先も指定できる */
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const ROOT = path.join(__dirname, '..', 'site'), OUT = process.argv[3] || path.join(__dirname, '..', 'src', 'keiri-shindan');
const ONLY = new RegExp(process.argv[2] || '.');
const TYPES = { '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.js': 'text/javascript', '.svg': 'image/svg+xml', '.woff2': 'font/woff2' };

(async () => {
  const server = http.createServer((req, res) => {
    const f = path.join(ROOT, decodeURIComponent(new URL(req.url, 'http://x').pathname));
    fs.readFile(f, (e, d) => { res.writeHead(e ? 404 : 200, { 'Content-Type': TYPES[path.extname(f)] || 'application/octet-stream' }); res.end(e ? '' : d); });
  }).listen(0);
  await new Promise(r => server.once('listening', r));
  const base = `http://localhost:${server.address().port}/ai/shindan.html?a=`;
  fs.mkdirSync(OUT, { recursive: true });
  const codes = [];
  for (const a of '123') for (const b of '123') for (const c of '1234') for (const d of '12345') if (ONLY.test(a + b + c + d)) codes.push(a + b + c + d);
  const browser = await chromium.launch();
  await Promise.all([0, 1, 2, 3].map(async () => {
    const page = await browser.newPage();
    await page.route(/googletagmanager|clarity|google-analytics/, r => r.abort());
    for (let code; (code = codes.shift());) {
      await page.goto(base + code);
      await page.evaluate(() => document.fonts.ready);
      await page.pdf({ path: path.join(OUT, code + '.pdf'), preferCSSPageSize: true, printBackground: true });
    }
  }));
  await browser.close(); server.close();
  console.log(fs.readdirSync(OUT).length, 'PDF');
})();
