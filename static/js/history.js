'use strict';
(() => {
  const modal = VD.byId('delete-modal'), form = VD.byId('delete-form');
  let previousFocus = null;
  document.querySelectorAll('.delete-row-btn').forEach(button => button.addEventListener('click', () => {
    previousFocus = button; form.action = button.dataset.deleteUrl; modal.hidden = false; VD.byId('modal-cancel').focus();
  }));
  function close() {modal.hidden = true; previousFocus?.focus();}
  VD.byId('modal-cancel').addEventListener('click', close);
  document.addEventListener('keydown', event => {
    if (modal.hidden) return;
    if (event.key === 'Escape') close();
    if (event.key === 'Tab') { event.preventDefault(); (document.activeElement === VD.byId('modal-cancel') ? VD.byId('modal-confirm') : VD.byId('modal-cancel')).focus(); }
  });
  form.addEventListener('submit', () => {VD.byId('modal-confirm').disabled = true;});
  document.querySelectorAll('.filter-btn').forEach(button => {
    const active = button.dataset.filter === VD.byId('operation-filter').value;
    button.className = 'filter-btn px-3 py-2 rounded-md border font-label text-label-md ' + (active ? 'bg-light-primary-container text-light-on-primary-container border-light-primary' : 'bg-light-surface-container-lowest text-light-on-surface-variant border-light-outline-variant');
    button.addEventListener('click', () => {VD.byId('operation-filter').value = button.dataset.filter; VD.byId('history-filter').requestSubmit();});
  });
  VD.byId('history-alert-dismiss')?.addEventListener('click', () => {VD.byId('history-alert').hidden = true;});
})();
