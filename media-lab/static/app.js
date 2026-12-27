(() => {
  'use strict';
  const $ = (sel, root) => (root || document).querySelector(sel);
  let data = null;
  let busy = false;
  let poll = null;
  let previewSig = null;

  function el(tag, cls, text) {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text !== undefined && text !== null) n.textContent = String(text);
    return n;
  }
  function clear(n) { while (n.firstChild) n.removeChild(n.firstChild); }
  function append(parent, ...kids) { for (const k of kids) if (k) parent.appendChild(k); }
  function fmtMs(v) { return v === null || v === undefined || !Number.isFinite(Number(v)) ? '—' : Number(v).toFixed(1).replace(/\.0$/, '') + ' ms'; }
  function fmtRate(v) { return v === null || v === undefined || !Number.isFinite(Number(v)) ? '' : Number(v).toFixed(2).replace(/\.?0+$/, '') + ' MB/s'; }
  function toast(text) { const t = $('#toast'); t.textContent = text; t.hidden = false; window.clearTimeout(toast._timer); toast._timer = window.setTimeout(() => { t.hidden = true; }, 6500); }

  async function api(path, method, body) {
    const opts = { method: method || 'GET', headers: { 'X-ReRouter-Media-Lab': '1' } };
    if (body !== undefined && body !== null) { opts.headers['Content-Type'] = 'application/json'; opts.body = JSON.stringify(body); }
    const r = await fetch(path, opts);
    let out = null; try { out = await r.json(); } catch (_) {}
    if (!r.ok || (out && out.ok === false)) throw new Error((out && out.message) || ('Request failed: HTTP ' + r.status));
    return out;
  }
  async function refresh() {
    try { data = await api('/api/state', 'GET'); render(); }
    catch (e) { showError(e.message); }
  }
  function showError(text) { const b = $('#errorBanner'); if (!text) { b.hidden = true; b.textContent = ''; return; } b.textContent = text; b.hidden = false; }

  function setBusy(value) {
    busy = value;
    if (value) {
      $('#discoverBtn').disabled = true; $('#scanBtn').disabled = true; $('#checkBtn').disabled = true; $('#playBtn').disabled = true;
      startPolling();
    } else { stopPolling(); syncButtons(); }
  }
  function syncButtons() {
    if (!data || busy) return;
    $('#discoverBtn').disabled = false;
    $('#scanBtn').disabled = !(data.discovery && data.discovery.status === 'pass');
    $('#checkBtn').disabled = !(data.listed_allowed > 0);
    $('#playBtn').disabled = !(data.listed_allowed > 0);
  }
  function startPolling() {
    stopPolling();
    poll = window.setInterval(async () => {
      if (!busy) return;
      try { const next = await api('/api/state', 'GET'); if (next) { data = next; render(); } } catch (_) {}
    }, 500);
  }
  function stopPolling() { if (poll) { window.clearInterval(poll); poll = null; } }

  async function action(fn, label) {
    if (busy) return;
    showError(''); setBusy(true);
    try { const out = await fn(); if (out && out.state) data = out.state; else await refresh(); render(); toast(label + ' complete'); }
    catch (e) { showError(e.message); try { await refresh(); } catch (_) {} }
    finally { setBusy(false); render(); }
  }

  function renderTask() {
    const t = (data && data.task) || {};
    $('#taskCurrent').textContent = t.current || 'Idle';
    $('#taskNext').textContent = t.next || '—';
    $('#taskUser').textContent = t.user_action_required ? ('YES — ' + (t.user_action || 'user action required')) : 'No';
    $('#taskAdmin').textContent = t.admin_login_required ? 'Yes' : 'No — read-only DLNA path';
    $('#taskUsb').textContent = t.usb_move_required ? 'Yes — move the USB drive' : 'No';
    $('#taskUpdated').textContent = t.updated_at ? new Date(t.updated_at).toLocaleTimeString() : '—';
    const list = $('#taskCompleted'); clear(list);
    const done = t.completed || [];
    if (!done.length) list.appendChild(el('li', 'none', 'None yet'));
    else for (let i = done.length - 1; i >= 0 && i >= done.length - 9; i--) list.appendChild(el('li', null, done[i]));
    $('#taskErrors').textContent = t.errors && t.errors.length ? t.errors.join('\n') : 'None';
    $('#taskRecovery').textContent = t.recovery || 'None needed';
    $('#taskRecovery').className = t.errors && t.errors.length ? 'error-text' : 'muted';
    const p = t.progress || { done: 0, total: 0, percent: 0, label: '' };
    $('#progressText').textContent = p.total ? (p.label || 'Operation') + ' · ' + p.done + ' / ' + p.total : 'No active operation';
    $('#progressBar').style.width = (p.total ? p.percent : 0) + '%';
    $('#progressTrack').setAttribute('aria-valuenow', String(p.total ? p.percent : 0));
    $('#progressText').title = p.total ? ('Last progress ' + p.percent + '%') : '';
    $('#sourceBadge').textContent = data && data.source_configured ? 'source address configured' : 'source address not configured — start with --source-ip';
    $('#hiddenCount').textContent = (data && data.hidden_non_allowlisted !== undefined ? data.hidden_non_allowlisted : 0) + ' non-designated item(s) hidden';
  }

  function renderSummary() {
    const s = (data && data.summary) || {};
    $('#summaryTotal').textContent = s.total || 0;
    $('#summaryPass').textContent = s.pass || 0;
    $('#summaryFail').textContent = s.fail || 0;
    $('#summaryUnsupported').textContent = s.unsupported || 0;
    $('#summaryUntested').textContent = s.untested || 0;
  }

  function statusTd(value) {
    const v = value || 'untested';
    const td = el('td'); td.appendChild(el('span', 'status ' + v, v)); return td;
  }
  function renderTable() {
    const body = $('#compatBody'); clear(body);
    const rows = (data && data.results) || [];
    if (!rows.length) { const tr = el('tr'); const td = el('td', 'empty-cell', 'No designated fixtures loaded'); td.colSpan = 9; tr.appendChild(td); body.appendChild(tr); return; }
    for (const r of rows) {
      const tr = el('tr');
      const fileTd = el('td', 'cell-file'); fileTd.appendChild(el('strong', null, r.title)); fileTd.appendChild(el('small', null, (r.experiment || '') + ' · ' + r.kind + ' · ' + r.mime)); tr.appendChild(fileTd);
      tr.appendChild(el('td', null, r.kind + ' · ' + r.mime));
      tr.appendChild(statusTd(r.listed)); tr.appendChild(statusTd(r.retrieval)); tr.appendChild(statusTd(r.integrity)); tr.appendChild(statusTd(r.decode)); tr.appendChild(statusTd(r.playback));
      const trTd = el('td'); trTd.appendChild(el('span', null, fmtMs(r.transfer_ms))); if (r.transfer_mb_s !== null && r.transfer_mb_s !== undefined) trTd.appendChild(el('span', 'muted', ' · ' + fmtRate(r.transfer_mb_s))); if (r.received_bytes) trTd.appendChild(el('div', 'muted', String(r.received_bytes) + ' bytes')); tr.appendChild(trTd);
      tr.appendChild(statusTd(r.verdict));
      if (r.detail) tr.title = r.detail;
      body.appendChild(tr);
    }
  }

  async function observe(key, check, status, detail) {
    try { const out = await api('/api/observe', 'POST', { key, check, status, detail }); if (out && out.state) { data = out.state; render(); } }
    catch (e) { showError(e.message); }
  }

  function previewElement(r) {
    const key = r.key;
    if (r.kind === 'image') {
      const img = el('img'); img.alt = r.title + ' preview'; img.dataset.preview = 'img';
      img.addEventListener('load', async () => { img.dataset.loaded = '1'; await observe(key, 'decode', 'pass', 'HTMLImageElement decoded ' + img.naturalWidth + 'x' + img.naturalHeight); await observe(key, 'playback', 'pass', 'Image preview displayed via HTMLImageElement'); });
      img.addEventListener('error', async () => { await observe(key, 'decode', 'fail', 'HTMLImageElement could not decode the returned image'); await observe(key, 'playback', 'fail', 'Image preview failed'); });
      img.src = '/api/media/' + encodeURIComponent(key); return img;
    }
    if (r.kind === 'audio' || r.kind === 'video') {
      const media = document.createElement(r.kind === 'audio' ? 'audio' : 'video');
      media.controls = true; media.preload = 'metadata'; media.hidden = false; media.dataset.preview = r.kind;
      media.addEventListener('loadedmetadata', () => { if (media.dataset.observedMeta) return; media.dataset.observedMeta = '1'; observe(key, 'decode', 'pass', 'HTML' + (r.kind === 'audio' ? 'Audio' : 'Video') + 'Element loaded metadata; duration ' + Number(media.duration || 0).toFixed(2) + ' s'); });
      media.addEventListener('error', () => { const code = media.error ? media.error.code : null; const st = code === 4 ? 'unsupported' : 'fail'; observe(key, 'decode', st, 'HTML' + (r.kind === 'audio' ? 'Audio' : 'Video') + 'Element error code ' + String(code)); });
      media.addEventListener('ended', () => { if (media.dataset.observedEnded) return; media.dataset.observedEnded = '1'; observe(key, 'playback', 'pass', 'Playback reached ended in the browser'); });
      media.src = '/api/media/' + encodeURIComponent(key); return media;
    }
    if (r.kind === 'text') {
      const pre = el('pre', null, 'Loading text…'); pre.dataset.preview = 'text';
      fetch('/api/media/' + encodeURIComponent(key)).then(res => { if (!res.ok) throw new Error('HTTP ' + res.status); return res.text(); }).then(async text => { pre.textContent = text; await observe(key, 'decode', 'pass', 'UTF-8 text decoded'); await observe(key, 'playback', 'pass', 'Text displayed in a pre element'); }).catch(e => { pre.textContent = 'Text load failed: ' + e.message; observe(key, 'decode', 'fail', 'Text decode failed: ' + e.message); });
      return pre;
    }
    if (r.kind === 'pdf') {
      // A frame load event is not proof that the PDF page was actually painted.
      // Show the browser PDF viewer, but ask the operator to confirm visible rendering.
      const wrap = el('div', 'pdf-preview');
      const frame = el('iframe'); frame.title = r.title + ' PDF document'; frame.dataset.preview = 'pdf';
      frame.addEventListener('load', () => { frame.dataset.loaded = '1'; });
      frame.src = '/api/media/' + encodeURIComponent(key);
      const confirm = el('button', 'btn pdf-confirm', 'Confirm PDF page is visible'); confirm.type = 'button';
      confirm.addEventListener('click', async () => { confirm.disabled = true; await observe(key, 'playback', 'pass', 'Operator confirmed a visibly rendered PDF page in the browser viewer'); confirm.textContent = 'PDF rendering confirmed'; });
      wrap.appendChild(frame); wrap.appendChild(confirm); return wrap;
    }
    return el('p', 'muted', 'No preview element for this type');
  }

  function renderPreviews() {
    const grid = $('#mediaGrid');
    const listed = ((data && data.results) || []).filter(r => r.listed === 'pass');
    const sig = listed.map(r => r.key).join('|');
    if (sig === previewSig) return;
    previewSig = sig; clear(grid);
    if (!listed.length) { grid.appendChild(el('p', 'empty', 'No allowed files listed yet. Discover the DMS and scan Storage first.')); return; }
    for (const r of listed) {
      const card = el('article', 'media-card'); card.dataset.key = r.key;
      card.appendChild(el('h3', null, r.title));
      card.appendChild(el('p', 'meta', (r.experiment || '') + ' · ' + r.kind + ' · ' + r.mime));
      try { card.appendChild(previewElement(r)); } catch (e) { card.appendChild(el('p', 'error-text', 'Preview setup error: ' + e.message)); }
      card.appendChild(el('p', 'preview-note', 'Browser-loaded preview. No non-allowlisted content is requested.'));
      grid.appendChild(card);
    }
  }

  async function playOneMedia(media) {
    if (media.dataset.observedEnded === '1') return true;
    try {
      media.currentTime = 0;
      await media.play();
      if (media.ended) { media.dispatchEvent(new Event('ended')); return true; }
      return await new Promise(resolve => {
        let done = false;
        const finish = ok => { if (done) return; done = true; media.removeEventListener('ended', one); media.removeEventListener('error', ol); resolve(ok); };
        const one = () => finish(true); const ol = () => finish(false);
        media.addEventListener('ended', one); media.addEventListener('error', ol);
        window.setTimeout(() => finish(false), 9000);
      }).then(ok => {
        if (!ok) observeCard(media, 'playback', 'fail', 'Playback did not reach ended within 9 s');
        return ok;
      });
    } catch (e) {
      const code = media.error ? media.error.code : null; const st = String(e.name === 'NotSupportedError' || code === 3 || code === 4 ? 'unsupported' : 'fail');
      const card = media.closest('.media-card'); if (card) { fetch('/api/observe', { method: 'POST', headers: { 'X-ReRouter-Media-Lab': '1', 'Content-Type': 'application/json' }, body: JSON.stringify({ key: card.dataset.key, check: 'playback', status: st, detail: 'Playback error: ' + (e.name || e.message) }) }).then(r => r.json()).then(out => { if (out && out.state) { data = out.state; render(); } }).catch(() => {}); }
      return false;
    }
  }
  function mediaForCard(card, kind) { return card.querySelector(kind === 'video' ? 'video' : 'audio'); }
  function observeCard(node, check, status, detail) { const card = node.closest('.media-card'); if (!card) return; const key = card.dataset.key; fetch('/api/observe', { method: 'POST', headers: { 'X-ReRouter-Media-Lab': '1', 'Content-Type': 'application/json' }, body: JSON.stringify({ key, check, status, detail }) }).then(r => r.json()).then(out => { if (out.state) { data = out.state; render(); } }).catch(() => {}); }

  async function runBrowserChecks() {
    if (busy) return;
    showError(''); setBusy(true);
    try {
      const cards = [...document.querySelectorAll('.media-card')];
      let n = 0;
      for (const card of cards) {
        const r = ((data && data.results) || []).find(x => x.key === card.dataset.key); if (!r) continue;
        if (r.kind === 'audio' || r.kind === 'video') {
          const media = mediaForCard(card, r.kind);
          if (!media) continue;
          const ok = await playOneMedia(media); n += ok ? 1 : 0;
        } else if (r.kind === 'image') {
          const img = card.querySelector('img');
          if (img && img.complete && img.naturalWidth > 0) {
            if (img.dataset.manualObserved !== '1') { img.dataset.manualObserved = '1'; n += 1; await observe(r.key, 'decode', 'pass', 'HTMLImageElement decoded ' + img.naturalWidth + 'x' + img.naturalHeight); await observe(r.key, 'playback', 'pass', 'Image preview displayed via HTMLImageElement'); }
          } else if (img) {
            try { await img.decode(); n += 1; if (img.dataset.manualObserved !== '1') { img.dataset.manualObserved = '1'; await observe(r.key, 'decode', 'pass', 'HTMLImageElement decode resolved ' + img.naturalWidth + 'x' + img.naturalHeight); await observe(r.key, 'playback', 'pass', 'Image preview displayed via HTMLImageElement'); } } catch (e) { await observe(r.key, 'decode', 'fail', 'HTMLImageElement decode rejected: ' + e.message); }
          }
        }
      }
      await new Promise(r => window.setTimeout(r, 1200));
      try { data = await api('/api/state', 'GET'); } catch (_) {}
      toast('Browser player checks completed for ' + n + ' audio/video/image item(s).');
    } catch (e) { showError(e.message); }
    finally { setBusy(false); render(); }
  }

  function renderHistory() {
    const box = $('#historyList'); if (!box) return; clear(box);
    const h = (data && data.history) || [];
    if (!h.length) { box.appendChild(el('li', 'none', 'None yet')); return; }
    const recent = h.slice(-6).reverse();
    for (const x of recent) {
      const s = x.summary || {}; let detail = '';
      if (x.kind === 'retrieve+verify') detail = x.retrieval_pass + '/' + x.items + ' retrieved · ' + x.integrity_pass + '/' + x.items + ' hashes';
      else if (s.pass !== undefined) detail = s.pass + ' pass' + ((s.untested || 0) ? ' / ' + s.untested + ' pending' : '');
      const text = new Date(x.at).toLocaleTimeString() + ' · ' + (x.kind || 'run') + (detail ? ' · ' + detail : '');
      box.appendChild(el('li', null, text));
    }
  }

  function render() {
    if (!data) return;
    renderTask(); renderSummary(); renderTable(); renderPreviews(); renderHistory();
    if (!busy) syncButtons();
  }

  $('#discoverBtn').addEventListener('click', () => action(() => api('/api/discover', 'POST', {}), 'DMS discovery'));
  $('#scanBtn').addEventListener('click', () => action(() => api('/api/scan', 'POST', {}), 'Storage listing scan'));
  $('#checkBtn').addEventListener('click', () => action(() => api('/api/check', 'POST', {}), 'Retrieval / integrity checks'));
  $('#playBtn').addEventListener('click', runBrowserChecks);
  refresh();
})();
