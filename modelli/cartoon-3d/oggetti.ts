// Oggetti e materiali pronti per le scene "cartoon-3d", da usare al posto di sfere e scatole scritte ogni volta. render.py lo copia in remotion/src/oggetti.ts.
// Misure in metri. y è sempre il punto più basso, tranne dove è scritto "centro". Ogni funzione restituisce il gruppo, da spostare, ruotare o animare.
import * as THREE from "three";
import { toCreasedNormals } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { blocco, materiale, metti } from "./diorama";
import { fbm, rng, woodTex } from "./kit3d/tex";

type Dove = THREE.Object3D;
type Mat = THREE.Material | string;
type Punto = { x?: number; y?: number; z?: number };
const gruppo = (dove: Dove, nome: string, { x = 0, y = 0, z = 0 }: Punto) => {
  const g = new THREE.Group(); g.name = nome; g.position.set(x, y, z); dove.add(g); return g;
};

// ---------------- materiali
const pronte = new Map<string, THREE.Texture>();
/** Una texture disegnata una volta sola. Il colore va in sRGB, il rilievo no. */
const disegnata = (chiave: string, crea: () => HTMLCanvasElement, colore = true) => {
  let t = pronte.get(chiave);
  if (!t) {
    t = new THREE.CanvasTexture(crea()); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8;
    if (colore) t.colorSpace = THREE.SRGBColorSpace;
    pronte.set(chiave, t);
  }
  return t;
};
const punti = (px: number, valore: (x: number, y: number) => number) => {
  const c = document.createElement("canvas"); c.width = c.height = px;
  const g = c.getContext("2d")!, d = g.createImageData(px, px);
  for (let y = 0; y < px; y++) for (let x = 0; x < px; x++) d.data.set([...Array(3).fill(Math.max(0, Math.min(255, valore(x, y) * 255))), 255], (y * px + x) * 4);
  g.putImageData(d, 0, 0);
  return c;
};
/** Grana in scala di grigi che si ripete senza giunture; sx e sy la allungano. */
const grana = (nome: string, sx: number, sy: number, base = 0.5, ampiezza = 1) => (colore: boolean) =>
  disegnata(nome + colore, () => punti(256, (x, y) => {
    const n = (u: number, v: number) => fbm(u * sx, v * sy, 4, 7), a = x / 256, b = y / 256;
    const v = (n(x, y) * (1 - a) + n(x - 256, y) * a) * (1 - b) + (n(x, y - 256) * (1 - a) + n(x - 256, y - 256) * a) * b;
    return base + (v - 0.5) * ampiezza;
  }), colore);
const ripeti = (t: THREE.Texture, [u, v]: [number, number]) => { const c = t.clone(); c.repeat.set(u, v); c.needsUpdate = true; return c; };
const VENE = grana("vene", 0.012, 0.16, 0.82, 0.75), GREZZO = grana("grezzo", 0.05, 0.05, 0.9, 0.35), NUBI = grana("nubi", 0.02, 0.02, 0.88, 0.55);

export const legno = (colore = "#8a5a34", rip: [number, number] = [1, 1]) => {
  const m = ripeti(VENE(true), rip);
  return new THREE.MeshStandardMaterial({ color: colore, map: m, bumpMap: ripeti(VENE(false), rip), bumpScale: 0.6, roughness: 0.55 });
};
/** Pavimento ad assi. */
export const assi = (base: [number, number, number] = [150, 100, 62], rip: [number, number] = [10, 10]) => {
  const t = woodTex(base, 8, 3); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rip);
  return new THREE.MeshStandardMaterial({ map: t, roughness: 0.5 });
};
export const intonaco = (colore = "#d9a55a", rip: [number, number] = [0.5, 0.5]) =>
  new THREE.MeshStandardMaterial({ color: colore, map: ripeti(GREZZO(true), rip), bumpMap: ripeti(GREZZO(false), rip), bumpScale: 1.2, roughness: 0.95 });
export const marmo = (colore = "#ece5d8", rip: [number, number] = [1, 1]) => new THREE.MeshStandardMaterial({ color: colore, map: ripeti(NUBI(true), rip), roughness: 0.28 });
export const oro = (colore = "#d8a33c") => new THREE.MeshStandardMaterial({ color: colore, metalness: 0.8, roughness: 0.36, bumpMap: GREZZO(false), bumpScale: 0.5 });
export const metallo = (colore = "#8d929c") => new THREE.MeshStandardMaterial({ color: colore, metalness: 0.85, roughness: 0.38 });
export const vetro = () => new THREE.MeshStandardMaterial({ color: "#dff1fb", transparent: true, opacity: 0.14, roughness: 0.05, metalness: 0.2, depthWrite: false });
/** Piastrelle a scacchi con le fughe. */
export const piastrelle = (a = "#b0603e", b = "#c8784e", rip: [number, number] = [14, 14]) => {
  const t = disegnata(`p${a}${b}`, () => {
    const c = document.createElement("canvas"); c.width = c.height = 512; const g = c.getContext("2d")!, r = rng(5);
    g.fillStyle = "#6e4a38"; g.fillRect(0, 0, 512, 512);
    for (let i = 0; i < 16; i++) {
      const x = (i % 4) * 128, y = Math.floor(i / 4) * 128;
      g.fillStyle = (i + Math.floor(i / 4)) % 2 ? a : b; g.fillRect(x + 3, y + 3, 122, 122);
      g.fillStyle = `rgba(${r() < 0.5 ? "0,0,0" : "255,240,220"},${0.04 + r() * 0.1})`; g.fillRect(x + 3, y + 3, 122, 122);
    }
    return c;
  });
  return new THREE.MeshStandardMaterial({ map: ripeti(t, rip), roughness: 0.42 });
};
export const pavimento = (dove: Dove, m: Mat, lato = 40) => { const p = metti(dove, new THREE.PlaneGeometry(lato, lato), m); p.rotation.x = -Math.PI / 2; return p; };

// ---------------- forme di base
/** Profilo girato al tornio: coppie [raggio, altezza] dal basso. */
export const tornito = (dove: Dove, profilo: [number, number][], m: Mat, x = 0, y = 0, z = 0) => {
  const curva = new THREE.SplineCurve(profilo.map(([r, h]) => new THREE.Vector2(r, h))).getPoints(profilo.length * 6);
  return metti(dove, new THREE.LatheGeometry(curva, 28), m, x, y, z);
};
/** Una sagoma di modanatura fatta correre intorno a un rettangolo, con gli angoli a 45 gradi. Profilo: [distanza dall'apertura, sporgenza]. */
const giro = (w: number, h: number, profilo: [number, number][]) => {
  const p: number[] = [], uv: number[] = [];
  const angolo = (k: number, [o, z]: [number, number]) => [[-1, -1], [1, -1], [1, 1], [-1, 1]][k % 4].map((s, i) => s * ((i ? h : w) / 2 + o)).concat(z);
  for (let k = 0; k < 4; k++) for (let i = 1; i < profilo.length; i++) {
    const [a, b, c, d] = [angolo(k, profilo[i]), angolo(k + 1, profilo[i]), angolo(k + 1, profilo[i - 1]), angolo(k, profilo[i - 1])], l = k % 2 ? h : w;
    p.push(...a, ...b, ...c, ...a, ...c, ...d);
    const [v0, v1] = [i / 6, (i - 1) / 6]; uv.push(0, v0, l, v0, l, v1, 0, v0, l, v1, 0, v1);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(p, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2));
  return toCreasedNormals(g, 0.7);
};
/** Modanatura dritta lungo x, per zoccoli e cornicioni. Profilo: [sporgenza, altezza]. y è la base, z il muro. */
export const modanatura = (dove: Dove, lungo: number, profilo: [number, number][], m: Mat, { x = 0, y = 0, z = 0 }: Punto = {}) => {
  const s = new THREE.Shape([new THREE.Vector2(0, profilo[0][1]), ...profilo.map(([a, b]) => new THREE.Vector2(a, b)), new THREE.Vector2(0, profilo[profilo.length - 1][1])]);
  const g = new THREE.ExtrudeGeometry(s, { depth: lungo, bevelEnabled: false }); g.rotateY(-Math.PI / 2); g.translate(lungo / 2, 0, 0);
  return metti(dove, toCreasedNormals(g, 0.6), m, x, y, z);
};
export const ZOCCOLO: [number, number][] = [[0.06, 0], [0.06, 0.16], [0.045, 0.19], [0.045, 0.22], [0.02, 0.25]];
export const CORNICIONE: [number, number][] = [[0.03, 0], [0.05, 0.05], [0.05, 0.09], [0.12, 0.17], [0.16, 0.2], [0.16, 0.25]];

// ---------------- quadri
/** Foglia d'acanto: lobi intorno a una nervatura, con lo spessore smussato. */
const foglia = (l: number) => {
  const s = new THREE.Shape(); s.moveTo(0, 0);
  const lobi = [[0.2, 0.2], [0.34, 0.5], [0.24, 0.78]];
  for (const [x, y] of lobi) s.quadraticCurveTo(x * 1.5 * l, (y - 0.14) * l, x * l, (y + 0.06) * l).lineTo(x * 0.55 * l, (y + 0.02) * l);
  s.lineTo(0, l);
  for (const [x, y] of [...lobi].reverse()) s.lineTo(-x * 0.55 * l, (y + 0.02) * l).lineTo(-x * l, (y + 0.06) * l).quadraticCurveTo(-x * 1.5 * l, (y - 0.14) * l, -x * 0.35 * l, (y - 0.24) * l);
  return new THREE.ExtrudeGeometry(s, { depth: 0.1 * l, bevelEnabled: true, bevelThickness: 0.07 * l, bevelSize: 0.05 * l, bevelSegments: 3, curveSegments: 8 });
};
/** Cornice intorno a un'apertura w x h, centro in x, y. "scolpita": foglie agli angoli, conchiglie e filo di perle. */
export const cornice = (dove: Dove, { w, h, spessore = 0.12, stile = "scolpita", colore, ...dov }: Punto & { w: number; h: number; spessore?: number; stile?: "scolpita" | "semplice"; colore?: string }) => {
  const g = gruppo(dove, "cornice", dov), k = spessore, m = stile === "scolpita" ? oro(colore) : legno(colore ?? "#5a3826", [3, 1]);
  metti(g, giro(w, h, [[0, 0.01], [0, 0.18 * k], [0.08 * k, 0.28 * k], [0.18 * k, 0.24 * k], [0.26 * k, 0.3 * k], [0.45 * k, 0.62 * k], [0.62 * k, 0.72 * k], [0.72 * k, 0.6 * k], [0.8 * k, 0.6 * k], [0.86 * k, 0.86 * k], [0.95 * k, 0.9 * k], [k, 0.78 * k], [k, 0]]), m);
  if (stile !== "scolpita") return g;
  const perle: THREE.Vector3[] = [], o = 0.13 * k, passo = 0.17 * k, W = w + 2 * o, H = h + 2 * o;
  for (const s of [-1, 1]) {
    for (let i = 0, n = Math.round(W / passo); i <= n; i++) perle.push(new THREE.Vector3(-W / 2 + (W * i) / n, (s * H) / 2, 0.27 * k));
    for (let i = 1, n = Math.round(H / passo); i < n; i++) perle.push(new THREE.Vector3((s * W) / 2, -H / 2 + (H * i) / n, 0.27 * k));
  }
  const filo = new THREE.InstancedMesh(new THREE.SphereGeometry(0.07 * k, 10, 8), m, perle.length), pos = new THREE.Matrix4();
  perle.forEach((p, i) => filo.setMatrixAt(i, pos.makeTranslation(p))); filo.castShadow = true; g.add(filo);
  const chiara = oro("#efc562"), f = foglia(0.75 * k), mezzo = 0.55 * k;
  const ciuffo = (x: number, y: number, verso: number, quante: number[], s = 1) => {
    const c = gruppo(g, "ciuffo", { x, y, z: 0.62 * k }); c.rotation.z = verso; c.scale.setScalar(s);
    for (const a of quante) metti(c, f, chiara).rotation.z = a;
    metti(c, new THREE.SphereGeometry(0.17 * k, 14, 10), chiara, 0, 0, 0.12 * k).scale.z = 0.7;
  };
  for (const a of [-1, 1]) for (const b of [-1, 1]) ciuffo(a * (w / 2 + mezzo), b * (h / 2 + mezzo), Math.atan2(-a, b), [0, -0.8, 0.8, Math.PI - 0.8, Math.PI + 0.8], 0.95);
  for (const b of [-1, 1]) { ciuffo(0, b * (h / 2 + mezzo), b > 0 ? 0 : Math.PI, [0, -0.75, 0.75, -1.45, 1.45], 0.8); ciuffo(b * (w / 2 + mezzo), 0, -b * Math.PI / 2, [0, -0.75, 0.75, -1.45, 1.45], 0.7); }
  return g;
};
/** Ritaglia un'immagine perché riempia w x h senza deformarsi. centro: il punto da tenere in mezzo, da 0 a 1, [sinistra-destra, alto-basso]. */
export const riempi = (t: THREE.Texture, w: number, h: number, centro: [number, number] = [0.5, 0.5], zoom = 1) => {
  const i = t.image as { width: number; height: number }, a = i.width / i.height / (w / h), u = Math.min(1, 1 / a) / zoom, v = Math.min(1, a) / zoom, c = t.clone();
  const dentro = (x: number, l: number) => Math.max(0, Math.min(1 - l, x - l / 2));
  c.repeat.set(u, v); c.offset.set(dentro(centro[0], u), dentro(1 - centro[1], v)); c.needsUpdate = true;
  return c;
};
/** Tela con cornice, centro in x, y. immagine: una texture (tela disegnata, oppure immagine() di risorse). */
export const quadro = (dove: Dove, { immagine, ...o }: Parameters<typeof cornice>[1] & { immagine: THREE.Texture }) => {
  const g = cornice(dove, o), tela = riempi(immagine, o.w, o.h); g.name = "quadro";
  metti(g, new THREE.PlaneGeometry(o.w, o.h), new THREE.MeshStandardMaterial({ map: tela, emissive: "#ffffff", emissiveMap: tela, emissiveIntensity: 0.16, roughness: 0.45 }), 0, 0, 0.012);
  return g;
};

// ---------------- mani
const INCHIOSTRO = new THREE.MeshBasicMaterial({ color: "#1d1420", side: THREE.BackSide });
const DITA = { aperta: [0.05, 0, 0, 0.05, 0.1], stringe: [0.5, 0.42, 0.42, 0.5, 0.2], pugno: [1.5, 1.5, 1.5, 1.5, 0.9], indica: [0.03, 1.45, 1.5, 1.5, 0.9] };
/** Mano con quattro dita e pollice, contornata come i personaggi. Centro nel palmo; le dita vanno verso x+ e si chiudono verso il fondo. lato: 1 destra dello schermo (specchiata), -1 sinistra. */
export const mano = (dove: Dove, { posa = "stringe", lato = -1, pelle = "#fbeadf", manica, scala = 1, ...dov }: Punto & { posa?: keyof typeof DITA; lato?: 1 | -1; pelle?: string; manica?: string; scala?: number }) => {
  const g = gruppo(dove, "mano", dov), m = materiale(pelle, { roughness: 0.6 }); g.scale.set(-lato * scala, scala, scala);
  const pezzo = (dv: Dove, geo: (piu: number) => THREE.BufferGeometry, mat: THREE.Material = m) => {
    const o = metti(dv, geo(0), mat); const c = new THREE.Mesh(geo(0.006), INCHIOSTRO); o.add(c); return o;
  };
  pezzo(g, (p) => new THREE.SphereGeometry(0.05 + p, 20, 16)).scale.set(0.95, 1.12, 0.62);
  DITA[posa].forEach((piega, i) => {
    const pollice = i === 4, r = pollice ? 0.0175 : 0.0155, l = pollice ? 0.034 : [0.036, 0.042, 0.04, 0.032][i];
    let nodo: Dove = gruppo(g, "dito", pollice ? { x: 0.005, y: 0.045, z: 0.012 } : { x: 0.034, y: 0.037 - i * 0.0247, z: 0.006 });
    nodo.rotation.z = pollice ? 0.95 : (1.5 - i) * (posa === "aperta" ? 0.16 : 0.03);
    for (let f = 0; f < (pollice ? 2 : 3); f++) { // falangi
      const giunto = gruppo(nodo, "falange", { x: f ? l : 0 }); giunto.rotation.y = piega * (f ? 0.75 : 0.55);
      pezzo(giunto, (p) => new THREE.CapsuleGeometry(r * (1 - f * 0.06) + p, l, 6, 12).rotateZ(Math.PI / 2).translate(l / 2, 0, 0));
      nodo = giunto;
    }
  });
  if (manica) pezzo(g, (p) => new THREE.CylinderGeometry(0.04 + p, 0.046 + p, 0.05 + p, 18).rotateZ(Math.PI / 2).translate(-0.062, 0, 0), materiale(manica));
  return g;
};

// ---------------- muri, finestre, porte
type Vano = { x: number; y: number; w: number; h: number; arco?: boolean };
/** Contorno di un vano: rettangolo, con l'arco in cima se richiesto (h comprende l'arco). */
const contorno = <T extends THREE.Path>(p: T, { x, y, w, h, arco }: Vano, o = 0): T => {
  const a = x - w / 2 - o, b = x + w / 2 + o, su = arco ? y + h - w / 2 : y + h + o;
  p.moveTo(a, y - o); p.lineTo(b, y - o); p.lineTo(b, su);
  if (arco) p.absarc(x, su, w / 2 + o, 0, Math.PI, false); else p.lineTo(a, su);
  p.lineTo(a, y - o);
  return p;
};
/** Muro con veri buchi: dietro si vede ciò che ci metti. z è la faccia davanti. */
export const muro = (dove: Dove, { w = 16, h = 7, z = -2.2, spessore = 0.35, m, vani = [] }: { w?: number; h?: number; z?: number; spessore?: number; m: THREE.Material; vani?: Vano[] }) => {
  const s = new THREE.Shape([[-w / 2, 0], [w / 2, 0], [w / 2, h], [-w / 2, h]].map(([a, b]) => new THREE.Vector2(a, b)));
  s.holes = vani.map((v) => contorno(new THREE.Path(), v));
  return metti(dove, new THREE.ExtrudeGeometry(s, { depth: spessore, bevelEnabled: false, curveSegments: 32 }), m, 0, 0, z - spessore);
};
/** Telaio, traversi, vetro e davanzale per un vano dello stesso muro. */
export const finestra = (dove: Dove, v: Vano, { z = -2.2, m = marmo("#e9ddc0"), telaio = legno("#6b4328"), divisioni = [2, 3] }: { z?: number; m?: Mat; telaio?: Mat; divisioni?: [number, number] } = {}) => {
  const g = gruppo(dove, "finestra", { z });
  const anello = (o: number, dentro: number, prof: number, mat: Mat, zz: number) => {
    const s = contorno(new THREE.Shape(), v, o); s.holes = [contorno(new THREE.Path(), v, dentro)];
    metti(g, new THREE.ExtrudeGeometry(s, { depth: prof, bevelEnabled: true, bevelSize: 0.012, bevelThickness: 0.012, bevelSegments: 2, curveSegments: 32 }), mat, 0, 0, zz);
  };
  anello(0.13, 0.005, 0.05, m, 0.005); anello(0.05, 0.005, 0.09, m, 0.01); anello(0.005, -0.045, 0.05, telaio, -0.2);
  if (v.arco) blocco(g, 0.16, 0.24, 0.13, m, v.x, v.y + v.h - 0.03, 0.06, 0.02); // chiave dell'arco
  const altoA = (x: number) => (v.arco ? v.y + v.h - v.w / 2 + Math.sqrt(Math.max(0, (v.w / 2) ** 2 - (x - v.x) ** 2)) : v.y + v.h);
  for (let i = 1; i < divisioni[0]; i++) { const x = v.x - v.w / 2 + (v.w * i) / divisioni[0]; blocco(g, 0.035, altoA(x) - v.y, 0.045, telaio, x, v.y, -0.175, 0.01); }
  const retta = v.arco ? v.h - v.w / 2 : v.h;
  for (let i = 1; i <= divisioni[1] - (v.arco ? 0 : 1); i++) blocco(g, v.w, 0.035, 0.045, telaio, v.x, v.y + (retta * i) / divisioni[1] - 0.017, -0.175, 0.01);
  metti(g, new THREE.ShapeGeometry(contorno(new THREE.Shape(), v), 32), vetro(), 0, 0, -0.19).castShadow = false;
  blocco(g, v.w + 0.42, 0.075, 0.24, m, v.x, v.y - 0.08, 0.07, 0.02);
  for (const s of [-1, 1]) blocco(g, 0.09, 0.13, 0.13, m, v.x + s * (v.w / 2 + 0.08), v.y - 0.2, 0.05, 0.03);
  return g;
};
/** Porta a pannelli con stipite e maniglia. aperta: da 0 a 1. */
export const porta = (dove: Dove, { w = 0.95, h = 2.1, colore = "#6b4328", aperta = 0, ...dov }: Punto & { w?: number; h?: number; colore?: string; aperta?: number }) => {
  const g = gruppo(dove, "porta", dov), m = legno(colore), bordo = legno(colore, [3, 1]);
  for (const s of [-1, 1]) blocco(g, 0.13, h + 0.02, 0.14, bordo, s * (w / 2 + 0.065), 0, 0.03, 0.02);
  modanatura(g, w + 0.42, CORNICIONE.map(([a, b]) => [a + 0.05, b * 0.8]), bordo, { y: h + 0.02 });
  const anta = gruppo(g, "anta", { x: -w / 2 }); anta.rotation.y = -aperta * 1.9;
  blocco(anta, w, h, 0.05, m, w / 2, 0, 0, 0.01);
  for (const x of [0.27, 0.73]) for (const [y, a] of [[0.05, 0.3], [0.39, 0.33], [0.76, 0.2]]) {
    const p = metti(anta, giro(w * 0.26, h * a - 0.09, [[0, 0], [0, 0.012], [0.02, 0.03], [0.04, 0.02], [0.045, 0]]), bordo, w * x, h * (y + a / 2), 0.025);
    blocco(p, w * 0.2, h * a - 0.16, 0.03, m, 0, -(h * a - 0.16) / 2, 0.005, 0.012);
  }
  tornito(anta, [[0.034, 0], [0.034, 0.012], [0.014, 0.02], [0.014, 0.045], [0.034, 0.06], [0.03, 0.085], [0.001, 0.095]], oro(), w * 0.9, h * 0.47, 0.025).rotation.x = Math.PI / 2;
  return g;
};
/** Colonna scanalata con base e capitello. */
export const colonna = (dove: Dove, { h = 3.4, r = 0.22, m = marmo(), ...dov }: Punto & { h?: number; r?: number; m?: Mat }) => {
  const g = gruppo(dove, "colonna", dov), fusto = new THREE.CylinderGeometry(r * 0.88, r, h - 0.5, 96, 1), p = fusto.attributes.position;
  for (let i = 0; i < p.count; i++) { const a = Math.atan2(p.getZ(i), p.getX(i)), k = 1 - 0.07 * Math.abs(Math.sin(a * 10)); p.setX(i, p.getX(i) * k); p.setZ(i, p.getZ(i) * k); }
  fusto.computeVertexNormals(); metti(g, fusto, m, 0, h / 2, 0);
  blocco(g, r * 2.7, 0.09, r * 2.7, m, 0, 0, 0, 0.015); blocco(g, r * 2.7, 0.08, r * 2.7, m, 0, h - 0.08, 0, 0.015);
  tornito(g, [[r * 1.25, 0], [r * 1.3, 0.05], [r * 1.1, 0.09], [r * 1.18, 0.13], [r, 0.17]], m, 0, 0.09); tornito(g, [[r * 0.9, 0], [r * 1.0, 0.03], [r * 0.95, 0.06], [r * 1.25, 0.15], [r * 1.28, 0.17]], m, 0, h - 0.25);
  return g;
};

// ---------------- arredi
const gamba = (g: Dove, h: number, r: number, m: Mat, x: number, z: number) =>
  tornito(g, [[r * 0.6, 0], [r * 0.9, h * 0.06], [r * 0.55, h * 0.14], [r * 0.75, h * 0.4], [r * 1.15, h * 0.62], [r * 0.6, h * 0.7], [r, h * 0.76], [r, h]], m, x, 0, z);
export const tavolo = (dove: Dove, { w = 1.3, h = 0.76, d = 0.7, m = legno(), ...dov }: Punto & { w?: number; h?: number; d?: number; m?: Mat }) => {
  const g = gruppo(dove, "tavolo", dov);
  blocco(g, w, 0.05, d, m, 0, h - 0.05, 0, 0.02); blocco(g, w - 0.14, 0.1, d - 0.14, m, 0, h - 0.15, 0, 0.01);
  for (const a of [-1, 1]) for (const b of [-1, 1]) gamba(g, h - 0.05, 0.045, m, a * (w / 2 - 0.09), b * (d / 2 - 0.09));
  return g;
};
export const sedia = (dove: Dove, { m = legno(), cuscino = "#8e332c", ...dov }: Punto & { m?: Mat; cuscino?: string }) => {
  const g = gruppo(dove, "sedia", dov);
  blocco(g, 0.44, 0.05, 0.42, m, 0, 0.42, 0, 0.02); blocco(g, 0.38, 0.05, 0.36, materiale(cuscino), 0, 0.46, 0, 0.025);
  for (const a of [-1, 1]) { gamba(g, 0.43, 0.032, m, a * 0.17, 0.16); blocco(g, 0.045, 1.0, 0.045, m, a * 0.19, 0, -0.18, 0.015); }
  for (const y of [0.92, 0.7]) blocco(g, 0.4, 0.09, 0.03, m, 0, y, -0.18, 0.015);
  for (const x of [-0.09, 0, 0.09]) blocco(g, 0.025, 0.2, 0.02, m, x, 0.75, -0.18, 0.008);
  return g;
};
export const cassettone = (dove: Dove, { w = 0.95, h = 0.85, d = 0.45, cassetti = 3, colore = "#6a3f28", ...dov }: Punto & { w?: number; h?: number; d?: number; cassetti?: number; colore?: string }) => {
  const g = gruppo(dove, "cassettone", dov), m = legno(colore), a = (h - 0.17) / cassetti;
  blocco(g, w, h - 0.12, d, m, 0, 0.08, 0, 0.015); blocco(g, w + 0.08, 0.045, d + 0.06, legno(colore, [2, 1]), 0, h - 0.045, 0.01, 0.015);
  for (const x of [-1, 1]) tornito(g, [[0.025, 0], [0.045, 0.03], [0.03, 0.08]], m, x * (w / 2 - 0.06), 0, d / 2 - 0.06);
  for (let i = 0; i < cassetti; i++) {
    const y = 0.1 + a * i;
    blocco(g, w - 0.1, a - 0.035, 0.025, m, 0, y, d / 2 + 0.008, 0.01); metti(g, giro(w - 0.2, a - 0.11, [[0, 0], [0, 0.008], [0.012, 0.016], [0.022, 0]]), m, 0, y + a / 2 - 0.018, d / 2 + 0.02);
    for (const x of [-1, 1]) { metti(g, new THREE.TorusGeometry(0.028, 0.006, 8, 16), oro(), x * w * 0.24, y + a / 2 - 0.035, d / 2 + 0.035); metti(g, new THREE.SphereGeometry(0.014, 10, 8), oro(), x * w * 0.24, y + a / 2 - 0.008, d / 2 + 0.032); }
  }
  return g;
};
/** Scaffale pieno di libri. */
export const libreria = (dove: Dove, { w = 1.1, h = 2.1, ripiani = 5, colore = "#5a3826", seme = 1, ...dov }: Punto & { w?: number; h?: number; ripiani?: number; colore?: string; seme?: number }) => {
  const g = gruppo(dove, "libreria", dov), m = legno(colore), r = rng(seme), d = 0.3, a = (h - 0.1) / ripiani, colori = ["#8e332c", "#2f5f6e", "#c49a4a", "#3f5a3a", "#5a3f6a", "#a8623a", "#d8c9a4"];
  blocco(g, w, h, 0.03, m, 0, 0, -d / 2, 0.005);
  for (const s of [-1, 1]) blocco(g, 0.05, h, d, m, s * (w / 2 - 0.025), 0, 0, 0.01);
  modanatura(g, w + 0.06, CORNICIONE.map(([x, y]) => [x * 0.5 + d / 2, y * 0.4]), m, { y: h });
  for (let i = 0; i <= ripiani; i++) {
    blocco(g, w - 0.08, 0.03, d - 0.02, m, 0, 0.04 + a * i, 0, 0.008);
    if (i < ripiani) for (let x = -w / 2 + 0.07; x < w / 2 - 0.1;) {
      const l = 0.028 + r() * 0.035, alto = a * (0.58 + r() * 0.28);
      if (r() < 0.07) { x += 0.08; continue; }
      const b = blocco(g, l, alto, d * 0.7, materiale(colori[Math.floor(r() * colori.length)], { roughness: 0.7 }), x + l / 2, 0.07 + a * i, 0.02, 0.006);
      if (r() < 0.55) blocco(b, l + 0.002, 0.012, d * 0.7 + 0.002, oro(), 0, alto * 0.22, 0, 0.002);
      x += l + 0.003;
    }
  }
  return g;
};
export const lampada = (dove: Dove, { paralume = "#f3dfae", accesa = 1.6, ...dov }: Punto & { paralume?: string; accesa?: number }) => {
  const g = gruppo(dove, "lampada", dov);
  tornito(g, [[0.09, 0], [0.09, 0.015], [0.03, 0.04], [0.025, 0.08], [0.06, 0.15], [0.05, 0.22], [0.015, 0.28], [0.015, 0.34]], oro());
  const p = metti(g, new THREE.CylinderGeometry(0.09, 0.16, 0.2, 28, 1, true), new THREE.MeshStandardMaterial({ color: paralume, emissive: paralume, emissiveIntensity: accesa * 0.5, side: THREE.DoubleSide, roughness: 0.9 }), 0, 0.42, 0); p.castShadow = false;
  if (accesa) { const l = new THREE.PointLight("#ffcf8a", accesa, 4, 1.6); l.position.set(0, 0.45, 0.05); g.add(l); }
  return g;
};
export const vaso = (dove: Dove, { h = 0.36, m = marmo("#3f7a9a"), ...dov }: Punto & { h?: number; m?: Mat }) =>
  tornito(gruppo(dove, "vaso", dov), [[0.16, 0], [0.2, 0.03], [0.17, 0.08], [0.36, 0.42], [0.34, 0.62], [0.16, 0.82], [0.15, 0.9], [0.23, 1], [0.19, 0.99], [0.12, 0.85]].map(([r, y]) => [r * h, y * h]), m);
/** Cordone da museo tra paletti d'oro. */
export const cordone = (dove: Dove, { xs = [-1, 0, 1], z = -1.3, colore = "#a3202c" }: { xs?: number[]; z?: number; colore?: string } = {}) => {
  const g = gruppo(dove, "cordone", { z }), velluto = materiale(colore, { roughness: 0.9 });
  xs.forEach((x, i) => {
    tornito(g, [[0.15, 0], [0.15, 0.02], [0.05, 0.05], [0.022, 0.1], [0.02, 0.4], [0.022, 0.74], [0.04, 0.78], [0.026, 0.81], [0.05, 0.87], [0.04, 0.92], [0.001, 0.94]], oro(), x);
    if (!i) return;
    const a = xs[i - 1], v = (px: number, y: number) => new THREE.Vector3(px, y, 0);
    metti(g, new THREE.TubeGeometry(new THREE.CatmullRomCurve3([v(a, 0.76), v(a + (x - a) * 0.25, 0.58), v((a + x) / 2, 0.52), v(a + (x - a) * 0.75, 0.58), v(x, 0.76)]), 32, 0.026, 12), velluto);
  });
  return g;
};

// ---------------- esterni
const TEGOLE = () => disegnata("tegole", () => punti(128, (x, y) => 0.45 + 0.5 * Math.abs(Math.sin((x / 128) * Math.PI * 8)) * (0.6 + 0.4 * ((y % 32) / 32))));
/** Casa a più piani con finestre, persiane, portone e tetto di tegole. */
export const casa = (dove: Dove, { w = 1.6, h = 2.4, d = 1.2, piani = 3, colore = "#e2b97c", tetto = "#b0563a", persiane = "#4f6b4a", portone = true, ...dov }: Punto & { w?: number; h?: number; d?: number; piani?: number; colore?: string; tetto?: string; persiane?: string; portone?: boolean }) => {
  const g = gruppo(dove, "casa", dov), k = h / piani, n = Math.max(1, Math.round(w / 0.6)), scuro = materiale("#2c3a4a", { roughness: 0.2, metalness: 0.3 }), bianco = materiale("#efe6d2"), legnoP = materiale(persiane);
  blocco(g, w, h, d, intonaco(colore, [1, 1]), 0, 0, 0, 0.01); blocco(g, w + 0.05, 0.05, d + 0.05, bianco, 0, h - 0.05, 0, 0.01);
  for (let p = 0; p < piani; p++) for (let i = 0; i < n; i++) {
    const x = -w / 2 + (w * (i + 0.5)) / n, y = k * p + k * 0.28, a = k * 0.5, l = Math.min(0.24, (w / n) * 0.4), z = d / 2;
    if (portone && !p && i === Math.floor(n / 2)) { blocco(g, l * 1.5, k * 0.72, 0.03, legno("#5a3826"), x, 0, z + 0.005, 0.01); continue; }
    blocco(g, l + 0.05, a + 0.05, 0.02, bianco, x, y - 0.025, z, 0.005); blocco(g, l, a, 0.025, scuro, x, y, z + 0.003, 0.003); blocco(g, 0.015, a, 0.03, bianco, x, y, z + 0.004, 0.002);
    blocco(g, l + 0.1, 0.03, 0.06, bianco, x, y - 0.04, z + 0.02, 0.005);
    for (const s of [-1, 1]) blocco(g, l * 0.52, a, 0.025, legnoP, x + s * l * 0.8, y, z + 0.015, 0.004);
  }
  const s = new THREE.Shape([[-d / 2 - 0.12, 0], [d / 2 + 0.12, 0], [0, d * 0.42]].map(([a, b]) => new THREE.Vector2(a, b))), t = new THREE.ExtrudeGeometry(s, { depth: w + 0.16, bevelEnabled: false });
  t.rotateY(Math.PI / 2); t.translate(-w / 2 - 0.08, 0, 0); metti(g, t, new THREE.MeshStandardMaterial({ color: tetto, map: ripeti(TEGOLE(), [2, 2]), bumpMap: ripeti(TEGOLE(), [2, 2]), bumpScale: 2, roughness: 0.9 }), 0, h, 0);
  return g;
};
/** Cupola a costoloni su tamburo, con lanterna. r è il raggio. */
export const cupola = (dove: Dove, { r = 1, colore = "#b4573a", pietra = "#efe3c8", ...dov }: Punto & { r?: number; colore?: string; pietra?: string }) => {
  const g = gruppo(dove, "cupola", dov), m = materiale(pietra), alto = 1.22 * r, arco = (t: number): [number, number] => [r * Math.cos(t) ** 0.8, alto * Math.sin(t)];
  const prof = Array.from({ length: 20 }, (_, i) => new THREE.Vector2(...arco((i / 19) * 1.42)));
  metti(g, new THREE.CylinderGeometry(r * 1.05, r * 1.08, 0.55 * r, 8).rotateY(Math.PI / 8), m, 0, 0.275 * r); metti(g, new THREE.CylinderGeometry(r * 1.14, r * 1.1, 0.08 * r, 8).rotateY(Math.PI / 8), m, 0, 0.56 * r);
  metti(g, toCreasedNormals(new THREE.LatheGeometry(prof, 8).rotateY(Math.PI / 8), 0.5), new THREE.MeshStandardMaterial({ color: colore, map: ripeti(TEGOLE(), [6, 5]), roughness: 0.9 }), 0, 0.6 * r);
  for (let i = 0; i < 8; i++) {
    const a = (i / 8) * Math.PI * 2 + Math.PI / 8, q = (i / 8) * Math.PI * 2;
    metti(g, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(prof.map((p) => new THREE.Vector3(Math.sin(a) * p.x * 1.01, p.y, Math.cos(a) * p.x * 1.01))), 24, 0.035 * r, 8), m, 0, 0.6 * r);
    const o = metti(g, new THREE.CylinderGeometry(0.13 * r, 0.13 * r, 0.04 * r, 24).rotateX(Math.PI / 2), "#3a4656", Math.sin(q) * r * 0.99, 0.3 * r, Math.cos(q) * r * 0.99); o.rotation.y = q; metti(o, new THREE.TorusGeometry(0.14 * r, 0.025 * r, 8, 24), m);
  }
  const su = 0.6 * r + arco(1.42)[1];
  metti(g, new THREE.CylinderGeometry(0.13 * r, 0.15 * r, 0.3 * r, 8), m, 0, su + 0.12 * r); metti(g, new THREE.ConeGeometry(0.17 * r, 0.26 * r, 8), m, 0, su + 0.4 * r); metti(g, new THREE.SphereGeometry(0.045 * r, 12, 10), oro(), 0, su + 0.56 * r);
  return g;
};
export const cipresso = (dove: Dove, { h = 1.6, ...dov }: Punto & { h?: number }) => {
  const g = gruppo(dove, "cipresso", dov);
  metti(g, new THREE.CylinderGeometry(0.03 * h, 0.04 * h, 0.12 * h, 8), "#5a4030", 0, 0.06 * h);
  const c = new THREE.SphereGeometry(1, 24, 32), p = c.attributes.position;
  for (let i = 0; i < p.count; i++) { const k = 0.85 + 0.3 * fbm(p.getX(i) * 5 + 9, p.getY(i) * 9 + p.getZ(i) * 5, 3, 3); p.setXYZ(i, p.getX(i) * k, p.getY(i), p.getZ(i) * k); }
  c.computeVertexNormals(); metti(g, c, materiale("#3f5f3a", { roughness: 1 }), 0, 0.54 * h).scale.set(0.11 * h, 0.46 * h, 0.11 * h);
  return g;
};
