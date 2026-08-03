/* ═══════════════════════════════════════════
   速记 QuickNote — 浮动面板 JS
   ═══════════════════════════════════════════ */

const API = '/api';

// ── State ───────────────────────────────────
let mode = 'search'; // 'search' | 'compose'
let selectedIndex = -1;
let notes = [];
let currentTag = null;
let imageFiles = [];  // pending image files

// ── DOM refs ────────────────────────────────
const $searchInput = document.getElementById('search-input');
const $composeArea = document.getElementById('compose-area');
const $composeInput = document.getElementById('compose-input');
const $tagInput = document.getElementById('tag-input');
const $results = document.getElementById('results');
const $empty = document.getElementById('empty-state');
const $modeIcon = document.getElementById('mode-icon');
const $btnModeToggle = document.getElementById('btn-mode-toggle');
const $btnManager = document.getElementById('btn-manager');
const $btnSave = document.getElementById('btn-save');
const $tagFilterBar = document.getElementById('tag-filter-bar');
const $activeTagFilter = document.getElementById('active-tag-filter');
const $btnClearTag = document.getElementById('btn-clear-tag');
const $imageIndicator = document.getElementById('image-indicator');
const $imagePreview = document.getElementById('image-preview');
const $statusText = document.getElementById('status-text');

// Detail modal refs
const $detailOverlay = document.getElementById('detail-overlay');
const $btnCloseDetail = document.getElementById('btn-close-detail');
const $btnCopyDetail = document.getElementById('btn-copy-detail');
const $btnDeleteDetail = document.getElementById('btn-delete-detail');
let currentDetailId = null;

// ── Init ────────────────────────────────────
function init() {
  bindEvents();

  // URL ?mode=compose → 直接进入录入模式
  const params = new URLSearchParams(window.location.search);
  if (params.get('mode') === 'compose') {
    setMode('compose');
  } else {
    loadRecentNotes();
    focusSearch();
  }
}

function bindEvents() {
  // Search input
  $searchInput.addEventListener('input', debounce(onSearchInput, 150));
  $searchInput.addEventListener('keydown', onSearchKeydown);
  $searchInput.addEventListener('focus', () => {
    if (mode === 'compose') return;
    if (notes.length === 0) loadRecentNotes();
  });

  // Compose
  $composeInput.addEventListener('keydown', onComposeKeydown);
  $composeInput.addEventListener('paste', onPaste);
  $tagInput.addEventListener('keydown', onTagKeydown);

  // Buttons
  $btnManager.addEventListener('click', openManager);
  $btnModeToggle.addEventListener('click', toggleMode);
  $btnSave.addEventListener('click', saveNote);
  $btnClearTag.addEventListener('click', clearTagFilter);

  // Global keyboard
  document.addEventListener('keydown', onGlobalKeydown);

  // Click on result
  $results.addEventListener('click', (e) => {
    const item = e.target.closest('.note-item');
    if (!item) return;
    const tagEl = e.target.closest('.tag');
    if (tagEl) {
      filterByTag(tagEl.dataset.tag);
      return;
    }
    openDetail(parseInt(item.dataset.id));
  });

  // Image preview remove buttons
  $imagePreview.addEventListener('click', (e) => {
    const btn = e.target.closest('.preview-remove');
    if (!btn) return;
    const idx = parseInt(btn.dataset.index);
    imageFiles.splice(idx, 1);
    updateImageIndicator();
  });

  // Detail modal
  $btnCloseDetail.addEventListener('click', closeDetail);
  $btnCopyDetail.addEventListener('click', copyDetailContent);
  $btnDeleteDetail.addEventListener('click', deleteDetailNote);
  $detailOverlay.addEventListener('click', (e) => {
    if (e.target === $detailOverlay) closeDetail();
  });

  // Clipboard image paste on document
  document.addEventListener('paste', onDocumentPaste);
}

// ── Mode Switching ──────────────────────────
function setMode(newMode) {
  mode = newMode;
  if (mode === 'compose') {
    $composeArea.classList.remove('hidden');
    $searchInput.classList.add('hidden');
    $modeIcon.textContent = '📝';
    $composeInput.focus();
  } else {
    $composeArea.classList.add('hidden');
    $searchInput.classList.remove('hidden');
    $modeIcon.textContent = '🔍';
    $searchInput.placeholder = '搜索笔记...';
    focusSearch();
  }
}

function toggleMode() {
  if (mode === 'compose') {
    setMode('search');
  } else {
    setMode('compose');
    imageFiles = [];
    updateImageIndicator();
  }
}

// ── Search ──────────────────────────────────
async function loadRecentNotes() {
  const url = currentTag
    ? `${API}/notes?tag=${encodeURIComponent(currentTag)}&limit=30`
    : `${API}/notes?limit=30`;

  try {
    const res = await fetch(url);
    notes = await res.json();
    renderResults();
  } catch (e) {
    setStatus('加载失败');
  }
}

async function onSearchInput() {
  const q = $searchInput.value.trim();

  // Check if it's a tag filter
  if (q.startsWith('#')) {
    const tagName = q.slice(1);
    if (tagName.length > 0) {
      filterByTag(tagName);
      return;
    }
  }

  // Check if it's a compose shortcut: /content
  if (q.startsWith('/') && q.length > 1) {
    enterComposeWithContent(q.slice(1));
    return;
  }

  // Search
  if (q.length === 0) {
    await loadRecentNotes();
    return;
  }

  const url = currentTag
    ? `${API}/notes?q=${encodeURIComponent(q)}&tag=${encodeURIComponent(currentTag)}&limit=20`
    : `${API}/notes?q=${encodeURIComponent(q)}&limit=20`;

  try {
    const res = await fetch(url);
    notes = await res.json();
    selectedIndex = -1;
    renderResults();
  } catch (e) {
    setStatus('搜索出错');
  }
}

function onSearchKeydown(e) {
  if (mode === 'compose') return;

  if (e.key === 'ArrowDown') {
    e.preventDefault();
    selectedIndex = Math.min(selectedIndex + 1, notes.length - 1);
    renderResults();
  } else if (e.key === 'ArrowUp') {
    e.preventDefault();
    selectedIndex = Math.max(selectedIndex - 1, -1);
    renderResults();
  } else if (e.key === 'Enter') {
    e.preventDefault();
    if (selectedIndex >= 0 && notes[selectedIndex]) {
      openDetail(notes[selectedIndex].id);
    }
  } else if (e.key === 'Escape') {
    if (currentTag) {
      clearTagFilter();
    }
  }
}

// ── Compose ─────────────────────────────────
function enterComposeWithContent(text) {
  setMode('compose');
  $composeInput.value = text;
  $composeInput.focus();
}

function onComposeKeydown(e) {
  if (e.key === 'Enter' && e.metaKey) {
    e.preventDefault();
    saveNote();
  } else if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault();
    saveNote();
  } else if (e.key === 'Escape') {
    e.preventDefault();
    cancelCompose();
  }
}

function onTagKeydown(e) {
  if (e.key === 'Enter') {
    e.preventDefault();
    saveNote();
  }
}

function cancelCompose() {
  $composeInput.value = '';
  $tagInput.value = '';
  imageFiles = [];
  updateImageIndicator();
  setMode('search');
  focusSearch();
}

async function saveNote() {
  const content = $composeInput.value.trim();
  if (!content && imageFiles.length === 0) return;

  const tagRaw = $tagInput.value.trim();
  // 支持: #tag1 #tag2, tag3 tag4  空格和逗号分隔，自动去 # 和空白
  const tags = tagRaw
    ? tagRaw.split(/[,\s]+/).map(t => t.replace(/^#+/, '').trim()).filter(t => t)
    : [];

  // Upload images first
  const imageFilenames = [];
  for (const file of imageFiles) {
    const formData = new FormData();
    formData.append('file', file);
    try {
      const res = await fetch(`${API}/images/upload`, { method: 'POST', body: formData });
      const meta = await res.json();
      imageFilenames.push(meta.filename);
    } catch (e) {
      setStatus('图片上传失败');
      return;
    }
  }

  // Create note
  try {
    await fetch(`${API}/notes`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        content: content || '[图片]',
        tags: tags,
        images: imageFilenames,
      }),
    });
  } catch (e) {
    setStatus('保存失败');
    return;
  }

  // Reset and close
  $composeInput.value = '';
  $tagInput.value = '';
  imageFiles = [];
  updateImageIndicator();
  loadRecentNotes();
  setStatus('✓ 已保存');

  // Auto-close after compose mode save
  if (mode === 'compose') {
    closePanel();
  } else {
    setMode('search');
    focusSearch();
    loadRecentNotes();
    setTimeout(() => setStatus(''), 2000);
  }
}

// ── Image Paste ─────────────────────────────
function onPaste(e) {
  handlePasteEvent(e);
}

function onDocumentPaste(e) {
  if (mode !== 'compose') return;
  // 在输入框内粘贴时，让 onPaste 单独处理，避免重复
  if (document.activeElement === $composeInput || document.activeElement === $tagInput) {
    return;
  }
  handlePasteEvent(e);
}

function handlePasteEvent(e) {
  const items = e.clipboardData?.items;
  if (!items) return;
  for (const item of items) {
    if (item.type.startsWith('image/')) {
      e.preventDefault();
      const file = item.getAsFile();
      if (file) {
        imageFiles.push(file);
        updateImageIndicator();
      }
      return;
    }
  }
}

function updateImageIndicator() {
  if (imageFiles.length > 0) {
    $imageIndicator.textContent = `📎 ${imageFiles.length} 张图片`;
    $imageIndicator.classList.remove('hidden');
    $imagePreview.classList.remove('hidden');
    // 渲染缩略图
    $imagePreview.innerHTML = imageFiles.map((file, i) => {
      const url = URL.createObjectURL(file);
      return `<div class="preview-item">
        <img src="${url}" alt="预览">
        <button class="preview-remove" data-index="${i}" title="移除">✕</button>
      </div>`;
    }).join('');
  } else {
    $imageIndicator.classList.add('hidden');
    $imagePreview.classList.add('hidden');
    $imagePreview.innerHTML = '';
  }
}

// ── Tag Filter ──────────────────────────────
function filterByTag(tagName) {
  currentTag = tagName;
  $activeTagFilter.textContent = `#${tagName}`;
  $tagFilterBar.classList.remove('hidden');
  $searchInput.value = '';
  loadRecentNotes();
}

function clearTagFilter() {
  currentTag = null;
  $tagFilterBar.classList.add('hidden');
  $searchInput.value = '';
  loadRecentNotes();
}

// ── Render ──────────────────────────────────
function renderResults() {
  if (notes.length === 0) {
    $results.innerHTML = '';
    $empty.classList.remove('hidden');
    return;
  }

  $empty.classList.add('hidden');
  $results.innerHTML = notes.map((note, i) => {
    const time = formatTime(note.created_at);
    const content = note.snippet
      ? note.snippet
      : escapeHtml(truncate(note.content, 80));
    const hasImage = note.attachments && note.attachments.length > 0;
    const selected = i === selectedIndex ? ' selected' : '';
    const imageBadge = hasImage ? '<span class="note-has-image">🖼️</span>' : '';
    const tagHtml = (note.tags || []).map(t =>
      `<span class="tag" data-tag="${escapeHtml(t.name)}">#${escapeHtml(t.name)}</span>`
    ).join('');

    return `
      <div class="note-item${selected}" data-id="${note.id}">
        <div class="note-meta">
          <span class="note-time">${time}</span>
          <div class="note-tags">${tagHtml}</div>
        </div>
        <div class="note-content">${content}${imageBadge}</div>
      </div>`;
  }).join('');
}

// ── Utils ───────────────────────────────────
function copyNoteContent(id) {
  const note = notes.find(n => n.id === id);
  if (!note) return;
  navigator.clipboard.writeText(note.content).then(() => {
    setStatus('✓ 已复制');
    setTimeout(() => setStatus(''), 1500);
  });
}

function focusSearch() {
  $searchInput.value = '';
  $searchInput.focus();
}

function setStatus(msg) {
  $statusText.textContent = msg;
}

function formatTime(dateStr) {
  if (!dateStr) return '';
  try {
    const d = new Date(dateStr.replace(' ', 'T'));
    const now = new Date();
    const isToday = d.toDateString() === now.toDateString();
    const yesterday = new Date(now);
    yesterday.setDate(yesterday.getDate() - 1);
    const isYesterday = d.toDateString() === yesterday.toDateString();

    const time = d.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' });
    if (isToday) return `今天 ${time}`;
    if (isYesterday) return `昨天 ${time}`;
    // 包含年月日
    const y = d.getFullYear();
    const m = d.getMonth() + 1;
    const day = d.getDate();
    return `${y}-${String(m).padStart(2,'0')}-${String(day).padStart(2,'0')} ${time}`;
  } catch {
    return dateStr;
  }
}

function truncate(text, maxLen) {
  return text.length > maxLen ? text.slice(0, maxLen) + '...' : text;
}

function escapeHtml(str) {
  const div = document.createElement('div');
  div.textContent = str;
  return div.innerHTML;
}

function debounce(fn, delay) {
  let timer;
  return function (...args) {
    clearTimeout(timer);
    timer = setTimeout(() => fn.apply(this, args), delay);
  };
}

function onGlobalKeydown(e) {
  // ⌘N or Ctrl+N: toggle compose mode
  if ((e.metaKey || e.ctrlKey) && e.key === 'n') {
    e.preventDefault();
    toggleMode();
    return;
  }

  // Escape: close/cancel
  if (e.key === 'Escape') {
    if (!$detailOverlay.classList.contains('hidden')) {
      closeDetail();
      return;
    }
    closePanel();
  }
}

// ── Detail Modal ────────────────────────────
async function openDetail(id) {
  try {
    const res = await fetch(`${API}/notes/${id}`);
    const note = await res.json();
    if (!note) return;
    currentDetailId = id;

    document.getElementById('detail-time').textContent = formatTimeFull(note.created_at);
    document.getElementById('detail-content').textContent = note.content;
    document.getElementById('detail-tags').innerHTML = (note.tags || []).map(t =>
      `<span class="tag">#${escapeHtml(t.name)}</span>`
    ).join('');
    document.getElementById('detail-images').innerHTML = (note.attachments || []).map(a =>
      `<img src="/api/images/${a.filename}" alt="">`
    ).join('');

    $detailOverlay.classList.remove('hidden');
  } catch (e) {
    setStatus('加载失败');
  }
}

function closeDetail() {
  $detailOverlay.classList.add('hidden');
  currentDetailId = null;
}

function copyDetailContent() {
  navigator.clipboard.writeText(
    document.getElementById('detail-content').textContent
  ).then(() => {
    $btnCopyDetail.textContent = '✓ 已复制';
    setTimeout(() => { $btnCopyDetail.textContent = '📋 复制'; }, 1500);
  });
}

async function deleteDetailNote() {
  if (!currentDetailId) return;
  await fetch(`${API}/notes/${currentDetailId}`, { method: 'DELETE' });
  closeDetail();
  loadRecentNotes();
  setStatus('✓ 已删除');
  setTimeout(() => setStatus(''), 2000);
}

function formatTimeFull(dateStr) {
  if (!dateStr) return '';
  try {
    const d = new Date(dateStr.replace(' ', 'T'));
    const now = new Date();
    const isToday = d.toDateString() === now.toDateString();
    const yest = new Date(now); yest.setDate(yest.getDate() - 1);
    const isYesterday = d.toDateString() === yest.toDateString();
    const time = d.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' });
    if (isToday) return `今天 ${time}`;
    if (isYesterday) return `昨天 ${time}`;
    const y = d.getFullYear();
    const m = String(d.getMonth() + 1).padStart(2, '0');
    const day = String(d.getDate()).padStart(2, '0');
    return `${y}-${m}-${day} ${time}`;
  } catch { return dateStr; }
}

// ── Close Panel ──────────────────────────────
function closePanel() {
  try {
    window.pywebview.api.close_window();
  } catch (e) {
    window.close();
  }
}

function openManager() {
  try {
    window.pywebview.api.open_manager();
  } catch (e) {
    window.open('http://127.0.0.1:8765/manager/', '_blank');
  }
}

// ── Start ───────────────────────────────────
init();
