// Scene 3D vere dentro lo stesso quadro dei disegni 2D: sottotitoli, testi e finitura restano uguali.
//   const m = mondo({ sfondo: "#0B1236" });  m.scene.add(...);  dentro disegna(): m.camera.position.set(...); m.disegna();
// Solo tempo e semi fissi: nessun orologio, nessun file esterno.
import * as THREE from "/node_modules/three/build/three.module.js";
import { st, c } from "./base.js";

export { THREE };

export function mondo({ sfondo = null, nebbia = null, fov = 35, esposizione = 1.1, ombre = true } = {}) {
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: !sfondo, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1);
  renderer.setSize(st.W, st.H, false);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = esposizione;
  renderer.shadowMap.enabled = ombre;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  const scene = new THREE.Scene();
  if (sfondo) scene.background = new THREE.Color(sfondo);
  if (nebbia) scene.fog = new THREE.Fog(nebbia[0], nebbia[1], nebbia[2]);
  const camera = new THREE.PerspectiveCamera(fov, st.W / st.H, .1, 400);
  return {
    scene, camera, renderer,
    /** Luce da studio: principale con ombre, riempimento freddo, controluce. */
    luci({ principale = "#FFF1D6", riempimento = "#7FA8FF", controluce = "#FFB37A", forza = 1 } = {}) {
      const p = new THREE.DirectionalLight(principale, 3 * forza); p.position.set(6, 10, 7); p.castShadow = ombre;
      p.shadow.mapSize.set(2048, 2048); Object.assign(p.shadow.camera, { left: -14, right: 14, top: 14, bottom: -14, near: 1, far: 50 }); p.shadow.bias = -.0004; p.shadow.radius = 5;
      const k = new THREE.DirectionalLight(controluce, 2.2 * forza); k.position.set(-7, 5, -8);
      scene.add(p, k, new THREE.HemisphereLight(riempimento, "#20183A", 1.1 * forza));
      return p;
    },
    /** Punto 3D in pixel del quadro, per agganciare un testo a un oggetto. */
    schermo(v) { const q = v.clone().project(camera); return [(q.x + 1) / 2 * st.W, (1 - q.y) / 2 * st.H]; },
    disegna() { renderer.render(scene, camera); c.drawImage(renderer.domElement, 0, 0, st.W, st.H); },
  };
}
