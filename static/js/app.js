/* ── DOM refs ─────────────────────────────────────────────── */
const form        = document.getElementById('irrigationForm');
const submitBtn   = document.getElementById('submitBtn');
const btnText     = submitBtn.querySelector('.btn-text');
const btnLoader   = submitBtn.querySelector('.btn-loader');

const placeholder     = document.getElementById('placeholder');
const errorBox        = document.getElementById('errorBox');
const errorMsg        = document.getElementById('errorMsg');
const resultContent   = document.getElementById('resultContent');
const scheduleOutput  = document.getElementById('scheduleOutput');
const copyBtn         = document.getElementById('copyBtn');
const resetBtn        = document.getElementById('resetBtn');

/* ── State helpers ────────────────────────────────────────── */
function showPlaceholder() {
  placeholder.hidden    = false;
  errorBox.hidden       = true;
  resultContent.hidden  = true;
}

function showError(msg) {
  placeholder.hidden    = true;
  errorBox.hidden       = false;
  errorMsg.textContent  = msg;
  resultContent.hidden  = true;
}

function showResult(text) {
  placeholder.hidden    = true;
  errorBox.hidden       = true;
  resultContent.hidden  = false;
  scheduleOutput.innerHTML = formatMarkdown(text);
}

function setLoading(on) {
  submitBtn.disabled  = on;
  btnText.hidden      = on;
  btnLoader.hidden    = !on;
}

/* ── Markdown formatter ───────────────────────────────────── */
function formatMarkdown(raw) {
  let html = escapeHtml(raw);

  // **bold**
  html = html.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');

  // ### heading → h3
  html = html.replace(/^#{1,3} (.+)$/gm, '<h3>$1</h3>');

  // - bullet list items → wrap in <ul>
  html = html.replace(/((?:^- .+\n?)+)/gm, (block) => {
    const items = block.trim().split('\n')
      .map(l => `<li>${l.replace(/^- /, '')}</li>`)
      .join('');
    return `<ul>${items}</ul>`;
  });

  // Day N: pattern → styled row
  html = html.replace(
    /^(Day \d+[:\-–]?\s*.{0,30?}?)\s*[:\-–]\s*(.+)$/gm,
    '<div class="day-row"><span class="day-label">$1</span><span>$2</span></div>'
  );

  // preserve blank lines as paragraph breaks
  html = html.replace(/\n{2,}/g, '<br/><br/>');
  html = html.replace(/\n/g, '<br/>');

  return html;
}

function escapeHtml(str) {
  return str
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

/* ── Form submission ──────────────────────────────────────── */
form.addEventListener('submit', async (e) => {
  e.preventDefault();

  // HTML5 validation
  if (!form.checkValidity()) {
    form.reportValidity();
    return;
  }

  const data = Object.fromEntries(new FormData(form).entries());

  setLoading(true);

  try {
    const res = await fetch('/generate', {
      method:  'POST',
      headers: { 'Content-Type': 'application/json' },
      body:    JSON.stringify(data),
    });

    const json = await res.json();

    if (!res.ok || json.error) {
      showError(json.error || `Server error: ${res.status}`);
    } else {
      showResult(json.schedule);
      resultContent.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  } catch (err) {
    showError(`Network error: ${err.message}`);
  } finally {
    setLoading(false);
  }
});

/* ── Copy button ──────────────────────────────────────────── */
copyBtn.addEventListener('click', () => {
  const text = scheduleOutput.innerText || scheduleOutput.textContent;
  navigator.clipboard.writeText(text).then(() => {
    const orig = copyBtn.innerHTML;
    copyBtn.textContent = '✓ Copied!';
    copyBtn.style.color = 'var(--success)';
    setTimeout(() => {
      copyBtn.innerHTML = orig;
      copyBtn.style.color = '';
    }, 2000);
  });
});

/* ── Reset button ─────────────────────────────────────────── */
resetBtn.addEventListener('click', () => {
  showPlaceholder();
  form.reset();
  window.scrollTo({ top: 0, behavior: 'smooth' });
});
