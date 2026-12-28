// Base comune delle scene di video-studio. render.py la copia in scene/base.js: non modificarla lì.
//   avvia(numero, [{ da: secondi, disegna(t, durata, T) }, ...])   t = tempo dell'inquadratura, T = del segmento
//   quando("parola", n)   secondo in cui la voce dice la n-esima "parola" nel segmento corrente
import { ExplainerStage } from "/core/runtime/stage.js";
import { clamp, Easing } from "/core/runtime/motion.js";
import { STILE, SEGMENTI } from "./data.js";
import { finitura } from "./details.js";

export { STILE };
export const FONT = (STILE.font && STILE.font !== "nessuno" ? `"${STILE.font}", ` : "") + '"Avenir Next", Inter, "Noto Sans", "DejaVu Sans", sans-serif';
export let st, c, seg;

const norm = (s) => s.replace(/[^\p{L}\p{N}]/gu, "");

export function prepara(numero) {
  seg = SEGMENTI.find((s) => s.numero === numero);
  st = new ExplainerStage({ id: `seg-${numero}`, aspect: STILE.formato, duration: seg.durata, fps: 30, captions: seg.sottotitoli, events: seg.effetti });
  c = st.ctx;
}

export function quando(parola, n = 1) {
  // Con l'iniziale maiuscola trova solo maiuscole: "A" è l'inizio di una frase, "a" una preposizione qualsiasi.
  const esatta = parola !== parola.toLowerCase(), chiave = (s) => (esatta ? norm(s) : norm(s).toLowerCase());
  const p = seg.parole.filter((w) => chiave(w.text) === chiave(parola))[n - 1];
  if (!p) throw new Error(`La voce non dice "${parola}" (${n}) in questo segmento`);
  return p.start;
}

export function avvia(inquadrature) {
  inquadrature.forEach((q, i) => {
    const prima = i ? inquadrature[i - 1].da : -1;
    if (!(q.da > prima && q.da < seg.durata)) throw new Error(`Inquadratura ${i + 1} fuori ordine: inizia a ${q.da} s, la precedente a ${prima} s`);
  });
  st.start((T) => {
    let i = inquadrature.length - 1;
    while (i > 0 && T < inquadrature[i].da) i--;
    const q = inquadrature[i], t = T - q.da;
    const fine = inquadrature[i + 1]?.da ?? seg.durata;
    // Piccolo assestamento della camera a ogni cambio, non sul primo e ultimo fotogramma del video.
    const zoom = q.fermo ? 1 : 1 + 0.05 * (1 - Easing.easeOutCubic(t / 0.45));
    st.useCamera({ zoom }, () => q.disegna(t, fine - q.da, T));
    if (STILE.finitura !== false) finitura(st, T, STILE.finitura);
    sottotitoli(T);
  });
}

// La parola evidenziata segue i tempi reali della voce.
function sottotitoli(T) {
  if (new URLSearchParams(location.search).get("senza") === "sottotitoli") return; // pezzi puliti per il montaggio a mano
  const cue = seg.sottotitoli.find((x) => T >= x.start && T < x.end);
  if (!cue) return;
  const o = STILE.sottotitoli || {};
  const y = o.y ?? (st.isPortrait ? 1380 : 930); // in verticale stanno sopra nome, didascalia e pulsanti delle app
  const max = st.isPortrait ? 840 : st.safe.w - 60;
  let size = o.size ?? (st.isPortrait ? 62 : 50);
  const misura = () => {
    c.font = `800 ${size}px ${FONT}`;
    const l = cue.words.map((w) => c.measureText(w.text).width);
    return { l, spazio: size * 0.3, tot: l.reduce((a, b) => a + b, 0) + size * 0.3 * (l.length - 1) };
  };
  c.save();
  let m = misura();
  if (m.tot > max) { size *= max / m.tot; m = misura(); }
  const attiva = cue.words.findLastIndex((w) => T >= w.start);
  const su = 10 * (1 - Easing.easeOutCubic((T - cue.start) / 0.14));
  c.fillStyle = o.fondo || "rgba(16,12,40,.86)";
  c.beginPath();
  c.roundRect(st.W / 2 - m.tot / 2 - 30, y - size * 0.85 + su, m.tot + 60, size * 1.7, 22);
  c.fill();
  c.restore();
  let x = st.W / 2 - m.tot / 2;
  cue.words.forEach((w, i) => {
    st.drawText(w.text, x, y + su, { size, weight: 800, family: FONT, baseline: "middle", role: "caption",
      color: i === attiva ? o.evidenza || "#FFD349" : o.colore || "#FFFFFF" });
    x += m.l[i] + m.spazio;
  });
}

export function testo(s, x, y, size, opz = {}) {
  const { pop, ...o } = opz; // pop: secondi trascorsi dalla comparsa
  if (pop !== undefined && pop <= 0) return;
  const k = pop === undefined ? 1 : Easing.easeOutBack(pop / 0.35);
  c.save();
  c.translate(x, y);
  c.scale(k, k);
  st.drawText(s, 0, 0, { size, weight: 800, family: FONT, align: "center", baseline: "middle", maxWidth: st.safe.w,
    shadowBlur: size * .22, shadowColor: "rgba(6,5,28,.55)", ...o }); // ombra morbida: leggibile su ogni sfondo
  c.restore();
}

export const conta = (t, da, a, valore) => Math.round(valore * clamp((t - da) / (a - da)));
