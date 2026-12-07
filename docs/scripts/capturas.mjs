// Toma las capturas del Avance 1 con Edge sin ventana (protocolo DevTools).
// Uso: node capturas.mjs <url> <carpeta-salida>
import { spawn } from 'node:child_process';
import { mkdirSync, writeFileSync, mkdtempSync } from 'node:fs';
import { join } from 'node:path';
import { tmpdir } from 'node:os';

const [url, out] = process.argv.slice(2);
mkdirSync(out, { recursive: true });
const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const PORT = 9333;
const perfil = mkdtempSync(join(tmpdir(), 'edge-cap-'));
const edge = spawn(EDGE, ['--headless=new', `--remote-debugging-port=${PORT}`, `--user-data-dir=${perfil}`, '--hide-scrollbars', '--force-device-scale-factor=1', 'about:blank']);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

let info;
for (let i = 0; i < 40 && !info; i++) {
  try { info = await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json(); } catch { await sleep(250); }
}
const page = info.find((t) => t.type === 'page');
const ws = new WebSocket(page.webSocketDebuggerUrl);
await new Promise((r) => ws.addEventListener('open', r, { once: true }));
let seq = 0; const pend = new Map();
ws.addEventListener('message', (e) => { const m = JSON.parse(e.data); if (m.id && pend.has(m.id)) { pend.get(m.id)(m); pend.delete(m.id); } });
const cdp = (method, params = {}) => new Promise((r) => { const id = ++seq; pend.set(id, r); ws.send(JSON.stringify({ id, method, params })); });
const js = async (expr) => (await cdp('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true })).result?.result?.value;

async function viewport(w, h, mobile = false) {
  await cdp('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: 1, mobile });
}
async function ir() { await cdp('Page.navigate', { url }); await sleep(1800); await js('document.fonts.ready.then(() => true)'); }
async function foto(nombre, full = false) {
  await sleep(300);
  let clip;
  if (full) {
    const h = await js('document.documentElement.scrollHeight');
    const w = await js('document.documentElement.clientWidth');
    clip = { x: 0, y: 0, width: w, height: h, scale: 1 };
  }
  const r = await cdp('Page.captureScreenshot', { format: 'png', captureBeyondViewport: full, ...(clip ? { clip } : {}) });
  writeFileSync(join(out, `${nombre}.png`), Buffer.from(r.result.data, 'base64'));
  console.log('ok', nombre);
}
const llenar = (d) => `(() => { const f = document.querySelector('#form-pedido');
  for (const [k, v] of Object.entries(${JSON.stringify(d)})) { f.elements[k].value = v; f.elements[k].dispatchEvent(new Event('input', { bubbles: true })); }
  return true; })()`;
const enviar = `(() => { document.querySelector('#form-pedido').requestSubmit(); return true; })()`;
const fecha = (dias) => { const d = new Date(Date.now() + dias * 864e5); return new Date(d.getTime() - d.getTimezoneOffset() * 6e4).toISOString().slice(0, 10); };

await cdp('Page.enable'); await cdp('Runtime.enable');
await viewport(1366, 820);
await ir();
await js('localStorage.clear(), true');
await ir();
await foto('01-estado-vacio');

// validación: enviar vacío y con datos inválidos
await js(enviar);
await foto('02-validacion-vacio');
await js(llenar({ cliente: 'Lu', telefono: '66412', personalizado: 'Sofía2026', colorBase: 'negro', colorTexto: 'negro' }));
await js(enviar);
await foto('03-validacion-invalidos');

// pedido válido antes de guardar
await ir();
await js(llenar({ cliente: 'Laura Beltrán', telefono: '6641234567', producto: 'esfera', cantidad: '3', personalizado: 'Beltrán', colorBase: 'rojo', colorTexto: 'blanco', entrega: fecha(3) }));
await foto('04-formulario-lleno');
await js(enviar);
await foto('05-pedido-guardado');

const mas = [
  { cliente: 'Mateo Ruiz', telefono: '6645551212', producto: 'animalito', cantidad: '1', personalizado: 'Mateo', colorBase: 'azul', colorTexto: 'blanco', entrega: fecha(2) },
  { cliente: 'Sofía Martínez', telefono: '6649870011', producto: 'llavero', cantidad: '3', personalizado: 'Sofía', colorBase: 'naranja', colorTexto: 'negro', entrega: fecha(5) },
  { cliente: 'Ana Torres', telefono: '6643332211', producto: 'combo', cantidad: '1', personalizado: 'Ana', colorBase: 'verde', colorTexto: 'dorado', entrega: fecha(4) },
  { cliente: 'Diego Peña', telefono: '6641110099', producto: 'llavero', cantidad: '2', personalizado: 'Diego', colorBase: 'rosa', colorTexto: 'negro', entrega: fecha(6) },
];
for (const p of mas) { await js(llenar(p)); await js(enviar); await sleep(150); }
await js('window.scrollTo(0, 0), true');
await foto('06-tarjetas-escritorio');

// persistencia: recargar y leer lo guardado
await ir();
await foto('07-despues-de-recargar');
const guardado = await js(`localStorage.getItem('piezamia.pedidos')`);
writeFileSync(join(out, 'localStorage.json'), JSON.stringify(JSON.parse(guardado), null, 2));

// responsivo
await viewport(820, 1180, true); await ir(); await foto('08-tablet');
await viewport(390, 844, true); await ir(); await foto('09-movil');
await js(`document.querySelector('#pedidos').scrollIntoView(), true`); await foto('10-movil-tarjetas');

ws.close(); edge.kill();
process.exit(0);
