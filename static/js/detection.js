'use strict';
(() => {
  const app = VD.byId('detection-app'), input = VD.byId('file-input');
  const list = VD.byId('selected-files-list'), banner = VD.byId('status-banner');
  const run = VD.byId('run-detection-btn'), clear = VD.byId('clear-btn');
  const slider = VD.byId('confidence-slider');
  let files = [], records = [], selected = null, busy = false;
  function renderFiles() {
    list.replaceChildren();
    files.forEach((item, index) => {
      const row = document.createElement('li'); row.className = 'px-3 py-2 flex items-center justify-between gap-2';
      const img = document.createElement('img'); img.src = item.url; img.alt = item.file.name; img.className = 'w-16 h-12 object-cover rounded-sm';
      const label = document.createElement('span'); label.textContent = item.file.name; label.className = 'font-mono text-mono-sm break-all';
      const remove = document.createElement('button'); remove.type = 'button'; remove.textContent = 'Remove'; remove.className = 'text-light-error text-label-sm'; remove.disabled = busy;
      remove.addEventListener('click', () => { URL.revokeObjectURL(item.url); files.splice(index, 1); renderFiles(); });
      row.append(img, label, remove); list.append(row);
    });
  }
  function addFiles(incoming) {
    if (busy) return;
    try {
      if (files.length + incoming.length > 10) throw new Error('Select at most 10 images per run.');
      Array.from(incoming).forEach(file => VD.validate(file));
      Array.from(incoming).forEach(file => files.push({file, url: URL.createObjectURL(file)}));
      renderFiles(); banner.hidden = true;
    } catch (error) { VD.message(banner, error.message, true); }
  }
  input.addEventListener('change', () => { addFiles(input.files); input.value = ''; });
  const drop = VD.byId('drop-zone');
  ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(event => drop.addEventListener(event, e => e.preventDefault()));
  drop.addEventListener('drop', e => addFiles(e.dataTransfer.files));
  slider.addEventListener('input', () => { VD.byId('confidence-value').textContent = Math.round(Number(slider.value) * 100) + '%'; });
  function show(record) {
    selected = record;
    VD.byId('results-container').hidden = false;
    VD.byId('empty-state').hidden = record.count !== 0;
    VD.byId('metric-total').textContent = record.count;
    VD.byId('metric-categories').textContent = Object.keys(record.categories).length;
    VD.byId('metric-confidence').textContent = record.average === null ? 'Unavailable' : (record.average * 100).toFixed(1) + '%';
    VD.byId('metric-time').textContent = (record.duration * 1000).toFixed(0) + ' ms';
    VD.image('original-preview-img', record.original); VD.image('result-preview-img', record.result);
    const categories = VD.byId('category-table-body'), details = VD.byId('details-table-body');
    categories.replaceChildren(); details.replaceChildren();
    Object.entries(record.categories).forEach(([name, count]) => {const row = categories.insertRow(); VD.cell(row, name); VD.cell(row, count, true);});
    record.detections.forEach(item => {const row = details.insertRow(); VD.cell(row, item.id); VD.cell(row, item.name); VD.cell(row, (item.confidence * 100).toFixed(1) + '%', true);});
    document.querySelectorAll('.image-tab-btn').forEach(button => {
      const active = Number(button.dataset.id) === record.id;
      button.setAttribute('aria-selected', String(active));
      button.className = 'image-tab-btn px-3 py-1.5 rounded-md border font-mono text-mono-sm ' + (active ? 'bg-light-primary-container text-light-on-primary-container border-light-primary' : 'bg-light-surface-container-lowest border-light-outline-variant');
    });
  }
  run.addEventListener('click', async () => {
    if (busy) return;
    if (!files.length) return VD.message(banner, 'Choose at least one image.', true);
    busy = true; run.disabled = clear.disabled = input.disabled = slider.disabled = true; renderFiles();
    VD.byId('loading-state').hidden = false; VD.byId('empty-state').hidden = true;
    VD.byId('results-container').hidden = true; banner.hidden = true;
    const timer = setInterval(async () => {
      try { const response = await fetch(app.dataset.modelUrl); const data = await response.json(); VD.byId('model-status-badge').textContent = data.status; } catch { /* Next request refreshes status. */ }
    }, 1000);
    try {
      const data = new FormData(); files.forEach(item => data.append('images', item.file)); data.append('confidence', slider.value);
      const result = await VD.post(app.dataset.runUrl, data); records = result.records;
      VD.byId('model-status-badge').textContent = result.model_status;
      const tabs = document.querySelector('[role=tablist]'); tabs.replaceChildren();
      records.forEach(record => {
        const tab = document.createElement('button'); tab.type = 'button'; tab.role = 'tab'; tab.className = 'image-tab-btn';
        tab.dataset.id = record.id; tab.textContent = record.filename; tab.addEventListener('click', () => show(record)); tabs.append(tab);
      });
      if (records.length) show(records[0]);
      VD.message(banner, `${records.length} image(s) completed and saved to history.` + (result.errors.length ? ' ' + result.errors.join(' ') : ''), result.errors.length > 0);
    } catch (error) { VD.message(banner, error.message, true); }
    finally { clearInterval(timer); busy = false; run.disabled = clear.disabled = input.disabled = slider.disabled = false; VD.byId('loading-state').hidden = true; renderFiles();
      fetch(app.dataset.modelUrl).then(r => r.json()).then(data => { VD.byId('model-status-badge').textContent = data.status; }).catch(() => {});
    }
  });
  clear.addEventListener('click', () => {
    files.forEach(item => URL.revokeObjectURL(item.url)); files = []; records = []; selected = null; renderFiles();
    slider.value = '0.50'; slider.dispatchEvent(new Event('input'));
    VD.byId('results-container').hidden = VD.byId('empty-state').hidden = true; banner.hidden = true;
  });
  document.querySelectorAll('.export-action-btn').forEach((button, index) => button.addEventListener('click', () => { if (selected) location.href = selected[['download', 'csv', 'json'][index]]; }));
  window.addEventListener('pagehide', () => files.forEach(item => URL.revokeObjectURL(item.url)));
})();
