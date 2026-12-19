'use strict';
const VD = {
  byId: id => document.getElementById(id),
  async post(url, data = new FormData()) {
    const response = await fetch(url, {method: 'POST', body: data,
      headers: {'X-CSRFToken': document.querySelector('[name=csrfmiddlewaretoken]').value}});
    let result;
    try { result = await response.json(); }
    catch { throw new Error('The server could not complete this request. Please try again.'); }
    if (!response.ok) throw new Error(result.error || (result.errors || []).join(' ') || 'Request failed.');
    return result;
  },
  validate(file) {
    if (!/\.(jpe?g|png)$/i.test(file.name)) throw new Error('Choose a JPG, JPEG or PNG image.');
    if (!file.size || file.size > 10 * 1024 * 1024) throw new Error('Each image must be non-empty and at most 10 MB.');
  },
  message(box, text, error = false) {
    box.hidden = false;
    box.className = 'flex items-center justify-between gap-4 px-4 py-3 rounded-md border ' +
      (error ? 'bg-light-error-container text-light-on-error-container border-light-error' : 'bg-success-container text-on-success-container border-success');
    const label = box.querySelector('[id$="-text"]');
    if (label) label.textContent = text;
  },
  image(id, url) { const image = this.byId(id); image.src = url; image.hidden = false; },
  cell(row, text, right = false) {
    const cell = row.insertCell(); cell.textContent = text;
    cell.className = 'px-4 py-2.5 text-body-md' + (right ? ' text-right' : ''); return cell;
  }
};
(() => {
  const sidebar = VD.byId('app-sidebar'), backdrop = VD.byId('sidebar-backdrop');
  function toggle(open) { sidebar.classList.toggle('-translate-x-full', !open); backdrop.classList.toggle('hidden', !open); }
  VD.byId('sidebar-open')?.addEventListener('click', () => toggle(true));
  VD.byId('sidebar-close')?.addEventListener('click', () => toggle(false));
  backdrop?.addEventListener('click', () => toggle(false));
})();
