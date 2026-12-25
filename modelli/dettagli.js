// Strumenti per dare ricchezza visiva alle scene 2D: materia, luce, profondità, finitura. render.py lo copia in scene/dettagli.js.
// Tutto dipende dal tempo e da semi fissi: ogni render è identico.
import { clamp, lerp, createRng, noise2D, TAU } from "/core/runtime/motion.js";

export function tela(w, h, f) { const t = document.createElement("canvas"); t.width = w; t.height = h; f(t.getContext("2d"), w, h); return t; }
/** Schiarisce o scurisce un colore "#rrggbb" o "rgb(r,g,b)": k da -1 (nero) a 1 (bianco). Restituisce "#rrggbb". */
export function schiarisci(col, k) {
  const v = col[0] === "#" ? [1, 3, 5].map((i) => parseInt(col.slice(i, i + 2), 16)) : col.match(/\d+/g).slice(0, 3).map(Number);
  return "#" + v.map((x) => Math.round(lerp(x, k > 0 ? 255 : 0, Math.abs(k))).toString(16).padStart(2, "0")).join("");
}

// ---------- materia: trame da stendere sopra le tinte piatte
const trame = {};
export function trama(tipo, c) {
  if (trame[tipo]) return trame[tipo];
  const r = createRng("trama-" + tipo), S = 512;
  const t = tela(S, S, (g) => {
    if (tipo === "grana") { const d = g.createImageData(S, S); for (let i = 0; i < d.data.length; i += 4) { const v = 128 + (r() - .5) * 150; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255; } g.putImageData(d, 0, 0); return; }
    const macchia = (x, y, w, h, col, rot = 0) => { for (const ox of [-S, 0, S]) for (const oy of [-S, 0, S]) { g.fillStyle = col; g.beginPath(); g.ellipse(x + ox, y + oy, w, h, rot, 0, TAU); g.fill(); } };
    if (tipo === "roccia") { // rumore a più scale, ripetibile senza giunture, illuminato dall'alto come un rilievo
      const alt = new Float32Array(S * S);
      for (const [n, f] of [[4, 1], [9, .6], [21, .42], [48, .26], [120, .13]]) {
        const q = Array.from({ length: n * n }, () => r()), m = (v) => v * v * (3 - 2 * v);
        for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
          const u = x * n / S, v = y * n / S, i = Math.floor(u), j = Math.floor(v), a = m(u - i), b = m(v - j), I = (i + 1) % n, J = (j + 1) % n;
          alt[y * S + x] += f * lerp(lerp(q[j * n + i], q[j * n + I], a), lerp(q[J * n + i], q[J * n + I], a), b);
        }
      }
      const d = g.createImageData(S, S);
      for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
        const h = alt[y * S + x], l = (alt[((y + 3) % S) * S + x] - h) * 1.5 + (h - 1.2) * .22, k = (y * S + x) * 4;
        d.data[k] = d.data[k + 1] = d.data[k + 2] = l > 0 ? 255 : 0; d.data[k + 3] = Math.min(150, Math.abs(l) * 430);
      }
      g.putImageData(d, 0, 0);
    }
    if (tipo === "pelle") for (let i = 0; i < 900; i++) macchia(r() * S, r() * S, 1 + r() ** 4 * 16, 1 + r() ** 4 * 10, r() < .5 ? `rgba(255,255,255,${.04 + r() * .1})` : `rgba(0,0,0,${.03 + r() * .09})`, r() * 3);
    if (tipo === "metallo") for (let i = 0; i < 420; i++) { g.fillStyle = r() < .5 ? `rgba(255,255,255,${r() * .07})` : `rgba(0,0,0,${r() * .08})`; g.fillRect(r() * S - 100, r() * S, 60 + r() * 300, 1 + r() * 2); }
  });
  return (trame[tipo] = c.createPattern(t, "repeat"));
}

/** Riempie il tracciato corrente con volume: tinta, ombra dal basso, trama, luce di taglio sul bordo. */
export function volume(c, col, { x, y, w, h, tipo = "pelle", forza = .7, luce = [-.5, -1], bordo = .5 } = {}) {
  c.save();
  const g = c.createLinearGradient(x + w * (.5 + luce[0] * .5), y + h * (.5 + luce[1] * .5), x + w * (.5 - luce[0] * .5), y + h * (.5 - luce[1] * .5));
  g.addColorStop(0, schiarisci(col, .34)); g.addColorStop(.42, col); g.addColorStop(1, schiarisci(col, -.42));
  c.fillStyle = g; c.fill(); c.clip();
  c.globalAlpha *= forza; c.fillStyle = trama(tipo, c); c.fillRect(x - 60, y - 60, w + 120, h + 120); c.globalAlpha /= forza;
  if (bordo) { c.lineWidth = Math.max(4, h * .07); c.strokeStyle = `rgba(255,255,255,${bordo * .5})`; c.translate(luce[0] * -h * .035, luce[1] * -h * .035); c.globalCompositeOperation = "soft-light"; c.stroke(); }
  c.restore();
}

// ---------- luce e aria
export function bagliore(c, x, y, r, rgb, a = .5) {
  const g = c.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, `rgba(${rgb},${a})`); g.addColorStop(.35, `rgba(${rgb},${a * .38})`); g.addColorStop(1, `rgba(${rgb},0)`);
  c.save(); c.globalCompositeOperation = "screen"; c.fillStyle = g; c.fillRect(x - r, y - r, 2 * r, 2 * r); c.restore();
}

/** Fascio di luce con polvere visibile solo dentro il fascio. Direzione in radianti, apertura in radianti. */
export function fascio(c, x, y, dir, lungo, apertura, T, { rgb = "255,240,190", a = .55, polvere = 46 } = {}) {
  c.save(); c.translate(x, y); c.rotate(dir); c.globalCompositeOperation = "screen";
  const strati = 14; // molti coni sottili sovrapposti: centro intenso, bordi morbidi
  const g = c.createRadialGradient(0, 0, 0, 0, 0, lungo); g.addColorStop(0, `rgba(${rgb},${a / strati * 2.4})`); g.addColorStop(.45, `rgba(${rgb},${a / strati})`); g.addColorStop(1, `rgba(${rgb},0)`); c.fillStyle = g;
  for (let i = 1; i <= strati; i++) { const k = apertura * i / strati; c.beginPath(); c.moveTo(0, 0); c.arc(0, 0, lungo, -k, k); c.fill(); }
  const r = createRng("polvere-fascio");
  for (let i = 0; i < polvere; i++) {
    const d = r() * lungo, an = (r() * 2 - 1) * apertura * .92, f = r() * TAU, s = .8 + r() * 2.6;
    const px = d * Math.cos(an) + 16 * Math.sin(T * .6 + f), py = d * Math.sin(an) + 12 * Math.cos(T * .5 + f) - ((T * 9 + f * 20) % 40) * .5;
    c.fillStyle = `rgba(${rgb},${(1 - d / lungo) * (.5 + .4 * Math.sin(T * 2 + f))})`; c.beginPath(); c.arc(px, py, s, 0, TAU); c.fill();
  }
  c.restore();
}

/** Elementi sfocati in primo piano: danno profondità come un obiettivo vero. */
export function sfocati(c, T, { n = 9, rgb = "190,235,255", a = .16, W = 1920, H = 1080, vy = -18, r0 = 26, r1 = 90, seme = "sfocati" } = {}) {
  const r = createRng(seme); c.save(); c.globalCompositeOperation = "screen";
  for (let i = 0; i < n; i++) {
    const R = lerp(r0, r1, r()), v = .5 + r(), x = r() * W + 30 * Math.sin(T * .3 + i), y = (((r() * (H + 400) + T * vy * v) % (H + 400)) + H + 400) % (H + 400) - 200;
    const g = c.createRadialGradient(x, y, R * .55, x, y, R); g.addColorStop(0, `rgba(${rgb},${a * .55})`); g.addColorStop(.86, `rgba(${rgb},${a})`); g.addColorStop(1, `rgba(${rgb},0)`);
    c.fillStyle = g; c.beginPath(); c.arc(x, y, R, 0, TAU); c.fill();
  }
  c.restore();
}

/** Profilo frastagliato di roccia, alto o basso, con volume. Usalo a più distanze per creare profondità. */
export function rocce(c, y, { col = "#22305F", a = 60, passo = 150, seme = 1, scorri = 0, W = 1920, H = 1080, trama: tr = .6, luce = .3 } = {}) {
  const pt = []; for (let x = -140; x <= W + 140; x += 14) { const u = x + scorri; pt.push([x, y - a * (.5 + .75 * noise2D(u / passo, seme * 7.3, 21) + .22 * noise2D(u / (passo * .26), seme * 3.1, 22) + .07 * noise2D(u / 16, seme, 23))]); }
  c.save(); c.beginPath(); c.moveTo(-140, H + 120); pt.forEach((p) => c.lineTo(...p)); c.lineTo(W + 140, H + 120); c.closePath();
  const g = c.createLinearGradient(0, y - a, 0, H); g.addColorStop(0, schiarisci(col, .16)); g.addColorStop(.3, col); g.addColorStop(1, schiarisci(col, -.55)); c.fillStyle = g; c.fill();
  c.clip();
  if (tr) { c.save(); c.globalAlpha *= tr; c.translate(-(scorri % 512), 0); c.fillStyle = trama("roccia", c); c.fillRect(-140, y - a * 2, W + 800, H); c.restore(); }
  if (luce) { c.strokeStyle = `rgba(200,225,255,${luce})`; c.lineWidth = 7; c.beginPath(); pt.forEach((p) => c.lineTo(...p)); c.stroke(); }
  c.restore();
  return (x) => y - a * (.5 + .75 * noise2D((x + scorri) / passo, seme * 7.3, 21));
}

// ---------- finitura: l'ultimo passaggio su tutta l'immagine, sotto i sottotitoli
let mini;
export function finitura(st, T, { alone = .3, vignetta = .32, grana = .06, calore = .08 } = {}) {
  const c = st.ctx, W = st.W, H = st.H;
  c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1;
  if (alone) { // le parti luminose si diffondono, come in un obiettivo
    mini = mini || tela(W >> 2, H >> 2, () => {});
    const g = mini.getContext("2d"); g.globalCompositeOperation = "copy"; g.filter = "brightness(.78) contrast(2.1) blur(9px)"; g.drawImage(st.canvas, 0, 0, mini.width, mini.height); g.filter = "none";
    c.globalCompositeOperation = "screen"; c.globalAlpha = alone; c.drawImage(mini, 0, 0, W, H); c.globalAlpha = 1;
  }
  if (calore) { const g = c.createLinearGradient(0, 0, W, H); g.addColorStop(0, `rgba(255,214,150,${calore})`); g.addColorStop(1, `rgba(40,60,160,${calore})`); c.globalCompositeOperation = "soft-light"; c.fillStyle = g; c.fillRect(0, 0, W, H); }
  c.globalCompositeOperation = "source-over";
  if (vignetta) { // ellisse proporzionata al formato: scurisce gli angoli, non i titoli
    c.save(); c.translate(W / 2, H / 2); c.scale(W / 2, H / 2);
    const g = c.createRadialGradient(0, 0, .92, 0, 0, 1.45); g.addColorStop(0, "rgba(3,5,20,0)"); g.addColorStop(1, `rgba(3,5,20,${vignetta * 1.25})`); c.fillStyle = g; c.fillRect(-1, -1, 2, 2); c.restore();
  }
  if (grana) { const q = Math.floor(T * 15); c.globalCompositeOperation = "overlay"; c.globalAlpha = grana; c.translate(-((q * 173) % 512), -((q * 311) % 512)); c.fillStyle = trama("grana", c); c.fillRect(0, 0, W + 512, H + 512); }
  c.restore();
}
