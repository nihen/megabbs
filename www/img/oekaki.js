// oekaki.js - PaintBBS(Java) の代わりに使う HTML5 canvas お絵描き（2026年追加）
// oekakimega.cgi の保存形式（先頭6バイトのヘッダ + PNG本体）に合わせて送信する。
(function () {
  var cv = document.getElementById('oekaki');
  if (!cv) return;
  var ctx = cv.getContext('2d');
  var color = document.getElementById('oe-color'), size = document.getElementById('oe-size');
  var tool = 'pen', drawing = false, last = null, undo = [];
  ctx.fillStyle = cv.getAttribute('data-bg') || '#ffffff';
  ctx.fillRect(0, 0, cv.width, cv.height);
  ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  function snap() { undo.push(ctx.getImageData(0, 0, cv.width, cv.height)); if (undo.length > 50) undo.shift(); }
  function pos(e) { var r = cv.getBoundingClientRect(); return { x: (e.clientX - r.left) * cv.width / r.width, y: (e.clientY - r.top) * cv.height / r.height }; }
  function line(a, b) {
    ctx.strokeStyle = tool === 'eraser' ? (cv.getAttribute('data-bg') || '#ffffff') : color.value;
    ctx.lineWidth = +size.value;
    ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
  }
  cv.addEventListener('pointerdown', function (e) {
    cv.setPointerCapture(e.pointerId); snap(); drawing = true; last = pos(e); line(last, last);
  });
  cv.addEventListener('pointermove', function (e) { if (!drawing) return; var p = pos(e); line(last, p); last = p; });
  ['pointerup', 'pointercancel'].forEach(function (t) { cv.addEventListener(t, function () { drawing = false; }); });
  document.querySelectorAll('[data-tool]').forEach(function (b) {
    b.addEventListener('click', function () {
      tool = b.getAttribute('data-tool');
      document.querySelectorAll('[data-tool]').forEach(function (x) { x.style.fontWeight = x === b ? 'bold' : 'normal'; });
    });
  });
  document.getElementById('oe-undo').addEventListener('click', function () { if (undo.length) ctx.putImageData(undo.pop(), 0, 0); });
  document.getElementById('oe-clear').addEventListener('click', function () {
    snap(); ctx.fillStyle = cv.getAttribute('data-bg') || '#ffffff'; ctx.fillRect(0, 0, cv.width, cv.height);
  });
  document.getElementById('oe-send').addEventListener('click', function () {
    var btn = this; btn.disabled = true;
    cv.toBlob(function (png) {
      fetch(cv.getAttribute('data-save'), {
        method: 'POST', headers: { 'Content-Type': 'application/octet-stream' },
        body: new Blob(['P00000', png])
      }).then(function (r) {
        if (!r.ok) throw new Error(r.status);
        location.href = cv.getAttribute('data-exit');
      }).catch(function (e) { alert('save failed: ' + e.message); btn.disabled = false; });
    }, 'image/png');
  });
})();
