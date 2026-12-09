// Checks the card-credits feature: which credits show for a merchant,
// marking used/unused, period keys, and expired credits staying hidden.
// Usage: node tests/benefits.js index.html cards.json
const {JSDOM} = require('jsdom');
const fs = require('fs');
const [,, htmlPath, jsonPath] = process.argv;
const html = fs.readFileSync(htmlPath, 'utf8');
const data = JSON.parse(fs.readFileSync(jsonPath, 'utf8'));
let fails = 0, checks = 0;
const ok = (cond, msg) => { checks++; if (!cond) { fails++; console.log('FAIL:', msg); } };

// Expected merchant -> {card.credit} for a wallet holding every card with credits.
const EXPECT = {
  uber: ['plat.uber', 'plat.uberone', 'gold.uber', 'csr.travel', 'dgold.ride', 'dplat.ride', 'dres.ride'],
  ubereats: ['plat.uber', 'plat.uberone', 'gold.uber', 'brilliant.dining'],
  lyft: ['csr.lyft', 'csr.travel', 'dgold.ride', 'dplat.ride', 'dres.ride'],
  stubhub: ['csr.stubhub'], viagogo: ['csr.stubhub'],
  doordash: ['csr.doordash', 'brilliant.dining'], restaurant: ['csr.dining', 'plat.resy', 'gold.resy', 'dplat.resy', 'dres.resy', 'brilliant.dining'],
  dunkin: ['gold.dunkin', 'brilliant.dining'], mcdonalds: ['brilliant.dining'],
  grubhub: ['gold.dining', 'bizgold.flex', 'brilliant.dining'], cheesecake: ['gold.dining', 'csr.dining', 'plat.resy', 'gold.resy', 'dplat.resy', 'dres.resy', 'brilliant.dining'],
  disneyplus: ['plat.digital', 'bcp.disney'], hulu: ['plat.digital', 'bcp.disney'], nytimes: ['plat.digital'],
  lululemon: ['plat.lulu'], walmart: ['plat.walmartplus'], equinox: ['plat.equinox'], clear: ['plat.clear'],
  oura: ['plat.oura'], peloton: ['csr.peloton'], blacklane: ['se.blacklane', 'csr.travel'],
  bestbuy: ['se.splurge'], livenation: ['se.splurge'],
  costco: [], target: [], shell: [], fedex: ['bizgold.flex'], staples: ['bizgold.flex'], hilton: ['aspire.resort','csp.hotel','csr.edit','csr.selecthotels','csr.travel','plat.hotel','se.hotel','sp.hotel','surpass.hilton','vx.travel'],
};

const wallet = data.cards.filter(c => c.benefits && c.benefits.length).map(c => c.id);
const dom = new JSDOM(html, {runScripts: 'dangerously', url: 'https://x.test/', beforeParse(w) {
  w.fetch = () => Promise.resolve({ok: true, json: () => Promise.resolve(data)});
  w.localStorage.setItem('cw-wallet', JSON.stringify(wallet));
}});
const w = dom.window, d = w.document;
const pick = id => { const q = d.getElementById('q'), name = eval(html.slice(html.indexOf('const M=[') + 8, html.indexOf('].map(([id,n,mcc,md,cat,o])') + 1)).find(m => m[0] === id)[1];
  q.value = name; q.dispatchEvent(new w.Event('input', {bubbles: true})); d.querySelector(`[data-m="${id}"]`).click(); };
const shown = () => [...d.querySelectorAll('#perks [data-benbtn]')].map(b => b.dataset.benbtn.replace('|', '.'));

setTimeout(() => {
  const now = new Date();
  // 1) Merchant -> credits shown
  for (const [mid, exp] of Object.entries(EXPECT)) {
    pick(mid);
    const got = shown();
    const want = exp.filter(x => { const [c, b] = x.split('.'); const ben = data.cards.find(k => k.id === c).benefits.find(z => z.id === b); return !ben.until || new Date(ben.until + 'T23:59:59') >= now; });
    ok(JSON.stringify([...got].sort()) === JSON.stringify([...want].sort()), `${mid}: credits shown ${JSON.stringify(got.sort())}, expected ${JSON.stringify(want.sort())}`);
  }
  // 2) Travel-site credits only when travel sites are on
  pick('marriott');
  ok(shown().includes('plat.hotel') && shown().includes('csp.hotel'), 'marriott: travel-site hotel credits shown when travel sites are on');
  const portal = d.getElementById('portal'); portal.checked = false; portal.dispatchEvent(new w.Event('change', {bubbles: true}));
  ok(!shown().includes('plat.hotel') && !shown().includes('csp.hotel'), 'marriott: travel-site hotel credits hidden when travel sites are off');
  portal.checked = true; portal.dispatchEvent(new w.Event('change', {bubbles: true}));
  // 3) Mark used / unused, keyed to the current period
  pick('uber');
  d.querySelector('[data-benbtn="gold|uber"]').click();
  const key = `gold.uber@${now.getFullYear()}-${now.getMonth() + 1}`;
  ok(JSON.parse(w.localStorage.getItem('cw-used'))[key] === true, `marking Gold Uber Cash used saves ${key}`);
  d.getElementById('tabCred').click();
  ok(d.querySelector('#credits [data-ben="gold|uber"]').checked, 'Credits tab checkbox reflects used');
  ok(/Used/.test(d.querySelector('[data-benbtn="gold|uber"]').closest('li').textContent), 'panel shows Used');
  d.querySelector('[data-ben="gold|uber"]').click();
  ok(!(key in JSON.parse(w.localStorage.getItem('cw-used'))), 'unticking in the wallet clears it');
  // 4) Wallet summary counts
  d.getElementById('tabCards').click();
  const sum = d.querySelector('#wallet [data-credfilter="plat"]').textContent;
  const n = data.cards.find(c => c.id === 'plat').benefits.length;
  ok(sum === `${n} unused`, `Platinum badge says ${n} unused: "${sum}"`);
  const tot = Number(d.getElementById('credCnt').textContent);
  ok(tot > 0, 'Credits tab shows the unused count');
  ok(!d.getElementById('wsum'), 'no folded wallet summary bar');
  // 4b) Credits tab: groups and filter
  d.querySelector('#wallet [data-credfilter="plat"]').click();
  ok(!d.getElementById('credits').hidden && d.querySelector('.cfil [data-credfilter="plat"][aria-pressed="true"]'), 'card badge opens the Credits tab filtered to that card');
  ok([...d.querySelectorAll('#credits [data-ben]')].every(x => x.dataset.ben.startsWith('plat|')), 'filtered list only shows that card');
  const groups = [...d.querySelectorAll('#credits .cgrp')].map(x => x.textContent);
  ok(groups.length >= 1 && groups.every(g => /^(Resets [A-Z][a-z]{2} \d+ · (last day|\d+ days left)\$[\d.,]+ unused|Card year · anniversary not set)/.test(g)), `groups are headed by reset date: ${JSON.stringify(groups.slice(0,3))}`);
  const days = [...d.querySelectorAll('#credits .cgrp')].map(g => +((g.textContent.match(/(\d+) days left/) || [])[1] || 0)).filter(Boolean);
  ok(days.every((v, i) => i === 0 || v >= days[i - 1]), 'groups are ordered soonest first');
  d.querySelector('.cfil [data-credfilter="all"]').click();
  ok(d.querySelectorAll('#credits [data-ben]').length > n, 'All cards shows every card\'s credits');
  // 5) Every credit is well-formed
  const mids = new Set(eval(html.slice(html.indexOf('const M=[') + 8, html.indexOf('].map(([id,n,mcc,md,cat,o])') + 1)).map(m => m[0]));
  for (const c of data.cards) for (const b of (c.benefits || [])) {
    ok(['month', 'quarter', 'half', 'year', 'anniversary'].includes(b.period), `${c.id}.${b.id}: period ${b.period}`);
    ok(typeof b.amount === 'number' && b.amount > 0, `${c.id}.${b.id}: amount`);
    for (const m of ((b.match || {}).merchants || [])) ok(mids.has(m), `${c.id}.${b.id}: merchant "${m}" exists in the search list`);
    for (const cat of ((b.match || {}).cats || [])) ok(data.categories.includes(cat), `${c.id}.${b.id}: category "${cat}"`);
  }
  // 7) Card-anniversary credits: manual until a month is set, then keyed to the card year
  pick('lyft');
  d.querySelector('[data-benbtn="csr|travel"]').click();
  ok(JSON.parse(w.localStorage.getItem('cw-used'))['csr.travel@cardyear'], 'anniversary credit without a month is stored as card-year (manual)');
  d.querySelector('.cfil [data-credfilter="csr"]').click();
  const sel = d.querySelector('#credits select[data-anniv="csr"]');
  ok(!!sel, 'CSR credits list offers an anniversary-month picker');
  d.querySelector('.cfil [data-credfilter="plat"]').click();
  ok(!d.querySelector('select[data-anniv="plat"]'), 'Platinum (calendar-year credits only) has no anniversary picker');
  d.querySelector('.cfil [data-credfilter="csr"]').click();
  const sel2 = d.querySelector('#credits select[data-anniv="csr"]'); sel2.value = '3'; sel2.dispatchEvent(new w.Event('change', {bubbles: true}));
  const cy = now.getMonth() + 1 >= 3 ? now.getFullYear() : now.getFullYear() - 1;
  const u2 = JSON.parse(w.localStorage.getItem('cw-used'));
  ok(u2[`csr.travel@cy${cy}`] && !u2['csr.travel@cardyear'], `setting March moves the mark to card year cy${cy}`);
  ok(JSON.parse(w.localStorage.getItem('cw-anniv')).csr === 3, 'anniversary month is saved');
  const li = d.querySelector('[data-ben="csr|travel"]').closest('li').textContent;
  ok(li.includes(`Card year since Mar ${cy}`) && /resets Mar 1/i.test(li), `label and reset date follow the anniversary: "${li.replace(/\s+/g,' ').trim()}"`);
  const yearLi = d.querySelector('[data-ben="csr|edit"]').closest('li').textContent;
  const yearHead = d.querySelector('[data-ben="csr|edit"]').closest('ul').previousElementSibling.textContent;
  ok(yearLi.includes(`${now.getFullYear()} calendar year`) && /Resets Jan 1/.test(yearHead), `calendar-year credits sit under the Jan 1 reset group: "${yearHead}"`);
  // 6) Adding a card with credits asks which are already used
  for (const id of ['plat', 'gold']) { const x = d.querySelector(`[data-rm="${id}"]`); if (x) x.click(); }
  const addBtn = d.getElementById('addBtn'); if (d.getElementById('picker').hidden) addBtn.click();
  d.querySelector('[data-add="plat"]').click();
  const boxes = [...d.querySelectorAll('#plist input[data-setup]')];
  const nPlat = data.cards.find(c => c.id === 'plat').benefits.filter(b => !b.until || new Date(b.until + 'T23:59:59') >= now).length;
  ok(boxes.length === nPlat, `adding Platinum lists its ${nPlat} credits (got ${boxes.length})`);
  ok(d.getElementById('pq').hidden, 'card search is hidden during the credits step');
  d.querySelector('#plist input[data-setup="uber"]').checked = true;
  d.querySelector('#plist input[data-setup="resy"]').checked = true;
  d.querySelector('[data-setupdone="save"]').click();
  const used = JSON.parse(w.localStorage.getItem('cw-used'));
  const pk = p => p === 'month' ? `${now.getFullYear()}-${now.getMonth() + 1}` : `${now.getFullYear()}Q${Math.floor(now.getMonth() / 3) + 1}`;
  ok(used[`plat.uber@${pk('month')}`] && used[`plat.resy@${pk('quarter')}`], 'ticked credits are saved as used for their current period');
  ok(Object.keys(used).filter(k => k.startsWith('plat.')).length === 2, 'unticked credits stay unused');
  ok(!d.getElementById('pq').hidden && d.querySelector('[data-add="gold"]'), 'picker returns to the card list after saving');
  ok(!d.querySelector('#wallet .clist, #wallet details.ben'), 'card rows stay one line (no credits lists in the Cards tab)');
  d.querySelector('[data-add="gold"]').click(); d.querySelector('[data-setupdone="skip"]').click();
  ok(!Object.keys(JSON.parse(w.localStorage.getItem('cw-used'))).some(k => k.startsWith('gold.')), '"None used yet" marks nothing');
  const xc = d.querySelector('[data-rm="costco"]'); if (xc) xc.click();
  d.querySelector('[data-add="costco"]').click();
  ok(!d.querySelector('#plist input[data-setup]'), 'a card without credits skips the step');
  console.log(`${checks} benefit checks`); console.log(fails ? `${fails} FAILURES` : 'ALL PASS');
  process.exit(fails ? 1 : 0);
}, 300);
