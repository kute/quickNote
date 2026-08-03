/* ═══════════════════════════════════════════
   速记 QuickNote — 管理页面 JS
   ═══════════════════════════════════════════ */

const API = '/api';

// State
let currentTimeRange = '3';
let currentTag = '';
let currentSearch = '';
let offset = 0;
const limit = 20;
let hasMore = true;
let tags = [];

// DOM
const $searchBox = document.getElementById('search-box');
const $timeFilters = document.getElementById('time-filters');
const $tagFilters = document.getElementById('tag-filters');
const $noteList = document.getElementById('note-list');
const $loadMore = document.getElementById('load-more');
const $btnLoadMore = document.getElementById('btn-load-more');
const $emptyHint = document.getElementById('empty-hint');
const $detailOverlay = document.getElementById('detail-overlay');
const $btnCloseDetail = document.getElementById('btn-close-detail');
const $btnCopyDetail = document.getElementById('btn-copy-detail');
const $btnDeleteDetail = document.getElementById('btn-delete-detail');
let currentDetailId = null;

// Init
async function init() {
  bindEvents();
  await loadTags();
  await loadNotes();
}

function bindEvents() {
  $searchBox.addEventListener('input', debounce(onSearch, 300));

  $timeFilters.addEventListener('click', (e) => {
    const li = e.target.closest('li');
    if (!li) return;
    document.querySelectorAll('#time-filters li').forEach(el => el.classList.remove('active'));
    li.classList.add('active');
    currentTimeRange = li.dataset.range;
    resetAndLoad();
  });

  $tagFilters.addEventListener('click', (e) => {
    const li = e.target.closest('li');
    if (!li) return;
    document.querySelectorAll('#tag-filters li').forEach(el => el.classList.remove('active'));
    li.classList.add('active');
    currentTag = li.dataset.tag;
    resetAndLoad();
  });

  $btnLoadMore.addEventListener('click', () => loadNotes());

  $btnCloseDetail.addEventListener('click', closeDetail);
  $detailOverlay.addEventListener('click', (e) => {
    if (e.target === $detailOverlay) closeDetail();
  });

  $btnCopyDetail.addEventListener('click', copyDetailContent);
  $btnDeleteDetail.addEventListener('click', deleteDetailNote);

  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') closeDetail();
  });

  // Click on note card
  $noteList.addEventListener('click', (e) => {
    const delBtn = e.target.closest('.btn-del-note');
    if (delBtn) {
      e.stopPropagation();
      quickDeleteNote(parseInt(delBtn.dataset.id));
      return;
    }
    const tagEl = e.target.closest('.tag');
    if (tagEl) {
      e.stopPropagation();
      selectTag(tagEl.dataset.tag);
      return;
    }
    const card = e.target.closest('.note-card');
    if (card) {
      openDetail(parseInt(card.dataset.id));
    }
  });
}

// Data loading
async function loadTags() {
  const res = await fetch(`${API}/tags`);
  tags = await res.json();
  renderTagFilters();
}

function renderTagFilters() {
  const items = tags.map(t =>
    `<li data-tag="${escapeHtml(t.name)}">#${escapeHtml(t.name)}</li>`
  ).join('');
  $tagFilters.innerHTML = '<li data-tag="" class="active">全部</li>' + items;
}

async function loadNotes() {
  if (!hasMore) return;

  const params = new URLSearchParams();
  params.set('limit', limit.toString());
  params.set('offset', offset.toString());

  if (currentSearch) params.set('q', currentSearch);
  if (currentTag) params.set('tag', currentTag);

  // Time range
  if (currentTimeRange !== 'all') {
    const days = parseInt(currentTimeRange);
    const to = new Date();
    const from = new Date();
    from.setDate(from.getDate() - days);
    params.set('from', formatDate(from));
    params.set('to', formatDate(to) + ' 23:59:59');
  }

  try {
    const res = await fetch(`${API}/notes?${params}`);
    const data = await res.json();

    if (offset === 0) {
      $noteList.innerHTML = '';
    }

    if (data.length === 0 && offset === 0) {
      $emptyHint.classList.remove('hidden');
      $loadMore.classList.add('hidden');
    } else {
      $emptyHint.classList.add('hidden');
    }

    data.forEach(note => {
      $noteList.insertAdjacentHTML('beforeend', renderNoteCard(note));
    });

    offset += data.length;
    hasMore = data.length >= limit;

    if (hasMore) {
      $loadMore.classList.remove('hidden');
    } else {
      $loadMore.classList.add('hidden');
    }
  } catch (e) {
    console.error('Failed to load notes:', e);
  }
}

function resetAndLoad() {
  offset = 0;
  hasMore = true;
  $noteList.innerHTML = '';
  loadNotes();
}

function onSearch() {
  currentSearch = $searchBox.value.trim();
  resetAndLoad();
}

async function quickDeleteNote(id) {
  await fetch(`${API}/notes/${id}`, { method: 'DELETE' });
  resetAndLoad();
  await loadTags();
}

function selectTag(tagName) {
  currentTag = tagName;
  const items = document.querySelectorAll('#tag-filters li');
  items.forEach(el => {
    el.classList.toggle('active', el.dataset.tag === tagName);
  });
  resetAndLoad();
}

// Render
function renderNoteCard(note) {
  const time = formatTimeFull(note.created_at);
  const content = note.snippet
    ? note.snippet
    : escapeHtml(truncate(note.content, 200));
  const hasImage = note.attachments && note.attachments.length > 0;
  const tagHtml = (note.tags || []).map(t =>
    `<span class="tag" data-tag="${escapeHtml(t.name)}">#${escapeHtml(t.name)}</span>`
  ).join('');
  const imageHtml = hasImage
    ? note.attachments.map(a =>
        `<img src="/api/images/${a.filename}" alt="${escapeHtml(a.original_name || '')}" loading="lazy">`
      ).join('')
    : '';

  return `
    <div class="note-card" data-id="${note.id}">
      <div class="note-card-header">
        <span class="note-time">${time}</span>
        <div class="note-card-actions">
          <div class="note-tags">${tagHtml}</div>
          <button class="btn-del-note" data-id="${note.id}" title="删除">🗑</button>
        </div>
      </div>
      <div class="note-body">${content}</div>
      ${imageHtml ? `<div class="note-images">${imageHtml}</div>` : ''}
    </div>`;
}

// Detail modal
async function openDetail(id) {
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
    `<img src="/api/images/${a.filename}" alt="${escapeHtml(a.original_name || '')}">`
  ).join('');

  $detailOverlay.classList.remove('hidden');
}

function closeDetail() {
  $detailOverlay.classList.add('hidden');
  currentDetailId = null;
}

function copyDetailContent() {
  const content = document.getElementById('detail-content').textContent;
  navigator.clipboard.writeText(content).then(() => {
    $btnCopyDetail.textContent = '✓ 已复制';
    setTimeout(() => { $btnCopyDetail.textContent = '📋 复制内容'; }, 1500);
  });
}

async function deleteDetailNote() {
  if (!currentDetailId) return;
  if (!confirm('确定删除这条笔记？')) return;

  await fetch(`${API}/notes/${currentDetailId}`, { method: 'DELETE' });
  closeDetail();
  resetAndLoad();
  await loadTags();
}

// Utils
function formatDate(d) {
  const y = d.getFullYear();
  const m = String(d.getMonth() + 1).padStart(2, '0');
  const day = String(d.getDate()).padStart(2, '0');
  return `${y}-${m}-${day}`;
}

function formatTimeFull(dateStr) {
  if (!dateStr) return '';
  try {
    const d = new Date(dateStr.replace(' ', 'T'));
    const now = new Date();
    const isToday = d.toDateString() === now.toDateString();
    const yesterday = new Date(now);
    yesterday.setDate(yesterday.getDate() - 1);
    const isYesterday = d.toDateString() === yesterday.toDateString();

    const time = d.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' });
    const date = d.toLocaleDateString('zh-CN', { month: 'short', day: 'numeric' });

    if (isToday) return `今天 ${time}`;
    if (isYesterday) return `昨天 ${time}`;
    return `${date} ${time}`;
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

// Start
init();
