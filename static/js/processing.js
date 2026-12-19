'use strict';
(() => {
  const app = VD.byId('processing-app'), input = VD.byId('processing-file'), banner = VD.byId('proc-status');
  const fields = ['grayscale', 'brightness', 'contrast', 'width', 'height', 'aspect', 'rotation', 'blur', 'edge'];
  const ctrl = name => VD.byId('ctrl-' + name);
  let record = null, busy = false, dirty = false;
  function controls() {
    ['brightness', 'contrast', 'rotation', 'blur'].forEach(name => { VD.byId('val-' + name).textContent = ctrl(name).value + ({rotation:' deg', blur:' px'}[name] || '%'); });
  }
  function defaults() {
    ctrl('grayscale').checked = ctrl('edge').checked = false; ctrl('aspect').checked = true;
    ctrl('brightness').value = ctrl('contrast').value = 100; ctrl('rotation').value = ctrl('blur').value = 0;
    ctrl('width').value = record.width; ctrl('height').value = record.height; controls(); dirty = false;
  }
  function show(data) {
    record = data;
    VD.image('original-preview', data.original); VD.image('processed-preview', data.result + '?v=' + Date.now());
    document.querySelectorAll('.source-filename').forEach(label => { label.textContent = data.filename; });
    VD.byId('result-filename').textContent = data.filename.replace(/\.[^.]+$/, '') + '_processed.png';
    VD.byId('original-dims').textContent = `${data.width} x ${data.height} px | ${data.format}`;
    VD.byId('processed-dims').textContent = `${data.result_width} x ${data.result_height} px | PNG | ${(data.duration * 1000).toFixed(0)} ms`;
  }
  function lock(value) {
    busy = value; input.disabled = value;
    app.querySelectorAll('button, input:not([type=file])').forEach(element => { element.disabled = value; });
  }
  async function action(kind) {
    if (busy) return;
    if (!record) return VD.message(banner, 'Choose an image first.', true);
    if (kind === 'save' && dirty) return VD.message(banner, 'Apply Changes before saving the current settings.', true);
    lock(true);
    try {
      const data = new FormData(); fields.forEach(name => { const field = ctrl(name); data.append(name, field.type === 'checkbox' ? (field.checked ? 'true' : '') : field.value); });
      const url = app.dataset[kind + 'Url'].replace('/0/', '/' + record.id + '/');
      const result = await VD.post(url, data);
      if (kind === 'save') VD.message(banner, result.message);
      else { show(result); if (kind === 'reset') defaults(); dirty = false; VD.message(banner, kind === 'reset' ? 'Original image restored.' : 'Image processed successfully.'); }
    } catch (error) { VD.message(banner, error.message, true); }
    finally { lock(false); }
  }
  input.addEventListener('change', async () => {
    if (!input.files.length || busy) return;
    lock(true);
    try {
      const file = input.files[0]; VD.validate(file); const data = new FormData(); data.append('image', file);
      show(await VD.post(app.dataset.uploadUrl, data)); defaults(); VD.message(banner, 'Image uploaded. Choose settings and apply changes.');
    } catch (error) { VD.message(banner, error.message, true); }
    finally { input.value = ''; lock(false); }
  });
  fields.forEach(name => ctrl(name).addEventListener('input', () => {dirty = true; controls();}));
  ctrl('width').addEventListener('input', () => { if (record && ctrl('aspect').checked) ctrl('height').value = Math.max(1, Math.round(Number(ctrl('width').value) * record.height / record.width)); });
  ctrl('height').addEventListener('input', () => { if (record && ctrl('aspect').checked) ctrl('width').value = Math.max(1, Math.round(Number(ctrl('height').value) * record.width / record.height)); });
  ['left', 'right'].forEach(direction => VD.byId('btn-rotate-' + direction).addEventListener('click', () => {
    ctrl('rotation').value = Math.max(-180, Math.min(180, Number(ctrl('rotation').value) + (direction === 'left' ? -90 : 90))); dirty = true; controls();
  }));
  VD.byId('btn-apply').addEventListener('click', () => action('apply'));
  VD.byId('btn-reset').addEventListener('click', () => action('reset'));
  VD.byId('btn-save-history').addEventListener('click', () => action('save'));
  VD.byId('btn-download').addEventListener('click', () => {
    if (!record) return VD.message(banner, 'Choose an image first.', true);
    if (dirty) return VD.message(banner, 'Apply Changes before downloading the current settings.', true);
    location.href = record.download;
  });
  VD.byId('proc-dismiss').addEventListener('click', () => {banner.hidden = true;});
})();
