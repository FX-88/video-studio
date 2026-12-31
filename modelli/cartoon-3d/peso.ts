// Peso e contatto nelle scene "cartoon-3d": passi, salti, spinte, cadute, emozioni di tutto il corpo e mani che afferrano gli oggetti. Lo usa diorama.tsx; cade e tiro si usano da "../oggetti".
// Tutto dipende solo dal fotogramma: ogni immagine esce uguale anche da sola. Le misure "px" sono quelle del disegno (1000 = 2,16 m).
import * as THREE from "three";
import { SU } from "./kit3d/chars";
import type { Beat } from "./kit3d/rig";
import { type Expr, frontRig, INK, mix, type Outfit, Pen } from "./kit3d/toon";

type P2 = [number, number];
type P3 = [number, number, number];
const G = 9.8, FPS = 30, SUOLA = 975, lim = (v: number, a: number, b: number) => Math.max(a, Math.min(b, v)), morbido = (t: number) => { const u = lim(t, 0, 1); return u * u * (3 - 2 * u); };
/** Molla smorzata, n fotogrammi dopo l'inizio: molla va da 0 a 1 superandolo un poco, colpo parte, tocca 1 e torna a 0. */
const molla = (n: number, hz = 2.2, z = 0.45) => { if (n <= 0) return 0; const t = n / FPS, w = 6.2832 * hz, d = w * Math.sqrt(1 - z * z); return 1 - Math.exp(-z * w * t) * (Math.cos(d * t) + ((z * w) / d) * Math.sin(d * t)); };
const colpo = (n: number, hz = 2.4, z = 0.35) => { if (n <= 0) return 0; const t = n / FPS, w = 6.2832 * hz, d = w * Math.sqrt(1 - z * z); return 1.5 * Math.exp(-z * w * t) * Math.sin(d * t); };

export type Azione = { f: number; tipo: "salta" | "spinta" | "cade"; forza?: number; verso?: 1 | -1 };
export type Presa = { nome: string; modo?: "tiene" | "porta" | "spinge"; da?: number; al?: number; peso?: number; mani?: "R" | "L" | "due"; dove?: P3 };
type Cammino = { da: number; al: number; x: number; z: number };

// ---------------- emozioni: il corpo segue la faccia
/** verso: 1 = verso ciò che guarda. tieni: come resta; urto: lo scatto iniziale. salto in metri, inclina in gradi (indietro se negativo), trema e sussulta 0-1. */
type Corpo = { lean?: number; sink?: number; spalle?: number; testa?: number; urto?: number; salto?: number; inclina?: number; trema?: number; sussulta?: number; R?: Beat["R"]; L?: Beat["L"] };
const CORPO: Record<Expr, Corpo> = {
  shock: { lean: -5, spalle: 10, urto: -9, salto: 0.09, inclina: -7, R: "up", L: "shrug" }, terror: { lean: -8, sink: 16, spalle: 16, urto: -10, salto: 0.1, inclina: -9, trema: 1, R: "chin", L: "chin" }, fear: { lean: -6, sink: 12, spalle: 13, urto: -7, salto: 0.04, inclina: -6, trema: 0.7, R: "chin", L: "palm" },
  nervous: { spalle: 7, sink: 3, trema: 0.35 }, worried: { lean: 2, sink: 6, spalle: 5, R: "chin" }, sad: { lean: 4, sink: 18, spalle: -12, testa: 9, inclina: 3 }, cry: { lean: 4, sink: 22, spalle: -9, testa: 10, inclina: 4, sussulta: 0.6, R: "chin" },
  tired: { lean: 5, sink: 24, spalle: -15, testa: 9, inclina: 3 }, bored: { lean: -3, sink: 14, spalle: -12, testa: -5 }, angry: { lean: 5, spalle: 9, urto: 6, inclina: 4, R: "hip", L: "hip" }, furious: { lean: 7, spalle: 13, urto: 8, salto: 0.05, inclina: 6, trema: 0.5, R: "shrug", L: "shrug" },
  determined: { lean: 4, spalle: 4, urto: 5, inclina: 3, R: "hip" }, laugh: { lean: -5, sink: 6, inclina: -4, sussulta: 1, R: "hip" }, joy: { sink: 2, spalle: 6, salto: 0.16, R: "up", L: "up" }, delighted: { spalle: 5, salto: 0.07, urto: 3, R: "palm", L: "palm" }, grin: { urto: 3 }, smile: { urto: 2 },
  awe: { lean: -4, testa: -7, spalle: 5, inclina: -6, L: "palm" }, idea: { lean: 2, spalle: 4, salto: 0.05, R: "up" }, thinking: { lean: 3, testa: 5, R: "chin" }, confused: { lean: -3, testa: 9, R: "shrug", L: "shrug" }, smug: { lean: -5, testa: -4, R: "hip" }, skeptic: { lean: -4, testa: -5, L: "hip" }, suspicious: { lean: 6, testa: 5, inclina: 3 }, neutral: {},
  // gioia e sollievo
  biggrin: { urto: 4, spalle: 5, R: "hip" }, laugh_xd: { lean: -6, sink: 8, inclina: -5, sussulta: 1, R: "hip", L: "chin" }, shout_xd: { lean: -4, spalle: 5, sussulta: 0.8, salto: 0.06, R: "up", L: "up" }, relief: { sink: 12, spalle: -11, inclina: -3, urto: -2 }, relief_open: { sink: 14, spalle: -12, inclina: -4, L: "palm", R: "palm" }, content: { sink: 3, spalle: -4, testa: 3 }, smile_closed: { urto: 2, testa: 2 }, smile_side: { lean: 4, testa: 6 }, aha: { salto: 0.05, spalle: 4, R: "up" }, whistle: { lean: -3, testa: 6, R: "hip" },
  // affetto e gioco
  wink: { lean: 5, testa: 8, urto: 3, R: "palm" }, kiss: { lean: 6, inclina: 5, testa: 5 }, blush: { lean: -3, sink: 6, spalle: 9, testa: 8, R: "chin", L: "chin" }, lick: { lean: 4, testa: 4, R: "chin" }, cool: { lean: -7, testa: -5, R: "hip" }, count: { testa: -3, R: "up" }, chew: { sink: 3, sussulta: 0.35 },
  // furbizia e superiorità
  sly: { lean: 6, testa: 6, spalle: 4 }, slygrin: { lean: 6, spalle: 7, testa: 5, R: "chin" }, smirk: { lean: -4, testa: -4, R: "hip" }, plotting: { lean: 6, sink: 9, spalle: 11, R: "chin", L: "chin" }, smug_content: { lean: -5, testa: -6, spalle: -3 }, unbothered: { lean: -5, spalle: -6 },
  // fastidio e rabbia
  stern: { lean: 3, spalle: 4, testa: -2, R: "hip" }, annoyed: { lean: 4, spalle: 6, testa: -4, R: "hip", L: "hip" }, vexed: { lean: 3, spalle: 9, trema: 0.25, L: "hip" }, pout: { lean: -3, sink: 6, spalle: 9, testa: -5, R: "hip" }, unamused: { lean: -3, sink: 6, spalle: -6, R: "hip" }, unimpressed: { lean: -4, testa: -5, L: "hip" }, deadpan: { spalle: -4 }, yell: { lean: 7, spalle: 8, urto: 7, inclina: 7, trema: 0.3, R: "point" }, rage: { lean: 8, spalle: 15, urto: 9, salto: 0.07, inclina: 7, trema: 0.8, R: "shrug", L: "shrug" }, disgust: { lean: -8, urto: -6, inclina: -5, testa: -4, R: "palm" },
  // disagio
  sheepish: { lean: -4, sink: 8, spalle: 9, testa: 7, R: "chin" }, awkward: { lean: -3, spalle: 9, testa: 5, R: "chin" }, fake_smile: { spalle: 9, trema: 0.15 }, cringe: { lean: -7, sink: 8, spalle: 14, urto: -6, R: "chin" }, puzzled: { lean: -3, testa: 9, R: "chin" }, crosseyed: { sink: 6, testa: 8 }, nervous_ring: { sink: 8, spalle: 12, trema: 0.8, R: "chin", L: "palm" },
  // paura, dolore, sfinimento
  alarmed: { lean: -5, spalle: 11, urto: -7, salto: 0.06, inclina: -5, R: "up", L: "palm" }, overwhelmed: { sink: 14, spalle: 8, trema: 0.5, R: "up", L: "up" }, gloom: { sink: 20, spalle: -8, testa: 6, trema: 0.35, R: "chin" }, pained: { lean: -4, sink: 14, spalle: 8, urto: -5, inclina: 3, R: "chin" }, dazed: { sink: 14, testa: 12, trema: 0.25 }, sleepy: { sink: 20, spalle: -14, testa: 13, inclina: 4 }, dead: { sink: 34, spalle: -20, testa: 15, inclina: 5 },
};
type Volti = [number, Expr, number?][];
/** Aggiunge ai gesti scritti nella scena quelli dell'emozione. Quello che la scena dice per nome vince; le mani si muovono da sole solo se la scena non le usa in quel momento. */
export const conEmozioni = (volti: Volti, gesti: Beat[], verso: number): Beat[] => {
  const out: Beat[] = [...gesti];
  volti.forEach(([f, e], i) => {
    const c = CORPO[e] ?? {}, base = { lean: (c.lean ?? 0) * verso, sink: c.sink ?? 0, shoulder: c.spalle ?? 0, head: (c.testa ?? 0) * verso }, fine = volti[i + 1]?.[0] ?? Infinity;
    const libera = !gesti.some((g) => (g.R || g.L) && g.f < fine && g.f > f - 45), R = verso < 0 ? c.L : c.R, L = verso < 0 ? c.R : c.L; // la mano che si alza è quella verso ciò che guarda
    if (i && c.urto) out.push({ f, ...base, lean: base.lean + c.urto * verso }, { f: f + 5, ...base }); else out.push({ f, ...base });
    if (libera && (c.R || c.L || i)) out.push({ f: f + 1, R: R ?? "rest", L: L ?? "rest" });
  });
  return out.map((b, i) => ({ b, i })).sort((a, c) => a.b.f - c.b.f || (gesti.includes(a.b) ? 1 : 0) - (gesti.includes(c.b) ? 1 : 0) || a.i - c.i).map(({ b }) => b);
};

// ---------------- salti, spinte, cadute
export type Moto = { x: number; y: number; inclina: number; ruota: number; lean: number; sink: number; mani: P2; trema: number; testa: number; gambe?: Gambe; steso: number };
/** Balzo alto h: quota e velocità n fotogrammi dopo lo stacco, e quando atterra. */
const balzo = (n: number, h: number) => { const v = Math.sqrt(2 * G * h), T = (2 * v) / G, t = n / FPS, giu = T * FPS; return { y: t > 0 && t < T ? v * t - (G * t * t) / 2 : 0, v: t > 0 && t < T ? v - G * t : 0, giu }; };
export const moto = (f: number, volti: Volti, azioni: Azione[], verso: number): Moto => {
  const m: Moto = { x: 0, y: 0, inclina: 0, ruota: 0, lean: 0, sink: 0, mani: [0, 0], trema: 0, testa: 0, steso: 0 };
  const salta = (n: number, h: number) => { const b = balzo(n, h); m.y += b.y; m.mani[1] += b.v * 26; m.sink += 260 * h ** 0.5 * 0.42 * colpo(n - b.giu, 2.6, 0.5); if (n > -7 && n <= 0) m.sink += 95 * h ** 0.5 * Math.sin(((n + 7) / 7) * Math.PI * 0.75); };
  volti.forEach(([a, e], i) => {
    const c = CORPO[e] ?? {}, k = (i ? molla(f - a) : 1) - (volti[i + 1] ? molla(f - volti[i + 1][0]) : 0);
    m.inclina += (c.inclina ?? 0) * k + (i ? (c.inclina ?? 0) * 0.6 * colpo(f - a) : 0); m.trema += (c.trema ?? 0) * Math.max(0, k);
    if (c.sussulta && k > 0) { const s = Math.abs(Math.sin((f - a) * (e === "cry" ? 0.3 : 0.42))) * c.sussulta * k; m.sink -= s * 9; m.mani[1] += s * 5; }
    if (i && c.salto) { salta(f - a, c.salto); if (e === "joy") salta(f - a - balzo(0, c.salto).giu - 5, c.salto * 0.7); }
  });
  for (const { f: a, tipo, forza = 1, verso: w = -verso } of azioni) {
    const n = f - a;
    if (tipo === "salta") salta(n, 0.32 * forza);
    if (tipo === "spinta") { m.x += w * 0.42 * forza * (n > 0 ? 1 - Math.exp(-n / 5) : 0); m.lean += w * 17 * forza * colpo(n, 1.5, 0.45); m.sink += 26 * forza * colpo(n - 4, 2, 0.5); m.mani[0] -= w * 95 * forza * colpo(n, 1.8, 0.4); m.mani[1] -= 60 * forza * colpo(n, 1.8, 0.4); }
    if (tipo === "cade" && n > 0) { // le ginocchia cedono, i piedi scivolano via, tocca prima il bacino e poi le spalle; a terra le gambe si piegano e si assestano
      const T = 19, u = lim(n / T, 0, 1), cede = morbido(n / 9), giu = lim((n - 5) / (T - 5), 0, 1) ** 1.9, urto = n - T, molle = urto > 0 ? colpo(urto, 2.1, 0.3) : 0, calma = urto > 0 ? morbido(urto / 14) : 0;
      m.ruota += -w * (86 * giu - 7 * Math.abs(molle)); m.x -= w * 0.62 * morbido((n - 3) / (T - 3)); m.steso = giu; m.sink += 150 * cede * (1 - giu * 0.45) - 40 * calma; m.lean += w * (9 * Math.sin(Math.PI * u) + 13 * molle);
      const calcia = Math.sin(Math.PI * lim((n - 6) / 16, 0, 1)), alta = 150 * giu + 95 * calcia + 60 * molle - 45 * calma, bassa = 48 * giu + 40 * calcia + 26 * molle; // la gamba di sopra resta più piegata di quella di sotto
      const sopra: P3 = [-w * (26 * giu + 46 * calcia), Math.max(0, alta), 26 * giu * w], sotto: P3 = [w * 18 * giu, Math.max(0, bassa), 10 * giu * w]; m.gambe = w > 0 ? { D: sotto, S: sopra, ginocchio: -w * 0.6 * giu } : { D: sopra, S: sotto, ginocchio: -w * 0.6 * giu };
      m.mani[0] += w * 60 * giu; m.mani[1] += -150 * Math.sin(Math.PI * lim(n / 15, 0, 1)) + 34 * molle; m.testa += w * (-15 * Math.sin(Math.PI * u) - 5 * giu + 16 * molle);
    }
  }
  return m;
};

// ---------------- camminata: i piedi restano dove appoggiano
/** Calzoni, gambiere o stivali disegnati sopra la gamba: colore, larghezza e da dove iniziano (0 anca, 1 caviglia). */
export type Gamba = { c: string; w: number; da: number };
export type Gambe = { D: P3; S: P3; ginocchio: number }; // spostamento in px, alzata in px, punta in gradi
/** Dove si trova chi cammina e come tiene le gambe. lato: quanta parte del cammino è di traverso alla camera, -1..1. */
export const camminata = (c: Cammino, x0: number, z0: number, f: number, lato: number, scala: number, fatica: number) => {
  const n = Math.max(2, c.al - c.da), t = lim(f - c.da, 0, n), r = Math.min(9, n / 2.5), area = n - r, s = (t < r ? (t * t) / (2 * r) : t < n - r ? t - r / 2 : area - (n - t) ** 2 / (2 * r)) / area, vel = Math.min(1, t / r, (n - t) / r);
  const D = Math.hypot(c.x - x0, c.z - z0), passi = Math.max(1, Math.round(D / (0.5 * scala * (1 - 0.35 * fatica)))), giri = (s * passi) / 2, falcata = (0.6 * (2 * D)) / passi / (SU * scala), alza = 46 * (1 - 0.4 * fatica), w = lato >= 0 ? 1 : -1;
  const piede = (d: number): P3 => { const p = (giri + d) % 1, u = (p - 0.6) / 0.4, avanti = p < 0.6 ? 0.5 - p / 0.6 : morbido(u) - 0.5; return [avanti * falcata * lato * vel, p < 0.6 ? 0 : Math.sin(u * Math.PI) * alza * vel, p < 0.6 ? 0 : Math.sin(u * Math.PI) * 24 * w * vel]; };
  const dopo = f - c.al, dove = f - c.da;
  return { x: x0 + (c.x - x0) * s, z: z0 + (c.z - z0) * s, vel, w, giri, gambe: { D: piede(0), S: piede(0.5), ginocchio: lato * vel } as Gambe,
    lean: lato * (4 * vel + 8 * (molla(dove, 2.6, 0.6) - molla(dove - r, 2.6, 0.6)) - 11 * (molla(dopo + r, 2.6, 0.6) - molla(dopo, 2.6, 0.5))) + 1.6 * vel * Math.sin(6.2832 * giri), sink: vel * (7 + 10 * Math.cos(12.566 * giri)) + 16 * colpo(dopo, 2.4, 0.5) };
};

// ---------------- gambe disegnate qui: quelle del kit non fanno il passo
type Tratto = (pts: P2[], w: number, fill?: string) => void;
let attesa: { restano: number; o: Outfit; gambe: Gambe; hipX: number; sink: number; seme: number; veste?: Gamba } | null = null;
const tratto = Pen.prototype.stroke as Tratto;
Pen.prototype.stroke = function (this: Pen, pts: P2[], w: number, fill?: string) { // i primi tratti di bodyFront sono le gambe: li salta e disegna le nostre, sotto al corpo
  if (!attesa) return tratto.call(this, pts, w, fill);
  if (--attesa.restano) return;
  const { o, gambe, hipX, sink, seme, veste } = attesa; attesa = null;
  const R = frontRig(o, seme), u = R.u, col = mix(o.pants, INK, 0.55), lunga = (SUOLA - 4 * u - R.hipY) * 1.012, gin = Math.abs(gambe.ginocchio);
  for (const [s, [dx, su, punta]] of [[-1, gambe.S], [1, gambe.D]] as [number, P3][]) {
    const h: P2 = [300 + s * 15 * u + hipX, R.hipY + sink], p: P2 = [300 + s * (22 - 12 * gin) * u + dx + s * Math.min(26, Math.max(0, sink) * 0.16) * u * 0.6, SUOLA - 4 * u - su], d = Math.max(1, Math.min(lunga * 0.9995, Math.hypot(p[0] - h[0], p[1] - h[1])));
    const arco = Math.sqrt(Math.max(0, (lunga / 2) ** 2 - (d / 2) ** 2)), verso = gin > 0.15 ? Math.sign(gambe.ginocchio) : s, quanto = gin > 0.15 ? 0.85 : 0.3 + 0.5 * lim((sink - 30) / 90, 0, 1), nx = (p[1] - h[1]) / d, ny = -(p[0] - h[0]) / d, k: P2 = [(h[0] + p[0]) / 2 + verso * nx * arco * quanto, (h[1] + p[1]) / 2 + verso * ny * arco * quanto], c: P2 = [2 * k[0] - (h[0] + p[0]) / 2, 2 * k[1] - (h[1] + p[1]) / 2];
    const gamba = Array.from({ length: 13 }, (_, i): P2 => { const t = i / 12, q = 1 - t; return [q * q * h[0] + 2 * q * t * c[0] + t * t * p[0], q * q * h[1] + 2 * q * t * c[1] + t * t * p[1]]; }); tratto.call(this, gamba, 5.8 * u, col); if (veste) { const q = gamba.slice(Math.round(veste.da * 12), 12); tratto.call(this, q, (veste.w + 4) * u, INK); tratto.call(this, q, veste.w * u, veste.c); }
    const v = gin > 0.3 ? Math.sign(gambe.ginocchio) : s, a = (punta * Math.PI) / 180, A: P2 = [p[0] - v * 3 * u, p[1]], B: P2 = [p[0] + v * 13 * u * Math.cos(a), p[1] + 0.5 * u + Math.abs(Math.sin(a)) * 13 * u];
    if (o.boots !== INK) tratto.call(this, [A, B], 7.5 * u + 3, INK);
    tratto.call(this, [A, B], 7.5 * u, o.boots);
  }
};
/** Da chiamare subito prima di disegnare. Con il vestito lungo restano quelle del kit. */
export const preparaGambe = (o: Outfit, gambe: Gambe | undefined, hipX = 0, sink = 0, seme = 1, veste?: Gamba) => { attesa = gambe && !o.dress ? { restano: o.boots !== INK ? 6 : 4, o, gambe, hipX, sink, seme, veste } : null; };

// ---------------- mani e oggetti
/** Un punto della scena nelle misure del disegno, visto dalla camera: così la mano cade proprio sull'oggetto. */
export const nelDisegno = (carta: THREE.Object3D, punto: THREE.Vector3, cam: THREE.Camera): P2 => { const inv = carta.matrixWorld.clone().invert(), p = punto.clone().applyMatrix4(inv), c = cam.position.clone().applyMatrix4(inv), t = c.z / (c.z - p.z || 1e-6); return [300 + (c.x + (p.x - c.x) * t) / SU, SUOLA - (c.y + (p.y - c.y) * t) / SU]; };
const scatole = new WeakMap<THREE.Object3D, THREE.Box3>();
/** Ingombro dell'oggetto nelle sue misure, calcolato una volta. */
const scatola = (o: THREE.Object3D) => { let b = scatole.get(o); if (!b) { b = new THREE.Box3(); o.updateWorldMatrix(true, true); const inv = o.matrixWorld.clone().invert(), t = new THREE.Box3(); o.traverse((k) => { const m = k as THREE.Mesh; if (!m.isMesh) return; m.geometry.computeBoundingBox(); b!.union(t.copy(m.geometry.boundingBox!).applyMatrix4(new THREE.Matrix4().multiplyMatrices(inv, m.matrixWorld))); }); scatole.set(o, b); } return b; };
/** Dove vanno le mani: sui pezzi chiamati "presa", altrimenti ai due lati a metà altezza. Restituisce [sinistra, destra] di chi guarda. */
export const prese = (o: THREE.Object3D, cam: THREE.Camera, chi: THREE.Vector3, modo: Presa["modo"]): [THREE.Vector3, THREE.Vector3] => {
  o.updateWorldMatrix(true, true); const p: THREE.Vector3[] = []; o.traverse((k) => { if (k.name === "presa") p.push(k.getWorldPosition(new THREE.Vector3())); });
  const destra = new THREE.Vector3(1, 0, 0).applyQuaternion(cam.quaternion).setY(0).normalize(), ordina = (a: THREE.Vector3, b: THREE.Vector3): [THREE.Vector3, THREE.Vector3] => (a.dot(destra) <= b.dot(destra) ? [a, b] : [b, a]);
  if (p.length === 2 && modo !== "spinge" && Math.abs(p[0].y - p[1].y) > 0.6 * p[0].distanceTo(p[1])) { const alta = p[0].y > p[1].y ? p[0] : p[1], bassa = alta === p[0] ? p[1] : p[0]; return p[0].clone().add(p[1]).multiplyScalar(0.5).sub(chi).dot(destra) >= 0 ? [alta, bassa] : [bassa, alta]; } // un manico in piedi: in alto sempre la stessa mano, anche quando si inclina
  if (p.length && modo !== "spinge") return ordina(p[0], p[1] ?? p[0].clone());
  const b = scatola(o).clone().applyMatrix4(o.matrixWorld), c = b.getCenter(new THREE.Vector3()), q = b.getSize(new THREE.Vector3()), largo = (Math.abs(destra.x) * q.x + Math.abs(destra.z) * q.z) / 2;
  if (modo === "spinge") { const w = Math.sign(c.clone().sub(chi).dot(destra)) || 1, y = Math.min(b.max.y * 0.8, 1.05), fianco = c.clone().addScaledVector(destra, -w * largo).setY(y); return [fianco.clone().add(new THREE.Vector3(0, -0.13, 0)), fianco.clone().add(new THREE.Vector3(0, 0.05, 0))]; }
  c.y = b.min.y + q.y * 0.45; return [c.clone().addScaledVector(destra, -largo * 0.94), c.clone().addScaledVector(destra, largo * 0.94)];
};
/** Quanto pesa per chi lo regge, 0-1: 5 kg si sentono poco, da 40 in su è il massimo. */
export const fatica = (kg = 3) => lim((kg / 40) ** 0.7, 0, 1);
/** Quanto deve abbassarsi e piegarsi per arrivare con le mani a quei punti: tra le pose possibili, quella che costa meno movimento. */
export const raggiungi = (o: Outfit, seme: number, mani: { lato: number; p: P2 }[], hipX: number, sink: number): { sink: number; lean: number; arriva: boolean } => {
  const R = frontRig(o, seme), braccio = 2.35 * R.bone, verso = Math.sign(mani.reduce((a, m) => a + m.p[0], 0) / mani.length - 300 - hipX) || 1; const giuCosta = mani.reduce((a, m) => a + m.p[1], 0) / mani.length > R.hipY ? 0.35 : 3; let meglio = { sink, lean: 0, arriva: false }, minimo = Infinity; // ci si accovaccia solo per ciò che sta sotto la vita
  for (let l = 0; l <= 18; l += 0.5) { const a = (l * verso * Math.PI) / 180, c = Math.cos(a), s = Math.sin(a); for (let giu = sink; giu <= Math.max(sink, 210); giu += 3) {
    const manca = Math.max(...mani.map(({ lato, p }) => { const [sx, sy] = R.sh(lato), x = sx - 300, y = sy - R.hipY; return Math.hypot(p[0] - (300 + hipX + x * c - y * s), p[1] - (R.hipY + giu + x * s + y * c)) - braccio; })), costo = Math.max(0, manca) + giuCosta * (giu - sink) + 1.6 * l;
    if (costo < minimo) { minimo = costo; meglio = { sink: giu, lean: l * verso, arriva: manca < 40 }; } if (manca <= 0) break; } }
  return meglio;
};
export type Tenuta = { o: THREE.Object3D; p: Presa; riposo: THREE.Vector3 };
/** Sposta l'oggetto portato o spinto e dice quanto le mani lo tengono (k, 0-1) e quanto pesa in quel momento (carico, 0-1). */
export const muoviTenuta = ({ o, p, riposo }: Tenuta, f: number, chi: { x: number; y: number; z: number; prima: P2 }, cam: THREE.Camera, dondolo: number): { k: number; carico: number } => {
  const { modo = "tiene", da = 0, al = Infinity, peso } = p, fat = fatica(peso), n = Math.round(9 + 15 * fat), metti = (v: THREE.Vector3) => { o.parent!.updateWorldMatrix(true, false); o.position.copy(o.parent!.worldToLocal(v)); };
  if (modo === "tiene") { const k = morbido((f - da + 8) / 8) * (1 - morbido((f - al) / 8)); return { k: da === 0 && f < 8 ? 1 - morbido((f - al) / 8) : k, carico: k * fat }; }
  if (modo === "spinge") { metti(new THREE.Vector3(riposo.x + chi.x - chi.prima[0], riposo.y, riposo.z + chi.z - chi.prima[1])); const k = morbido((f - da + 8) / 8) * (1 - morbido((f - al) / 8)); return { k, carico: k * Math.max(0.35, fat) }; }
  const b = scatola(o), alto = (b.max.y - b.min.y) * o.scale.y, verso = cam.position.clone().setY(0).sub(new THREE.Vector3(chi.x, 0, chi.z)).normalize(), fianco = p.mani === "R" || p.mani === "L" ? new THREE.Vector3(1, 0, 0).applyQuaternion(cam.quaternion).setY(0).normalize().multiplyScalar(p.mani === "R" ? 0.42 : -0.42) : new THREE.Vector3();
  const su = new THREE.Vector3(chi.x, chi.y + Math.max(0.12, (p.mani === "R" || p.mani === "L" ? 0.62 : 0.92 - 0.12 * fat) - (alto * 0.45)) + dondolo, chi.z).addScaledVector(verso, 0.12 + ((b.max.z - b.min.z) * o.scale.z) / 2).add(fianco);
  const manici: THREE.Vector3[] = []; o.updateWorldMatrix(true, true); o.traverse((k) => { if (k.name === "presa") manici.push(k.getWorldPosition(new THREE.Vector3())); }); // un'arma o un attrezzo si tiene per il manico, non per il centro
  if (manici.length) { const c = manici.reduce((a, v) => a.add(v), new THREE.Vector3()).multiplyScalar(1 / manici.length).sub(o.getWorldPosition(new THREE.Vector3())); su.set(chi.x, chi.y + (fianco.lengthSq() ? 0.86 : 0.98) + dondolo, chi.z).addScaledVector(verso, 0.16).add(fianco).sub(c); }
  const giu = p.dove ? new THREE.Vector3(...p.dove) : new THREE.Vector3(su.x, riposo.y, su.z);
  const alza = p.da === undefined ? 1 : f <= da ? 0 : morbido((f - da) / n) ** (1 + fat), posa = morbido((f - al) / n), v = riposo.clone().lerp(su, alza).lerp(giu, posa); if (alza > 0 && alza < 1) v.y += 0.05 * Math.sin(alza * Math.PI) * (1 - fat); metti(v);
  return { k: (p.da === undefined ? 1 : morbido((f - da + 9) / 9)) * (1 - morbido((f - al - n) / 7)), carico: fat * alza * (1 - posa) };
};

// ---------------- oggetti con la gravità
const poi = (o: THREE.Object3D, fai: (f: number) => void) => { o.userData.cade = true; const prima = o.userData.muovi as ((f: number) => void) | undefined; o.userData.muovi = (f: number) => { prima?.(f); fai(f); }; o.userData.muovi(0); return o; };
/** L'oggetto cade dove si trova adesso, da h metri più in alto, al fotogramma da. peso in kg: i leggeri rimbalzano, i pesanti si piantano. Restituisce anche atterra, il fotogramma dell'urto, per polvere, scossa ed effetto sonoro. */
export const cade = <T extends THREE.Object3D>(o: T, { da = 0, h = 2, peso = 5, gira = 0 }: { da?: number; h?: number; peso?: number; gira?: number } = {}): { oggetto: T; atterra: number } => {
  const y = o.position.y, rz = o.rotation.z, T = Math.sqrt((2 * h) / G) * FPS, e = 0.42 * (1 - fatica(peso)) + 0.06;
  poi(o, (f) => { let n = f - da, q = h; if (n > 0) { if (n < T) q = h - (G * (n / FPS) ** 2) / 2; else { n -= T; q = 0; for (let v = e * Math.sqrt(2 * G * h); v > 0.25; v *= e) { const d = (2 * v * FPS) / G; if (n < d) { q = v * (n / FPS) - (G * (n / FPS) ** 2) / 2; break; } n -= d; } } } o.position.y = y + q; o.rotation.z = rz + gira * (q / h) + 0.09 * (1 - fatica(peso)) * colpo(f - da - T, 3.4, 0.25); });
  return { oggetto: o, atterra: Math.round(da + T) };
};
/** L'oggetto vola da dove si trova fino ad a, con una parabola. alto: metri sopra il punto più alto dei due. giri: rotazioni in volo. Restituisce atterra. */
export const tiro = <T extends THREE.Object3D>(o: T, { da = 0, a, alto = 0.6, giri = 1 }: { da?: number; a: P3; alto?: number; giri?: number }): { oggetto: T; atterra: number } => {
  const p = o.position.clone(), rz = o.rotation.z, cima = Math.max(p.y, a[1]) + alto, v = Math.sqrt(2 * G * (cima - p.y)), T = v / G + Math.sqrt((2 * (cima - a[1])) / G);
  poi(o, (f) => { const t = lim((f - da) / FPS, 0, T), u = t / T; o.position.set(p.x + (a[0] - p.x) * u, p.y + v * t - (G * t * t) / 2, p.z + (a[2] - p.z) * u); o.rotation.z = rz - Math.sign(a[0] - p.x || 1) * giri * 6.2832 * u; });
  return { oggetto: o, atterra: Math.round(da + T * FPS) };
};

// ---------------- controllo: niente resta sospeso
const POGGIA = /^(palazzo|fabbrica|ciminiera|casa|torre|castello|tempio|casaGraticcio|capanna|piramide|mulino|colonna|cipresso|albero|abete|palma|lampione|semaforo|panchina|tavolo|sedia|cassettone|libreria|letto|divano|automobile|trattore|carretto|locomotiva|bicicletta|carroArmato|cannone|botte|cassa|forziere|steccato|cavallo|cane|gatto|bidone|pallet|scatolone|scaffale|quadroElettrico|nastroTrasportatore|bombola|transenna|bobina|carriola|scalaDoppia|trono|calderone|incudine|pozzo|stufa|baule|vasca|carrozza|torchio|cabina|frigorifero|fornelli|lavatrice|pompaBenzina|lavagna|cassaforte|carrelloSpesa)$/;
const INGOMBRA = /^(tavolo|cassettone|libreria|letto|divano|automobile|trattore|carretto|locomotiva|carroArmato|cannone|botte|cassa|forziere|bidone|pallet|scatolone|scaffale|quadroElettrico|nastroTrasportatore|carriola|trono|calderone|incudine|pozzo|stufa|baule|vasca|carrozza|torchio|cabina|frigorifero|fornelli|lavatrice|pompaBenzina|cassaforte|carrelloSpesa|colonna|lampione|cavallo)$/;
/** Nomi e posizioni di ciò che dovrebbe poggiare e sotto non ha nulla. Solo nella prova. */
export const sospesi = (mondo: THREE.Object3D, persone: { x: number; y: number; z: number; va?: { x: number; z: number }; tiene?: string[] }[]): string[] => {
  mondo.updateMatrixWorld(true); const cose: THREE.Object3D[] = [], solidi: THREE.Mesh[] = [], raggio = new THREE.Raycaster(), out: string[] = [];
  mondo.traverse((o) => { if (POGGIA.test(o.name) && !o.userData.cade) { let p = o.parent, dentro = false; while (p) { if (POGGIA.test(p.name)) dentro = true; p = p.parent; } if (!dentro) cose.push(o); } const m = o as THREE.Mesh; if (m.isMesh && m.visible && !(m.material as THREE.Material).transparent && !(m as THREE.InstancedMesh).isInstancedMesh && !m.userData.carta) solidi.push(m); });
  const poggia = (x: number, y: number, z: number, su: number, tol: number, senza?: THREE.Object3D) => { raggio.set(new THREE.Vector3(x, y + su, z), new THREE.Vector3(0, -1, 0)); raggio.far = su + tol; const altri = senza ? solidi.filter((m) => { let p: THREE.Object3D | null = m; while (p) { if (p === senza) return false; p = p.parent; } return true; }) : solidi; altri.forEach((m) => { const l = Array.isArray(m.material) ? m.material : [m.material]; l.forEach((k) => (k.userData.lato = k.side, k.side = THREE.DoubleSide)); }); const si = raggio.intersectObjects(altri, false).length > 0; altri.forEach((m) => { const l = Array.isArray(m.material) ? m.material : [m.material]; l.forEach((k) => (k.side = k.userData.lato)); }); return si; };
  for (const o of cose) { const b = new THREE.Box3().setFromObject(o), c = b.getCenter(new THREE.Vector3()), q = b.getSize(new THREE.Vector3()), su = Math.min(1.5, q.y * 0.5), tol = Math.max(0.1, q.y * 0.03); let n = 0; for (const [i, j] of [[0, 0], [-0.3, -0.3], [0.3, -0.3], [-0.3, 0.3], [0.3, 0.3]]) if (poggia(c.x + i * q.x, b.min.y, c.z + j * q.z, su, tol, o)) n++; if (n < 2) out.push(`"${o.name}" a x ${c.x.toFixed(1)}, y ${b.min.y.toFixed(1)}, z ${c.z.toFixed(1)} è sospeso nel vuoto: allarga il terreno sotto, abbassa y o, se la scena è su un tetto, usa terrazza()`); }
  // pezzi fatti a mano (mesh senza nome): a pochi centimetri da terra e niente che li regga da sotto
  for (const o of mondo.children) {
    const m = o as THREE.Mesh; if (!m.isMesh || o.name || !m.visible || o.userData.cade || m.geometry.type === "TubeGeometry") continue; // cavi e corde pendono per davvero
    const b = new THREE.Box3().setFromObject(o); if (b.min.y < 0.03 || b.min.y > 0.6) continue;
    const sotto = b.clone(); sotto.min.y -= 0.03; sotto.max.y = b.min.y + 0.02;
    if (!solidi.some((s) => { if (s === m) return false; const a = new THREE.Box3().setFromObject(s); return a.min.y < b.min.y - 0.005 && a.intersectsBox(sotto); })) out.push(`un pezzo senza nome a x ${b.getCenter(new THREE.Vector3()).x.toFixed(1)}, z ${b.getCenter(new THREE.Vector3()).z.toFixed(1)} è sospeso a ${b.min.y.toFixed(2)} da terra: appoggialo`);
  }
  for (const p of persone) for (const o of cose) { // chi ci passa in mezzo
    if (!INGOMBRA.test(o.name) || p.tiene?.includes(o.name)) continue; const b = new THREE.Box3().setFromObject(o), q = b.getSize(new THREE.Vector3()); if (b.min.y > p.y + 1.6 || b.max.y < p.y + 0.25) continue;
    b.expandByVector(new THREE.Vector3(-q.x * 0.12, 0, -q.z * 0.12)); let dentro = false; for (let i = 0; i <= 24; i++) { const t = p.va ? i / 24 : 0, x = p.x + ((p.va?.x ?? p.x) - p.x) * t, z = p.z + ((p.va?.z ?? p.z) - p.z) * t; if (x > b.min.x && x < b.max.x && z > b.min.z && z < b.max.z) dentro = true; }
    if (dentro) out.push(`il personaggio a x ${p.x.toFixed(1)}, z ${p.z.toFixed(1)} ${p.va ? "attraversa" : "sta dentro a"} "${o.name}": cambia z o fallo girare intorno`);
  }
  for (const p of persone) if (!poggia(p.x, p.y, p.z, 0.4, 0.15)) out.push(`il personaggio a x ${p.x.toFixed(1)}, z ${p.z.toFixed(1)} non ha un terreno sotto i piedi (se è nello spazio o in volo, ignora)`);
  return out;
};
