// Local live server: serves this folder and reloads the browser when a file changes.
//   node dev-server.mjs [--open]      (PORT=5000 to use another port)
// For development only. It has no dependencies and listens on this computer only.
import { spawn } from 'node:child_process';
import { createReadStream, promises as fs, watch } from 'node:fs';
import http from 'node:http';
import path from 'node:path';

const ROOT = await fs.realpath(import.meta.dirname);
// 3000 is the origin the backend allows by default (CORS_ORIGINS).
const PORT = Number(process.env.PORT ?? 3000);
const URL_LOCAL = `http://localhost:${PORT}`;
const RELOAD_PATH = '/__live-reload';
const BOOT_ID = String(Date.now());

const TYPES = {
  '.html': 'text/html; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.mjs': 'text/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.txt': 'text/plain; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.png': 'image/png',
  '.gif': 'image/gif',
  '.webp': 'image/webp',
  '.avif': 'image/avif',
  '.ico': 'image/x-icon',
  '.mp4': 'video/mp4',
  '.webm': 'video/webm',
  '.woff': 'font/woff',
  '.woff2': 'font/woff2',
};

// Added to HTML responses only. The files on disk are never modified.
const CLIENT = `
<script>(() => {
  let boot;
  const es = new EventSource('${RELOAD_PATH}');
  es.addEventListener('hello', (e) => { if (boot && boot !== e.data) location.reload(); boot = e.data; });
  es.addEventListener('reload', () => location.reload());
})()</script>
`;

const clients = new Set();

function send(res, status, text) {
  res.writeHead(status, { 'Content-Type': 'text/plain; charset=utf-8', 'Cache-Control': 'no-store' });
  res.end(text);
}

/** Maps a URL path to a file inside ROOT, or null. Blocks traversal, dotfiles (.env) and links out. */
async function resolveFile(pathname) {
  let rel;
  try {
    rel = decodeURIComponent(pathname);
  } catch {
    return null;
  }
  const parts = rel.split(/[\\/]/).filter(Boolean);
  if (parts.some((p) => p.startsWith('.') || /[\0:]/.test(p) || p === 'node_modules')) return null;
  try {
    let file = path.join(ROOT, ...parts);
    if ((await fs.stat(file)).isDirectory()) file = path.join(file, 'index.html');
    file = await fs.realpath(file);
    if (!file.startsWith(ROOT + path.sep)) return null;
    const stat = await fs.stat(file);
    return stat.isFile() ? { file, stat } : null;
  } catch {
    return null;
  }
}

const server = http.createServer(async (req, res) => {
  // Refuse other host names, so a website cannot reach this server through DNS rebinding.
  if (![`localhost:${PORT}`, `127.0.0.1:${PORT}`].includes(req.headers.host)) {
    return send(res, 403, 'Forbidden');
  }
  if (req.method !== 'GET' && req.method !== 'HEAD') return send(res, 405, 'Method not allowed');

  const pathname = req.url.split('?')[0];
  if (pathname === RELOAD_PATH) {
    res.writeHead(200, { 'Content-Type': 'text/event-stream', 'Cache-Control': 'no-store' });
    res.write(`retry: 1000\nevent: hello\ndata: ${BOOT_ID}\n\n`);
    clients.add(res);
    res.on('close', () => clients.delete(res));
    return;
  }

  const found = await resolveFile(pathname);
  if (!found) {
    if (pathname !== '/favicon.ico') console.log(`404  ${pathname}`);
    return send(res, 404, `Not found: ${pathname}`);
  }

  const { file, stat } = found;
  const type = TYPES[path.extname(file).toLowerCase()] ?? 'application/octet-stream';
  const headers = { 'Content-Type': type, 'X-Content-Type-Options': 'nosniff' };

  if (type.startsWith('text/html')) {
    const html = (await fs.readFile(file, 'utf8')) + CLIENT;
    res.writeHead(200, { ...headers, 'Cache-Control': 'no-store' });
    return res.end(req.method === 'HEAD' ? undefined : html);
  }

  // Images are revalidated, so a reload does not download unchanged frames again.
  const etag = `"${stat.size}-${stat.mtimeMs}"`;
  Object.assign(headers, { 'Cache-Control': 'no-cache', ETag: etag });
  if (req.headers['if-none-match'] === etag) return res.writeHead(304, headers).end();
  res.writeHead(200, { ...headers, 'Content-Length': stat.size });
  if (req.method === 'HEAD') return res.end();
  createReadStream(file)
    .on('error', () => res.destroy())
    .pipe(res);
});

let timer;
watch(ROOT, { recursive: true }, (_event, name) => {
  if (name && name.split(/[\\/]/).some((p) => p.startsWith('.') || p === 'node_modules')) return;
  // One save can fire several events, so wait for them to settle.
  clearTimeout(timer);
  timer = setTimeout(() => {
    console.log(`changed: ${name ?? 'files'} -> reloading ${clients.size} tab(s)`);
    for (const res of clients) res.write('event: reload\ndata: 1\n\n');
  }, 120);
}).on('error', (err) => console.error('Live reload stopped:', err.message));

server.on('error', (err) => {
  console.error(
    err.code === 'EADDRINUSE'
      ? `Port ${PORT} is already in use. Is the live server already running? Open ${URL_LOCAL}`
      : err.message,
  );
  process.exit(1);
});

server.listen(PORT, '127.0.0.1', () => {
  console.log(`Frontend live server: ${URL_LOCAL}   (Ctrl+C to stop)`);
  if (process.argv.includes('--open') && process.platform === 'win32') {
    spawn(process.env.ComSpec ?? 'cmd.exe', ['/c', 'start', '', URL_LOCAL], { stdio: 'ignore' });
  }
});
