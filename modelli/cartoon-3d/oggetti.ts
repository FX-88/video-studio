// Oggetti e materiali pronti per le scene "cartoon-3d", da usare al posto di sfere e scatole scritte ogni volta. render.py lo copia in remotion/src/oggetti.ts.
// Misure in metri. y è sempre il punto più basso, tranne dove è scritto "centro". Ogni funzione restituisce il gruppo, da spostare, ruotare o animare.
import * as THREE from "three";
import { mergeGeometries, toCreasedNormals } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { blocco, materiale, metti } from "./diorama";
import { fbm, rng, woodTex } from "./kit3d/tex";
import { sassi } from "./citta";
export * from "./effetti"; // fumo, fuoco, pioggia
export * from "./citta"; // palazzi, strade, treni, costruzioni, dettagli del terreno
export * from "./animali";
export * from "./officina"; // materiali industriali, nastro, scope, attrezzi, fabbrica
export * from "./epoche"; // oggetti dalla preistoria a oggi, terrazza
export { costume, type Vestito } from "./costumi"; // armature, tuniche, divise
export { cade, tiro } from "./peso"; // oggetti con la gravità
export * from "./cose"; // tecnologia, scienza, storia, veicoli, oggetti di ogni giorno

type Dove = THREE.Object3D;
type Mat = THREE.Material | string;
type Punto = { x?: number; y?: number; z?: number };
export const gruppo = (dove: Dove, nome: string, { x = 0, y = 0, z = 0 }: Punto) => {
  const g = new THREE.Group(); g.name = nome; g.position.set(x, y, z); dove.add(g); return g;
};

// ---------------- materiali
const pronte = new Map<string, THREE.Texture>();
/** Una texture disegnata una volta sola. Il colore va in sRGB, il rilievo no. */
export const disegnata = (chiave: string, crea: () => HTMLCanvasElement, colore = true) => {
  let t = pronte.get(chiave);
  if (!t) {
    t = new THREE.CanvasTexture(crea()); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8;
    if (colore) t.colorSpace = THREE.SRGBColorSpace;
    pronte.set(chiave, t);
  }
  return t;
};
export const punti = (px: number, valore: (x: number, y: number) => number) => {
  const c = document.createElement("canvas"); c.width = c.height = px;
  const g = c.getContext("2d")!, d = g.createImageData(px, px);
  for (let y = 0; y < px; y++) for (let x = 0; x < px; x++) d.data.set([...Array(3).fill(Math.max(0, Math.min(255, valore(x, y) * 255))), 255], (y * px + x) * 4);
  g.putImageData(d, 0, 0);
  return c;
};
/** Grana in scala di grigi che si ripete senza giunture; sx e sy la allungano. */
export const grana = (nome: string, sx: number, sy: number, base = 0.5, ampiezza = 1) => (colore: boolean) =>
  disegnata(nome + colore, () => punti(256, (x, y) => {
    const n = (u: number, v: number) => fbm(u * sx, v * sy, 4, 7), a = x / 256, b = y / 256;
    const v = (n(x, y) * (1 - a) + n(x - 256, y) * a) * (1 - b) + (n(x, y - 256) * (1 - a) + n(x - 256, y - 256) * a) * b;
    return base + (v - 0.5) * ampiezza;
  }), colore);
export const ripeti = (t: THREE.Texture, [u, v]: [number, number]) => { const c = t.clone(); c.repeat.set(u, v); c.needsUpdate = true; return c; };
export const VENE = grana("vene", 0.012, 0.16, 0.82, 0.75), GREZZO = grana("grezzo", 0.05, 0.05, 0.9, 0.35), NUBI = grana("nubi", 0.02, 0.02, 0.88, 0.55);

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
  g.userData.vano = v; // Diorama ci fa entrare il sole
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
export const TEGOLE = () => disegnata("tegole", () => punti(128, (x, y) => 0.45 + 0.5 * Math.abs(Math.sin((x / 128) * Math.PI * 8)) * (0.6 + 0.4 * ((y % 32) / 32))));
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

// ---------------- mare e costa
// Ciò che si muove ha userData.muovi: in ogni scena basta anima={(f, mondo) => O.muovi(mondo, f)}.
export const muovi = (mondo: Dove, f: number) => mondo.traverse((o) => (o.userData.muovi as ((f: number) => void) | undefined)?.(f));
export const liscio = (a: number, b: number, v: number) => { const t = Math.max(0, Math.min(1, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
/** Altezza dell'onda in un punto, da -a ad a circa. */
export const onda = (x: number, z: number, f: number, a: number) =>
  a * (0.55 * Math.sin(x * 0.9 + z * 0.35 + f * 0.07) + 0.35 * Math.sin(z * 1.5 - x * 0.5 - f * 0.09) + 0.16 * Math.sin((x + z) * 2.9 + f * 0.15) + 0.1 * Math.sin((x - z * 1.3) * 4.7 - f * 0.19));
/** Acqua dipinta: chiazze di due blu e una rete di schiuma spezzata. Si ripete senza giunture. */
const acqua = (scuro: string, chiaro: string, schiuma: number) => disegnata(`acqua${scuro}${chiaro}${schiuma}`, () => {
  const px = 512, n = 7, r = rng(11), semi = Array.from({ length: n * n }, () => [r(), r()]), a = new THREE.Color(scuro), b = new THREE.Color(chiaro);
  const c = document.createElement("canvas"); c.width = c.height = px;
  const g = c.getContext("2d")!, d = g.createImageData(px, px), giro = (u: number, v: number, s: number, k: number) => { // rumore che si richiude sui bordi
    const q = (x: number, y: number) => fbm(x * s, y * s, 4, k), i = u / px, j = v / px;
    return (q(u, v) * (1 - i) + q(u - px, v) * i) * (1 - j) + (q(u, v - px) * (1 - i) + q(u - px, v - px) * i) * j;
  };
  for (let y = 0; y < px; y++) for (let x = 0; x < px; x++) {
    const u = (x / px) * n + (giro(x, y, 0.02, 3) - 0.5) * 1.3, v = (y / px) * n + (giro(x, y, 0.02, 8) - 0.5) * 1.3; let f1 = 9, f2 = 9;
    for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) {
      const p = Math.floor(u) + i, q = Math.floor(v) + j, s = semi[(((q % n) + n) % n) * n + (((p % n) + n) % n)], l = Math.hypot(p + s[0] - u, q + s[1] - v);
      if (l < f1) { f2 = f1; f1 = l; } else if (l < f2) f2 = l;
    }
    const nube = giro(x, y, 0.012, 5), orlo = giro(x, y, 0.09, 13), filo = (1 - liscio(0.0, 0.1 + 0.3 * orlo, f2 - f1)) ** 1.5 * liscio(0.4, 0.75, giro(x, y, 0.02, 21) * 0.6 + orlo * 0.5) * 0.7 * schiuma, k = liscio(0.3, 0.7, nube);
    d.data.set([a.r + (b.r - a.r) * k, a.g + (b.g - a.g) * k, a.b + (b.b - a.b) * k].map((w) => { const s = w ** (1 / 2.2); return (s + (0.97 - s) * filo) * 255; }).concat(255), (y * px + x) * 4);
  }
  g.putImageData(d, 0, 0);
  return c;
});
type Scafo = (f: number) => { x: number; y: number; z: number; giro: number; lungo: number; largo: number };
/** Mare fino all'orizzonte, con onde, creste chiare e schiuma. onde: altezza in metri (0.05 calmo, 0.15 mosso, 0.4 tempesta). y è il livello dell'acqua. */
export const mare = (dove: Dove, { onde = 0.12, scuro = "#145a8c", chiaro = "#2f93b8", schiuma = 0.8, ...dov }: Punto & { onde?: number; scuro?: string; chiaro?: string; schiuma?: number } = {}) => {
  const n = 170, g = new THREE.PlaneGeometry(1, 1, n, n), p = g.attributes.position as THREE.BufferAttribute, uv = g.attributes.uv as THREE.BufferAttribute;
  const lontano = (t: number) => Math.sign(t) * (Math.abs(t) * 9 + 111 * Math.abs(t) ** 3.2); // fitto vicino alla scena, rado all'orizzonte
  for (let i = 0; i < p.count; i++) { const x = lontano(p.getX(i) * 2), z = lontano(-p.getY(i) * 2); p.setXYZ(i, x, 0, z); uv.setXY(i, x / 3.6, -z / 3.6); }
  const tinte = new THREE.BufferAttribute(new Float32Array(p.count * 3), 3); g.setAttribute("color", tinte);
  const mappa = ripeti(acqua(scuro, chiaro, schiuma), [1, 1]), rilievo = ripeti(NUBI(false), [1.6, 1.6]);
  const o = metti(dove, g, new THREE.MeshStandardMaterial({ map: mappa, bumpMap: rilievo, bumpScale: 2.5, vertexColors: true, roughness: 0.3, metalness: 0.05 }), dov.x ?? 0, dov.y ?? 0, dov.z ?? 0);
  o.name = "mare"; o.castShadow = false; o.frustumCulled = false;
  const X0 = o.position.x, Z0 = o.position.z;
  const scafi: Scafo[] = [];
  o.userData = { onde, scafi, muovi: (f: number) => {
    const sotto = scafi.map((s) => s(f));
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i) + X0, z = p.getZ(i) + Z0, h = onda(x, z, f, onde) * (1 - 0.9 * liscio(18, 60, Math.hypot(x, z))), cresta = liscio(0.35, 0.95, h / onde) * (0.6 + 0.8 * Math.abs(Math.sin(x * 2.3 + z * 3.1))), t = 0.8 + 0.22 * (h / onde) + cresta * 0.75;
      let y = h;
      for (const s of sotto) { const c = Math.cos(s.giro), q = Math.sin(s.giro), u = ((x - s.x) * c - (z - s.z) * q) / s.lungo, w = ((x - s.x) * q + (z - s.z) * c) / s.largo; if (u * u + w * w < 1) y = Math.min(y, s.y - 0.12); }
      p.setY(i, y); tinte.setXYZ(i, t * (1 + cresta * 0.7), t, t);
    }
    p.needsUpdate = tinte.needsUpdate = true; g.computeVertexNormals(); mappa.offset.set(f * 0.0007, f * 0.0004); rilievo.offset.set(-f * 0.001, f * 0.0013);
  } };
  o.userData.muovi(0);
  return o;
};
/** Fa galleggiare un oggetto dove si trova: sale, scende e si inclina con le onde. vx, vz: deriva in metri al secondo. sotto: quanto è immerso. */
export const galleggia = <T extends Dove>(o: T, sulMare: Dove, { sotto = 0.05, vx = 0, vz = 0 } = {}): T => {
  const { x, z } = o.position, giro = o.rotation.y, a = sulMare.userData.onde as number, scafo = o.userData.scafo as [number, number] | undefined, l = scafo ? scafo[0] * 0.7 : 0.35;
  const posto = (f: number) => { const px = x + (vx * f) / 30, pz = z + (vz * f) / 30; return { px, pz, h: (i: number, j: number) => onda(px + i, pz + j, f, a) }; };
  const alto = (f: number) => { const { h } = posto(f); return scafo ? (h(0, 0) * 2 + h(l, 0) + h(-l, 0)) / 4 + a * 0.25 : h(0, 0); }; // una barca non segue ogni increspatura
  o.userData.muovi = (f: number) => {
    const { px, pz, h } = posto(f);
    o.position.set(px, sulMare.position.y + alto(f) - sotto, pz); o.rotation.set((h(0, l) - h(0, -l)) / -l / 2, giro, (h(l, 0) - h(-l, 0)) / l / 2, "YXZ");
  };
  if (scafo) (sulMare.userData.scafi as Scafo[]).push((f) => { const { px, pz } = posto(f); return { x: px, z: pz, y: alto(f) - sotto, giro, lungo: scafo[0], largo: scafo[1] }; });
  o.userData.muovi(0); sulMare.userData.muovi(0);
  return o;
};
/** Spiaggia con il suo mare: sabbia increspata, bagnasciuga, risacca, sassi e conchiglie. I personaggi stanno a y 0, davanti alla riva (z). */
export const spiaggia = (dove: Dove, { riva = -1.8, colore = "#e3c389", onde = 0.05, sassi = 60, seme = 1, ...acque }: { riva?: number; colore?: string; onde?: number; sassi?: number; seme?: number; scuro?: string; chiaro?: string; schiuma?: number } = {}) => {
  const g = gruppo(dove, "spiaggia", {}), r = rng(seme * 13 + 5), livello = -0.14, frastaglio = (x: number) => 0.35 * Math.sin(x * 0.55) + 0.18 * Math.sin(x * 1.7 + 1);
  const alto = (x: number, z: number) => { const d = z - riva - frastaglio(x); return d < 0 ? livello + d * 0.16 : livello - livello * liscio(0, 1.6, d) + 0.02 * Math.sin(x * 0.8 + z * 1.3) * liscio(1.5, 3, d); };
  const p = new THREE.PlaneGeometry(60, 30, 240, 160), q = p.attributes.position as THREE.BufferAttribute, uv = p.attributes.uv as THREE.BufferAttribute, tinte: number[] = [];
  for (let i = 0; i < q.count; i++) {
    const x = q.getX(i), z = riva + 12 - q.getY(i), b = 0.62 + 0.38 * liscio(0.15, 1.1, z - riva - frastaglio(x)); q.setXYZ(i, x, alto(x, z), z); uv.setXY(i, x / 3, -z / 3); tinte.push(b, b * 0.98, b * 0.95);
  }
  p.setAttribute("color", new THREE.Float32BufferAttribute(tinte, 3)); p.computeVertexNormals();
  const dune = disegnata("dune", () => punti(256, (x, y) => 0.5 + 0.3 * Math.sin(((y + 9 * Math.sin((x / 256) * Math.PI * 4)) / 256) * Math.PI * 2 * 9) * (0.55 + 0.45 * Math.sin((x / 256) * Math.PI * 6))), false);
  metti(g, p, new THREE.MeshStandardMaterial({ color: colore, map: ripeti(GREZZO(true), [2, 2]), bumpMap: ripeti(dune, [1, 1]), bumpScale: 3, vertexColors: true, roughness: 0.95 })).castShadow = false;
  mare(g, { y: livello - 0.01, onde, ...acque });
  const pizzo = disegnata("pizzo", () => punti(256, (x, y) => { const q = (u: number) => fbm(u * 0.05, y * 0.06, 4, 5), n = q(x) * (1 - x / 256) + (q(x - 256) * x) / 256, dietro = 1 - y / 256; return liscio(0, 0.12, n + 0.32 - dietro * 0.62); }), false);
  const N = 300, risacca = (z0: number, largo: number, opaca: number, fase: number) => {
    const s = new THREE.PlaneGeometry(1, 1, N, 1), v = s.attributes.position as THREE.BufferAttribute, o = metti(g, s, new THREE.MeshStandardMaterial({ color: "#ffffff", transparent: true, opacity: opaca, alphaMap: ripeti(pizzo, [26, 1]), roughness: 0.6, depthWrite: false, side: THREE.DoubleSide }));
    o.castShadow = false; o.frustumCulled = false; o.name = "risacca";
    o.userData.muovi = (f: number) => {
      for (let i = 0; i <= N; i++) {
        const x = (i / N) * 60 - 30, corre = 0.28 * Math.sin(f * 0.045 + x * 0.12 + fase), bordo = riva + frastaglio(x) + z0 + corre + 0.09 * Math.sin(x * 3.7 + fase) + 0.05 * Math.sin(x * 8.3 + f * 0.04), dietro = bordo - largo * (0.55 + 0.45 * Math.abs(Math.sin(x * 2.1 + fase + f * 0.02)));
        v.setXYZ(i, x, Math.max(alto(x, bordo), livello) + 0.02, bordo); v.setXYZ(i + N + 1, x, Math.max(alto(x, dietro), livello) + 0.05, dietro);
      }
      v.needsUpdate = true; s.computeVertexNormals();
    };
    o.userData.muovi(0);
  };
  risacca(0.15, 0.3, 0.92, 0); risacca(-0.75, 0.22, 0.7, 2); risacca(-1.7, 0.16, 0.5, 4);
  const grigi = ["#8d8a86", "#b7ab98", "#6f6d70", "#d9cfbc"], guscio = ["#f6e3d2", "#efb8a0", "#ffffff"];
  for (let i = 0; i < sassi; i++) {
    const x = (r() - 0.5) * 12, z = riva + 0.8 + r() * 6.5, k = 0.02 + r() * 0.05;
    if (i % 5) { const s = metti(g, new THREE.SphereGeometry(k, 12, 8), materiale(grigi[i % 4]), x, alto(x, z) + k * 0.2, z); s.scale.set(1.3, 0.6, 1); s.rotation.y = r() * 6; continue; }
    const c = gruppo(g, "conchiglia", { x, y: alto(x, z) + 0.005, z }), m = materiale(guscio[i % 3], { roughness: 0.5, side: THREE.DoubleSide }); c.rotation.set(0.25, r() * 6, 0); c.scale.setScalar(0.7 + r() * 0.7);
    for (let j = -3; j <= 3; j++) { const d = metti(c, new THREE.SphereGeometry(0.035, 10, 6), m, Math.sin(j * 0.33) * 0.032, 0.008, -Math.cos(j * 0.33) * 0.032); d.scale.set(0.3, 0.35, 1); d.rotation.y = -j * 0.33; }
  }
  return g;
};
/** Gruppo di scogli irregolari. In acqua lascia schiuma: true e y uguale al livello del mare. */
export const scogli = (dove: Dove, { n = 5, scala = 1, colore = "#6d6a6c", schiuma = true, seme = 1, ...dov }: Punto & { n?: number; scala?: number; colore?: string; schiuma?: boolean; seme?: number } = {}) => {
  const g = gruppo(dove, "scogli", dov), r = rng(seme * 23 + 1), m = new THREE.MeshStandardMaterial({ color: "#ffffff", vertexColors: true, bumpMap: ripeti(GREZZO(false), [2, 2]), bumpScale: 4, roughness: 0.95 }); g.scale.setScalar(scala);
  const secco = new THREE.Color(colore), alga = new THREE.Color("#33402f"), sale = new THREE.Color("#a7a29b"), t = new THREE.Color(), bianca = new THREE.MeshBasicMaterial({ color: "#eef7fa", transparent: true, opacity: 0.75, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -8, polygonOffsetUnits: -400 });
  for (let i = 0; i < n; i++) {
    const k = (i ? 0.25 + r() * 0.4 : 0.8), a = r() * 6.28, l = i ? 0.75 + r() * 0.6 : 0, x = Math.cos(a) * l, z = Math.sin(a) * l * 0.7, s = new THREE.SphereGeometry(1, 40, 30), p = s.attributes.position, c: number[] = [], q = i * 7.3 + seme * 3;
    for (let j = 0; j < p.count; j++) {
      const X = p.getX(j), Y = p.getY(j), Z = p.getZ(j), v = 0.62 + 0.75 * fbm(X * 1.4 + q + 5, Y * 1.6 + Z * 1.3 + q + 5, 4, 3), piano = Math.round(v * 9) / 9 * 0.6 + v * 0.4; // strati: la pietra si spacca a gradini
      p.setXYZ(j, X * piano, Y * piano * 0.95, Z * piano);
      const y = Y * piano; t.copy(secco).lerp(sale, liscio(0.35, 0.9, y) * 0.55).lerp(alga, 1 - liscio(-0.05, 0.22, y)).multiplyScalar(0.8 + 0.4 * fbm(X * 6 + q, Z * 6 + Y * 5, 2, 9)); c.push(t.r, t.g, t.b);
    }
    s.setAttribute("color", new THREE.Float32BufferAttribute(c, 3)); s.computeVertexNormals();
    const o = metti(g, s, m, x, k * 0.12, z); o.scale.set(k * (0.9 + r() * 0.4), k * (0.8 + r() * 0.5), k); o.rotation.y = r() * 6;
    if (!schiuma) continue;
    const forma = new THREE.Shape(), buco = new THREE.Path(), N = 40, raggio = (j: number, e: number) => k * (e + 0.1 * Math.sin(j * 1.9 + q) + 0.07 * Math.sin(j * 4.1));
    for (let j = 0; j <= N; j++) { const b = (j / N) * 6.2832; for (const [f, e] of [[forma, 1.12], [buco, 0.75]] as const) { const e1 = raggio(j % N, e); f[j ? "lineTo" : "moveTo"](Math.cos(b) * e1, Math.sin(b) * e1); } }
    forma.holes = [buco]; const anello = metti(g, new THREE.ShapeGeometry(forma).rotateX(-Math.PI / 2), bianca, x, 0.05, z); anello.castShadow = false;
    anello.userData.muovi = (f: number) => { const e = 1 + 0.07 * Math.sin(f * 0.08 + q); anello.scale.set(e, 1, e); };
  }
  return g;
};
/** Molo di assi: il piano è a y (0: ci camminano i personaggi) e va da z verso il fondo. L'acqua sta sotto, ad esempio mare(m, { y: -0.7 }). */
export const molo = (dove: Dove, { w = 2.4, lungo = 9, colore = "#9a7350", corda = true, ...dov }: Punto & { w?: number; lungo?: number; colore?: string; corda?: boolean } = {}) => {
  const g = gruppo(dove, "molo", dov), r = rng(3), toni = [0.7, 0.95, 1.15, 0.82].map((k) => legno("#" + new THREE.Color(colore).multiplyScalar(k).getHexString(), [1, 1])), scuro = legno("#5d432e", [1, 2]), fune = materiale("#d9c08a", { roughness: 1 });
  for (let z = 0.1, i = 0; z < lungo; z += 0.22, i++) { const a = blocco(g, w + (r() - 0.5) * 0.12, 0.06, 0.2, toni[i % 4], (r() - 0.5) * 0.03, -0.06, -z, 0.015); a.rotation.y = (r() - 0.5) * 0.02; for (const s of [-1, 1]) metti(g, new THREE.SphereGeometry(0.012, 8, 6), "#3b3a3c", s * (w / 2 - 0.15), 0.002, -z); }
  for (const s of [-1, 1]) {
    blocco(g, 0.12, 0.16, lungo, scuro, s * (w / 2 - 0.2), -0.23, -lungo / 2, 0.02);
    const pali: number[] = []; for (let z = 0.25; z < lungo; z += 1.9) pali.push(z);
    pali.forEach((z, i) => {
      const x = s * (w / 2 + 0.06), alto = 0.55 + r() * 0.08; metti(g, new THREE.CylinderGeometry(0.085, 0.1, alto + 2.2, 16), scuro, x, (alto - 2.2) / 2, -z); metti(g, new THREE.CylinderGeometry(0.095, 0.095, 0.03, 16), toni[2], x, alto, -z);
      if (!corda) return;
      metti(g, new THREE.TorusGeometry(0.1, 0.022, 8, 20).rotateX(Math.PI / 2), fune, x, alto - 0.14, -z);
      if (i) { const v = (k: number, y: number) => new THREE.Vector3(x, alto - 0.14 - y, -(pali[i - 1] + (z - pali[i - 1]) * k)); metti(g, new THREE.TubeGeometry(new THREE.CatmullRomCurve3([v(0, 0), v(0.25, 0.17), v(0.5, 0.23), v(0.75, 0.17), v(1, 0)]), 24, 0.02, 8), fune); }
    });
  }
  return g;
};
/** Venature lungo l'asse v: aste, remi e assi messe per il lungo. */
export const perLungo = (m: THREE.MeshStandardMaterial) => { for (const t of [m.map!, m.bumpMap!]) { t.rotation = Math.PI / 2; t.center.set(0.5, 0.5); } return m; };
const TELI = () => disegnata("teli", () => punti(256, (x, y) => (y % 51 < 2 ? 0.72 : 0.95) + 0.04 * Math.sin(x * 1.9) * Math.sin(y * 1.7)));
/** Barca di legno, prua verso x+, galleggiamento a y. vela: colore della vela, altrimenti ha i remi. Per muoverla: galleggia(barca(...), mare). */
export const barca = (dove: Dove, { lungo = 2.8, colore = "#c0453a", vela, ...dov }: Punto & { lungo?: number; colore?: string; vela?: string } = {}) => {
  const g = gruppo(dove, "barca", dov), k = lungo / 2.8, A = 48, B = 12; g.scale.setScalar(k); g.userData.scafo = [1.36 * k, 0.5 * k];
  const largo = (u: number) => 0.52 * Math.max(0, 1 - Math.max(0, u) ** 2.4) * (u < 0 ? 1 - 0.32 * u * u : 1), bordo = (u: number) => 0.34 + 0.2 * Math.max(0, u) ** 2 + 0.05 * u * u, chiglia = (u: number) => -0.2 + 0.3 * Math.max(0, u) ** 4;
  const punto = (u: number, v: number, e: number): [number, number, number] => { const s = Math.abs(v); return [u * 1.4 * (e < 1 ? 0.97 : 1) + 0.12 * Math.max(0, u) * s, chiglia(u) + (bordo(u) - chiglia(u)) * s ** 1.7 + (1 - e) * 0.5, Math.sign(v) * largo(u) * Math.min(1, s * 1.9) ** 0.75 * (0.82 + 0.18 * s) * e]; };
  const guscio = (e: number, m: THREE.Material) => {
    const p = new THREE.PlaneGeometry(1, 1, A, B * 2), q = p.attributes.position; for (let i = 0; i < q.count; i++) q.setXYZ(i, ...punto(q.getX(i) * 2, q.getY(i) * 2, e));
    p.computeVertexNormals(); m.side = THREE.DoubleSide; return metti(g, p, m);
  };
  const interno = legno("#a9794c", [4, 2]), chiaro = perLungo(legno("#d9b27c", [1, 0.35]));
  guscio(1, new THREE.MeshStandardMaterial({ color: colore, roughness: 0.55, map: ripeti(disegnata("fasciame", () => punti(256, (_, y) => ((y % 32) < 3 ? 0.6 : 0.95 + 0.05 * Math.sin(y)))), [1, 1]) })); guscio(0.9, interno);
  for (const s of [-1, 1]) metti(g, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(Array.from({ length: 24 }, (_, i) => new THREE.Vector3(...punto((i / 23) * 2 - 1, s, 1)))), 60, 0.032, 10), chiaro);
  const fondo = new THREE.Shape(Array.from({ length: 40 }, (_, i) => { const u = i < 20 ? -1 + (i / 19) * 1.93 : 0.93 - ((i - 20) / 19) * 1.93; return new THREE.Vector2(u * 1.4, (i < 20 ? 1 : -1) * largo(u) * 0.93); }));
  metti(g, new THREE.ShapeGeometry(fondo).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ map: ripeti(VENE(true), [0.6, 0.6]), color: "#8f6238", roughness: 0.8 }), 0, 0.14, 0);
  blocco(g, 0.05, 0.44, largo(-1) * 2, chiaro, -1.39, -0.1, 0, 0.02);
  for (const x of [-0.85, -0.1, 0.6]) blocco(g, 0.24, 0.045, largo(x / 1.4) * 1.8, chiaro, x, 0.2, 0, 0.015);
  if (vela) {
    metti(g, new THREE.CylinderGeometry(0.03, 0.045, 2.7, 14), chiaro, 0.25, 1.4, 0); const boma = metti(g, new THREE.CylinderGeometry(0.022, 0.022, 1.5, 10), chiaro, -0.48, 0.62, 0); boma.rotation.z = Math.PI / 2;
    const triangolo = (x0: number, x1: number, y0: number, y1: number, tinta: string) => {
      const p = new THREE.PlaneGeometry(1, 1, 20, 24), q = p.attributes.position;
      for (let i = 0; i < q.count; i++) { const a = q.getX(i) + 0.5, b = q.getY(i) + 0.5, l = a * (1 - b); q.setXYZ(i, x0 + (x1 - x0) * l, y0 + (y1 - y0) * b, 0.26 * Math.sin(Math.PI * Math.min(1, l * 1.1)) * (1 - b * 0.7)); }
      p.computeVertexNormals(); metti(g, p, new THREE.MeshStandardMaterial({ color: tinta, side: THREE.DoubleSide, roughness: 0.9, emissive: tinta, emissiveIntensity: 0.12, map: TELI() }));
    };
    triangolo(0.2, -1.2, 0.66, 2.65, vela); triangolo(0.32, 1.35, 0.6, 2.35, "#f4ead2");
  } else for (const s of [-1, 1]) { const o = gruppo(g, "remo", { x: -0.2, y: 0.42, z: s * 0.5 }); o.rotation.set(s * 0.32, s * 0.35, 0); const asta = metti(o, new THREE.CylinderGeometry(0.018, 0.022, 1.5, 10), chiaro, 0, 0, s * 0.35); asta.rotation.x = Math.PI / 2; blocco(o, 0.13, 0.02, 0.4, chiaro, 0, -0.01, s * 1.2, 0.01); }
  return g;
};
/** Gabbiano. In volo batte le ali e gira in tondo intorno a x, y, z (raggio); con vola: false sta posato, y ai piedi. */
export const gabbiano = (dove: Dove, { vola = true, raggio = 1.6, fase = 0, scala = 1, ...dov }: Punto & { vola?: boolean; raggio?: number; fase?: number; scala?: number } = {}) => {
  const g = gruppo(dove, "gabbiano", dov), c = gruppo(g, "corpo", { y: vola ? 0 : 0.17 }), bianco = materiale("#fbfaf6", { roughness: 0.7 }), grigio = materiale("#9aa6b2", { roughness: 0.7, side: THREE.DoubleSide }), nero = materiale("#24262c", { side: THREE.DoubleSide }), giallo = materiale("#f0a726", { roughness: 0.5 }); g.scale.setScalar(scala);
  const uovo = (r: number, x: number, y: number, z: number, m: THREE.Material, sx = 1, sy = 1, sz = 1) => { const o = metti(c, new THREE.SphereGeometry(r, 22, 16), m, x, y, z); o.scale.set(sx, sy, sz); return o; };
  uovo(0.1, 0, 0, 0, bianco, 1.9, 0.85, 0.85); uovo(0.065, 0.19, 0.075, 0, bianco, 1.1); const becco = metti(c, new THREE.ConeGeometry(0.02, 0.09, 12), giallo, 0.29, 0.065, 0); becco.rotation.z = -Math.PI / 2 - 0.12;
  for (const s of [-1, 1]) uovo(0.011, 0.225, 0.095, s * 0.05, nero);
  const coda = metti(c, new THREE.ConeGeometry(0.075, 0.17, 4), bianco, -0.22, 0.01, 0); coda.rotation.z = Math.PI / 2; coda.scale.z = 1; coda.scale.x = 0.25;
  const penna = (l: number, a: number, b: number, m: THREE.Material) => { const f = new THREE.Shape([[a, 0], [b * 0.9, l], [-b * 1.1, l], [-a, 0]].map(([x, y]) => new THREE.Vector2(x, y))); return new THREE.Mesh(new THREE.ExtrudeGeometry(f, { depth: 0.012, bevelEnabled: true, bevelSize: 0.008, bevelThickness: 0.006, bevelSegments: 2 }).rotateX(Math.PI / 2), m); };
  const ali = [-1, 1].map((s) => {
    const spalla = gruppo(c, "ala", { x: 0.02, y: 0.05, z: s * 0.05 }), dentro = penna(0.3, 0.1, 0.085, grigio), polso = gruppo(spalla, "polso", { z: s * 0.3 }), fuori = penna(0.27, 0.085, 0.03, grigio), punta = penna(0.1, 0.034, 0.008, nero);
    punta.position.z = 0.27; punta.position.x = -0.0; for (const o of [dentro, fuori, punta]) o.castShadow = true;
    const dx = new THREE.Group(), dx2 = new THREE.Group(); dx.scale.z = dx2.scale.z = s; dx.add(dentro); dx2.add(fuori, punta); spalla.add(dx); polso.add(dx2);
    return { spalla, polso, s };
  });
  if (!vola) {
    for (const { spalla, polso, s } of ali) { spalla.rotation.set(s * 0.35, -s * 1.4, 0, "YXZ"); spalla.scale.setScalar(0.6); polso.rotation.y = -s * 0.1; }
    for (const s of [-1, 1]) { metti(g, new THREE.CylinderGeometry(0.008, 0.008, 0.12, 8), giallo, 0.01, 0.06, s * 0.035); blocco(g, 0.06, 0.01, 0.045, giallo, 0.025, 0, s * 0.035, 0.004); }
    return g;
  }
  const { x, y, z } = g.position;
  g.userData.muovi = (f: number) => {
    const a = f * 0.03 + fase, b = Math.sin(f * 0.32 + fase * 3) * (0.55 + 0.45 * Math.sin(f * 0.05 + fase)); // ogni tanto plana
    g.position.set(x + Math.cos(a) * raggio, y + 0.12 * Math.sin(f * 0.07 + fase), z - Math.sin(a) * raggio * 0.6); g.rotation.set(-0.25, a + Math.PI / 2, 0, "YXZ");
    for (const { spalla, polso, s } of ali) { spalla.rotation.x = -s * (0.2 + 0.5 * b); polso.rotation.x = s * (0.3 - 0.35 * b); }
  };
  g.userData.muovi(0);
  return g;
};

// ---------------- piante
type V3 = THREE.Vector3;
export const v3 = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
/** Fa ondeggiare le parti lontane dalla base: foglie, fili d'erba, petali. Il tempo lo dà muovi(). */
const alVento = (o: THREE.Mesh, forza: number) => {
  const m = o.material as THREE.MeshStandardMaterial, tempo = { value: 0 };
  m.onBeforeCompile = (s) => {
    s.uniforms.tempo = tempo;
    s.vertexShader = "uniform float tempo;\n" + s.vertexShader.replace("#include <begin_vertex>", `#include <begin_vertex>
      vec3 dove = vec3(instanceMatrix[3]);
      float soffio = sin(tempo * 0.06 + dove.x * 1.4 + dove.z * 0.9) + 0.5 * sin(tempo * 0.17 + dove.x * 5.0 + dove.y * 7.0);
      transformed.xz += vec2(soffio, soffio * 0.5) * ${forza.toFixed(4)} * position.y;`);
  };
  m.customProgramCacheKey = () => "vento" + forza;
  o.userData.muovi = (f: number) => { tempo.value = f; };
  return o;
};
/** Tubo lungo una curva con raggio variabile: tronchi e rami. raggio(t, angolo). */
export const tubo = (curva: THREE.Curve<V3>, raggio: (t: number, a: number) => number, n = 12, lati = 10, giri = 1) => {
  const { normals, binormals } = curva.computeFrenetFrames(n), p: number[] = [], uv: number[] = [], ind: number[] = [], lungo = curva.getLength();
  for (let i = 0; i <= n; i++) {
    const c = curva.getPointAt(i / n);
    for (let j = 0; j <= lati; j++) { const a = (j / lati) * Math.PI * 2, r = raggio(i / n, a % (Math.PI * 2)); p.push(...c.clone().addScaledVector(normals[i], Math.cos(a) * r).addScaledVector(binormals[i], Math.sin(a) * r).toArray()); uv.push((j / lati) * giri, (i / n) * lungo); }
  }
  const w = lati + 1; for (let i = 0; i < n; i++) for (let j = 0; j < lati; j++) { const a = i * w + j; ind.push(a, a + 1, a + w, a + 1, a + w + 1, a + w); }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(p, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(ind); g.computeVertexNormals();
  return g;
};
/** Corteccia con solchi profondi lungo il tronco. */
const SCORZA = (colore: boolean) => disegnata("scorza" + colore, () => punti(256, (x, y) => {
  const n = (u: number, v: number) => fbm(u * 0.06, v * 0.017, 4, 17), a = x / 256, b = y / 256, q = (v: number) => n(x, v) * (1 - a) + n(x - 256, v) * a;
  const v = q(y) * (1 - b) + q(y - 256) * b, solco = liscio(0, 0.09, Math.abs(v - 0.5)) * liscio(0, 0.05, Math.abs(v - 0.62)); return 0.32 + 0.55 * solco + 0.3 * (fbm(x * 0.3, y * 0.12, 3, 4) - 0.5);
}), colore);
export const corteccia = (colore = "#7a604a", rip: [number, number] = [2, 1.2]) => new THREE.MeshStandardMaterial({ color: new THREE.Color(colore).multiplyScalar(1.35), map: ripeti(SCORZA(true), rip), bumpMap: ripeti(SCORZA(false), rip), bumpScale: 6, roughness: 0.95 });
/** Una foglia dipinta con nervature, su sfondo trasparente. Bianca e grigia: il colore lo dà ogni foglia. */
const FOGLIA = () => disegnata("foglia", () => {
  const c = document.createElement("canvas"); c.width = 128; c.height = 256; const g = c.getContext("2d")!, r = rng(2), s = g.createLinearGradient(0, 256, 0, 0); s.addColorStop(0, "#b9b9b9"); s.addColorStop(1, "#ffffff");
  const lato = (k: number) => { for (let i = 0; i <= 26; i++) { const t = i / 26, w = 56 * Math.sin(Math.PI * t ** 0.8) ** 0.85 + (i % 2 ? 3 : 0); g.lineTo(64 + k * w, 236 - t * 230); } };
  g.fillStyle = s; g.beginPath(); g.moveTo(64, 236); lato(1); g.lineTo(64, 4); g.closePath(); g.fill(); g.fillStyle = "rgba(225,225,225,1)"; g.beginPath(); g.moveTo(64, 236); lato(-1); g.lineTo(64, 4); g.closePath(); g.fill();
  g.globalCompositeOperation = "source-atop"; for (let i = 0; i < 500; i++) { g.fillStyle = `rgba(${r() < 0.5 ? "0,0,0" : "255,255,255"},0.05)`; g.fillRect(r() * 128, r() * 256, 3 + r() * 5, 3 + r() * 5); }
  g.strokeStyle = "rgba(255,255,240,0.9)"; g.lineWidth = 4; g.beginPath(); g.moveTo(64, 256); g.lineTo(64, 14); g.stroke(); g.lineWidth = 1.8;
  for (let i = 1; i < 9; i++) for (const k of [-1, 1]) { const y = 232 - i * 23; g.beginPath(); g.moveTo(64, y); g.quadraticCurveTo(64 + k * 28, y - 12, 64 + k * 52, y - 34); g.stroke(); }
  g.globalCompositeOperation = "source-over"; g.fillStyle = "#c9c9a8"; g.fillRect(62, 232, 4, 24);
  return c;
});
/** Foglia piegata lungo la nervatura e arcuata; la base è nell'origine, la punta verso y+. */
const lamina = () => { const p = new THREE.PlaneGeometry(0.5, 1, 2, 5).translate(0, 0.5, 0), q = p.attributes.position; for (let i = 0; i < q.count; i++) { const y = q.getY(i); q.setZ(i, Math.abs(q.getX(i)) * 0.45 - y * y * 0.28); } p.computeVertexNormals(); return p; };
/** Migliaia di foglie in un colpo solo. punti: dove nascono e verso dove guardano. */
const fogliame = (dove: Dove, nodi: { p: V3; n: V3 }[], misura: number, colori: string[], r: () => number, vento = 0.16) => {
  const m = new THREE.MeshStandardMaterial({ map: FOGLIA(), alphaTest: 0.45, side: THREE.DoubleSide, roughness: 0.55, emissive: colori[0], emissiveIntensity: 0.1 }), o = new THREE.InstancedMesh(lamina(), m, nodi.length), M = new THREE.Matrix4(), q = new THREE.Quaternion(), giro = new THREE.Quaternion(), su = v3(0, 1, 0), tinte = colori.map((c) => new THREE.Color(c)), t = new THREE.Color();
  nodi.forEach(({ p, n }, i) => {
    q.setFromUnitVectors(su, n.clone().add(v3((r() - 0.5) * 1.3, (r() - 0.65) * 1.1, (r() - 0.5) * 1.3)).normalize()).multiply(giro.setFromAxisAngle(su, r() * 6.28));
    const s = misura * (0.65 + r() * 0.7); o.setMatrixAt(i, M.compose(p, q, v3(s, s, s)));
    o.setColorAt(i, t.copy(tinte[Math.floor(r() * tinte.length)]).multiplyScalar(0.72 + r() * 0.55));
  });
  o.castShadow = o.receiveShadow = true; o.frustumCulled = false; o.name = "foglie"; dove.add(o);
  return alVento(o, vento);
};
const VERDI = ["#4f8a2f", "#6ba23a", "#3f7a2c", "#85b346"];
/** Albero con tronco, rami veri e migliaia di foglie. colori: per l'autunno ["#d9822b", "#c4502a", "#e3b23c"]; foglie: [] per un albero spoglio. dettaglio: 0.2 per quelli lontani. */
export const albero = (dove: Dove, { h = 3.6, colori = VERDI, scorza = "#75604c", dettaglio = 1, seme = 1, ...dov }: Punto & { h?: number; colori?: string[]; scorza?: string; dettaglio?: number; seme?: number } = {}) => {
  const g = gruppo(dove, "albero", dov), r = rng(seme * 41 + 9), rami: THREE.BufferGeometry[] = [], nodi: { p: V3; n: V3 }[] = [], centro = v3(0, h * 0.64, 0);
  const cresci = (da: V3, dir: V3, l: number, r0: number, liv: number) => {
    const a = da.clone().addScaledVector(dir, l), piega = v3(r() - 0.5, r() * 0.5, r() - 0.5).multiplyScalar(l * 0.22), c = new THREE.CatmullRomCurve3([da, da.clone().addScaledVector(dir, l * 0.5).add(piega), a]), r1 = r0 * (liv ? 0.5 : 0.62);
    rami.push(tubo(c, (t, k) => (r0 + (r1 - r0) * t) * (1 + (liv ? 0 : 0.09 * Math.sin(k * 5) * (1 - t))) + (liv ? 0 : r0 * 0.9 * Math.exp(-t * 11) * (0.7 + 0.45 * Math.sin(k * 4 + 1))), liv ? 6 : 18, liv ? 7 : 20, liv ? 1 : 2));
    if (liv === 3) { for (let i = 0, n = Math.round(74 * dettaglio); i < n; i++) { const p = c.getPointAt(0.15 + 0.85 * r()).add(v3(r() - 0.5, r() - 0.5, r() - 0.5).normalize().multiplyScalar(h * 0.085 * r() ** 0.5)); nodi.push({ p, n: p.clone().sub(centro).normalize() }); } return; }
    for (let i = 0, n = [5, 4, 4][liv], giro = r() * 6.28; i < n; i++) {
      const az = giro + (i / n) * 6.28 + (r() - 0.5) * 0.7, apri = [0.75, 0.75, 0.85][liv] * (0.7 + r() * 0.6), lato = v3(Math.cos(az), 0, Math.sin(az)), nd = dir.clone().multiplyScalar(Math.cos(apri)).addScaledVector(lato, Math.sin(apri)).add(v3(0, 0.12, 0)).normalize();
      cresci(c.getPointAt(liv ? 0.55 + 0.45 * ((i + 1) / n) : 0.72 + 0.28 * ((i + 1) / n)), nd, l * [0.62, 0.68, 0.62][liv] * (0.8 + r() * 0.4), r1 * 0.8, liv + 1);
    }
  };
  cresci(v3(0, 0, 0), v3((r() - 0.5) * 0.12, 1, (r() - 0.5) * 0.12).normalize(), h * 0.42, h * 0.036, 0);
  metti(g, mergeGeometries(rami)!, corteccia(scorza)); if (colori.length) fogliame(g, nodi, h * 0.05 * dettaglio ** -0.4, colori, r);
  return g;
};
/** Cespuglio fitto, anche fiorito o con bacche. */
export const cespuglio = (dove: Dove, { h = 0.7, colori = VERDI, bacche, seme = 1, ...dov }: Punto & { h?: number; colori?: string[]; bacche?: string; seme?: number } = {}) => {
  const g = gruppo(dove, "cespuglio", dov), r = rng(seme * 19 + 2), nodi: { p: V3; n: V3 }[] = [], gobbe = Array.from({ length: 7 }, (_, i) => ({ c: v3((r() - 0.5) * h * 1.1, h * (0.36 + r() * 0.2), (r() - 0.5) * h * 0.8), k: h * (0.3 + r() * 0.16), i })), buio = materiale(new THREE.Color(colori[0]).multiplyScalar(0.28).getStyle(), { roughness: 1 });
  for (const { c, k } of gobbe) {
    metti(g, new THREE.SphereGeometry(k * 0.8, 14, 10), buio, c.x, c.y, c.z);
    for (let i = 0; i < 330; i++) { const n = v3(r() - 0.5, r() - 0.38, r() - 0.5).normalize(), p = c.clone().addScaledVector(n, k * (0.78 + r() * 0.3)); if (p.y > 0.01) nodi.push({ p, n }); }
    if (bacche) for (let i = 0; i < 9; i++) { const n = v3(r() - 0.5, r() * 0.7, r() - 0.2).normalize(), p = c.clone().addScaledVector(n, k * 1.1); metti(g, new THREE.SphereGeometry(h * 0.022, 12, 10), materiale(bacche, { roughness: 0.25 }), p.x, p.y, p.z); }
  }
  fogliame(g, nodi, h * 0.13, colori, r, 0.1);
  return g;
};
/** Palma da cocco: tronco curvo ad anelli, fronde con le foglioline una per una, noci e fronde secche. */
export const palma = (dove: Dove, { h = 3.4, curva = 0.5, fronde = 15, noci = true, seme = 1, ...dov }: Punto & { h?: number; curva?: number; fronde?: number; noci?: boolean; seme?: number } = {}) => {
  const g = gruppo(dove, "palma", dov), r = rng(seme * 37 + 4), cima = v3(curva * h * 0.32, h, 0), asse = new THREE.CatmullRomCurve3([v3(0, 0, 0), v3(curva * h * 0.05, h * 0.33, 0), v3(curva * h * 0.17, h * 0.68, 0), cima]), anelli = Math.round(h * 11), R = h * 0.03;
  metti(g, tubo(asse, (t, a) => { const k = (t * anelli) % 1; return R * (1 - 0.42 * t) * (1 + 0.13 * (1 - k) ** 2 + 0.03 * Math.sin(a * 7 + t * 60)) + R * 0.9 * Math.exp(-t * 16) * (1 + 0.2 * Math.sin(a * 6)); }, anelli * 5, 22, 2), corteccia("#8f7c66", [2, 2]));
  const c = gruppo(g, "chioma", { x: cima.x, y: cima.y, z: cima.z }), P: number[] = [], C: number[] = [], U: number[] = [], verde = new THREE.Color(), chiaro = new THREE.Color("#a9c24a"), secco = new THREE.Color("#b08a4e"), nervi: THREE.BufferGeometry[] = [];
  metti(c, new THREE.SphereGeometry(R * 1.25, 18, 14), corteccia("#8a6a44", [3, 1])).scale.y = 1.5;
  const fronda = (az: number, su: number, L: number, cade: number, morta: boolean) => {
    const d = v3(Math.cos(az), 0, Math.sin(az)), lato = v3(-d.z, 0, d.x), pt = (t: number) => d.clone().multiplyScalar(L * t * (1 - 0.22 * t * cade)).add(v3(0, L * (su * t - cade * t * t), 0)), asta = new THREE.CatmullRomCurve3([0, 0.25, 0.5, 0.75, 1].map(pt));
    nervi.push(tubo(asta, (t) => 0.018 * L * (1 - 0.9 * t) * 0.6 + 0.001, 14, 6)); const n = 46; verde.set(["#4c7f2b", "#5c9434", "#3f7228"][Math.floor(r() * 3)]); if (morta) verde.copy(secco);
    for (let i = 2; i < n; i++) for (const s of [-1, 1]) {
      const t = i / n + r() * 0.008, base = asta.getPointAt(Math.min(1, t)), avanti = asta.getTangentAt(Math.min(1, t)), l = L * 0.34 * Math.sin(Math.PI * (0.1 + 0.86 * t)) ** 0.7 * (0.9 + r() * 0.2), w = 0.017 * L * (1 - 0.35 * t);
      const via = lato.clone().multiplyScalar(s * 0.82).addScaledVector(avanti, 0.55 + 0.5 * t).add(v3(0, 0.22 - (morta ? 0.9 : 0), 0)).normalize(), giu = (q: number) => base.clone().addScaledVector(via, l * q).add(v3(0, -l * (0.42 + 0.3 * r() * 0.4) * q * q, 0)), traverso = avanti.clone().multiplyScalar(w), nerv = v3(0, -w * 0.55, 0);
      const sez = [[0, 0.5], [0.35, 1], [0.7, 0.7], [1, 0.02]].map(([q, k]) => { const m = giu(q); return [m.clone().addScaledVector(traverso, -k), m.clone().addScaledVector(nerv, k), m.clone().addScaledVector(traverso, k)]; }), tono = 0.75 + r() * 0.45;
      for (let j = 0; j < 3; j++) for (let e = 0; e < 2; e++) for (const [a, b] of [[j, e], [j + 1, e], [j + 1, e + 1], [j, e], [j + 1, e + 1], [j, e + 1]]) {
        P.push(...sez[a][b].toArray()); U.push(b / 2, a / 3); const v = verde.clone().lerp(morta ? secco : chiaro, (a / 3) ** 2 * 0.45 + (b === 1 ? 0.12 : 0)).multiplyScalar(tono); C.push(v.r, v.g, v.b);
      }
    }
  };
  for (let i = 0; i < fronde; i++) { const q = i / fronde; fronda(i * 2.39996, 1.05 - q * 1.05 + r() * 0.12, h * (0.4 + 0.1 * r()), 0.72 + 0.22 * r(), false); }
  for (let i = 0; i < 3; i++) fronda(r() * 6.28, -0.5, h * 0.3, 0.7, true);
  const f = new THREE.BufferGeometry(); f.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); f.setAttribute("color", new THREE.Float32BufferAttribute(C, 3)); f.setAttribute("uv", new THREE.Float32BufferAttribute(U, 2)); f.computeVertexNormals();
  metti(c, f, new THREE.MeshStandardMaterial({ vertexColors: true, side: THREE.DoubleSide, roughness: 0.48, emissive: "#3f6a1f", emissiveIntensity: 0.14 })); metti(c, mergeGeometries(nervi)!, materiale("#a3a653", { roughness: 0.6 }));
  if (noci) for (let i = 0; i < 6; i++) { const a = i * 1.05 + r(), n = metti(c, new THREE.SphereGeometry(h * 0.026, 18, 14), new THREE.MeshStandardMaterial({ color: i % 3 ? "#7d8a3a" : "#7a5230", bumpMap: GREZZO(false), bumpScale: 2, roughness: 0.6 }), Math.cos(a) * R * 1.7, -R * (1.1 + r()), Math.sin(a) * R * 1.7); n.scale.y = 1.2; }
  c.userData.muovi = (q: number) => { c.rotation.set(0.018 * Math.sin(q * 0.05 + seme), 0.02 * Math.sin(q * 0.033), 0.025 * Math.sin(q * 0.06 + seme * 2)); };
  return g;
};
/** Ramo d'abete dipinto ago per ago, con i getti chiari in punta; con la neve sopra se richiesta. */
const RAMO = (neve: boolean) => disegnata("ramo" + neve, () => {
  const c = document.createElement("canvas"); c.width = 1024; c.height = 512; const g = c.getContext("2d")!, r = rng(8); g.lineCap = "round";
  const stelo = (x: number, y: number, a: number, l: number, spesso: number, aghi: number) => {
    const X = x + Math.cos(a) * l, Y = y + Math.sin(a) * l; g.strokeStyle = "#5b4129"; g.lineWidth = spesso; g.beginPath(); g.moveTo(x, y); g.lineTo(X, Y); g.stroke();
    for (let i = 0; i < l * 0.8; i++) { const t = r(), s = r() < 0.5 ? -1 : 1, b = a + s * (0.55 + r() * 0.45), k = aghi * (0.7 + r() * 0.5) * (1 - t * 0.35), px = x + (X - x) * t, py = y + (Y - y) * t, punta = t * 0.5 + r() * 0.5; g.strokeStyle = `rgb(${34 + punta * 58},${62 + punta * 62},${40 + punta * 22})`; g.lineWidth = 2.1; g.beginPath(); g.moveTo(px, py); g.lineTo(px + Math.cos(b) * k, py + Math.sin(b) * k); g.stroke(); }
    if (neve) for (let i = 0; i < l / 13; i++) { const t = r(); g.fillStyle = `rgba(250,253,255,${0.75 + r() * 0.25})`; g.beginPath(); g.ellipse(x + (X - x) * t, y + (Y - y) * t, 11 + r() * 13, 6 + r() * 6, a, 0, 7); g.fill(); }
  };
  for (let i = 0; i < 10; i++) for (const s of [-1, 1]) { const t = (i + 0.7 + s * 0.2) / 10.5, l = 235 * (1 - t) ** 0.75 * (0.85 + r() * 0.25) + 26; stelo(20 + t * 930, 256, s * (0.95 - t * 0.35), l, 5, 24); if (l > 90) for (const [q, v] of [[0.35, 1], [0.35, -1], [0.62, 1], [0.62, -1]]) { const a = s * (0.95 - t * 0.35); stelo(20 + t * 930 + Math.cos(a) * l * q, 256 + Math.sin(a) * l * q, a + v * 0.7, l * 0.36, 3, 20); } }
  stelo(4, 256, 0, 985, 11, 26);
  return c;
});
/** Abete con palchi di rami ago per ago. neve: true per l'inverno. */
export const abete = (dove: Dove, { h = 4, neve = false, seme = 1, dettaglio = 1, ...dov }: Punto & { h?: number; neve?: boolean; seme?: number; dettaglio?: number } = {}) => {
  const g = gruppo(dove, "abete", dov), r = rng(seme * 29 + 6), palchi = Math.round(24 * dettaglio ** 0.5), M: THREE.Matrix4[] = [], o3 = new THREE.Object3D(); o3.rotation.order = "YZX";
  metti(g, tubo(new THREE.LineCurve3(v3(0, 0, 0), v3(0, h * 0.97, 0)), (t, a) => h * 0.028 * (1 - 0.93 * t) + h * 0.022 * Math.exp(-t * 26) * (1 + 0.4 * Math.sin(a * 5)), 30, 14, 2), corteccia("#6a4f3b"));
  for (let i = 0; i < palchi; i++) { const t = i / (palchi - 1), y = h * (0.1 + 0.86 * t), l = h * 0.31 * (1 - t) ** 0.85 + h * 0.035, n = Math.round((13 - 6 * t) * dettaglio ** 0.3); for (let j = 0; j < n; j++) for (const rollio of [-0.5, 0.5]) { o3.position.set(0, y + (r() - 0.5) * h * 0.025, 0); o3.rotation.set(rollio, (j / n) * 6.28 + i * 1.7 + r() * 0.3, -0.1 + 0.75 * t + (r() - 0.5) * 0.16); o3.scale.setScalar(l * (0.85 + r() * 0.3)); o3.updateMatrix(); M.push(o3.matrix.clone()); } }
  const p = new THREE.PlaneGeometry(1, 0.62, 8, 4).translate(0.5, 0, 0), q = p.attributes.position; for (let i = 0; i < q.count; i++) { const x = q.getX(i), y = q.getY(i); q.setXYZ(i, x, -0.34 * x * x + 0.13 * x ** 4 - Math.abs(y) * 0.35, y); } p.computeVertexNormals();
  const o = new THREE.InstancedMesh(p, new THREE.MeshStandardMaterial({ map: RAMO(neve), alphaTest: 0.35, side: THREE.DoubleSide, roughness: 0.75, emissive: neve ? "#8fa0b0" : "#1d2f1a", emissiveIntensity: neve ? 0.3 : 0.12, emissiveMap: neve ? RAMO(neve) : null }), M.length), t = new THREE.Color(); M.forEach((m, i) => { o.setMatrixAt(i, m); o.setColorAt(i, t.setScalar(0.85 + r() * 0.5)); }); o.castShadow = o.receiveShadow = true; o.frustumCulled = false; o.name = "rami"; g.add(o);
  g.userData.muovi = (f: number) => { g.rotation.z = 0.007 * Math.sin(f * 0.045 + seme); };
  return g;
};
/** Fili d'erba curvi, uno per uno, mossi dal vento. x, z: centro della zona; alto(x, z) segue un terreno non piatto. */
export const erba = (dove: Dove, { w = 6, d = 5, n = 9000, h = 0.17, colori = ["#5f9434", "#7fae45", "#4b7f2c", "#a3b85a"], alto = () => 0, seme = 1, ...dov }: Punto & { w?: number; d?: number; n?: number; h?: number; colori?: string[]; alto?: (x: number, z: number) => number; seme?: number } = {}) => {
  const r = rng(seme * 11 + 3), p = new THREE.PlaneGeometry(1, 1, 2, 5).translate(0, 0.5, 0), q = p.attributes.position, c: number[] = []; for (let i = 0; i < q.count; i++) { const y = q.getY(i), s = q.getX(i); q.setXYZ(i, s * 0.085 * (1 - y ** 1.8), y * (1 - 0.12 * y), 0.32 * y * y + Math.abs(s) * 0.04); const k = 0.4 + 0.75 * y; c.push(k, k, k * 0.95); } p.setAttribute("color", new THREE.Float32BufferAttribute(c, 3)); p.computeVertexNormals();
  const o = new THREE.InstancedMesh(p, new THREE.MeshStandardMaterial({ vertexColors: true, side: THREE.DoubleSide, roughness: 0.6, emissive: "#30501a", emissiveIntensity: 0.15 }), n), k = new THREE.Object3D(), t = new THREE.Color(), tinte = colori.map((x) => new THREE.Color(x)), X = dov.x ?? 0, Y = dov.y ?? 0, Z = dov.z ?? 0; k.rotation.order = "YXZ";
  for (let i = 0; i < n; i++) { const x = X + (r() - 0.5) * w, z = Z + (r() - 0.5) * d, s = h * (0.5 + r() * 0.8) * (0.6 + 0.8 * fbm(x * 0.9 + 40, z * 0.9 + 40, 3, 6)); k.position.set(x, Y + alto(x, z) - 0.01, z); k.rotation.set((r() - 0.5) * 0.5, r() * 6.28, (r() - 0.5) * 0.35); k.scale.set(s * 1.1, s, s); k.updateMatrix(); o.setMatrixAt(i, k.matrix); o.setColorAt(i, t.copy(tinte[Math.floor(r() * tinte.length)]).multiplyScalar(0.8 + r() * 0.4)); }
  o.receiveShadow = true; o.frustumCulled = false; o.name = "erba"; dove.add(o); return alVento(o, 0.13);
};
const PETALI = { margherita: "#ffffff", papavero: "#d8301f", tulipano: "#e8447a", girasole: "#f5b81f" };
/** Fiori con stelo, foglie e petali modellati. n: 1 per uno solo in primo piano. */
export const fiori = (dove: Dove, { tipo = "margherita", n = 24, w = 5, d = 3, h = 0.28, colore, alto = () => 0, seme = 1, ...dov }: Punto & { tipo?: keyof typeof PETALI; n?: number; w?: number; d?: number; h?: number; colore?: string; alto?: (x: number, z: number) => number; seme?: number } = {}) => {
  const r = rng(seme * 53 + 1), pezzi: THREE.BufferGeometry[] = [], M = new THREE.Matrix4(), E = new THREE.Euler();
  const pezzo = (g: THREE.BufferGeometry, tinta: string, punta = tinta, m?: THREE.Matrix4) => { const q = g.attributes.position, a = new THREE.Color(tinta), b = new THREE.Color(punta), t = new THREE.Color(), c: number[] = []; g.computeBoundingBox(); const { min, max } = g.boundingBox!; for (let i = 0; i < q.count; i++) { t.copy(a).lerp(b, (q.getY(i) - min.y) / (max.y - min.y || 1)); c.push(t.r, t.g, t.b); } g.setAttribute("color", new THREE.Float32BufferAttribute(c, 3)); if (m) g.applyMatrix4(m); pezzi.push(g.index ? g.toNonIndexed() : g); };
  const petalo = (l: number, largo: number, coppa: number, tondo: number) => { const p = new THREE.PlaneGeometry(1, 1, 4, 6).translate(0, 0.5, 0), q = p.attributes.position; for (let i = 0; i < q.count; i++) { const y = q.getY(i), x = q.getX(i) * 2, k = Math.sin(Math.PI * (0.12 + 0.85 * y)) ** tondo; q.setXYZ(i, x * largo * k, y * l, coppa * l * (y * y + 0.5 * x * x * k) + 0.02 * l * Math.sin(x * 9) * y); } p.computeVertexNormals(); return p; };
  const testa = v3(0, 0.97, 0), inclina = new THREE.Matrix4().makeTranslation(testa).multiply(new THREE.Matrix4().makeRotationX({ margherita: 0.35, papavero: 0.3, tulipano: 0, girasole: 1.15 }[tipo])).multiply(new THREE.Matrix4().makeTranslation(testa.clone().negate()));
  const tinta = colore ?? PETALI[tipo], corona = (quanti: number, y: number, apri: number, l: number, largo: number, coppa: number, tondo: number, base: string, s = 0) => { for (let i = 0; i < quanti; i++) pezzo(petalo(l, largo, coppa, tondo), base, tinta, M.makeRotationFromEuler(E.set(apri + (r() - 0.5) * 0.12, (i / quanti) * 6.283 + s, 0, "YXZ")).setPosition(0, y, 0).clone().premultiply(inclina)); };
  pezzo(tubo(new THREE.CatmullRomCurve3([v3(0, 0, 0), v3(0.02, 0.5, 0.015), v3(0, 0.97, 0)]), () => 0.011, 10, 7), "#4f7d2f", "#7fa548");
  for (const [y, a] of [[0.12, 0.4], [0.3, 2.6], [0.45, 4.4]]) pezzo(petalo(tipo === "tulipano" ? 0.5 : 0.24, 0.05, -0.35, 0.8), "#3f6f2a", "#6f9c40", M.makeRotationFromEuler(E.set(0.7, a, 0, "YXZ")).setPosition(0, y * (tipo === "tulipano" ? 0.2 : 1), 0).clone());
  if (tipo === "margherita") { corona(17, 0.97, 1.35, 0.17, 0.026, 0.12, 0.5, "#e9e6da"); corona(15, 0.975, 1.2, 0.15, 0.024, 0.12, 0.5, "#f4f2ea", 0.2); }
  if (tipo === "papavero") { corona(4, 0.97, 0.75, 0.2, 0.15, 0.28, 0.45, "#5a0d0a"); corona(3, 0.97, 0.45, 0.17, 0.13, 0.25, 0.45, "#5a0d0a", 0.6); }
  if (tipo === "tulipano") { corona(3, 0.95, 0.2, 0.27, 0.095, -0.3, 0.6, "#f2d8a0"); corona(3, 0.95, 0.27, 0.26, 0.095, -0.28, 0.6, "#f2d8a0", 1.05); }
  if (tipo === "girasole") { corona(21, 0.97, 1.35, 0.17, 0.03, 0.1, 0.8, "#d98a12"); corona(19, 0.98, 1.15, 0.15, 0.028, 0.1, 0.8, "#e09a18", 0.15); }
  const semi = { margherita: [0.052, "#e2a411"], papavero: [0.03, "#26301c"], tulipano: [0.02, "#d9c24a"], girasole: [0.1, "#4a2c14"] }[tipo] as [number, string];
  pezzo(new THREE.SphereGeometry(semi[0], 18, 12).scale(1, 0.5, 1).translate(0, 0.985, 0), semi[1], undefined, inclina); for (let i = 0; i < 60; i++) { const a = i * 2.39996, q = semi[0] * Math.sqrt(i / 60); pezzo(new THREE.SphereGeometry(semi[0] * 0.13, 5, 4).translate(Math.cos(a) * q, 0.985 + semi[0] * 0.52 * Math.sqrt(1 - i / 61), Math.sin(a) * q), new THREE.Color(semi[1]).multiplyScalar(i % 2 ? 1.35 : 0.8).getStyle(), undefined, inclina); }
  const o = new THREE.InstancedMesh(mergeGeometries(pezzi)!, new THREE.MeshStandardMaterial({ vertexColors: true, side: THREE.DoubleSide, roughness: 0.6 }), n), k = new THREE.Object3D(); k.rotation.order = "YXZ";
  for (let i = 0; i < n; i++) { const x = (dov.x ?? 0) + (n > 1 ? (r() - 0.5) * w : 0), z = (dov.z ?? 0) + (n > 1 ? (r() - 0.5) * d : 0), s = h * (n > 1 ? 0.75 + r() * 0.5 : 1); k.position.set(x, (dov.y ?? 0) + alto(x, z), z); k.rotation.set(0.22 + r() * 0.25, (r() - 0.5) * 2.2, (r() - 0.5) * 0.25); k.scale.setScalar(s); k.updateMatrix(); o.setMatrixAt(i, k.matrix); }
  o.castShadow = o.receiveShadow = true; o.frustumCulled = false; o.name = "fiori"; dove.add(o); return alVento(o, 0.05);
};

// ---------------- paesaggio
/** Terreno a griglia: alto(u, v) con u e v da -1 a 1, tinta(altezza, pendenza, x, z). */
const rilievo = (dove: Dove, nome: string, dov: Punto, w: number, d: number, n: number, alto: (u: number, v: number) => number, tinta: (t: THREE.Color, y: number, piano: number, x: number, z: number) => void, m: THREE.MeshStandardMaterial, passo: number) => {
  const g = new THREE.PlaneGeometry(w, d, n, n), p = g.attributes.position, uv = g.attributes.uv as THREE.BufferAttribute, c: number[] = [], t = new THREE.Color();
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = -p.getY(i); p.setXYZ(i, x, alto((x / w) * 2, (z / d) * 2), z); uv.setXY(i, x / passo, -z / passo); }
  g.computeVertexNormals(); const N = g.attributes.normal; for (let i = 0; i < p.count; i++) { tinta(t, p.getY(i), N.getY(i), p.getX(i), p.getZ(i)); c.push(t.r, t.g, t.b); }
  g.setAttribute("color", new THREE.Float32BufferAttribute(c, 3)); m.vertexColors = true; const o = metti(dove, g, m, dov.x ?? 0, dov.y ?? 0, dov.z ?? 0); o.name = nome; return o;
};
/** Montagna con creste, canaloni, roccia a strati, boschi in basso e neve dove si ferma davvero. neve: quota da 0 (tutta) a 1 (niente). Va lontana, z da -30 in poi. */
export const montagna = (dove: Dove, { w = 34, h = 13, neve = 0.55, bosco = 0.3, roccia = "#7d7873", foschia = "#a9c4da", velo = 0.22, seme = 1, ...dov }: Punto & { w?: number; h?: number; neve?: number; bosco?: number; roccia?: string; foschia?: string; velo?: number; seme?: number } = {}) => {
  const q = seme * 13.7, cresta = (x: number, y: number) => { let s = 0, a = 0.5, f = 1, peso = 1; for (let i = 0; i < 7; i++) { const v = (1 - Math.abs(2 * fbm(x * f + q + 50, y * f + q + 50, 1, 5 + i) - 1)) ** 2 * peso; s += v * a; peso = Math.min(1, v * 1.7); a *= 0.5; f *= 2.05; } return s; };
  const alto = (u: number, v: number) => { const storto = 0.16 * (fbm(u * 2 + q + 20, v * 2 + 20, 3, 2) - 0.5), l = Math.hypot(u + storto, v * 0.95 + storto), cima = Math.max(0, 1 - Math.sqrt(l * l + 0.012)); return h * (cima * 0.78 + (cres(u, v) - 0.25) * 0.62 * liscio(1, 0.6, l) * (0.35 + 0.65 * liscio(0, 0.3, l))) - 0.4; }, cres = (u: number, v: number) => cresta(u * 3.1, v * 3.1);
  const pietra = new THREE.Color(roccia), scura = pietra.clone().multiplyScalar(0.62), calda = new THREE.Color("#9a8672"), bianca = new THREE.Color("#f4f8fd"), abeti = new THREE.Color("#35502f"), prati = new THREE.Color("#5f7a3e"), aria = new THREE.Color(foschia), t2 = new THREE.Color();
  return rilievo(dove, "montagna", { z: -42, ...dov }, w, w * 0.8, 340, alto, (t, y, piano, x, z) => {
    const k = y / h, n = fbm(x * 1.7 + 60, z * 1.7 + 60, 4, 3), strati = 0.5 + 0.5 * Math.sin(y * 9 + n * 7);
    t.copy(pietra).lerp(scura, strati * 0.55 + (1 - piano) * 0.3).lerp(calda, liscio(0.5, 0.75, n) * 0.4);
    t.lerp(t2.copy(prati).lerp(abeti, liscio(0.35, 0.55, fbm(x * 0.9 + 9, z * 0.9 + 9, 3, 8)) * (0.75 + 0.5 * fbm(x * 9 + 9, z * 9 + 9, 1, 4))), liscio(bosco + 0.12, bosco - 0.06, k + (n - 0.5) * 0.25) * liscio(0.35, 0.6, piano));
    t.lerp(bianca, liscio(neve - 0.05, neve + 0.1, k + (n - 0.5) * 0.3) * liscio(0.42, 0.62, piano + (k - neve) * 0.5)).lerp(aria, velo * (1 - 0.5 * k));
  }, new THREE.MeshStandardMaterial({ bumpMap: ripeti(GREZZO(false), [1, 1]), bumpScale: 9, roughness: 0.95 }), 5);
};
/** Erba dipinta per i terreni, con chiazze e fili. */
const VERDE = () => disegnata("verde", () => { const c = document.createElement("canvas"); c.width = c.height = 512; const g = c.getContext("2d")!, r = rng(6); g.fillStyle = "#b9b9b9"; g.fillRect(0, 0, 512, 512); for (let i = 0; i < 26000; i++) { const x = r() * 512, y = r() * 512, l = 5 + r() * 10, k = Math.round(120 + r() * 135); g.strokeStyle = `rgba(${k},${k},${k},0.55)`; g.lineWidth = 1 + r(); for (const [a, b] of [[0, 0], [x > 490 ? -512 : 0, y < 20 ? 512 : 0]]) { g.beginPath(); g.moveTo(x + a, y + b); g.lineTo(x + a + (r() - 0.5) * 7, y + b - l); g.stroke(); } } return c; });
const tinteErba = (colore: string) => { const a = new THREE.Color(colore), b = a.clone().lerp(new THREE.Color("#b3a55a"), 0.45), c = a.clone().multiplyScalar(0.62); return (t: THREE.Color, x: number, z: number) => { const n = fbm(x * 0.35 + 70, z * 0.35 + 70, 4, 12); t.copy(a).lerp(b, liscio(0.5, 0.72, n) * 0.75).lerp(c, liscio(0.48, 0.3, n) * 0.7); }; };
/** Collina erbosa, con alberi veri sparsi. Dietro la scena, z da -12 a -30. */
export const collina = (dove: Dove, { w = 30, h = 3.6, colore = "#6f9a44", alberi = 10, seme = 1, ...dov }: Punto & { w?: number; h?: number; colore?: string; alberi?: number; seme?: number } = {}) => {
  const g = gruppo(dove, "collina", { z: -20, ...dov }), r = rng(seme * 7 + 2), q = seme * 9, tinte = tinteErba(colore), alto = (u: number, v: number) => h * liscio(1, 0, Math.hypot(u, v)) * (0.7 + 0.6 * fbm(u * 1.6 + q + 9, v * 1.6 + q + 9, 3, 4)) - 0.25;
  rilievo(g, "terra", {}, w, w * 0.6, 120, alto, (t, _y, _p, x, z) => tinte(t, x + q, z), new THREE.MeshStandardMaterial({ map: ripeti(VERDE(), [1, 1]), bumpMap: ripeti(VERDE(), [1, 1]), bumpScale: 3, roughness: 0.95 }), 2.4);
  if (!alberi) return g;
  const modelli = [albero(g, { h: 1.9, dettaglio: 0.16, seme }), abete(g, { h: 2.3, dettaglio: 0.4, seme }), albero(g, { h: 1.6, dettaglio: 0.16, seme: seme + 3, colori: ["#7f9a35", "#94a944", "#62862f"] })]; modelli.forEach((m) => { m.removeFromParent(); });
  for (let i = 0; i < alberi; i++) { const u = (((i + 0.5) / alberi) * 2 - 1) * 0.72 + (r() - 0.5) * 0.1, v = (r() - 0.35) * 0.75, m = modelli[i % 3].clone(); m.userData = {}; m.traverse((o) => { o.userData = {}; }); m.position.set((u * w) / 2, alto(u, v) - 0.05, (v * w * 0.6) / 2); m.rotation.y = r() * 6; m.scale.multiplyScalar(0.75 + r() * 0.6); g.add(m); }
  return g;
};
/** Prato pronto: terreno appena mosso, erba vera vicino alla scena e fiori. I personaggi stanno a y 0. */
export const prato = (dove: Dove, { colore = "#6f9a44", h = 0.15, n = 16000, fiore = "margherita", quanti = 30, seme = 1 }: { colore?: string; h?: number; n?: number; fiore?: keyof typeof PETALI | null; quanti?: number; seme?: number } = {}) => {
  const g = gruppo(dove, "prato", {}), tinte = tinteErba(colore), alto = (x: number, z: number) => 0.05 * (fbm(x * 0.5 + 30, z * 0.5 + 30, 3, 5) - 0.5) + 0.22 * liscio(3, 12, Math.abs(z)) * Math.sin(x * 0.4 + seme);
  rilievo(g, "terra", {}, 80, 60, 200, (u, v) => alto(u * 40, v * 30), (t, _y, _p, x, z) => { tinte(t, x, z); t.multiplyScalar(0.8); }, new THREE.MeshStandardMaterial({ map: ripeti(VERDE(), [1, 1]), bumpMap: ripeti(VERDE(), [1, 1]), bumpScale: 3, roughness: 1 }), 1.6);
  erba(g, { w: 8, d: 8, z: 0.4, n, h, alto, seme }); erba(g, { w: 16, d: 9, z: -7.5, n: Math.round(n * 0.4), h: h * 1.8, alto, seme: seme + 1 }); sassi(g, { n: 26, w: 9, d: 7, r: 0.035, alto, seme }); if (fiore) fiori(g, { tipo: fiore, n: quanti, w: 6.5, d: 5, z: -0.6, h: h * 1.9, alto, seme });
  return g;
};
/** Tronco caduto o tagliato: corteccia a solchi, anelli sulle facce, moncherini, muschio e funghi. */
export const tronco = (dove: Dove, { lungo = 1.8, r = 0.17, colore = "#76604b", muschio = true, funghi = 3, ry = 0.2, seme = 1, ...dov }: Punto & { lungo?: number; r?: number; colore?: string; muschio?: boolean; funghi?: number; ry?: number; seme?: number } = {}) => {
  const g = gruppo(dove, "tronco", dov), k = rng(seme * 5 + 1), q = seme * 4, L = lungo / 2, raggio = (t: number, a: number) => r * (0.94 + 0.14 * t + 0.07 * Math.sin(a * 3 + q + t * 2) + 0.12 * (fbm(Math.cos(a) * 3 + q + 9, Math.sin(a) * 3 + t * 5 + 9, 4, 3) - 0.5)); g.rotation.y = ry;
  const c = new THREE.CatmullRomCurve3([v3(-L, r, 0), v3(-L * 0.3, r * 1.04, r * 0.12), v3(L * 0.4, r * 1.02, -r * 0.08), v3(L, r * 1.05, 0)]), f = tubo(c, raggio, 60, 36, 2), p = f.attributes.position, tinte: number[] = [], legnoso = new THREE.Color("#ffffff"), verde = new THREE.Color("#7f9c3f"), t = new THREE.Color();
  for (let i = 0; i < p.count; i++) { const m = muschio ? liscio(r * 1.35, r * 1.85, p.getY(i)) * liscio(0.4, 0.6, fbm(p.getX(i) * 4 + q + 20, p.getZ(i) * 7 + 20, 3, 7)) : 0; t.copy(legnoso).lerp(verde, m); tinte.push(t.r, t.g, t.b); }
  f.setAttribute("color", new THREE.Float32BufferAttribute(tinte, 3)); const m = corteccia(colore, [2, 1.6]); m.vertexColors = true; metti(g, f, m);
  const anelli = disegnata("anelli", () => { const e = document.createElement("canvas"); e.width = e.height = 512; const d = e.getContext("2d")!; d.fillStyle = "#d3ac78"; d.fillRect(0, 0, 512, 512); for (let i = 34; i > 0; i--) { d.beginPath(); for (let j = 0; j <= 90; j++) { const a = (j / 90) * 6.2832, R = (i / 34) * 244 * (1 + 0.05 * Math.sin(a * 2 + i * 0.05) + 0.025 * Math.sin(a * 5 + 1)); d.lineTo(256 + Math.cos(a) * R, 256 + Math.sin(a) * R); } d.strokeStyle = `rgba(104,66,32,${0.25 + (i % 5 === 0 ? 0.4 : 0.15)})`; d.lineWidth = i % 5 === 0 ? 4 : 2; d.stroke(); } d.strokeStyle = "rgba(70,42,20,0.75)"; for (const a of [0.4, 2.2, 3.9, 5.1]) { d.lineWidth = 3; d.beginPath(); d.moveTo(256, 256); d.lineTo(256 + Math.cos(a) * 190, 256 + Math.sin(a) * 190); d.stroke(); } return e; });
  for (const s of [0, 1]) { const { normals, binormals } = c.computeFrenetFrames(60), i = s * 60, o = c.getPointAt(s), P: number[] = [...o.toArray()], U = [0.5, 0.5], I: number[] = []; for (let j = 0; j <= 36; j++) { const a = (j / 36) * 6.283185, R = raggio(s, a % 6.283185) * 0.985; P.push(...o.clone().addScaledVector(normals[i], Math.cos(a) * R).addScaledVector(binormals[i], Math.sin(a) * R).toArray()); U.push(0.5 + Math.cos(a) * 0.48, 0.5 + Math.sin(a) * 0.48); if (j) I.push(0, j, j + 1); } const e = new THREE.BufferGeometry(); e.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); e.setAttribute("uv", new THREE.Float32BufferAttribute(U, 2)); e.setIndex(I); e.computeVertexNormals(); metti(g, e, new THREE.MeshStandardMaterial({ map: anelli, side: THREE.DoubleSide, roughness: 0.85 })); }
  for (const [x, a] of [[-0.35, 0.9], [0.4, 1.9]]) { const s = v3(x * lungo, r * (1 + Math.sin(a) * 0.8), Math.cos(a) * r * 0.8), e = s.clone().add(v3(0.05, Math.sin(a) * r * 0.9, Math.cos(a) * r * 0.9)); metti(g, tubo(new THREE.LineCurve3(s, e), (u) => r * 0.28 * (1 - 0.35 * u), 4, 12), corteccia(colore)); metti(g, new THREE.CircleGeometry(r * 0.18, 16), new THREE.MeshStandardMaterial({ map: anelli }), e.x, e.y, e.z).lookAt(e.clone().add(e.clone().sub(s))); }
  for (let i = 0; i < funghi; i++) { const b = gruppo(g, "fungo", { x: -L * 0.55 + i * r * 0.42 + k() * 0.03, y: r * (0.75 + k() * 0.6), z: r * 0.98 }), s = r * (0.17 + k() * 0.13); b.rotation.x = 0.35; tornito(b, [[s * 0.22, -s * 0.9], [s * 0.18, -s * 0.2], [s * 0.2, 0]], materiale("#efe3cc")); for (let j = 0; j < 26; j++) blocco(b, s * 0.68, s * 0.12, s * 0.02, "#e8d3b0", 0, 0, 0, 0.001).geometry.translate(s * 0.55, -s * 0.12, 0).rotateY(j * 0.2417);
    for (let j = 0; j < 14; j++) { const a = j * 2.4, q = s * 0.8 * Math.sqrt((j + 1) / 15); metti(b, new THREE.SphereGeometry(s * (0.05 + k() * 0.05), 8, 6), "#f0dfc2", Math.cos(a) * q, s * (0.53 - 0.42 * (q / s) ** 2), Math.sin(a) * q).scale.y = 0.4; }
    tornito(b, [[s * 0.2, 0], [s * 0.95, -s * 0.08], [s, s * 0.05], [s * 0.7, s * 0.42], [s * 0.001, s * 0.55]], new THREE.MeshStandardMaterial({ color: "#9a5a34", bumpMap: GREZZO(false), bumpScale: 2, roughness: 0.65 })); }
  return g;
};
