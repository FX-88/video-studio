// Materiali, modelli e luci scaricati con /setup --hd-assets, e immagini in scene/images. render.py lo copia in remotion/src/risorse.ts e scrive accanto risorse.json.
// Ogni funzione ha una riserva: la stessa scena funziona anche senza niente di scaricato.
import * as THREE from "three";
import { staticFile } from "remotion";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { HDRLoader } from "three/examples/jsm/loaders/HDRLoader.js";
import elenco from "./risorse.json";

type Superficie = { colore: string; rilievo?: string; ruvido?: string };
const E = elenco as { superfici: Record<string, Superficie>; modelli: Record<string, string>; luci: Record<string, string>; immagini: Record<string, string> };
const texture = new Map<string, THREE.Texture>(), modelli = new Map<string, THREE.Object3D>(), luci = new Map<string, THREE.Texture>();

const prendi = async (file: string, colore: boolean) => {
  const t = await new THREE.TextureLoader().loadAsync(staticFile(file));
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; if (colore) t.colorSpace = THREE.SRGBColorSpace;
  texture.set(file, t);
};
export const stato = { pronto: ![E.superfici, E.modelli, E.luci, E.immagini].some((x) => Object.keys(x).length) };
/** Diorama aspetta questa promessa prima di costruire la scena. */
export const carica: Promise<void> = stato.pronto ? Promise.resolve() : Promise.all([
  ...Object.values(E.superfici).flatMap((s) => [prendi(s.colore, true), ...[s.rilievo, s.ruvido].filter((x): x is string => !!x).map((x) => prendi(x, false))]),
  ...Object.values(E.immagini).map((f) => prendi(f, true)),
  ...Object.entries(E.modelli).map(async ([k, f]) => { modelli.set(k, (await new GLTFLoader().loadAsync(staticFile(f))).scene); }),
  ...Object.entries(E.luci).map(async ([k, f]) => { const t = await new HDRLoader().loadAsync(staticFile(f)); t.mapping = THREE.EquirectangularReflectionMapping; luci.set(k, t); }),
]).then(() => { stato.pronto = true; });

/** Materiale fotografico, oppure la riserva. colore lo tinge e luce lo schiarisce: le foto sono più scure e spente della tavolozza dei personaggi. */
export const superficie = (id: string, riserva: THREE.Material, { rip = [1, 1], colore = "#ffffff", luce = 1.5 }: { rip?: [number, number]; colore?: string; luce?: number } = {}): THREE.Material => {
  const s = E.superfici[id]; if (!s) return riserva;
  const t = (f?: string) => { if (!f) return null; const c = texture.get(f)!.clone(); c.repeat.set(...rip); c.needsUpdate = true; return c; };
  return new THREE.MeshStandardMaterial({ map: t(s.colore), normalMap: t(s.rilievo), roughnessMap: t(s.ruvido), color: new THREE.Color(colore).multiplyScalar(luce) });
};
/** Modello pronto, alto quanto indicato e appoggiato a y; null se manca: "modello(...) ?? sedia(...)". */
export const modello = (dove: THREE.Object3D, id: string, { alto, x = 0, y = 0, z = 0, ry = 0 }: { alto: number; x?: number; y?: number; z?: number; ry?: number }) => {
  const m = modelli.get(id); if (!m) return null;
  const c = m.clone(), s = new THREE.Box3().setFromObject(c), k = alto / (s.max.y - s.min.y), g = new THREE.Group();
  c.position.set(-(s.min.x + s.max.x) / 2, -s.min.y, -(s.min.z + s.max.z) / 2); g.add(c);
  g.traverse((o) => { o.castShadow = o.receiveShadow = true; });
  g.name = id; g.scale.setScalar(k); g.position.set(x, y, z); g.rotation.y = ry; dove.add(g);
  return g;
};
/** Immagine di scene/images, senza estensione; null se manca. */
export const immagine = (nome: string) => texture.get(E.immagini[nome] ?? "") ?? null;
export const luceVera = (nome: string) => luci.get(nome) ?? null;
