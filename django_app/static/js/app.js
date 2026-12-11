/* ============================================================
   FabricPrep — Global App JS
   Theme toggle + markdown renderer + utilities
   ============================================================ */

// ---- Theme ----
const THEME_KEY = 'fabricprep_theme';

function applyTheme(theme) {
  document.documentElement.setAttribute('data-theme', theme);
  const btn = document.getElementById('themeToggle');
  if (btn) btn.textContent = theme === 'dark' ? '🌙 Dark Mode' : '☀️ Light Mode';
  localStorage.setItem(THEME_KEY, theme);
}

function toggleTheme() {
  const current = document.documentElement.getAttribute('data-theme') || 'dark';
  applyTheme(current === 'dark' ? 'light' : 'dark');
}

// Apply saved theme on load
(function() {
  const saved = localStorage.getItem(THEME_KEY) || 'dark';
  applyTheme(saved);
})();

// ---- CSRF helper ----
function getCsrfToken() {
  const name = 'csrftoken';
  const cookies = document.cookie.split(';');
  for (let c of cookies) {
    c = c.trim();
    if (c.startsWith(name + '=')) return decodeURIComponent(c.substring(name.length + 1));
  }
  const meta = document.querySelector('meta[name="csrf-token"]');
  return meta ? meta.getAttribute('content') : '';
}

async function fetchPost(url, data) {
  const res = await fetch(url, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'X-CSRFToken': getCsrfToken(),
    },
    body: JSON.stringify(data),
  });
  return res.json();
}

// ---- Simple Markdown renderer ----
function renderMarkdown(text) {
  if (!text) return '';
  let html = text
    .replace(/```(\w*)\n([\s\S]*?)```/g, (_, lang, code) =>
      `<pre><code class="lang-${lang}">${escHtml(code.trim())}</code></pre>`)
    .replace(/`([^`]+)`/g, (_, c) => `<code>${escHtml(c)}</code>`)
    .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
    .replace(/\*(.+?)\*/g, '<em>$1</em>')
    .replace(/^### (.+)$/gm, '<h3>$1</h3>')
    .replace(/^## (.+)$/gm, '<h2>$1</h2>')
    .replace(/^# (.+)$/gm, '<h1>$1</h1>')
    .replace(/^[\-\*] (.+)$/gm, '<li>$1</li>')
    .replace(/(<li>.*<\/li>)/gs, '<ul>$1</ul>')
    .replace(/^> (.+)$/gm, '<blockquote>$1</blockquote>')
    .replace(/^---$/gm, '<hr/>')
    .replace(/\n\n/g, '</p><p>')
    .replace(/\n/g, '<br/>');

  return `<p>${html}</p>`;
}

function escHtml(str) {
  return String(str || '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

// ---- Tab switcher ----
function switchTab(groupId, tabId) {
  document.querySelectorAll(`[data-tabgroup="${groupId}"] .tab-btn`).forEach(b => b.classList.remove('active'));
  document.querySelectorAll(`[data-tabgroup="${groupId}"] .tab-content`).forEach(c => c.classList.remove('active'));
  const tabBtn = document.querySelector(`[data-tabgroup="${groupId}"] [data-tab="${tabId}"]`);
  if (tabBtn) tabBtn.classList.add('active');
  const target = document.getElementById(tabId);
  if (target) target.classList.add('active');
}

// ---- Toast notifications ----
function showToast(msg, type = 'info', duration = 3000) {
  const existing = document.getElementById('fp-toast');
  if (existing) existing.remove();

  const colors = {
    info: 'var(--accent-blue)',
    success: 'var(--accent-green)',
    error: 'var(--accent-rose)',
    warning: 'var(--accent-amber)',
  };

  const toast = document.createElement('div');
  toast.id = 'fp-toast';
  toast.style.cssText = `
    position: fixed; bottom: 1.5rem; right: 1.5rem; z-index: 9999;
    background: var(--bg-card); border: 1px solid ${colors[type] || colors.info};
    border-left: 4px solid ${colors[type] || colors.info};
    color: var(--text-primary); padding: 0.75rem 1.25rem;
    border-radius: 10px; font-size: 0.875rem; font-weight: 500;
    box-shadow: 0 8px 32px rgba(0,0,0,0.3);
    animation: fadeIn 0.25s ease;
    max-width: 320px;
  `;
  toast.textContent = msg;
  document.body.appendChild(toast);
  setTimeout(() => toast.remove(), duration);
}

// ---- Mobile Drawer Toggle ----
function toggleSidebar() {
  const sidebar = document.getElementById('sidebar');
  const overlay = document.getElementById('sidebarOverlay');
  if (!sidebar) return;
  const isOpen = sidebar.classList.toggle('open');
  if (overlay) overlay.classList.toggle('active', isOpen);
}


