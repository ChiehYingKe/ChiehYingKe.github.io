// 名片 HTML → 印刷用 PDF（96 × 60 mm，含 3 mm 出血）與預覽 PNG（已裁到 9 × 5.4 cm 成品尺寸）
const path = require('path');
const { chromium } = require('playwright');

(async () => {
  const dir = path.join(__dirname, 'card');
  const browser = await chromium.launch();
  const page = await browser.newPage({ deviceScaleFactor: 4 });
  await page.goto('file://' + path.join(dir, 'card.html'));
  await page.pdf({ path: path.join(dir, 'Chieh-Ying_Ke_business_card.pdf'), width: '96mm', height: '60mm', printBackground: true, preferCSSPageSize: true });
  const cards = await page.$$('section.card');
  const names = ['card_front_zh.png', 'card_back_en.png'];
  const mm = 96 / 25.4; // CSS px per mm
  for (let i = 0; i < cards.length; i++) {
    const b = await cards[i].boundingBox();
    await page.screenshot({ path: path.join(dir, names[i]), clip: { x: b.x + 3 * mm, y: b.y + 3 * mm, width: 90 * mm, height: 54 * mm } });
  }
  await browser.close();
  console.log('wrote card PDF and previews');
})();
