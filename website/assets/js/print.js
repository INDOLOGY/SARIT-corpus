/* SARIT search — printable view of a whole text (for "Save as PDF" in the browser).
   The text is the one the reading page shows, made from the TEI file during the build
   (data/t/<id>.txt and data/m/<id>.json). Nothing is stored for this page beyond that. */
(function () {
  'use strict';
  const C = self.SaritCommon, S = C.S;
  const $ = s => document.querySelector(s);
  const id = new URLSearchParams(location.search).get('t');
  let t = null, lines = null, kinds = '', meta = null, job = 0;
  const BATCH = 2000;      // passages rendered at a time, so that a long text does not freeze the page

  function status(s, err) { const el = $('#p-status'); el.innerHTML = s || ''; el.classList.toggle('error', !!err); }

  function header() {
    const au = C.authorsOf(t);
    let h = '<h1 class="p-title">' + C.esc(t.title) + '</h1>';
    if (t.subtitle) h += '<p class="p-sub">' + C.esc(t.subtitle) + '</p>';
    if (au) h += '<p class="p-author">' + C.esc(au) + '</p>';
    h += '<dl class="p-meta">';
    if (t.source) h += '<dt>Source</dt><dd>' + t.source.map(C.esc).join('<br>') + '</dd>';
    if (t.gretilHeader) h += '<dt>GRETIL</dt><dd>' + t.gretilHeader.map(C.esc).join('<br>') + '</dd>';
    if (t.resp) h += '<dt>Responsibility</dt><dd>' + t.resp.map(C.esc).join('<br>') + '</dd>';
    if (t.licence) h += '<dt>Licence</dt><dd>' + C.esc(t.licence) + '</dd>';
    h += '<dt>TEI file</dt><dd>' + C.esc(C.xmlUrl(t)) + '</dd>';
    h += '<dt>Printed</dt><dd>' + new Date().toISOString().slice(0, 10) + ' from the SARIT Corpora site, ' +
      C.esc(location.origin + S.base) + '</dd>';
    h += '</dl>';
    $('#p-head').innerHTML = h;
    document.title = t.title + (au ? ' · ' + au : '');
  }

  function segHTML(i, script, refs, pages) {
    const m = meta.segs[i], text = lines[i], kind = kinds[i];
    const inserts = (m[4] || []).filter(x => x[1] === 'r' ? refs : pages)
      .map(mk => [mk[0], '<span class="' + (mk[1] === 'r' ? 'mk-ref' : 'mk-pg') + '">' + C.esc(mk[2]) + '</span>']);
    const html = C.renderText(text, null, script, m[5], inserts);
    const ref = refs ? (m[1] || '') : '';
    const loc = pages && m[2] ? C.locLabel(m[2]) : '';
    const cls = 'pseg k-' + (kind === '.' ? 't' : kind) + ' ' + C.scriptClass(text, script);
    return '<div class="' + cls + '">' +
      (ref || loc ? '<span class="p-ref">' + C.esc(ref) + (ref && loc ? ' ' : '') + (loc ? '<span class="p-loc">' + C.esc(loc) + '</span>' : '') + '</span>' : '') +
      '<div class="stext">' + html + '</div></div>';
  }

  function render() {
    const my = ++job;
    const script = $('#p-script').value, refs = $('#p-refs').checked, pages = $('#p-pages').checked, notes = $('#p-notes').checked;
    const body = $('#p-body');
    body.classList.toggle('no-refs', !refs);
    body.innerHTML = '';
    $('#p-print').disabled = true;
    let i = 0, lastCtx = -1;
    function step() {
      if (my !== job) return;           // the settings changed: a newer rendering has started
      let html = '';
      const end = Math.min(lines.length, i + BATCH);
      for (; i < end; i++) {
        if (!notes && (kinds[i] === 'n' || kinds[i] === 'v')) continue;
        const c = meta.segs[i][0];
        if (c !== lastCtx) {
          lastCtx = c;
          if (meta.ctx[c] && kinds[i] !== 'h') html += '<div class="p-ctx">' + C.esc(meta.ctx[c]) + '</div>';
        }
        html += segHTML(i, script, refs, pages);
      }
      body.insertAdjacentHTML('beforeend', html);
      if (i < lines.length) {
        status('Preparing the text… ' + Math.round(100 * i / lines.length) + '%');
        setTimeout(step, 0);
      } else {
        status('');
        $('#p-print').disabled = false;
      }
    }
    step();
  }

  async function boot() {
    if (!id) { $('#p-head').innerHTML = '<p>No text chosen. See the <a href="' + S.base + 'texts.html">list of texts</a>.</p>'; return; }
    try {
      const cat = await C.catalogue();
      t = cat.byId.get(id);
      if (!t) throw new Error('Unknown text “' + id + '”.');
      header();
      const [txt, m] = await Promise.all([
        fetch(S.base + 'data/t/' + encodeURIComponent(id) + '.txt').then(r => { if (!r.ok) throw new Error('text not found'); return r.text(); }),
        fetch(S.base + 'data/m/' + encodeURIComponent(id) + '.json').then(r => { if (!r.ok) throw new Error('citation data not found'); return r.json(); })
      ]);
      meta = m;
      const all = txt.split('\n'); if (all[all.length - 1] === '') all.pop();
      lines = all.map(l => l.slice(1)); kinds = all.map(l => l[0]).join('');
      $('#p-tools').hidden = false;
      render();
    } catch (e) { status(C.esc(e.message || e), true); }
  }

  $('#p-script').value = C.getScript();
  $('#p-script').addEventListener('change', () => C.setScript($('#p-script').value));
  ['#p-script', '#p-refs', '#p-pages', '#p-notes'].forEach(s => $(s).addEventListener('change', () => lines && render()));
  $('#p-print').addEventListener('click', () => window.print());
  boot();
})();
