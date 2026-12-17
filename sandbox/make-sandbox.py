# Builds "Sync Up Sandbox.html": the real app (source/index.html) with its
# database replaced by a pretend one that lives in this browser only, so ideas
# can be tried without touching the live Sync Up or its data.
#
#   python3 source/scripts/make-sandbox.py        (from the sandbox folder)
#
# Run it again after changing source/index.html, then reopen the sandbox file.
# Sample tasks are made up. Changes made in the sandbox are kept in the
# browser (localStorage) until "Reset" on the orange SANDBOX badge.
import base64, json, pathlib, re, sys

SOURCE = pathlib.Path(__file__).resolve().parent.parent      # .../source
OUT = SOURCE.parent / 'Sync Up Sandbox.html'

html = (SOURCE / 'index.html').read_text()

# Never let the sandbox reach a real database.
if re.search(r'https://(?!sandbox\.)[a-z0-9]+\.supabase\.co', html):
    sys.exit('index.html points at a real Supabase project; the sandbox must use https://sandbox.supabase.co')

# Pictures built into the file, so it opens by double-click.
def data_uri(name, mime):
    return f'data:{mime};base64,' + base64.b64encode((SOURCE / name).read_bytes()).decode()
for name, mime in [('favicon.ico', 'image/x-icon'), ('favicon-32.png', 'image/png'), ('icon-192.png', 'image/png'),
                   ('apple-touch-icon.png', 'image/png'), ('logo-mark.png', 'image/png'), ('safari-pinned-tab.svg', 'image/svg+xml')]:
    uri = data_uri(name, mime)
    html = re.sub(r'(["\'])/?' + re.escape(name) + r'(\?v=\d+)?\1', lambda m: m.group(1) + uri + m.group(1), html)
html = html.replace("navigator.serviceWorker.register('/sw.js')", "Promise.reject()")  # no offline worker in the sandbox
html = re.sub(r'<title>(.*?)</title>', r'<title>\1 (Sandbox)</title>', html, count=1)

FAKE_DB = r"""<script>
// ===== SANDBOX: a pretend database in this browser (see source/scripts/make-sandbox.py) =====
(() => {
const KEY = 'sync-up-sandbox-db';
const day = n => { const d = new Date(); d.setDate(d.getDate() + n); return d.toISOString().slice(0, 10); };
const at = (n, h, m = 0) => { const d = new Date(); d.setDate(d.getDate() + n); d.setHours(h, m, 0, 0); return d.toISOString(); };
const ago = n => at(-n, 9);
let seq = 1000;
const id = () => 'sb-' + (++seq) + '-' + Math.random().toString(36).slice(2, 8);
function task(assignee, title, more = {}) {
  return { id: id(), title, assignee, tag: null, status: 'todo', notes: null, due_date: null, created_at: ago(more.age ?? 3),
    updated_at: ago(more.age ?? 3), completed_at: null, completed_by: null, pinned: false, recurring: false, steps: [],
    position: null, my_day: null, source: null, sf_url: null, phone: null, email: null, waiting_on: null, repeat: null,
    website: null, snooze_until: null, ...more };
}
function seed() {
  const tag = (assignee, title, i) => ({ id: id(), assignee, color: 'tag', title, body: String(i), created_at: ago(30), updated_at: ago(30) });
  return {
    sticky_notes: [
      tag('evan', 'Projects', 0), tag('evan', 'Follow Up', 1), tag('evan', 'Schedule', 2), tag('evan', 'Personal', 3),
      tag(null, 'Hot Topics', 0), tag(null, 'Follow Up', 1), tag(null, 'Schedule Pending', 2),
      tag('sarah', 'Credits', 0), tag('sarah', 'Orders', 1),
      { id: id(), assignee: 'mary', color: 'note', title: 'Sample note', body: '1. This is a sandbox note\n2. Nothing here is real', created_at: ago(2), updated_at: ago(2) },
    ],
    tasks: [
      task('evan', 'Sample kitchen – review layout', { tag: 'Projects', pinned: true, due_date: day(0), steps: [{ id: 1, text: 'Check island size', done: true }, { id: 2, text: 'Confirm appliances', done: false }] }),
      task('evan', 'Sample bath vanity – pricing', { tag: 'Projects', due_date: day(2) }),
      task('evan', 'Showroom display refresh', { tag: 'Projects' }),
      task('evan', 'Call back sample client', { tag: 'Follow Up', due_date: day(-1), phone: '555-0100' }),
      task('evan', 'Vendor quote – hardware', { tag: 'Follow Up' }),
      task('evan', 'Lunch with sample partner', { tag: 'Schedule', due_date: day(3) }),
      task('evan', 'Weekly team check-in', { tag: 'Schedule', repeat: JSON.stringify({ f: 'weekly', n: 1, days: [1] }), due_date: day(4) }),
      task('evan', 'Renew sample membership', { tag: 'Personal', snooze_until: day(7) }),
      task('evan', 'Old sample task (done)', { tag: 'Projects', status: 'done', completed_at: ago(1), completed_by: 'evan' }),
      task('mary', 'Holiday gifts list', { tag: 'Hot Topics', due_date: day(0) }),
      task('mary', 'Sample order replacement', { tag: 'Hot Topics' }),
      task('mary', 'Book sample dinner reservation', { tag: 'Hot Topics', due_date: day(5) }),
      task('mary', 'Follow up – sample vendor', { tag: 'Follow Up', email: 'vendor@example.com' }),
      task('mary', 'Follow up – sample showroom visit', { tag: 'Follow Up', due_date: day(-2) }),
      task('mary', 'Schedule – sample site meeting', { tag: 'Schedule Pending' }),
      task('mary', 'Schedule – sample lunch', { tag: 'Schedule Pending' }),
      task('mary', 'Loose sample task', {}),
      task('mary', 'Sample quote from EHL', { source: 'evan', waiting_on: 'Quote', due_date: day(1), notes: 'EHL completed this, waiting on quote.' }),
      task('mary', 'Sample measurements from Sarah', { source: 'sarah', waiting_on: 'Measurements', due_date: day(2), notes: 'Sarah completed this, waiting on measurements.' }),
      task('sarah', 'Sample credit – review', { tag: 'Credits' }),
      task('sarah', 'Sample credit – file', { tag: 'Credits', due_date: day(1) }),
      task('sarah', 'Order sample doors', { tag: 'Orders', status: 'doing' }),
      task('sarah', 'Sample to-do', {}),
    ],
    calendar_events: [
      ['Daily Sync', -1, 14], ['Sample client meeting', -1, 10], ['Sample vendor call', -1, 16], ['Sample site visit', 0, 9], ['Sample lunch', 0, 12],
    ].map(([subject, n, h]) => ({ id: id(), owner: 'evan', subject, start_at: at(n, h), end_at: at(n, h + 1), is_all_day: false,
      location: subject.includes('site') ? 'Sample address' : null, notes: null, imported_at: at(0, 8) })),
    task_photos: [], daily_review: [], files: {},
  };
}
let db;
try { db = JSON.parse(localStorage.getItem(KEY)); } catch {}
if (!db || !db.tasks) db = seed();
window.__db = db;
// The live app hears about changes from the database right away; here, a
// change just refreshes the app a moment later instead.
let refreshTimer = null;
const store = () => { try { localStorage.setItem(KEY, JSON.stringify(window.__db)); } catch (e) { console.warn('Sandbox: too much to save in this browser (big files?)', e); } };
const save = () => {
  store();
  clearTimeout(refreshTimer);
  refreshTimer = setTimeout(() => window.dispatchEvent(new Event('online')), 400); // the app's "back online" refresh
};
store();
localStorage.setItem('daily-sync-auth', 'sandbox-refresh');
localStorage.removeItem('daily-sync-only');

const realFetch = window.fetch;
window.fetch = async (input, init = {}) => {
  const url = new URL(String(input?.url || input));
  if (!url.hostname.endsWith('supabase.co')) return realFetch(input, init);
  const single = (new Headers(init.headers || {}).get('accept') || '').includes('vnd.pgrst.object');
  const json = (body, status = 200) => new Response(JSON.stringify(single && Array.isArray(body) ? body[0] ?? null : body), { status, headers: { 'content-type': 'application/json' } });
  const method = (init.method || 'GET').toUpperCase();
  const now = new Date().toISOString();
  if (url.pathname.startsWith('/auth/v1/')) {
    if (method === 'PUT') return json({ id: 'sandbox-user', email: 'team@example.com', user_metadata: {} });
    return json({ access_token: 'sandbox', refresh_token: 'sandbox-refresh', token_type: 'bearer', expires_in: 3600, expires_at: Math.floor(Date.now() / 1000) + 3600,
      user: { id: 'sandbox-user', email: 'mary@ccabinet.com', aud: 'authenticated', role: 'authenticated', user_metadata: {} } });
  }
  if (url.pathname.startsWith('/storage/v1/')) {
    // Uploaded photos and documents are kept in the browser as data URLs.
    const path = decodeURIComponent(url.pathname.split('/task-photos/')[1] || '');
    if (method === 'POST' || method === 'PUT') {
      const body = init.body instanceof FormData ? [...init.body.values()].find(v => v instanceof Blob) : init.body;
      if (body instanceof Blob) db.files[path] = await new Promise(r => { const fr = new FileReader(); fr.onload = () => r(fr.result); fr.readAsDataURL(body); });
      save();
    } else if (method === 'DELETE') {
      const paths = JSON.parse(init.body || '{}').prefixes || [];
      paths.forEach(p => delete db.files[p]); save();
    }
    return json({ Key: 'task-photos/' + path });
  }
  if (url.pathname.includes('/rpc/')) {
    const fn = url.pathname.split('/').pop(), b = JSON.parse(init.body || '{}');
    if (fn === 'hand_off_sarah_task') {
      const t = db.tasks.find(x => x.id === b.p_task && x.assignee === 'sarah' && x.status !== 'done');
      if (!t) return json({ message: 'That task is no longer open.' }, 400);
      const nid = id();
      db.tasks.push(task('mary', t.title, { id: nid, due_date: b.p_due, waiting_on: b.p_reason, notes: b.p_notes, source: 'sarah', age: 0, created_at: now, updated_at: now }));
      Object.assign(t, { status: 'done', completed_at: now, completed_by: 'sarah', notes: b.p_done_notes, updated_at: now });
      save(); return json(nid);
    }
    if (fn === 'undo_sarah_hand_off') {
      db.tasks = db.tasks.filter(x => !(x.id === b.p_new && x.source === 'sarah'));
      const t = db.tasks.find(x => x.id === b.p_task);
      if (t) Object.assign(t, { status: b.p_status || 'todo', completed_at: null, completed_by: null, notes: b.p_notes });
      save(); return json(null);
    }
    return json({ message: 'Unknown function ' + fn }, 404);
  }
  const table = url.pathname.split('/').pop();
  const rows = db[table] || (db[table] = []);
  const filters = [...url.searchParams].filter(([k]) => !['select', 'order', 'limit', 'on_conflict', 'columns'].includes(k));
  const match = r => filters.every(([k, v]) => {
    if (k === 'or') return true;
    const [op, ...rest] = v.split('.'); const val = rest.join('.'); const x = r[k];
    if (op === 'eq') return String(x) === val;
    if (op === 'neq') return String(x) !== val;
    if (op === 'is') return x === null || x === undefined;
    if (op === 'in') return val.replace(/[()]/g, '').split(',').includes(String(x));
    if (op === 'gte') return String(x ?? '') >= val;
    if (op === 'lt') return String(x ?? '') < val;
    if (op === 'like') return new RegExp('^' + val.replace(/[.*+?^${}()|[\]\\]/g, '\\$&').replace(/%/g, '.*') + '$').test(String(x ?? ''));
    return true;
  });
  if (method === 'GET' || method === 'HEAD') return json(rows.filter(match));
  const body = init.body ? JSON.parse(init.body) : null;
  if (method === 'POST') {
    const list = (Array.isArray(body) ? body : [body]).map(b => ({ id: id(), created_at: now, updated_at: now, ...b }));
    list.forEach(r => {
      if (table === 'task_photos' && db.files[r.path]) r.url = db.files[r.path];
      const i = rows.findIndex(x => x.id === r.id || (table === 'daily_review' && x.day === r.day && x.item === r.item));
      if (i >= 0) rows[i] = { ...rows[i], ...r }; else rows.push(r);
    });
    save(); return json(list, 201);
  }
  if (method === 'PATCH') { const hit = rows.filter(match); hit.forEach(r => Object.assign(r, body)); save(); return json(hit); }
  if (method === 'DELETE') { const hit = rows.filter(match); db[table] = rows.filter(r => !hit.includes(r)); save(); return json(hit); }
  return json([]);
};

// The orange badge: a reminder this isn't the live app, and a way to start over.
addEventListener('DOMContentLoaded', () => {
  const b = document.createElement('div');
  b.innerHTML = 'SANDBOX · sample data <button type="button">Reset</button>';
  b.style.cssText = 'position:fixed;left:50%;top:6px;transform:translateX(-50%);z-index:9999;white-space:nowrap;background:#E07B00;color:#fff;font:700 11px/1 system-ui,sans-serif;letter-spacing:.04em;padding:6px 6px 6px 10px;border-radius:99px;box-shadow:0 2px 8px rgba(0,0,0,.2);display:flex;align-items:center;gap:8px';
  b.querySelector('button').style.cssText = 'background:#fff;color:#E07B00;border:none;border-radius:99px;padding:3px 8px;font:700 11px system-ui,sans-serif;cursor:pointer';
  b.querySelector('button').onclick = () => { if (confirm('Start over with fresh sample data? Your sandbox changes will be cleared.')) { localStorage.removeItem(KEY); location.reload(); } };
  document.body.appendChild(b);
});
})();
</script>
"""
html = html.replace('<meta charset="UTF-8">', '<meta charset="UTF-8">\n' + FAKE_DB, 1)
OUT.write_text(html)
print('Built', OUT)
