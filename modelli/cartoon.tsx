// Base delle scene "cartoon" di video-studio, sopra il kit di claude-stickman-shorts. render.py la copia in remotion/src/base.tsx.
//   export default () => <Scene n={1} lista={[{ da: 0, disegna: (durata) => <...> }, { da: quando(1, "Sembra"), disegna: ... }]} />
import React from "react";
import { AbsoluteFill, Composition, getInputProps, Sequence, useCurrentFrame, useVideoConfig } from "remotion";
import dati from "./data.json";
import { StickDefs } from "./kit/Stick";
import { C, FONT } from "./kit/style";

export const FPS = 30;
export const VERTICALE = dati.stile.formato === "9:16";
export const [W, H] = VERTICALE ? [1080, 1920] : [1920, 1080];
/** Sotto questa riga ci sono i sottotitoli. */
export const BASSO = VERTICALE ? 1300 : 860;

type Parola = { text: string; start: number; end: number };
type Segmento = { numero: number; durata: number; parole: Parola[]; sottotitoli: { start: number; end: number; words: Parola[] }[] };
const segmento = (n: number) => (dati.segmenti as unknown as Segmento[]).find((s) => s.numero === n)!;
export const parole = (n: number) => segmento(n).parole;
const norm = (s: string) => s.replace(/[^\p{L}\p{N}]/gu, "");

/** Fotogramma in cui la voce dice la n-esima "parola" nel segmento. Con la maiuscola trova solo maiuscole. */
export const quando = (seg: number, parola: string, n = 1): number => {
  const esatta = parola !== parola.toLowerCase();
  const chiave = (s: string) => (esatta ? norm(s) : norm(s).toLowerCase());
  const p = segmento(seg).parole.filter((w) => chiave(w.text) === chiave(parola))[n - 1];
  if (!p) throw new Error(`segmento ${seg}: la voce non dice "${parola}" (${n})`);
  return Math.round(p.start * FPS);
};

/** Tela SVG in pixel del video, con le definizioni del kit già pronte. */
export const Tela: React.FC<{ sfondo?: string; children?: React.ReactNode }> = ({ sfondo = "#1d1712", children }) => (
  <svg viewBox={`0 0 ${W} ${H}`} width="100%" height="100%" style={{ position: "absolute", inset: 0, background: sfondo }}>
    <StickDefs />
    {children}
  </svg>
);

const Sottotitoli: React.FC<{ n: number }> = ({ n }) => {
  const t = useCurrentFrame() / useVideoConfig().fps;
  const cue = segmento(n).sottotitoli.find((c) => t >= c.start && t < c.end);
  if (!cue || (getInputProps() as { puliti?: boolean }).puliti) return null;
  const attiva = cue.words.filter((w) => t >= w.start).length - 1;
  const lettere = cue.words.reduce((a, w) => a + w.text.length + 1, 0);
  const size = Math.min(VERTICALE ? 74 : 60, ((W - (VERTICALE ? 240 : 120)) / lettere) * 1.45); // il Montserrat 900 maiuscolo è largo circa 0,69 em
  return (
    <div style={{ position: "absolute", top: VERTICALE ? 1330 : 905, width: "100%", textAlign: "center", whiteSpace: "nowrap", fontFamily: FONT.caption, fontWeight: 900, fontSize: size, WebkitTextStroke: `${size * 0.16}px #000`, paintOrder: "stroke fill" }}>
      {cue.words.map((w, i) => (
        <span key={i} style={{ margin: "0 0.14em", color: i === attiva ? C.capYellow : "white" }}>{w.text.toUpperCase()}</span>
      ))}
    </div>
  );
};

/** Inquadrature in ordine, con stacco netto. "da" è in fotogrammi del segmento; dentro, useCurrentFrame() riparte da 0. */
export const Scene: React.FC<{ n: number; lista: { da: number; disegna: (durata: number) => React.ReactNode }[] }> = ({ n, lista }) => {
  const totale = Math.round(segmento(n).durata * FPS);
  lista.forEach((q, i) => {
    if (i ? q.da <= lista[i - 1].da : q.da !== 0) throw new Error(`segmento ${n}, inquadratura ${i + 1}: la prima inizia a 0 e le altre in ordine (qui ${q.da})`);
    if (q.da >= totale) throw new Error(`segmento ${n}, inquadratura ${i + 1}: inizia dopo la fine`);
  });
  return (
    <AbsoluteFill style={{ background: "black", overflow: "hidden" }}>
      {lista.map((q, i) => {
        const durata = (lista[i + 1]?.da ?? totale) - q.da;
        return <Sequence key={i} from={q.da} durationInFrames={durata}>{q.disegna(durata)}</Sequence>;
      })}
      <Sottotitoli n={n} />
    </AbsoluteFill>
  );
};

export const radice = (scene: Record<number, React.FC>): React.FC => () => (
  <>
    {Object.entries(scene).map(([n, S]) => (
      <Composition key={n} id={`seg-${n}`} component={S} durationInFrames={Math.round(segmento(Number(n)).durata * FPS)} fps={FPS} width={W} height={H} />
    ))}
  </>
);
