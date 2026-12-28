// Inquadratura "diorama": personaggi di carta in un modellino 3D, sopra il kit di cartoon-3d-short. render.py la copia in remotion/src/diorama.tsx.
//   <Diorama n={1} durata={durata} luce="tramonto" costruisci={(m) => {...}} attori={[...]} camera={[{ f: 0, pos: [0, 2.6, 6], guarda: [0, .9, 0] }, ...]} />
import React, { useEffect, useMemo, useState } from "react";
import * as THREE from "three";
import { AbsoluteFill, cancelRender, continueRender, delayRender, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { EffectComposer, N8AO } from "@react-three/postprocessing";
import { BlendFunction, BloomEffect, BrightnessContrastEffect, HueSaturationEffect, ToneMappingEffect, ToneMappingMode, VignetteEffect } from "postprocessing";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { FPS, H, parole, VERTICALE, W } from "./base";
import { Card } from "./kit3d/chars";
import { LensBlur } from "./kit3d/lensblur";
import { type Beat, rigPose, type Word } from "./kit3d/rig";
import { CHAR } from "./kit3d/shade";
import { carica, luceVera, stato } from "./risorse";
import { bodyFront, type Expr, frontRig, type FrontOpts, type Outfit, Pen } from "./kit3d/toon";

type P2 = [number, number];
type P3 = [number, number, number];
/** Un personaggio. I fotogrammi sono quelli dell'inquadratura, che riparte da 0. */
export type Attore = {
  vestito: Outfit; x: number; z: number; scala?: number;
  /** trapunta o borchie sulla giacca; senza, giacca liscia */
  stoffa?: "quilt" | "studs";
  gesti?: Beat[];                              // { f, R?, L?, lean?, look?, head?, ... }
  volti?: [number, Expr, number?][];           // [fotogramma, espressione, durata del passaggio]
  parla?: [number, number][];                  // intervalli in cui muove la bocca, a tempo con la voce
  cammina?: { da: number; al: number; x: number; z: number };  // arriva a (x, z), camminando
  posa?: Partial<FrontOpts>;                   // oggetto in mano e altro, sopra lo scheletro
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

/** Come Card, ma con la giacca liscia quando non è indicata una stoffa, e con un giornale che si regge a due mani. */
class Carta extends Card {
  liscia: boolean;
  constructor(m: THREE.Object3D, o: Outfit, stoffa?: "quilt" | "studs") { super(m, o, stoffa ?? "quilt"); this.liscia = !stoffa; }
  draw(opzioni: FrontOpts) {
    const legge = opzioni.prop === "newspaper";
    if (!this.liscia && !legge) return super.draw(opzioni); // con il giornale la giacca è comunque liscia: la stoffa finirebbe sulla carta
    const chiave = JSON.stringify(opzioni);
    if (chiave === this.key) return;
    this.key = chiave;
    const k = this.cv.width / 600, g = this.cv.getContext("2d")!;
    g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, this.cv.width, this.cv.height);
    g.setTransform(k, 0, 0, k, 0, this.cv.height - 1000 * k);
    const mani = maniGiornale(this.o, opzioni.hipX, opzioni.lean);
    bodyFront(new Pen(g), this.o, legge ? { ...opzioni, prop: null, ...mani } : opzioni);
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
};

const Dentro: React.FC<Proprieta & { inizio: number }> = ({ n, durata, costruisci, attori = [], camera: riprese, luce = "giorno", anima, sfocatura = 11, inizio }) => {
  const f = useCurrentFrame(), { camera, gl, scene } = useThree(), cam = camera as THREE.PerspectiveCamera;
  const L = typeof luce === "string" ? LUCI[luce] : luce;
  const { mondo, carte } = useMemo(() => {
    const m = new THREE.Group(), sole = new THREE.DirectionalLight(L.colore, L.forza);
    sole.position.set(...L.sole).multiplyScalar(2); sole.castShadow = true; sole.shadow.mapSize.set(4096, 4096); sole.shadow.bias = -0.0005; sole.shadow.normalBias = 0.03; sole.shadow.radius = 5;
    Object.assign(sole.shadow.camera, { left: -11, right: 11, top: 11, bottom: -11, near: 1, far: 50 });
    m.add(sole, sole.target, new THREE.HemisphereLight(L.cielo, L.terra, L.riempi));
    costruisci(m);
    return { mondo: m, carte: attori.map((a) => new Carta(m, a.vestito, a.stoffa)) };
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
  cam.position.set(...fra(a.pos, b.pos, k)); cam.lookAt(...fra(a.guarda, b.guarda, k));
  cam.fov = (a.fov ?? 40) + ((b.fov ?? 40) - (a.fov ?? 40)) * k; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  const punto = new THREE.Vector3(...fra(a.fuoco ?? a.guarda, b.fuoco ?? b.guarda, k));
  fx.lente.focus = Math.max(0.3, punto.sub(cam.position).dot(cam.getWorldDirection(new THREE.Vector3()))); fx.lente.cInf = sfocatura;
  // Qualcosa da riflettere: senza, oro e metallo sembrano plastica.
  scene.environment = useMemo(() => luceVera(typeof luce === "string" ? luce : "giorno") ?? new THREE.PMREMGenerator(gl).fromScene(new RoomEnvironment(), 0.04).texture, []); // eslint-disable-line react-hooks/exhaustive-deps
  scene.environmentIntensity = 0.35;
  scene.background = useMemo(() => new THREE.Color(L.sfondo), [L]);
  CHAR.uCharTint.value.set(...L.carta); CHAR.uCharShade.value = 0.88;

  attori.forEach((t, j) => {
    const suono: Word[] = parole(n).map((p): Word => [Math.round(p.start * FPS) - inizio, Math.max(3, Math.round((p.end - p.start) * FPS)), p.text.length > 6 ? 0.8 : 0.4])
      .filter(([w]) => w >= 0 && w < durata && (t.parla ?? []).some(([x, y]) => w >= x && w < y));
    const { fo } = rigPose(f, t.vestito, t.gesti ?? [], suono, t.volti ?? [[0, "neutral"]], j + 1);
    const c = t.cammina, q = c ? Math.max(0, Math.min(1, (f - c.da) / (c.al - c.da))) : 0, inCammino = !!c && f >= c.da && f < c.al;
    const x = c ? t.x + (c.x - t.x) * q : t.x, z = c ? t.z + (c.z - t.z) * q : t.z;
    const passo: Partial<FrontOpts> = inCammino ? { mode: "stroll", phase: (f - c.da) / 16, facing: c.x >= t.x ? 1 : -1, turn: 0.8, handR: undefined, handL: undefined, hipX: 0, sink: 0 } : {};
    const inMano = t.posa?.prop || t.posa?.arm ? { handR: undefined, handL: undefined } : {}; // oggetti e bracci del kit seguono pose loro
    carte[j].draw({ ...fo, seed: j + 3, ...inMano, ...t.posa, ...passo });
    carte[j].place(x, z, cam, t.scala ?? 1);
  });
  anima?.(f, mondo);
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
