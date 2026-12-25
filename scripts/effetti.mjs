// Crea gli effetti sonori in codice, con il sintetizzatore di music-engine (nessun file di terzi, nessun diritto da pagare).
// Uso: node effetti.mjs <cartella>   scrive un WAV per effetto e picchi.json (istante del punto più forte, in secondi)
import fs from "node:fs";
import path from "node:path";
import { studio, freeverb, SR } from "../vendor/music-engine/skills/short-editing/engine/lib/dsp.js";

const hz = (m) => 440 * 2 ** ((m - 69) / 12);
// [durata, riverbero 0-1, disegno]. Ogni suono unisce più strati: attacco, corpo e coda.
const RICETTE = {
  whoosh: [1.0, .5, (s) => { s.swish(.02, .62, .5, { p0: -.7, p1: .7, f0: 260, f1: 3400, pk: .55 }); s.air(.06, .6, .4); }],
  paper_flip: [.7, .25, (s) => { s.swish(.02, .26, .5, { p0: -.3, p1: .3, f0: 900, f1: 4200 }); s.thud(.24, .25); }],
  pop: [.5, .35, (s) => { s.pop(.01, 620, .5); s.pop(.012, 1240, .16); s.tap(.008, .25); }],
  click: [.2, .1, (s) => s.tap(.01, .6)],
  keystroke: [.7, .1, (s) => [0, .09, .2, .28, .41, .5].forEach((t) => s.key(.01 + t, .5))],
  marker: [.7, .15, (s) => { s.marker(.02, .42, .5); s.scratch(.03, .38, .3); }],
  chime: [2.6, .9, (s) => [72, 76, 79, 84].forEach((m, i) => s.bell(.01 + i * .07, hz(m), .2, i % 2 ? .3 : -.3, .8))],
  radar_ping: [2.4, 1, (s) => s.bell(.01, hz(76), .35, 0, .7)],
  data_tick: [1.2, .2, (s) => { for (let i = 0; i < 14; i++) s.tick(.01 + 1.05 * (i / 14) ** .8, 2100 + 60 * i, .3, i % 2 ? .25 : -.25); }],
  shutter: [.4, .15, (s) => s.shutter(.01, .7)],
  glitch: [.5, .2, (s) => [0, .05, .08, .15, .21, .24].forEach((t, i) => { s.tick(.01 + t, 700 + 900 * (i % 3), .4); s.tap(.01 + t, .4); })],
  stamp: [1.0, .45, (s) => { s.thud(.01, 1.1); s.tom(.01, .7, 85); s.snap(.012, .35); }],
  impact: [2.6, 1, (s) => { s.tom(.01, 1.3, 58); s.thud(.01, 1.2); s.kick(.01, 1.2); s.swish(.0, .9, .22, { f0: 1800, f1: 260, pk: .04 }); s.bell(.01, hz(48), .1, 0, 1); }],
  sub_drop: [1.6, .5, (s) => { s.tom(.01, 1.2, 62); s.kick(.01, 1.1); }],
  riser: [2.0, .4, (s) => { s.swish(.0, 1.95, .5, { p0: -.5, p1: .5, f0: 240, f1: 5200, pk: .93 }); for (let i = 0; i < 24; i++) s.tick(1.9 * (i / 24) ** .6, 500 + 70 * i, .05 + .004 * i); }],
  sparkle: [2.4, 1, (s) => [96, 91, 88, 93, 100, 95].forEach((m, i) => s.bell(.01 + i * .085 + .02 * (i % 2), hz(m), .1, (i % 3 - 1) * .6, .45))],
};

const dir = process.argv[2];
fs.mkdirSync(dir, { recursive: true });
const picchi = {};
for (const [nome, [dur, rv, disegna]] of Object.entries(RICETTE)) {
  const s = studio(dur, 11);
  disegna(s);
  const W = freeverb(s.REV[0], s.REV[1], s.N, { room: .72 });
  const out = [0, 1].map((k) => Float32Array.from({ length: s.N }, (_, i) =>
    (s.SFX[k][i] + s.NZ[k][i] + s.DRM[k][i] + W[k][i] * rv * 3) * Math.min(1, (s.N - i) / (SR * .06))));
  let max = 0, dove = 0, forte = 0;
  for (const X of out) for (const v of X) max = Math.max(max, Math.abs(v));
  const F = SR / 50; // il punto più forte si misura come energia su 20 ms: è ciò che sente l'orecchio
  for (let i = 0; i + F <= s.N; i += F / 4) {
    let e = 0;
    for (let j = i; j < i + F; j++) e += (out[0][j] + out[1][j]) ** 2;
    if (e > forte) { forte = e; dove = i + F / 2; }
  }
  if (!(max > 0)) throw new Error(`effetto muto: ${nome}`);
  const b = Buffer.alloc(44 + s.N * 4);
  b.write("RIFF", 0); b.writeUInt32LE(36 + s.N * 4, 4); b.write("WAVEfmt ", 8); b.writeUInt32LE(16, 16); b.writeUInt16LE(1, 20); b.writeUInt16LE(2, 22);
  b.writeUInt32LE(SR, 24); b.writeUInt32LE(SR * 4, 28); b.writeUInt16LE(4, 32); b.writeUInt16LE(16, 34); b.write("data", 36); b.writeUInt32LE(s.N * 4, 40);
  for (let i = 0; i < s.N; i++) for (const k of [0, 1]) b.writeInt16LE(Math.round(out[k][i] / max * .7079 * 32767), 44 + 4 * i + 2 * k); // picco a -3 dBFS
  fs.writeFileSync(path.join(dir, `${nome}.wav`), b);
  picchi[nome] = +(dove / SR).toFixed(3);
}
fs.writeFileSync(path.join(dir, "picchi.json"), JSON.stringify(picchi));
