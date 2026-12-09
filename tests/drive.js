// Drives the real CardWise page headlessly and records every ranked row
// for every merchant under several scenarios. Output: JSON on stdout.
const {JSDOM} = require('jsdom');
const fs = require('fs');
const [,, htmlPath, jsonPath] = process.argv;
const html = fs.readFileSync(htmlPath, 'utf8');
const data = fs.readFileSync(jsonPath, 'utf8');
const ALL = JSON.parse(data).cards.map(k => k.id);

// Merchant list straight from the page source (evaluated, so quoting doesn't matter).
const mSrc = html.slice(html.indexOf('const M=[') + 'const M='.length, html.indexOf('].map(([id,n,mcc,md,cat,o])') + 1);
const merchants = eval(mSrc).map(([id, name, mcc, md, cat]) => ({id, name, mcc, cat}));

const SCENARIOS = [
  {name: 'default', act: {}, portal: true},
  {name: 'not-activated', act: {'cff:2026Q4': 'no', 'dit:2026Q4': 'no'}, portal: true},
  {name: 'portal-off', act: {}, portal: false, only: ['marriott','united','hertz','hilton']},
  {name: 'online-grocery', act: {}, portal: true, only: ['safeway','wholefoods','kroger'], online: true},
  {name: 'citi-night', act: {}, portal: true, only: ['restaurant','starbucks'], night: true},
  {name: 'choices', act: {}, portal: true, choice: {ccash: {top: ['grocery']}, boacc: {c3: ['online']}, bizgold: {top2: ['electronics', 'wireless']},
     biltob: {c3: ['grocery']}, usbcash: {c5: ['tv', 'fastfood'], c2: ['grocery']}}},
  {name: 'no-applepay', act: {}, portal: true, applepay: false, only: ['nike','walgreens','safeway','apple','uber','hertz','restaurant']},
];

function runScenario(sc) {
  return new Promise(resolve => {
    const dom = new JSDOM(html, {runScripts: 'dangerously', url: 'https://x.test/', beforeParse(w) {
      w.fetch = () => Promise.resolve({ok: true, json: () => Promise.resolve(JSON.parse(data))});
      w.localStorage.setItem('cw-wallet', JSON.stringify(ALL));
      w.localStorage.setItem('cw-act2', JSON.stringify(sc.act));
      w.localStorage.setItem('cw-portal', JSON.stringify(sc.portal));
      if (sc.choice) w.localStorage.setItem('cw-choice', JSON.stringify(sc.choice));
    }});
    const w = dom.window, doc = w.document;
    setTimeout(() => {
      const out = {};
      for (const m of merchants) {
        if (sc.only && !sc.only.includes(m.id)) continue;
        const q = doc.getElementById('q');
        q.value = m.name; q.dispatchEvent(new w.Event('input', {bubbles: true}));
        const btn = doc.querySelector(`[data-m="${m.id}"]`);
        if (!btn) { out[m.id] = {error: 'not found in search'}; continue; }
        btn.click();
        const setBox = (id, v) => { const el = doc.getElementById(id); if (el && el.checked !== v) { el.checked = v; el.dispatchEvent(new w.Event('change', {bubbles: true})); } };
        if (sc.online) setBox('online', true);
        setBox('night', !!sc.night);
        setBox('applepay', sc.applepay !== false);
        const more = doc.getElementById('moreBtn');
        if (!more.hidden && more.textContent.startsWith('Show all')) more.click();
        const rows = [...doc.querySelectorAll('#rank tr')].map(tr => {
          const td = tr.querySelectorAll('td'), cn = td[1].querySelector('.cn');
          const via = cn.querySelector('.via');
          return {
            card: cn.childNodes[0].textContent.trim(),
            via: via ? via.textContent : null,
            earns: td[2].textContent, value: td[4].textContent,
            out: tr.classList.contains('out'), why: td[1].querySelector('.why').textContent,
          };
        });
        out[m.id] = {cat: m.cat, mcc: m.mcc, win: doc.querySelector('#win .card').textContent, winLab: doc.querySelector('#win .lab').textContent, rows};
      }
      resolve(out);
    }, 300);
  });
}

(async () => {
  const res = {merchants};
  for (const sc of SCENARIOS) res[sc.name] = await runScenario(sc);
  process.stdout.write(JSON.stringify(res));
})();
