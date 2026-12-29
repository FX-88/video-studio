// Prova e render di un segmento "cartoon" o "cartoon-3d" con Remotion. Lo chiama render.py.
// Uso: node cartoon.mjs <progetto remotion> <motore explainer> <n> prova|finale <uscita> <formato> [--clean]
import { spawnSync } from "node:child_process";
import fs from "node:fs";
import { createRequire } from "node:module";
import os from "node:os";
import path from "node:path";
import { pathToFileURL } from "node:url";

const [progetto, motore, n, azione, uscita, formato, opzione] = process.argv.slice(2);
const richiedi = createRequire(path.join(progetto, "package.json")); // le librerie stanno nella cartella dati, non accanto a questo file
const { bundle } = richiedi("@remotion/bundler");
const { selectComposition, renderStill, renderMedia } = richiedi("@remotion/renderer");
const { findChromeExecutable } = await import(pathToFileURL(path.join(motore, "core/render/browser.mjs")));

const ffmpeg = (...a) => {
  const r = spawnSync("ffmpeg", ["-v", "error", "-y", ...a], { encoding: "utf8" });
  if (r.status) throw new Error(`ffmpeg: ${r.stderr.slice(-600)}`);
};
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "vs-cartoon-"));
try {
  const serveUrl = await bundle({ entryPoint: path.join(progetto, "src/index.tsx"), outDir: path.join(tmp, "sito"), enableCaching: false, publicDir: path.join(progetto, "public") }); // la cache non viene mai svuotata: cresce di centinaia di MB per risparmiare 2 secondi
  const problemi = [];
  const tred = fs.existsSync(path.join(progetto, "src/diorama.tsx")); // il 3D usa la scheda grafica su Mac, il calcolo software altrove
  const comuni = {
    ...(tred ? { chromiumOptions: { gl: process.platform === "darwin" ? "angle" : "swangle" }, timeoutInMilliseconds: 120000 } : {}),
    serveUrl, inputProps: { puliti: opzione === "--clean", prova: azione === "prova" }, browserExecutable: findChromeExecutable(), chromeMode: "chrome-for-testing", logLevel: "error",
    onBrowserLog: (l) => l.type === "error" && problemi.push(l.text.slice(0, 300)),
  };
  const composition = await selectComposition({ ...comuni, id: `seg-${n}` });
  let tempi = [];
  if (azione === "prova") {
    // Nel 3D uno al secondo: gli stacchi sono veloci e ogni inquadratura va vista.
    const q = Math.max(6, tred ? Math.ceil(composition.durationInFrames / 30) + 1 : Math.round(composition.durationInFrames / 45)), alto = formato === "9:16", colonne = alto ? 6 : 4;
    const f = Array.from({ length: q }, (_, i) => Math.round((i * (composition.durationInFrames - 1)) / (q - 1)));
    for (const [i, frame] of f.entries())
      await renderStill({ ...comuni, composition, frame, scale: alto ? 300 / 1080 : 0.25, imageFormat: "png", output: path.join(tmp, `p-${String(i + 1).padStart(3, "0")}.png`) });
    ffmpeg("-i", path.join(tmp, "p-%03d.png"), "-vf", `tile=${colonne}x${Math.ceil(q / colonne)}:padding=6`, "-frames:v", "1", uscita);
    tempi = f.map((x) => x / 30);
  } else {
    const grezzo = path.join(tmp, "grezzo.mp4");
    await renderMedia({ ...comuni, composition, codec: "h264", crf: 12, muted: true, colorSpace: "bt709", concurrency: 2, outputLocation: grezzo });
    // Stesse caratteristiche dei segmenti di explainer-video, che unisci.py si aspetta.
    ffmpeg("-i", grezzo, "-an", "-vf", "scale=in_color_matrix=bt709:in_range=tv:out_color_matrix=bt601:out_range=pc,format=yuvj420p", "-colorspace", "bt470bg", "-color_range", "pc",
      "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-video_track_timescale", "15360", uscita);
  }
  console.log(JSON.stringify({ problemi: [...new Set(problemi)], tempi }));
} catch (e) {
  console.error(String(e.stack ?? e).slice(0, 800)); // Node stamperebbe anche migliaia di righe di dettagli, e render.py ne tiene solo la fine
  process.exitCode = 1;
} finally {
  fs.rmSync(tmp, { recursive: true, force: true });
}
