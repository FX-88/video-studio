// Inquadratura "diorama": personaggi di carta in un modellino 3D, sopra il kit di cartoon-3d-short. render.py la copia in remotion/src/diorama.tsx.
//   <Diorama n={1} durata={durata} luce="tramonto" costruisci={(m) => {...}} attori={[...]} camera={[{ f: 0, pos: [0, 2.6, 6], guarda: [0, .9, 0] }, ...]} />
import React, { useEffect, useMemo, useState } from "react";
import * as THREE from "three";
import { AbsoluteFill, cancelRender, continueRender, delayRender, getInputProps, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { EffectComposer, N8AO } from "@react-three/postprocessing";
import { BlendFunction, BloomEffect, BrightnessContrastEffect, HueSaturationEffect, ToneMappingEffect, ToneMappingMode, VignetteEffect } from "postprocessing";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { FPS, H, parole, VERTICALE, W } from "./base";
import { Card, SU } from "./kit3d/chars";
import { LensBlur } from "./kit3d/lensblur";
import { type Beat, rigPose, type Word } from "./kit3d/rig";
import { CHAR } from "./kit3d/shade";
import { conPelle, type Panno, type Vestito, vesti } from "./costumi";
import { type Azione, camminata, conEmozioni, fatica, type Gambe, moto, muoviTenuta, nelDisegno, type Presa, prese, raggiungi, sospesi, type Tenuta } from "./peso";
import { carica, luceVera, stato } from "./risorse";
import { bodyFront, type Expr, frontRig, type FrontOpts, INK, type Outfit, Pen } from "./kit3d/toon";

type P2 = [number, number];
type P3 = [number, number, number];
/** Un personaggio. I fotogrammi sono quelli dell'inquadratura, che riparte da 0. */
export type Attore = {
  vestito: Vestito; x: number; z: number; scala?: number;
  /** altezza di ciò su cui sta: gradino, palco, carro */
  y?: number;
  /** trapunta o borchie sulla giacca; senza, giacca liscia */
  stoffa?: "quilt" | "studs";
  gesti?: Beat[];                              // { f, R?, L?, lean?, look?, head?, ... }
  volti?: [number, Expr, number?][];           // [fotogramma, espressione, durata del passaggio]
  parla?: [number, number][];                  // intervalli in cui muove la bocca, a tempo con la voce
  cammina?: { da: number; al: number; x: number; z: number };  // arriva a (x, z), camminando
  posa?: Partial<FrontOpts>;                   // oggetto in mano e altro, sopra lo scheletro
  azioni?: Azione[];                           // salta, spinta, cade: con gravità e rimbalzo
  oggetti?: Presa[];                           // oggetti della scena che tiene, porta o spinge, per nome
};
export type Ripresa = { f: number; pos: P3; guarda: P3; fov?: number; fuoco?: P3 };
type Luce = { sole: P3; colore: string; forza: number; cielo: string; terra: string; riempi: number; sfondo: string; carta: P3 };
/** Il sole è una direzione: da dove arriva la luce. */
export const LUCI: Record<"giorno" | "tramonto" | "notte" | "interno", Luce> = {
  giorno: { sole: [5, 9, 6], colore: "#fff0d8", forza: 3.2, cielo: "#cfe6ff", terra: "#a08a6a", riempi: 1.3, sfondo: "#9cc8ee", carta: [1, 0.98, 0.95] },
  tramonto: { sole: [7, 5, 5], colore: "#ffbf80", forza: 3.6, cielo: "#ffd9c0", terra: "#8a5a48", riempi: 1.1, sfondo: "#f2a878", carta: [1, 0.93, 0.84] },
  notte: { sole: [-5, 8, 5], colore: "#9db8ff", forza: 2.4, cielo: "#8a9ce0", terra: "#4a4870", riempi: 2, sfondo: "#34407a", carta: [0.82, 0.87, 1] },
  interno: { sole: [4, 7, 7], colore: "#ffdcae", forza: 2.6, cielo: "#ffe9cf", terra: "#7a5a44", riempi: 1.2, sfondo: "#3a2a26", carta: [1, 0.95, 0.88] },
};

// ---------------- costruzione del modellino
export const materiale = (colore: string, altro: THREE.MeshStandardMaterialParameters = {}) => new THREE.MeshStandardMaterial({ color: colore, roughness: 0.85, ...altro });
/** Aggiunge un solido con le sue ombre. y è il centro. */
export const metti = (dove: THREE.Object3D, forma: THREE.BufferGeometry, m: THREE.Material | string, x = 0, y = 0, z = 0) => {
  const o = new THREE.Mesh(forma, typeof m === "string" ? materiale(m) : m);
  o.position.set(x, y, z); o.castShadow = o.receiveShadow = true;
  dove.add(o);
  return o;
};
/** Blocco dagli spigoli morbidi, appoggiato a y: è ciò che fa sembrare tutto un modellino. */
export const blocco = (dove: THREE.Object3D, w: number, h: number, d: number, m: THREE.Material | string, x = 0, y = 0, z = 0, raggio = 0.05) =>
  metti(dove, new RoundedBoxGeometry(w, h, d, 3, Math.min(raggio, w / 2.1, h / 2.1, d / 2.1)), m, x, y + h / 2, z);

// ---------------- personaggi
/** Le due mani che reggono il giornale aperto, ai lati del busto. */
const maniGiornale = (o: Outfit, hipX = 0, lean = 0): Pick<FrontOpts, "handR" | "handL"> => {
  const r = frontRig(o), x = 300 + hipX + Math.sin((lean * Math.PI) / 180) * r.torsoH * 0.6, y = r.chin + 0.62 * r.HH, l = r.Ta + 24 * r.u;
  return { handR: [x + l, y], handL: [x - l, y] };
};
/** Giornale aperto, davanti al busto e sotto il mento. Quello del kit resta incollato al petto, con le braccia giù. */
const giornale = (p: Pen, o: Outfit, [xr, y]: P2, [xl]: P2) => {
  const { u, HH, chin } = frontRig(o), cx = (xl + xr) / 2, su = chin + 0.12 * HH, giu = su + 1.02 * HH, piega = 7 * u;
  for (const s of [-1, 1]) {
    const bordo = s < 0 ? xl : xr, q = (a: number, b: number): P2 => [cx + (bordo - cx) * a, su + (giu - su) * b + piega * (1 - a)]; // a: 0 piega, 1 bordo
    p.poly([q(0, 0), q(1, 0), q(1, 1), q(0, 1)], s < 0 ? "#f4eedd" : "#e9e1cc", 2.6 * u);
    p.band([q(0.12, 0.1), q(0.88, 0.1)], "#2a2228", 7 * u, 0);
    if (s > 0) p.poly([q(0.14, 0.22), q(0.86, 0.22), q(0.86, 0.52), q(0.14, 0.52)], "#6d6468", 1.4 * u);
    for (let i = s > 0 ? 5 : 0; i < 9; i++) for (const [a, b] of [[0.12, 0.46], [0.54, 0.88]]) p.stroke([q(a, 0.24 + i * 0.08), q(b, 0.24 + i * 0.08)], 1.8 * u, "#857b7b");
  }
  for (const x of [xl, xr]) p.dot(x, y, 6.5 * u);
};

type Disegno = FrontOpts & { gambe?: Gambe; panno?: Panno };
/** Ombra morbida sotto i piedi: è ciò che incolla la figura al terreno. */
let MACCHIA: THREE.Texture | null = null;
const macchia = () => { if (MACCHIA) return MACCHIA; const c = document.createElement("canvas"); c.width = c.height = 128; const g = c.getContext("2d")!, s = g.createRadialGradient(64, 64, 4, 64, 64, 64); s.addColorStop(0, "rgba(20,12,24,.75)"); s.addColorStop(0.45, "rgba(20,12,24,.4)"); s.addColorStop(1, "rgba(20,12,24,0)"); g.fillStyle = s; g.fillRect(0, 0, 128, 128); return (MACCHIA = new THREE.CanvasTexture(c)); };
/** Come Card, ma con la giacca liscia quando non è indicata una stoffa, e con un giornale che si regge a due mani. */
class Carta extends Card {
  liscia: boolean; ombra: THREE.Mesh; pugni: THREE.Mesh[];
  constructor(m: THREE.Object3D, o: Vestito, stoffa?: "quilt" | "studs") {
    super(m, conPelle(o), stoffa ?? "quilt"); this.liscia = !stoffa; this.mesh.rotation.order = "YXZ"; this.mesh.userData.carta = true;
    this.ombra = new THREE.Mesh(new THREE.PlaneGeometry(1.15, 0.85).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: macchia(), transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 })); m.add(this.ombra);
    this.pugni = [0, 1].map(() => { const p = new THREE.Mesh(new THREE.SphereGeometry(5.8 * frontRig(o).u * SU, 18, 14), new THREE.MeshBasicMaterial({ color: INK })); p.visible = false; m.add(p); return p; });
  }
  /** In piedi a (x, y, z), con il balzo, l'inclinazione in avanti e la caduta di lato. */
  metti(x: number, y: number, z: number, cam: THREE.Camera, scala: number, m: { y: number; inclina: number; ruota: number }) {
    this.place(x, z, cam, scala); const a = (m.ruota * Math.PI) / 180;
    this.mesh.position.y = y + m.y + Math.abs(Math.sin(a)) * 0.35 * scala; this.mesh.rotation.x = (m.inclina * Math.PI) / 180; this.mesh.rotation.z = a; this.mesh.updateMatrixWorld(true);
    const k = 1 / (1 + m.y * 2.2); this.ombra.position.set(x - Math.sin(a) * 0.75 * scala, y + 0.012, z + 0.04); this.ombra.rotation.y = this.mesh.rotation.y; this.ombra.scale.set(scala * (0.75 + 0.25 * k + Math.abs(Math.sin(a)) * 0.9), 1, scala); (this.ombra.material as THREE.MeshBasicMaterial).opacity = k;
  }
  draw(opzioni: Disegno) {
    const legge = opzioni.prop === "newspaper";
    if (!this.liscia && !legge && !(this.o as Vestito).costume && !(this.o as Vestito).mantello) { if (JSON.stringify(opzioni) !== this.key) vesti(new Pen(this.cv.getContext("2d")!), this.o, { ...opzioni, gambe: opzioni.gambe }); return super.draw(opzioni); } // con il giornale la giacca è comunque liscia: la stoffa finirebbe sulla carta
    const chiave = JSON.stringify(opzioni);
    if (chiave === this.key) return;
    this.key = chiave;
    const k = this.cv.width / 600, g = this.cv.getContext("2d")!;
    g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, this.cv.width, this.cv.height);
    g.setTransform(k, 0, 0, k, 0, this.cv.height - 1000 * k);
    const mani = maniGiornale(this.o, opzioni.hipX, opzioni.lean);
    const penna = new Pen(g), dopo = vesti(penna, this.o, opzioni); bodyFront(penna, this.o, legge ? { ...opzioni, prop: null, ...mani } : opzioni); dopo();
    if (legge) giornale(new Pen(g), this.o, mani.handR!, mani.handL!);
    g.setTransform(1, 0, 0, 1, 0, 0);
    // Margine di carta bianca e bordo tagliato, come nell'originale.
    const tinta = (colore: string) => {
      const c = document.createElement("canvas"); c.width = this.cv.width; c.height = this.cv.height;
      const q = c.getContext("2d")!; q.drawImage(this.cv, 0, 0); q.globalCompositeOperation = "source-in"; q.fillStyle = colore; q.fillRect(0, 0, c.width, c.height);
      return c;
    };
    const bianca = tinta("#fffaf0"), grigia = tinta("#8e8272");
    g.save(); g.globalCompositeOperation = "destination-over";
    for (const [img, r] of [[bianca, 3.5], [bianca, 7], [grigia, 8.6]] as const)
      for (let i = 0; i < 32; i++) g.drawImage(img, Math.cos((i / 16) * Math.PI) * r * k, Math.sin((i / 16) * Math.PI) * r * k);
    g.restore();
    this.tex.needsUpdate = true;
  }
}

const morbido = (t: number) => { const u = Math.max(0, Math.min(1, t)); return u * u * (3 - 2 * u); };
const fra = (a: P3, b: P3, k: number): P3 => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k];

type Proprieta = {
  n: number; durata: number; costruisci: (mondo: THREE.Group) => void; attori?: Attore[]; camera: Ripresa[];
  luce?: keyof typeof LUCI | Luce; anima?: (f: number, mondo: THREE.Group) => void;
  /** 0 = tutto a fuoco, 15 = modellino visto da vicino */
  sfocatura?: number;
  /** la camera trema per un urto: esplosione, crollo, oggetto pesante che cade. forza 0-1 */
  scosse?: { f: number; forza?: number }[];
};

const Dentro: React.FC<Proprieta & { inizio: number }> = ({ n, durata, costruisci, attori = [], camera: riprese, luce = "giorno", anima, sfocatura = 11, scosse = [], inizio }) => {
  const f = useCurrentFrame(), { camera, gl, scene } = useThree(), cam = camera as THREE.PerspectiveCamera;
  const L = typeof luce === "string" ? LUCI[luce] : luce;
  const { mondo, carte, tenute } = useMemo(() => {
    const m = new THREE.Group(), sole = new THREE.DirectionalLight(L.colore, L.forza);
    sole.position.set(...L.sole).multiplyScalar(2); sole.castShadow = true; sole.shadow.mapSize.set(4096, 4096); sole.shadow.bias = -0.0005; sole.shadow.normalBias = 0.03; sole.shadow.radius = 5;
    Object.assign(sole.shadow.camera, { left: -11, right: 11, top: 11, bottom: -11, near: 1, far: 50 });
    m.add(sole, sole.target, new THREE.HemisphereLight(L.cielo, L.terra, L.riempi));
    costruisci(m);
    m.updateMatrixWorld(true);
    const tenute = attori.map((a) => (a.oggetti ?? []).map((p): Tenuta => { const o = m.getObjectByName(p.nome); if (!o) throw new Error(`segmento ${n}: nessun oggetto si chiama "${p.nome}" (dagli un name)`); return { o, p, riposo: o.getWorldPosition(new THREE.Vector3()) }; }));
    if ((getInputProps() as { prova?: boolean }).prova) for (const s of sospesi(m, attori.map((a) => ({ x: a.x, y: a.y ?? 0, z: a.z, va: a.cammina, tiene: a.oggetti?.map((p) => p.nome) })))) console.error(`segmento ${n}: ${s}`);
    return { mondo: m, tenute, carte: attori.map((a) => new Carta(m, a.vestito, a.stoffa)) };
  }, []); // eslint-disable-line react-hooks/exhaustive-deps
  const fx = useMemo(() => ({
    lente: new LensBlur({ maxCoC: 30, nearScale: 1.4 }),
    alone: new BloomEffect({ blendFunction: BlendFunction.ADD, intensity: 0.7, luminanceThreshold: 1.0, luminanceSmoothing: 0.25, mipmapBlur: true, levels: 6, radius: 0.7 }),
    toni: new ToneMappingEffect({ mode: ToneMappingMode.NEUTRAL }), colore: new HueSaturationEffect({ saturation: 0 }),
    contrasto: new BrightnessContrastEffect({ contrast: 0.02 }), bordi: new VignetteEffect({ offset: 0.3, darkness: 0.45 }),
  }), []);
  useEffect(() => () => { fx.lente.dispose(); mondo.traverse((o) => { if (o instanceof THREE.Mesh) o.geometry.dispose(); }); }, [fx, mondo]);
  // La lente sta prima di N8AO: al contrario sfoca anche i personaggi a fuoco (bible/modes/pbr.md).
  const finitura = useMemo(() => (
    <EffectComposer multisampling={4}>
      <primitive object={fx.lente.pre} dispose={null} />
      <primitive object={fx.lente.main} dispose={null} />
      <N8AO aoRadius={0.8} distanceFalloff={0.6} intensity={2} aoSamples={16} denoiseSamples={8} denoiseRadius={8} />
      <primitive object={fx.alone} dispose={null} />
      <primitive object={fx.toni} dispose={null} />
      <primitive object={fx.colore} dispose={null} />
      <primitive object={fx.contrasto} dispose={null} />
      <primitive object={fx.bordi} dispose={null} />
    </EffectComposer>
  ), [fx]);

  const i = riprese.filter((r) => r.f <= f).length - 1, a = riprese[i], b = riprese[i + 1] ?? a;
  const k = b === a ? 0 : morbido((f - a.f) / (b.f - a.f));
  const urto: P3 = [0, 0, 0]; for (const { f: s, forza = 0.5 } of scosse) if (f >= s) { const q = f - s, v = 0.09 * forza * Math.exp(-q / 7); urto[0] += v * Math.sin(q * 2.3 + 0.6); urto[1] += v * Math.cos(q * 2.9); }
  cam.position.set(...fra(a.pos, b.pos, k)); cam.lookAt(...fra(a.guarda, b.guarda, k)); cam.position.add(new THREE.Vector3(...urto));
  cam.fov = (a.fov ?? 40) + ((b.fov ?? 40) - (a.fov ?? 40)) * k; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  const punto = new THREE.Vector3(...fra(a.fuoco ?? a.guarda, b.fuoco ?? b.guarda, k));
  fx.lente.focus = Math.max(0.3, punto.sub(cam.position).dot(cam.getWorldDirection(new THREE.Vector3()))); fx.lente.cInf = sfocatura;
  // Qualcosa da riflettere: senza, oro e metallo sembrano plastica.
  scene.environment = useMemo(() => luceVera(typeof luce === "string" ? luce : "giorno") ?? new THREE.PMREMGenerator(gl).fromScene(new RoomEnvironment(), 0.04).texture, []); // eslint-disable-line react-hooks/exhaustive-deps
  scene.environmentIntensity = 0.35;
  scene.background = useMemo(() => new THREE.Color(L.sfondo), [L]);
  CHAR.uCharTint.value.set(...L.carta); CHAR.uCharShade.value = 0.88;

  anima?.(f, mondo); // prima gli oggetti, poi le mani che li seguono
  attori.forEach((t, j) => {
    const suono: Word[] = parole(n).map((p): Word => [Math.round(p.start * FPS) - inizio, Math.max(3, Math.round((p.end - p.start) * FPS)), p.text.length > 6 ? 0.8 : 0.4])
      .filter(([w]) => w >= 0 && w < durata && (t.parla ?? []).some(([x, y]) => w >= x && w < y));
    const scala = t.scala ?? 1, volti = t.volti ?? [[0, "neutral"]], guarda = [...(t.gesti ?? [])].reverse().find((b) => b.look && b.f <= f)?.look, verso = guarda ? Math.sign(guarda) : t.x > 0 ? -1 : 1, seme = j + 3;
    const { fo } = rigPose(f, t.vestito, conEmozioni(volti, t.gesti ?? [], verso), suono, volti, j + 1), m = moto(f, volti, t.azioni ?? [], verso), carta = carte[j], R = frontRig(t.vestito, seme);
    const peso = Math.max(0, ...tenute[j].map(({ p }) => (p.modo === "tiene" || !p.modo || f < (p.da ?? 0) || f > (p.al ?? 1e9) ? 0 : fatica(p.peso)))), c = t.cammina;
    const destra = new THREE.Vector3(1, 0, 0).applyQuaternion(cam.quaternion), lato = c ? new THREE.Vector3(c.x - t.x, 0, c.z - t.z).normalize().dot(destra.setY(0).normalize()) : 0;
    const w = c ? camminata(c, t.x, t.z, f, lato, scala, peso) : null, inCammino = !!w && w.vel > 0;
    const x = (w?.x ?? t.x) + m.x, z = w?.z ?? t.z, y = t.y ?? 0;
    const o: Disegno = { ...fo, seed: seme, gambe: m.gambe ?? w?.gambe ?? { D: [0, 0, 0], S: [0, 0, 0], ginocchio: 0 } };
    o.lean = (fo.lean ?? 0) + m.lean + (w?.lean ?? 0); o.sink = Math.max(-6, (fo.sink ?? 0) + m.sink + (w?.sink ?? 0)); o.shoulder = fo.shoulder ?? 0; o.headTilt = (fo.headTilt ?? 0) + m.testa;
    const segui = ([a, b]: P2): P2 => { const r = (((o.lean ?? 0) - (fo.lean ?? 0)) * Math.PI) / 180, dx = a - 300, dy = b - R.hipY; return [300 + dx * Math.cos(r) - dy * Math.sin(r) + m.mani[0], R.hipY + dx * Math.sin(r) + dy * Math.cos(r) + (o.sink ?? 0) - (fo.sink ?? 0) + m.mani[1]]; };
    o.handR = segui(fo.handR!); o.handL = segui(fo.handL!);
    if (inCammino) { // le braccia oscillano contro le gambe
      const q = w.vel, s = Math.sin(6.2832 * w.giri), giu = (l: number, a: number): P2 => { const [hx, hy] = segui(R.rest(l)); return [hx + a * 30 * R.u * lato + l * 4 * R.u, hy - Math.abs(a) * 9 * R.u]; }, mischia = (a: P2, b: P2): P2 => [a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q];
      o.handR = mischia(o.handR, giu(1, -s)); o.handL = mischia(o.handL, giu(-1, s)); o.hipX = (fo.hipX ?? 0) * (1 - q); o.facing = lato >= 0 ? 1 : -1; o.turn = 0.8 * q * Math.min(1, Math.abs(lato) * 1.6);
    }
    if (m.trema) o.hipX = (o.hipX ?? 0) + m.trema * 2.4 * R.u * Math.sin(f * 2.5);
    if (t.posa?.prop || t.posa?.arm) { o.handR = o.handL = undefined; } // oggetti e bracci del kit seguono pose loro
    carta.metti(x, y, z, cam, scala, m); carta.pugni.forEach((p) => { p.visible = false; });
    for (const tenuta of tenute[j]) {
      const { k, carico } = muoviTenuta(tenuta, f, { x, y: y + m.y, z, prima: c && tenuta.p.da ? (({ x: a, z: b }) => [a, b] as P2)(camminata(c, t.x, t.z, tenuta.p.da, lato, scala, peso)) : [t.x, t.z] }, cam, w ? -(w.sink * SU) * 0.8 : 0);
      if (k <= 0) continue;
      const chi = new THREE.Vector3(x, y, z), [sx, dx] = prese(tenuta.o, cam, chi, tenuta.p.modo), due = tenuta.p.mani === "due" || (!tenuta.p.mani && (tenuta.p.modo === "porta" || tenuta.p.modo === "spinge" || sx.distanceTo(dx) > 0.02)), pd = nelDisegno(carta.mesh, dx, cam), ps = nelDisegno(carta.mesh, sx, cam);
      const mani: { lato: number; p: P2; w: THREE.Vector3 }[] = due ? [{ lato: 1, p: pd, w: dx }, { lato: -1, p: ps, w: sx }] : (tenuta.p.mani ?? (pd[0] > 300 ? "R" : "L")) === "R" ? [{ lato: 1, p: ps, w: sx }] : [{ lato: -1, p: pd, w: dx }];
      const giu = raggiungi(t.vestito, seme, mani, o.hipX ?? 0, o.sink ?? 0), spinge = tenuta.p.modo === "spinge" ? Math.sign(mani[0].p[0] - 300) * 9 : 0;
      o.sink = (o.sink ?? 0) + (giu.sink - (o.sink ?? 0)) * k + carico * 20; o.shoulder = (o.shoulder ?? 0) - carico * 14; o.lean = (o.lean ?? 0) + ((spinge ? Math.max(-17, Math.min(17, giu.lean * 0.4 + spinge * (0.6 + carico))) : giu.lean) - (due ? 0 : mani[0].lato * carico * 9)) * k; if (carico > 0.6) o.hipX = (o.hipX ?? 0) + (carico - 0.6) * 4 * Math.sin(f * 2.1);
      if (k > 0.98 && !giu.arriva && (getInputProps() as { prova?: boolean }).prova) console.error(`segmento ${n}: le mani non arrivano a "${tenuta.p.nome}" (fotogramma ${f} dell'inquadratura): avvicina il personaggio o l'oggetto`);
      for (const h of mani) { const q = h.lato > 0 ? o.handR : o.handL, da: P2 = q ?? R.rest(h.lato), v: P2 = [da[0] + (h.p[0] - da[0]) * k, da[1] + (h.p[1] - da[1]) * k]; if (h.lato > 0) o.handR = v; else o.handL = v; if (k > 0.9 && giu.arriva) { const g = carta.pugni[h.lato > 0 ? 0 : 1]; g.visible = true; g.scale.setScalar(scala); g.position.copy(h.w).addScaledVector(cam.position.clone().sub(h.w).normalize(), 0.035); } }
    }
    if (t.vestito.costume || t.vestito.mantello) { // la stoffa insegue il corpo: media dei fotogrammi passati, più il peso che la riporta in verticale
      const dove = (q: number) => { const n = moto(q, volti, t.azioni ?? [], verso), v = c ? camminata(c, t.x, t.z, q, lato, scala, peso) : null, p = new THREE.Vector3((v?.x ?? t.x) + n.x, 0, v?.z ?? t.z); return [p.dot(destra), n.y, (n.ruota * Math.PI) / 180]; }, ora = dove(f), S = [0, 0, 0]; let tot = 0;
      for (let i = 1; i <= 14; i++) { const k = Math.exp(-i / 4.5), p = dove(Math.max(0, f - i)); tot += k; for (let q = 0; q < 3; q++) S[q] += k * p[q]; }
      const px = SU * scala, dx = (S[0] / tot - ora[0]) / px, dy = (S[1] / tot - ora[1]) / px, giro = ora[2] - S[2] / tot, a = ora[2] - ((o.lean ?? 0) * Math.PI) / 180, L = 380, stringi = (v: number, m: number) => m * Math.tanh(v / m);
      o.panno = { x: stringi(dx * 1.15, 95) - Math.sin(a) * L * (Math.abs(ora[2]) > 0.6 ? 0.16 : 0.5) - giro * L * 0.35, y: Math.max(-85, Math.min(10, -dy * 0.8)) + (Math.cos(a) - 1) * L * 0.16, onda: 2.5 + Math.min(11, Math.abs(dx) * 0.14 + Math.abs(dy) * 0.1), f };
    }
    carta.draw({ ...o, ...t.posa });
  });
  return <><primitive object={mondo} dispose={null} />{finitura}</>;
};

/** inizio: il "da" dell'inquadratura, serve solo con "parla". */
export const Diorama: React.FC<Proprieta & { inizio?: number }> = (p) => {
  if (p.camera[0]?.f !== 0 || p.camera.some((r, i) => i > 0 && r.f <= p.camera[i - 1].f)) throw new Error(`segmento ${p.n}: la prima ripresa di camera ha f: 0 e le altre seguono in ordine`);
  const [pronto, segna] = useState(stato.pronto), [attesa] = useState(() => (stato.pronto ? null : delayRender("risorse")));
  useEffect(() => { if (!pronto) carica.then(() => segna(true)).catch(cancelRender); else if (attesa !== null) continueRender(attesa); }, [pronto, attesa]);
  if (!pronto) return <AbsoluteFill />;
  return (
    <AbsoluteFill>
      <ThreeCanvas width={W} height={H} shadows="soft" gl={{ antialias: false, stencil: false, powerPreference: "high-performance" }} camera={{ fov: VERTICALE ? 46 : 36, near: 0.1, far: 300 }}>
        <Dentro {...p} inizio={p.inizio ?? 0} />
      </ThreeCanvas>
    </AbsoluteFill>
  );
};
