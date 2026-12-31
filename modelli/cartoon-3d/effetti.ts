// Effetti per le scene "cartoon-3d": fumo, vapore, fuoco, esplosioni, tempo atmosferico. Si usano da "../oggetti", che li riesporta.
// Tutto dipende solo dal fotogramma: basta anima={(f, m) => O.muovi(m, f)}. da: fotogramma dell'inquadratura in cui parte un effetto che succede una volta sola.
import * as THREE from "three";
import { materiale, metti } from "./diorama";
import { fbm, rng } from "./kit3d/tex";
import { corteccia, disegnata, grana, gruppo, intonaco, legno, mattoni, pianeta, tornito, tubo, v3 } from "./oggetti";

type Dove = THREE.Object3D;
type Posto = { x?: number; y?: number; z?: number; ry?: number; scala?: number };
type P3 = [number, number, number];
const G = (dove: Dove, nome: string, o: Posto) => { const g = gruppo(dove, nome, o); g.rotation.y = o.ry ?? 0; g.scale.setScalar(o.scala ?? 1); return g; };
const RUMORE = () => grana("rumore", 0.028, 0.028, 0.5, 1.7)(false);
const lin = (c: string) => new THREE.Color(c);
/** Quadratini tutti uguali, ognuno con il suo seme casuale: il resto lo fa lo shader. */
export const sciame = (n: number, seme: number) => {
  const p = new THREE.PlaneGeometry(1, 1), g = new THREE.InstancedBufferGeometry(), r = rng(seme * 71 + 13), a = new Float32Array(n * 4), b = new Float32Array(n * 4); g.index = p.index; g.setAttribute("position", p.attributes.position); g.setAttribute("uv", p.attributes.uv);
  for (let i = 0; i < n; i++) { a.set([(i + r() * 0.8) / n, r(), r(), r()], i * 4); b.set([r(), r(), r(), r()], i * 4); } g.setAttribute("seme", new THREE.InstancedBufferAttribute(a, 4)); g.setAttribute("caso", new THREE.InstancedBufferAttribute(b, 4)); g.instanceCount = n; return g;
};
export const posa = (g: Dove, geo: THREE.BufferGeometry, m: THREE.ShaderMaterial, ordine = 5) => { const o = new THREE.Mesh(geo, m); o.frustumCulled = false; o.castShadow = o.receiveShadow = false; o.renderOrder = ordine; g.add(o); const t = m.uniforms.tempo; o.userData.muovi = (f: number) => { t.value = f / 30; }; return o; };

// ================ FUMO E VAPORE
const SBUFFI_V = `
attribute vec4 seme; attribute vec4 caso;
uniform float tempo, durata, sale, l0, l1, turbo, da, forza; uniform vec3 area; uniform vec2 vento;
varying vec2 u; varying float eta; varying vec3 alea; varying float suolo; varying float grande;
void main() {
  u = uv; alea = caso.xyz; vec3 c;
  if (forza > 0.0) { // scoppio: una volta sola, con l'aria che frena
    eta = (tempo - da) / (durata * (0.55 + 0.45 * seme.y)); float a = seme.x * 251.3, q = 1.0 - exp(-5.0 * max(eta, 0.0)), v = caso.y;
    vec3 d = normalize(vec3(cos(a) * sqrt(1.0 - v * v * 0.8), v * 0.95 + 0.08, sin(a) * sqrt(1.0 - v * v * 0.8))); c = d * area * forza * (0.25 + 0.75 * sqrt(seme.z)) * q + vec3(0.0, sale * eta * eta, 0.0);
  } else {
    eta = fract(tempo / durata + seme.x); c = (seme.yzw - 0.5) * area; c.y += sale * (1.0 - pow(1.0 - eta, 1.35));
    float k = turbo * eta * (0.4 + sale * 0.32); c.x += k * (sin(tempo * 0.9 + eta * 5.0 + caso.x * 2.5) * 0.35 + (caso.y - 0.5) * 0.9); c.z += k * (cos(tempo * 0.7 + eta * 4.3 + caso.z * 2.5) * 0.3 + (caso.w - 0.5) * 0.9);
  }
  c.xz += vento * pow(max(eta, 0.0), 1.4) * durata * 0.6;
  float s = length(modelMatrix[0].xyz), l = mix(l0, l1, pow(clamp(eta, 0.0, 1.0), 0.65)) * (0.75 + 0.5 * caso.w), g = caso.x * 6.283 + (caso.y - 0.5) * tempo * 0.7;
  if (eta < 0.0 || eta > 1.0) l = 0.0;
  vec4 w = modelMatrix * vec4(c, 1.0); vec4 m = viewMatrix * w; vec2 p = position.xy * l * s; m.xy += mat2(cos(g), sin(g), -sin(g), cos(g)) * p;
  suolo = (inverse(viewMatrix) * m).y; grande = l * s; gl_Position = projectionMatrix * m;
}`;
const SBUFFI_F = `
uniform sampler2D rumore; uniform vec3 chiaro, scuro, brace; uniform float opaco, tempo, piede, calore, morbido;
varying vec2 u; varying float eta; varying vec3 alea; varying float suolo; varying float grande;
float n(vec2 p) { return texture2D(rumore, p).r; }
void main() {
  vec2 p = (u - 0.5) * 2.0; float d = length(p); if (d > 1.0) discard;
  vec2 q = u * 0.42 + alea.xy * 7.0, w = vec2(n(q + eta * 0.12), n(q.yx + 0.37 - eta * 0.1)) - 0.5; q += w * 0.16;
  float a = n(q), b = n(q * 2.3 + 0.21), c = n(q * 5.1 + 0.6), e = a * 0.55 + b * 0.3 + c * 0.15, corpo = 1.0 - d * d;
  float dens = corpo * (0.35 + 1.25 * e), taglio = 0.16 + 0.5 * eta * morbido, al = smoothstep(taglio, taglio + 0.5, dens);
  al *= smoothstep(0.0, 0.08, eta) * (1.0 - smoothstep(0.45, 1.0, eta)) * opaco; if (piede > -90.0) al *= smoothstep(piede, piede + grande * 0.35, suolo); if (al < 0.003) discard;
  vec2 gr = vec2(n(q + vec2(0.012, 0.0)) - n(q - vec2(0.012, 0.0)), n(q + vec2(0.0, 0.012)) - n(q - vec2(0.0, 0.012)));
  vec3 N = normalize(vec3(p * 0.75 - gr * 5.0, sqrt(max(0.05, 1.0 - d * d)))); float l = clamp(dot(N, normalize(vec3(-0.35, 0.8, 0.45))) * 0.62 + 0.4, 0.0, 1.0) * (0.72 + 0.45 * e);
  vec3 col = mix(scuro, chiaro, l); float f = calore * (1.0 - smoothstep(0.02, 0.42, eta + (0.5 - e) * 0.35)); col = mix(col, brace * (1.0 + 2.2 * smoothstep(0.4, 0.75, e)), clamp(f, 0.0, 1.0));
  gl_FragColor = vec4(col, al);
}`;
type Sbuffi = Posto & { n?: number; sale?: number; durata?: number; l0?: number; l1?: number; area?: P3; vento?: [number, number]; turbolenza?: number; chiaro?: string; scuro?: string; opaco?: number; brace?: string; calore?: number; terra?: number | null; morbido?: number; da?: number; forza?: number; seme?: number };
/** La base di fumo, vapore, polvere e nebbia. sale: metri percorsi in durata secondi; l0, l1: larghezza alla nascita e alla fine; vento: metri al secondo in x e z. */
export const sbuffi = (dove: Dove, nome: string, { n = 90, sale = 2, durata = 4, l0 = 0.2, l1 = 1.2, area = [0.05, 0.02, 0.05], vento = [0.12, 0], turbolenza = 1, chiaro = "#ffffff", scuro = "#9aa0a8", opaco = 0.5, brace = "#ff7a22", calore = 0, terra = null, morbido = 1, da = 0, forza = 0, seme = 1, ...o }: Sbuffi) => {
  const g = G(dove, nome, o); posa(g, sciame(n, seme), new THREE.ShaderMaterial({ vertexShader: SBUFFI_V, fragmentShader: SBUFFI_F, transparent: true, depthWrite: false, uniforms: { tempo: { value: 0 }, durata: { value: durata }, sale: { value: sale }, l0: { value: l0 }, l1: { value: l1 }, turbo: { value: turbolenza }, da: { value: da / 30 }, forza: { value: forza }, area: { value: v3(...area) }, vento: { value: new THREE.Vector2(...vento) }, rumore: { value: RUMORE() }, chiaro: { value: lin(chiaro) }, scuro: { value: lin(scuro) }, brace: { value: lin(brace) }, opaco: { value: opaco }, piede: { value: terra ?? -99 }, calore: { value: calore }, morbido: { value: morbido } } })); return g;
};
/** Fumo che sale, da camini, incendi, ciminiere. h: altezza della colonna; w: larghezza alla base. colore "#4a4a4c" per il fumo nero. */
export const fumo = (dove: Dove, { h = 2.5, w = 0.18, colore = "#c9ccd0", vento = [0.25, 0], densita = 1, ...o }: Posto & { h?: number; w?: number; colore?: string; vento?: [number, number]; densita?: number; seme?: number } = {}) =>
  sbuffi(dove, "fumo", { n: Math.round(110 * densita), sale: h, durata: 2.2 + h * 0.75, l0: w * 1.3, l1: w * 2 + h * 0.42, area: [w * 0.5, 0.02, w * 0.5], vento, chiaro: colore, scuro: lin(colore).multiplyScalar(0.42).getStyle(), opaco: 0.42 * Math.min(1.6, densita), turbolenza: 0.9, ...o });
/** Vapore bianco e leggero, che svanisce presto: tazze, pentole, geyser, treni. forte: getto denso e veloce. */
export const vapore = (dove: Dove, { h = 0.6, w = 0.06, forte = false, vento = [0.03, 0], ...o }: Posto & { h?: number; w?: number; forte?: boolean; vento?: [number, number]; seme?: number } = {}) =>
  sbuffi(dove, "vapore", { n: forte ? 150 : 46, sale: h, durata: forte ? 0.9 + h * 0.35 : 1.6 + h * 1.6, l0: w * (forte ? 1.1 : 0.9), l1: w * 1.2 + h * (forte ? 0.6 : 0.34), area: [w * 0.7, 0.01, w * 0.7], vento, chiaro: "#ffffff", scuro: forte ? "#b9c6d2" : "#e4eaf0", opaco: forte ? 0.5 : 0.13, turbolenza: forte ? 0.5 : 0.8, morbido: forte ? 1 : 1.25, ...o });
/** Banco di nebbia basso, che scorre piano. area: larghezza, altezza e profondità. */
export const nebbia = (dove: Dove, { area = [14, 0.8, 9], densita = 1, colore = "#e6ebf0", ...o }: Posto & { area?: P3; densita?: number; colore?: string; seme?: number } = {}) =>
  sbuffi(dove, "nebbia", { n: Math.round(70 * densita), sale: 0.15, durata: 11, l0: 2.4, l1: 4.2, area, vento: [0.09, 0.02], turbolenza: 0.5, chiaro: colore, scuro: lin(colore).multiplyScalar(0.8).getStyle(), opaco: 0.2, morbido: 0.45, terra: (o.y ?? 0) - 0.02, ...o, y: (o.y ?? 0) + area[1] / 2 });
/** Polvere sollevata da terra: di continuo (dietro a un veicolo), oppure in un colpo solo con da. */
export const polvere = (dove: Dove, { r = 0.8, colore = "#cdb48c", da, ...o }: Posto & { r?: number; colore?: string; da?: number; seme?: number } = {}) =>
  sbuffi(dove, "polvere", { n: da === undefined ? 70 : 90, sale: r * 0.7, durata: da === undefined ? 1.7 : 2.4, l0: r * 0.35, l1: r * 1.3, area: da === undefined ? [r, 0.05, r * 0.6] : [r, r * 0.22, r], vento: [0, 0], chiaro: colore, scuro: lin(colore).multiplyScalar(0.55).getStyle(), opaco: 0.38, terra: o.y ?? 0, da, forza: da === undefined ? 0 : 1.6, ...o });

// ================ FUOCO
const FUOCO_V = `
uniform vec2 misura; varying vec2 u;
void main() { // il quadro gira intorno al suo asse per guardare sempre la camera
  u = uv; float s = length(modelMatrix[1].xyz); vec3 b = (modelMatrix * vec4(0.0, 0.0, 0.0, 1.0)).xyz, a = normalize(modelMatrix[1].xyz), d = normalize(cross(a, cameraPosition - b));
  gl_Position = projectionMatrix * viewMatrix * vec4(b + d * position.x * misura.x * s + a * (position.y + 0.46) * misura.y * s, 1.0);
}`;
const FUOCO_F = `
uniform sampler2D rumore; uniform vec3 fuori, mezzo, dentro; uniform float tempo, turbo, fase, veloce; varying vec2 u;
float n(vec2 p) { return texture2D(rumore, p).r; }
void main() {
  float y = u.y, x = (u.x - 0.5) * 2.0, t = tempo * veloce + fase * 3.7;
  float lento = n(vec2(fase, y * 0.22 - t * 0.16)) - 0.5, a = n(vec2(x * 0.15 + fase, y * 0.3 - t * 0.42)), b = n(vec2(x * 0.36 - fase, y * 0.62 - t * 0.72)), c = n(vec2(x * 0.8 + fase * 2.0, y * 1.2 - t * 1.1));
  x += lento * turbo * y * 1.5 + (a - 0.5) * turbo * y * 0.9;
  float largo = 0.56 * pow(max(0.0, 1.0 - y), 0.62) * (0.3 + 0.7 * smoothstep(0.0, 0.2, y)) , s = 1.0 - abs(x) / max(largo, 0.001);
  s -= (1.0 - (a * 0.45 + b * 0.35 + c * 0.2) * 1.55) * turbo * (0.25 + 1.5 * y); s *= smoothstep(0.0, 0.05, y);
  float al = smoothstep(0.0, 0.3, s) * (1.0 - smoothstep(0.7, 1.0, y)); if (al < 0.004) discard;
  float caldo = clamp(s * 1.35, 0.0, 1.0) * (1.0 - 0.55 * y); vec3 col = mix(fuori, mezzo, smoothstep(0.12, 0.42, caldo)); col = mix(col, dentro, smoothstep(0.45, 0.85, caldo));
  gl_FragColor = vec4(col * al * (0.9 + 1.5 * caldo), al * 0.8);
}`;
/** Fuoco. y è la base. turbolenza: 0.15 una candela ferma, 1 un incendio. luce: quanto illumina intorno. colori: [bordo, corpo, cuore]. */
export const fiamma = (dove: Dove, { h = 0.12, w, turbolenza, luce = 1, colori = ["#ff3a08", "#ff8a1a", "#ffe08a"], fase = 0, ...o }: Posto & { h?: number; w?: number; turbolenza?: number; luce?: number; colori?: string[]; fase?: number } = {}) => {
  const g = G(dove, "fiamma", o), k = turbolenza ?? Math.max(0.12, Math.min(1, h * 1.9)), q = fase + (o.x ?? 0) * 3.1 + (o.z ?? 0) * 1.7;
  posa(g, new THREE.PlaneGeometry(1, 1), new THREE.ShaderMaterial({ vertexShader: FUOCO_V, fragmentShader: FUOCO_F, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: { tempo: { value: 0 }, misura: { value: new THREE.Vector2(w ?? h * (0.42 + 0.4 * k), h) }, turbo: { value: k }, fase: { value: q }, veloce: { value: 0.9 + 0.5 * k }, rumore: { value: RUMORE() }, fuori: { value: lin(colori[0]) }, mezzo: { value: lin(colori[1]) }, dentro: { value: lin(colori[2]) } } }), 7);
  if (luce) { const l = new THREE.PointLight(colori[1], luce, h * 40, 1.6); l.position.y = h * 0.5; l.userData.muovi = (f: number) => { l.intensity = luce * (1 + 0.16 * k * (Math.sin(f * 0.9 + q) + Math.sin(f * 0.53 + q * 2) * 0.8)); }; g.add(l); } return g;
};
/** Fuoco vivo e irregolare: più lingue insieme, scintille e, se fumo è true, il fumo sopra. r: raggio della base. */
export const fuoco = (dove: Dove, { r = 0.2, h = 0.7, luce = 2, fumo: conFumo = true, faville = 26, ...o }: Posto & { r?: number; h?: number; luce?: number; fumo?: boolean; faville?: number } = {}) => {
  const g = G(dove, "fuoco", o), k = rng(17); for (let i = 0; i < 9; i++) { const a = i * 2.4, q = i ? r * Math.sqrt(i / 9) : 0; fiamma(g, { x: Math.cos(a) * q, z: Math.sin(a) * q * 0.8, h: h * (i ? 0.45 + 0.42 * (1 - q / r) + k() * 0.15 : 1), w: r * (1.5 + k() * 0.7), turbolenza: 0.85, luce: i ? 0 : luce, fase: i * 1.37 }); }
  if (faville) scintille(g, { y: h * 0.25, r, h: h * 2.4, n: faville }); if (conFumo) sbuffi(g, "fumo", { y: h * 0.75, n: 70, sale: h * 3.6, durata: 3.4, l0: r * 1.1, l1: h * 1.7, area: [r, 0.05, r], vento: [0.16, 0], chiaro: "#a9a7a6", scuro: "#4c4846", opaco: 0.17, calore: 0.2, brace: "#ff8a3a" }); return g;
};
const PUNTI_V = `
attribute vec4 seme; attribute vec4 caso; uniform float tempo, durata, h, r, largo, da, modo; uniform vec2 vento; varying vec2 u; varying float eta;
void main() {
  u = uv; float e = tempo / durata * (0.7 + 0.6 * caso.x) + seme.x; eta = modo > 0.5 ? (tempo - da) / (durata * (0.5 + 0.5 * caso.x)) : fract(e); float a = seme.y * 6.283, q = sqrt(seme.z); vec3 c;
  if (modo > 0.5) { float v = 1.0 - exp(-3.0 * max(eta, 0.0)); c = vec3(cos(a) * q, 0.35 + seme.w, sin(a) * q) * r * v - vec3(0.0, h * eta * eta, 0.0); }
  else { c = vec3(cos(a) * q * r, h * eta * (0.55 + 0.45 * caso.y), sin(a) * q * r); c.x += eta * h * 0.16 * sin(tempo * 3.0 + caso.z * 20.0); c.z += eta * h * 0.13 * cos(tempo * 2.6 + caso.w * 20.0); }
  c.xz += vento * eta; vec4 m = viewMatrix * modelMatrix * vec4(c, 1.0); float s = length(modelMatrix[0].xyz) * largo * (0.4 + caso.w) * step(0.0, eta) * step(eta, 1.0); m.xy += position.xy * s; gl_Position = projectionMatrix * m;
}`;
const PUNTI_F = `uniform vec3 colore; uniform float forza; varying vec2 u; varying float eta; void main() { float d = length(u - 0.5) * 2.0, a = smoothstep(1.0, 0.0, d); a *= a * (1.0 - eta) * smoothstep(0.0, 0.06, eta); if (a < 0.01) discard; gl_FragColor = vec4(colore * forza * a, a); }`;
/** Scintille che salgono; con da schizzano una volta sola in tutte le direzioni (saldatura, urto di spade). */
export const scintille = (dove: Dove, { r = 0.15, h = 1.2, n = 40, colore = "#ffb04a", grandi = 0.022, da, ...o }: Posto & { r?: number; h?: number; n?: number; colore?: string; grandi?: number; da?: number } = {}) => {
  const g = G(dove, "scintille", o); posa(g, sciame(n, 5), new THREE.ShaderMaterial({ vertexShader: PUNTI_V, fragmentShader: PUNTI_F, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { tempo: { value: 0 }, durata: { value: da === undefined ? 1.6 : 0.8 }, h: { value: h }, r: { value: da === undefined ? r : r * 5 }, largo: { value: grandi }, da: { value: (da ?? 0) / 30 }, modo: { value: da === undefined ? 0 : 1 }, vento: { value: new THREE.Vector2(0.1, 0) }, colore: { value: lin(colore) }, forza: { value: 4 } } }), 8); return g;
};
/** Esplosione al fotogramma da: palla di fuoco, fumo nero, schegge, lampo. r: raggio in metri. */
export const esplosione = (dove: Dove, { da = 10, r = 1.2, ...o }: Posto & { da?: number; r?: number } = {}) => {
  const g = G(dove, "esplosione", o), terra = o.y ?? 0; sbuffi(g, "fumo", { n: 150, da, forza: 1.35, area: [r * 0.95, r * 1.75, r * 0.95], sale: r * 1.6, durata: 3.2, l0: r * 0.55, l1: r * 1.6, chiaro: "#8a8683", scuro: "#2a2725", opaco: 0.62, calore: 1.25, brace: "#ff6a14", terra, morbido: 0.9 }); sbuffi(g, "vampa", { n: 90, da, forza: 1.3, area: [r * 0.85, r * 1.45, r * 0.85], sale: r * 0.3, durata: 1.0, l0: r * 0.6, l1: r * 1.05, chiaro: "#ffd27a", scuro: "#ff6a1a", opaco: 0.9, calore: 2, brace: "#ffb040", terra, seme: 2 }); const p = polvere(g, { da, r: r * 1.15 }); p.children.forEach((c) => { c.renderOrder = 3; });
  scintille(g, { da, r: r * 0.55, h: r * 2.4, n: 110, grandi: r * 0.05 }); const l = new THREE.PointLight("#ff9a3a", 0, r * 22, 1.4); l.position.y = r * 0.6; l.userData.muovi = (f: number) => { const e = (f - da) / 30; l.intensity = e < 0 ? 0 : 60 * r * Math.exp(-e * 6); }; g.add(l);
  const k = rng(9), pezzi = Array.from({ length: 22 }, () => { const s = r * (0.03 + k() * 0.06), p = metti(g, new THREE.DodecahedronGeometry(s, 0), materiale(k() < 0.5 ? "#3a3532" : "#6b5a48")), a = k() * 6.283, v = r * (1.6 + k() * 2.6); return { p, vx: Math.cos(a) * v * 0.75, vz: Math.sin(a) * v * 0.75, vy: r * (2.6 + k() * 3), g: k() * 9, s }; }); g.userData.muovi = (f: number) => { const e = (f - da) / 30; pezzi.forEach((q) => { q.p.visible = e >= 0; const vola = q.vy / 4.9, t = Math.min(Math.max(e, 0), vola); q.p.position.set(q.vx * t, Math.max(q.s * 0.5, q.vy * t - 4.9 * t * t), q.vz * t); q.p.rotation.set(q.g * t, q.g * t * 1.3, 0); }); }; g.userData.muovi(0); return g;
};
/** Torcia accesa, impugnatura in basso, lunga 0.7. */
export const torcia = (dove: Dove, { fumo: conFumo = true, ...o }: Posto & { fumo?: boolean } = {}) => {
  const g = G(dove, "torcia", o); metti(g, tubo(new THREE.CatmullRomCurve3([v3(0.006, 0, 0), v3(-0.006, 0.25, 0), v3(0.004, 0.5, 0)]), (t) => 0.015 + 0.006 * t, 24, 12), corteccia("#7a5a3c", [1, 2])); const s = intonaco("#5a4636", [3, 3]); tornito(g, [[0.018, 0.42], [0.036, 0.46], [0.045, 0.54], [0.04, 0.63], [0.02, 0.67], [0.001, 0.675]], s); for (let i = 0; i < 6; i++) { const a = metti(g, new THREE.TorusGeometry(0.03 + 0.014 * Math.sin((i + 0.6) * 0.55), 0.008, 8, 26).rotateX(Math.PI / 2 + (i % 2 ? 0.25 : -0.22)), s, 0, 0.455 + i * 0.034, 0); void a; }
  fuoco(g, { y: 0.56, r: 0.05, h: 0.42, luce: 1.3, faville: 14, fumo: conFumo }); const p = new THREE.Object3D(); p.name = "presa"; p.position.y = 0.2; g.add(p); return g;
};
/** Camino di mattoni con il fuoco acceso, per interni: z è il muro a cui si appoggia, largo circa 1.8. */
export const camino = (dove: Dove, { acceso = true, ...o }: Posto & { acceso?: boolean } = {}) => {
  const g = G(dove, "camino", o), m = mattoni(), nero = materiale("#1b1512"), p = (w: number, h: number, d: number, x: number, y: number, z: number, k: THREE.Material) => metti(g, new THREE.BoxGeometry(w, h, d), k, x, y + h / 2, z); for (const x of [-1, 1]) p(0.42, 1.15, 0.5, x * 0.7, 0, 0.25, mattoni("#a65a42", [0.7, 1.9])); p(1.82, 0.34, 0.5, 0, 1.15, 0.25, mattoni("#a65a42", [3, 0.55])); p(1.0, 1.15, 0.04, 0, 0, 0.03, nero); p(2.0, 0.08, 0.75, 0, 0, 0.36, mattoni("#8a5444", [3, 0.2])); p(2.05, 0.09, 0.62, 0, 1.49, 0.29, legno("#5f3a22", [3, 1])); p(1.35, 1.9, 0.38, 0, 1.58, 0.19, m); const k = rng(4); for (let i = 0; i < 5; i++) { const t = metti(g, new THREE.CylinderGeometry(0.05, 0.055, 0.62, 14).rotateZ(Math.PI / 2), corteccia("#5a412d", [1, 1]), (k() - 0.5) * 0.06, 0.14 + Math.floor(i / 3) * 0.09, 0.2 + (i % 3) * 0.1); t.rotation.y = (k() - 0.5) * 0.35; } for (const x of [-0.24, 0.24]) p(0.03, 0.22, 0.4, x, 0.08, 0.3, materiale("#26262a", { metalness: 0.7, roughness: 0.5 })); if (acceso) fuoco(g, { y: 0.24, z: 0.3, r: 0.24, h: 0.62, luce: 2.4, fumo: false, faville: 16 }); return g;
};

// ================ TEMPO E ALTRO
const CADE_V = `
attribute vec4 seme; attribute vec4 caso; uniform float tempo, veloce, lungo, largo, neve; uniform vec3 area; uniform vec2 vento; varying vec2 u; varying float tinta;
void main() {
  u = uv; tinta = 0.45 + 0.55 * caso.x; float v = veloce * (0.8 + 0.4 * caso.y), t = area.y / v, e = fract(tempo / t + seme.x); vec3 giu = normalize(vec3(vento.x, -v, vento.y)), c = vec3((seme.y - 0.5) * area.x, area.y * (1.0 - e), (seme.z - 0.5) * area.z); c.xz += vento * e * t - vento * t * 0.5;
  if (neve > 0.5) { c.x += 0.22 * sin(tempo * (0.7 + caso.z) + caso.w * 20.0); c.z += 0.18 * cos(tempo * (0.6 + caso.w) + caso.z * 20.0); vec4 m = viewMatrix * modelMatrix * vec4(c, 1.0); m.xy += position.xy * largo * (0.5 + caso.x); gl_Position = projectionMatrix * m; }
  else { vec3 w = (modelMatrix * vec4(c, 1.0)).xyz, d = normalize(cross(giu, cameraPosition - w)); gl_Position = projectionMatrix * viewMatrix * vec4(w + d * position.x * largo - giu * position.y * lungo * (0.7 + 0.6 * caso.x), 1.0); }
}`;
const CADE_F = `uniform vec3 colore; uniform float opaco, neve; varying vec2 u; varying float tinta; void main() { vec2 p = (u - 0.5) * 2.0; float a = neve > 0.5 ? smoothstep(1.0, 0.35, length(p)) : (1.0 - p.x * p.x) * smoothstep(1.0, 0.3, abs(p.y)); a *= opaco * tinta; if (a < 0.01) discard; gl_FragColor = vec4(colore, a); }`;
const ANELLI_V = `attribute vec4 seme; uniform float tempo; uniform vec3 area; varying vec2 u; varying float eta; void main() { u = uv; float e = tempo * 1.9 + seme.x * 9.0; eta = fract(e); float k = floor(e); vec3 c = vec3((fract(seme.y + k * 0.618) - 0.5) * area.x, 0.012, (fract(seme.z + k * 0.377) - 0.5) * area.z); c.xz += position.xy * (0.03 + eta * 0.17); gl_Position = projectionMatrix * viewMatrix * modelMatrix * vec4(c, 1.0); }`;
const ANELLI_F = `uniform vec3 colore; uniform float opaco; varying vec2 u; varying float eta; void main() { float d = length(u - 0.5) * 2.0, a = smoothstep(0.62, 0.8, d) * smoothstep(1.0, 0.84, d) * (1.0 - eta) * opaco; if (a < 0.01) discard; gl_FragColor = vec4(colore, a); }`;
const cade = (dove: Dove, nome: string, n: number, neve: boolean, area: P3, vento: [number, number], u: Record<string, number>, colore: string, o: Posto) => { const g = G(dove, nome, o); posa(g, sciame(n, 3), new THREE.ShaderMaterial({ vertexShader: CADE_V, fragmentShader: CADE_F, transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { tempo: { value: 0 }, area: { value: v3(...area) }, vento: { value: new THREE.Vector2(...vento) }, neve: { value: neve ? 1 : 0 }, colore: { value: lin(colore) }, ...Object.fromEntries(Object.entries(u).map(([k, value]) => [k, { value }])) } }), 9); return g; };
/** Pioggia, con i cerchi delle gocce a terra. forza: 0.4 leggera, 1 normale, 2 diluvio. vento: [x, z]. */
export const pioggia = (dove: Dove, { forza = 1, area = [10, 7, 9], vento = [-0.9, 0], terra = true, ...o }: Posto & { forza?: number; area?: P3; vento?: [number, number]; terra?: boolean } = {}) => { const g = cade(dove, "pioggia", Math.round(1500 * forza), false, area, vento, { veloce: 9, lungo: 0.34, largo: 0.009, opaco: 0.42 }, "#dbe8f5", o); if (terra) posa(g, sciame(Math.round(170 * forza), 6), new THREE.ShaderMaterial({ vertexShader: ANELLI_V, fragmentShader: ANELLI_F, transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { tempo: { value: 0 }, area: { value: v3(...area) }, colore: { value: lin("#eef6ff") }, opaco: { value: 0.5 } } })); return g; };
/** Neve che cade piano. */
export const neve = (dove: Dove, { forza = 1, area = [11, 6, 9], vento = [0.25, 0], ...o }: Posto & { forza?: number; area?: P3; vento?: [number, number] } = {}) => cade(dove, "neve", Math.round(900 * forza), true, area, vento, { veloce: 0.75, lungo: 0, largo: 0.05, opaco: 0.95 }, "#ffffff", o);
/** Fulmine al fotogramma da, dal cielo (h) a terra in x, z, con il lampo che illumina la scena. */
export const fulmine = (dove: Dove, { da = 10, h = 12, seme = 1, ...o }: Posto & { da?: number; h?: number; seme?: number } = {}) => {
  const g = G(dove, "fulmine", o), r = rng(seme * 19 + 2), m = new THREE.MeshBasicMaterial({ color: new THREE.Color("#dfe9ff").multiplyScalar(5), transparent: true }), ramo = (a: THREE.Vector3, b: THREE.Vector3, w: number, liv: number) => { const P = [a]; const n = 14 - liv * 4, l = a.distanceTo(b); for (let i = 1; i < n; i++) P.push(a.clone().lerp(b, i / n).add(v3((r() - 0.5) * l * 0.13, (r() - 0.5) * l * 0.03, (r() - 0.5) * l * 0.08))); P.push(b); for (let i = 0; i < n; i++) { const d = P[i + 1].clone().sub(P[i]), c = new THREE.Mesh(new THREE.CylinderGeometry(w * (1 - ((i + 1) / n) * 0.6), w * (1 - (i / n) * 0.6), d.length() * 1.04, 6), m); c.position.copy(P[i]).addScaledVector(d, 0.5); c.quaternion.setFromUnitVectors(v3(0, 1, 0), d.normalize()); g.add(c); if (liv < 2 && r() < 0.32) ramo(P[i], P[i].clone().add(v3((r() - 0.5) * l * 0.5, -l * (0.14 + r() * 0.16), (r() - 0.5) * l * 0.2)), w * 0.5, liv + 1); } }; ramo(v3((r() - 0.5) * 2, h, 0), v3(0, 0, 0), h * 0.0055, 0); const l = new THREE.DirectionalLight("#cfdcff", 0); l.position.set(0, h, 4); g.add(l, l.target);
  g.userData.muovi = (f: number) => { const e = f - da, k = e < 0 || e > 14 ? 0 : [1, 0.8, 0.25, 0.1, 0.95, 0.7, 0.5, 0.35, 0.25, 0.18, 0.12, 0.08, 0.05, 0.03, 0.01][e]; m.opacity = Math.min(1, k * 1.3); g.children.forEach((c) => { if (c instanceof THREE.Mesh) c.visible = k > 0.09; }); l.intensity = k * 7; }; g.userData.muovi(0); return g;
};
/** Bolle: sott'acqua oppure di sapone, che salgono ondeggiando. */
export const bolle = (dove: Dove, { n = 30, area = [3, 3, 2], grandi = 0.06, sapone = false, ...o }: Posto & { n?: number; area?: P3; grandi?: number; sapone?: boolean } = {}) => { const g = G(dove, "bolle", o), r = rng(8), b = Array.from({ length: n }, (_, i) => { const m = new THREE.MeshPhysicalMaterial({ color: sapone ? ["#ffd9f2", "#d9f0ff", "#e8ffd9"][i % 3] : "#dff4ff", transparent: true, opacity: 0.28, roughness: 0.02, iridescence: sapone ? 1 : 0.2, iridescenceIOR: 1.4, envMapIntensity: 3, depthWrite: false }), p = metti(g, new THREE.SphereGeometry(grandi * (0.35 + r() * 0.9), 24, 18), m); p.castShadow = false; return { p, x: (r() - 0.5) * area[0], z: (r() - 0.5) * area[2], q: r(), v: 0.6 + r() * 0.8, k: r() * 6 }; }); g.userData.muovi = (f: number) => b.forEach(({ p, x, z, q, v, k }) => { const t = ((f / 30) * 0.16 * v + q) % 1; p.position.set(x + 0.12 * Math.sin(f * 0.05 * v + k), t * area[1], z + 0.1 * Math.cos(f * 0.04 * v + k)); p.scale.set(1 + 0.05 * Math.sin(f * 0.2 + k), 1 - 0.05 * Math.sin(f * 0.2 + k), 1).multiplyScalar(Math.min(1, t * 8, (1 - t) * 12)); }); g.userData.muovi(0); return g; };

// ================ CIELO
const NUVOLA_V = `
attribute vec3 centro; attribute vec4 caso; varying vec2 u; varying vec3 alea; varying float alta; uniform float tempo;
void main() { u = uv; alea = caso.yzw; alta = caso.w; vec4 m = viewMatrix * modelMatrix * vec4(centro, 1.0); float s = length(modelMatrix[0].xyz) * caso.x, g = caso.y * 6.283 + tempo * 0.012 * (caso.z - 0.5); m.xy += mat2(cos(g), sin(g), -sin(g), cos(g)) * position.xy * s; gl_Position = projectionMatrix * m; }`;
const NUVOLA_F = `
uniform sampler2D rumore; uniform vec3 luce, ombra, sole; uniform float tempo, opaco; varying vec2 u; varying vec3 alea; varying float alta;
float n(vec2 p) { return texture2D(rumore, p).r; }
void main() {
  vec2 p = (u - 0.5) * 2.0; float d = length(p); if (d > 1.0) discard; vec2 q = u * 0.55 + alea.xy * 9.0 + tempo * 0.0016; q += (vec2(n(q + 0.3), n(q.yx + 0.7)) - 0.5) * 0.1;
  float a = n(q), b = n(q * 2.1 + 0.2), c = n(q * 4.7 + 0.6), e = a * 0.5 + b * 0.32 + c * 0.18, dens = (1.0 - d * d) * (0.45 + 1.15 * e), al = smoothstep(0.2, 0.62, dens) * opaco; if (al < 0.004) discard;
  vec2 gr = vec2(n(q + vec2(0.014, 0.0)) - n(q - vec2(0.014, 0.0)), n(q + vec2(0.0, 0.014)) - n(q - vec2(0.0, 0.014)));
  vec3 N = normalize(vec3(p * 0.62 - gr * 2.3, sqrt(max(0.06, 1.0 - d * d)))); float l = dot(N, normalize(sole)) * 0.5 + 0.5;
  float k = clamp(0.62 * alta + 0.75 * (l - 0.42) + 0.22 * (e - 0.5), 0.0, 1.0); gl_FragColor = vec4(mix(ombra, luce, k), al);
}`;
/** Nuvola soffice con la base piatta e in ombra. w: larghezza; gonfia: 0.3 stratificata, 1 cumulo, 2 temporalesca. */
export const nuvola = (dove: Dove, { w = 5, gonfia = 1, colore = "#ffffff", ombra = "#9fb2c6", opaco = 0.92, sole = [0.45, 0.75, 0.5], seme = 1, ...o }: Posto & { w?: number; gonfia?: number; colore?: string; ombra?: string; opaco?: number; sole?: P3; seme?: number } = {}) => {
  const g = G(dove, "nuvola", o), r = rng(seme * 97 + 31), lobi = Array.from({ length: 7 }, (_, i) => { const t = (i / 6) * 2 - 1; return { x: t * w * 0.4 + (r() - 0.5) * w * 0.08, r: w * (0.1 + 0.13 * (1 - t * t) * (0.6 + r() * 0.7)) }; }), P: { p: P3; s: number; a: number }[] = [];
  for (const l of lobi) for (let i = 0; i < 24; i++) { const a = r() * 6.283, v = r() ** 0.7, q = l.r * (0.35 + 0.75 * r()), y = v * l.r * 1.5 * gonfia; P.push({ p: [l.x + Math.cos(a) * q, y, Math.sin(a) * q * 0.7], s: w * (0.13 + r() * 0.13) * (1.15 - v * 0.35), a: Math.min(1, 0.12 + y / (w * 0.3 * Math.max(0.5, gonfia))) }); }
  P.sort((a, b) => a.p[2] - b.p[2]); const q = new THREE.PlaneGeometry(1, 1), geo = new THREE.InstancedBufferGeometry(); geo.index = q.index; geo.setAttribute("position", q.attributes.position); geo.setAttribute("uv", q.attributes.uv); geo.setAttribute("centro", new THREE.InstancedBufferAttribute(new Float32Array(P.flatMap((c) => c.p)), 3)); geo.setAttribute("caso", new THREE.InstancedBufferAttribute(new Float32Array(P.flatMap((c) => [c.s, r(), r(), c.a])), 4)); geo.instanceCount = P.length;
  posa(g, geo, new THREE.ShaderMaterial({ vertexShader: NUVOLA_V, fragmentShader: NUVOLA_F, transparent: true, depthWrite: false, uniforms: { tempo: { value: 0 }, rumore: { value: RUMORE() }, luce: { value: lin(colore) }, ombra: { value: lin(ombra) }, sole: { value: v3(...sole) }, opaco: { value: opaco } } }), 1); return g;
};
/** Alone luminoso: sole, lune, lampioni. */
export const alone = (dove: Dove, { r = 1, colore = "#fff2cf", forza = 1, nucleo = 0.12, raggi = false, ...o }: Posto & { r?: number; colore?: string; forza?: number; nucleo?: number; raggi?: boolean } = {}) => {
  const c = document.createElement("canvas"); c.width = c.height = 256; const q = c.getContext("2d")!, s = q.createRadialGradient(128, 128, 0, 128, 128, 128); s.addColorStop(0, "rgba(255,255,255,1)"); s.addColorStop(nucleo, "rgba(255,255,255,1)"); s.addColorStop(nucleo * 1.25, "rgba(255,255,255,.42)"); s.addColorStop(0.36, "rgba(255,255,255,.12)"); s.addColorStop(0.65, "rgba(255,255,255,.03)"); s.addColorStop(1, "rgba(255,255,255,0)"); q.fillStyle = s; q.fillRect(0, 0, 256, 256);
  if (raggi) { const k = rng(4); q.globalCompositeOperation = "lighter"; for (let i = 0; i < 26; i++) { const a = k() * 6.283, l = 60 + k() * 62, b = 0.012 + k() * 0.03, e = q.createRadialGradient(128, 128, 10, 128, 128, l); e.addColorStop(0, "rgba(255,255,255,.12)"); e.addColorStop(1, "rgba(255,255,255,0)"); q.fillStyle = e; q.beginPath(); q.moveTo(128, 128); q.arc(128, 128, l, a - b, a + b); q.fill(); } }
  const t = new THREE.CanvasTexture(c), p = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, color: lin(colore).multiplyScalar(forza), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); p.scale.setScalar(r * 2); p.position.set(o.x ?? 0, o.y ?? 0, o.z ?? 0); p.renderOrder = 0; dove.add(p); return p;
};
const CIELI = {
  giorno: { c: ["#1f6fc4", "#6bb0e6", "#d3eaf8"], luce: "#ffffff", ombra: "#9db4cc", n: 8, gonfia: 1 }, alba: { c: ["#4f79b8", "#f0b9a0", "#ffe6bf"], luce: "#fff0e2", ombra: "#c59aa0", n: 7, gonfia: 0.7 },
  tramonto: { c: ["#3f4a8c", "#d8747a", "#ffc27a"], luce: "#ffd2a6", ombra: "#8d5a78", n: 9, gonfia: 0.7 }, notte: { c: ["#080c26", "#18224f", "#3a4a80"], luce: "#8f9fcf", ombra: "#1f294f", n: 6, gonfia: 0.7 },
  nuvoloso: { c: ["#8fa2b3", "#b3c0ca", "#dce3e8"], luce: "#eef1f3", ombra: "#8795a3", n: 20, gonfia: 0.6 }, tempesta: { c: ["#1d2530", "#434f5b", "#8a979f"], luce: "#8d99a5", ombra: "#262e39", n: 22, gonfia: 1.5 },
};
/** Cielo completo: sfumatura, velature, nuvole vere che scorrono, sole o luna. nuvole: quante. sole: false per toglierlo, o [x, y] nel cielo (x -20..20, y 0..45). */
export const cielo = (dove: Dove, { ora = "giorno", nuvole, sole = true, seme = 1 }: { ora?: keyof typeof CIELI; nuvole?: number; sole?: boolean | [number, number]; seme?: number } = {}) => {
  const g = gruppo(dove, "cielo", {}), K = CIELI[ora], r = rng(seme * 31 + 7), coperto = ora === "nuvoloso" || ora === "tempesta", t = disegnata("cielo2" + ora, () => {
    const c = document.createElement("canvas"); c.width = 2048; c.height = 1024; const q = c.getContext("2d")!, s = q.createLinearGradient(0, 0, 0, 512); s.addColorStop(0, K.c[0]); s.addColorStop(0.5, K.c[0]); s.addColorStop(0.83, K.c[1]); s.addColorStop(0.985, K.c[2]); s.addColorStop(1, K.c[2]); q.fillStyle = s; q.fillRect(0, 0, 2048, 1024);
    if (ora === "notte") { for (let i = 0; i < 1500; i++) { q.fillStyle = ["#ffffff", "#ffe9cf", "#cfe0ff"][i % 3]; q.globalAlpha = 0.25 + r() ** 2 * 0.75; q.beginPath(); q.arc(r() * 2048, r() * 480, 0.35 + r() ** 5 * 1.7, 0, 7); q.fill(); } q.globalAlpha = 1; }
    const v = document.createElement("canvas"); v.width = 768; v.height = 192; const k = v.getContext("2d")!, d = k.createImageData(768, 192), tinta = new THREE.Color(K.luce).convertLinearToSRGB(); for (let y = 0; y < 192; y++) for (let x = 0; x < 768; x++) { const a = x / 768, f = (u: number) => fbm(u * 0.011 + y * 0.012 + 40, y * 0.055 + 40 + 0.6 * fbm(u * 0.02 + 9, y * 0.02 + 9, 2, 3), 5, 21), n = f(x) * (1 - a) + f(x - 768) * a, m = Math.max(0, Math.min(1, (n - 0.5) / 0.26)); d.data.set([tinta.r * 255, tinta.g * 255, tinta.b * 255, m * m * (coperto ? 150 : 120) * Math.min(1, (192 - y) / 34)], (y * 768 + x) * 4); } k.putImageData(d, 0, 0); q.drawImage(v, 0, 0, 2048, 512); return c;
  }); const volta = new THREE.Mesh(new THREE.SphereGeometry(150, 64, 40), new THREE.MeshBasicMaterial({ map: t, side: THREE.BackSide, depthWrite: false })); volta.name = "volta"; volta.renderOrder = -10; g.add(volta);
  if (sole && !coperto) { const [x, y] = Array.isArray(sole) ? sole : { giorno: [12, 29], alba: [-10, 7], tramonto: [-9, 8], notte: [-11, 28] }[ora as "giorno"], z = -118; g.userData.astro = [x, y, z]; if (ora === "notte") { pianeta(g, { tipo: "luna", r: 3.6, x, y, z, gira: 0 }); alone(g, { x, y, z: z - 5, r: 17, colore: "#9db4ff", forza: 0.55, nucleo: 0.02 }); } else { const basso = ora !== "giorno"; alone(g, { x, y, z, r: basso ? 34 : 30, colore: basso ? "#ffb066" : "#fff1cf", forza: basso ? 1.5 : 1.7, nucleo: basso ? 0.15 : 0.1, raggi: true }); } }
  const n = nuvole ?? K.n; for (let i = 0; i < n; i++) { const z = -66 - r() * 42, k = -z / 30, x = (((i + 0.5) / n) * 2 - 1) * (coperto ? 26 : 23) * k + (r() - 0.5) * 7, alto = coperto ? 3.2 + ((i * 0.618) % 1) * 11 : 1.6 + ((i * 0.618) % 1) * 11, c = nuvola(g, { w: (coperto ? 9 + r() * 7 : 3.6 + r() * 5.2) * k, gonfia: K.gonfia * (0.75 + r() * 0.5), x, y: alto * k, z, colore: K.luce, ombra: K.ombra, seme: seme * 50 + i, sole: ora === "tramonto" || ora === "alba" ? [-0.35, 0.05, 0.7] : [0.45, 0.75, 0.5] }); c.userData.muovi = (f: number) => { c.position.x = x + f * (coperto ? 0.011 : 0.0055) * k; }; }
  return g;
};
const VORTICE_V = `
attribute vec4 seme; attribute vec4 caso; uniform float tempo, h, r0, r1; varying vec2 u; varying float eta; varying vec3 alea; varying float suolo; varying float grande;
void main() { u = uv; alea = caso.xyz; float q = fract(seme.x + tempo * 0.1), y = pow(q, 0.8); eta = 0.16 + 0.2 * caso.z + 0.62 * smoothstep(0.62, 1.0, y); float r = mix(r0, r1, pow(y, 2.6)) * (0.75 + 0.35 * caso.y), a = seme.y * 6.283 + tempo * mix(8.0, 2.6, y); vec3 c = vec3(cos(a) * r, y * h, sin(a) * r); c.x += sin(y * 3.4 + tempo * 0.7) * h * 0.075; c.z += cos(y * 2.7 + tempo * 0.5) * h * 0.05;
  float l = (0.55 + r * 1.15) * (0.7 + 0.6 * caso.w) * smoothstep(0.0, 0.05, q) * 1.0, s = length(modelMatrix[0].xyz), g = caso.x * 6.283 - tempo; vec4 m = viewMatrix * modelMatrix * vec4(c, 1.0); m.xy += mat2(cos(g), sin(g), -sin(g), cos(g)) * position.xy * l * s; suolo = 99.0; grande = 1.0; gl_Position = projectionMatrix * m; }`;
/** Tornado, y a terra. h: altezza. */
export const tornado = (dove: Dove, { h = 14, colore = "#8d8a86", ...o }: Posto & { h?: number; colore?: string } = {}) => { const g = G(dove, "tornado", o); posa(g, sciame(620, 4), new THREE.ShaderMaterial({ vertexShader: VORTICE_V, fragmentShader: SBUFFI_F, transparent: true, depthWrite: false, uniforms: { tempo: { value: 0 }, h: { value: h }, r0: { value: h * 0.022 }, r1: { value: h * 0.2 }, rumore: { value: RUMORE() }, chiaro: { value: lin(colore) }, scuro: { value: lin(colore).multiplyScalar(0.22) }, brace: { value: lin("#000000") }, opaco: { value: 0.6 }, piede: { value: -99 }, calore: { value: 0 }, morbido: { value: 0.9 } } })); for (let i = 0; i < 3; i++) polvere(g, { r: h * (0.1 + i * 0.035), x: (i - 1) * h * 0.06, colore: ["#8f7b60", "#7f6f5a", "#9a876a"][i], seme: i + 1 }); return g; };
/** Arcobaleno sullo sfondo. */
export const arcobaleno = (dove: Dove, { r = 32, z = -58, forza = 0.5, ...o }: Posto & { r?: number; forza?: number } = {}) => { const g = G(dove, "arcobaleno", { ...o, z }), c = document.createElement("canvas"); c.width = 128; c.height = 4; const q = c.getContext("2d")!, s = q.createLinearGradient(0, 0, 128, 0); [["0,0,0,0", 0], ["120,60,220,.5", 0.16], ["50,90,240,.8", 0.32], ["40,190,110,.9", 0.48], ["250,225,60,.95", 0.62], ["250,140,40,.95", 0.75], ["235,45,45,.85", 0.87], ["0,0,0,0", 1]].forEach(([k, a]) => s.addColorStop(a as number, `rgba(${k})`)); q.fillStyle = s; q.fillRect(0, 0, 128, 4); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; const a = new THREE.RingGeometry(r * 0.88, r, 120, 1, 0, Math.PI), u = a.attributes.uv, p = a.attributes.position; for (let i = 0; i < u.count; i++) u.setXY(i, (Math.hypot(p.getX(i), p.getY(i)) / r - 0.88) / 0.12, 0.5); const m = new THREE.Mesh(a, new THREE.MeshBasicMaterial({ map: t, transparent: true, opacity: forza, depthWrite: false })); m.renderOrder = 2; g.add(m); return g; };
/** Pozzanghera che riflette, con i cerchi delle gocce se piove. */
export const pozzanghera = (dove: Dove, { r = 0.6, piove = false, seme = 1, ...o }: Posto & { r?: number; piove?: boolean; seme?: number } = {}) => { const g = G(dove, "pozzanghera", o), k = rng(seme * 7), a = [k() * 6, k() * 6, k() * 6], s = new THREE.Shape(Array.from({ length: 60 }, (_, i) => { const t = (i / 60) * 6.283, q = r * (1 + 0.17 * Math.sin(t * 2 + a[0]) + 0.1 * Math.sin(t * 3 + a[1]) + 0.05 * Math.sin(t * 7 + a[2])); return new THREE.Vector2(Math.cos(t) * q, Math.sin(t) * q * 0.62); })), terra = metti(g, new THREE.ShapeGeometry(s).rotateX(-Math.PI / 2).scale(1.09, 1, 1.13), materiale("#4a3f33", { transparent: true, opacity: 0.55 }), 0, 0.006, 0); terra.castShadow = false; const p = metti(g, new THREE.ShapeGeometry(s).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ color: "#7f95a8", roughness: 0.03, metalness: 0.75, envMapIntensity: 2.4, bumpMap: RUMORE(), bumpScale: 0.25 }), 0, 0.011, 0); p.castShadow = false; if (piove) posa(g, sciame(26, 9), new THREE.ShaderMaterial({ vertexShader: ANELLI_V, fragmentShader: ANELLI_F, transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { tempo: { value: 0 }, area: { value: v3(r * 1.3, 0, r * 0.75) }, colore: { value: lin("#eef6ff") }, opaco: { value: 0.75 } } })).position.y = 0.012; return g; };
/** Il tempo che fa, in una riga: cielo, nuvole, precipitazioni, foschia. Per la luce della scena usa la stessa ora in Diorama ("temporale" e "pioggia" stanno bene con "notte" o "giorno"). lampi: fotogrammi dei fulmini. */
export const meteo = (dove: Dove, tipo: "sereno" | "poco nuvoloso" | "nuvoloso" | "pioggia" | "temporale" | "neve" | "nebbia" | "arcobaleno", { lampi = [12, 58], forza = 1, pozze = true }: { lampi?: number[]; forza?: number; pozze?: boolean } = {}) => {
  const g = gruppo(dove, "meteo", {}), bagnato = () => { if (pozze) for (const [x, z, r] of [[-1.1, 1.3, 0.55], [1.25, 0.4, 0.42], [0.35, 2.1, 0.38], [-2, -1.5, 0.6]]) pozzanghera(g, { x, z, r, piove: true, seme: Math.round(r * 100) }); };
  if (tipo === "sereno") cielo(g, { nuvole: 2 }); if (tipo === "poco nuvoloso") cielo(g); if (tipo === "nuvoloso") cielo(g, { ora: "nuvoloso" }); if (tipo === "arcobaleno") { cielo(g, { nuvole: 7, sole: false }); arcobaleno(g); }
  if (tipo === "pioggia") { cielo(g, { ora: "nuvoloso" }); pioggia(g, { forza }); nebbia(g, { z: -7, area: [22, 1.6, 6], densita: 0.6, colore: "#c3ced8" }); bagnato(); } if (tipo === "temporale") { cielo(g, { ora: "tempesta" }); pioggia(g, { forza: 1.8 * forza, vento: [-2.4, 0.3] }); nebbia(g, { z: -7, area: [22, 1.6, 6], densita: 0.6, colore: "#7f8c99" }); lampi.forEach((da, i) => fulmine(g, { da, x: [-3.5, 4, -7][i % 3], z: -26 - i * 5, h: 22, seme: i + 1 })); bagnato(); }
  if (tipo === "neve") { cielo(g, { ora: "nuvoloso" }); neve(g, { forza }); neve(g, { forza: forza * 0.8, z: -7, area: [20, 8, 7] }); nebbia(g, { z: -9, area: [24, 2, 6], densita: 0.6 }); } if (tipo === "nebbia") { cielo(g, { ora: "nuvoloso" }); nebbia(g, { z: -2.5, area: [16, 1.6, 7], densita: 1.3 * forza }); nebbia(g, { z: -11, area: [26, 4, 6], densita: 1.6 * forza }); } return g;
};
