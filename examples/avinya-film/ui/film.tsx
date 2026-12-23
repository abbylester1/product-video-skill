/* The whole film, drawn as a function of time: window.frame(t) renders the frame at t seconds.
   Springs come from Motion's generator, so every render of a given t is identical. */
import { createRoot } from "react-dom/client";
import { flushSync } from "react-dom";
import { spring } from "motion";
import { createContext, useContext, type CSSProperties, type ReactNode } from "react";

declare const DATA: { lines: { id: number; text: string; start: number; end: number }[]; total: number; logo: string; img: Record<string, string> };

const curve = (() => { const g = spring({ keyframes: [0, 1], stiffness: 110, damping: 18 }); return Array.from({ length: 121 }, (_, i) => g.next((i * 1000) / 60).value as number); })();
const sp = (x: number) => x <= 0 ? 0 : x >= 2 ? 1 : curve[Math.round(x * 60)];
const clamp = (v: number) => Math.max(0, Math.min(1, v));
const ease = (v: number) => 1 - Math.pow(1 - clamp(v), 3);

const Time = createContext(0); // seconds since this scene began
type From = { x?: number; y?: number; scale?: number };
const In = ({ at = 0, from = { y: 40 }, style, className, children }: { at?: number; from?: From; style?: CSSProperties; className?: string; children?: ReactNode }) => {
  const s = useContext(Time), p = sp(s - at), k = from.scale ?? 1;
  return <div className={className} style={{ ...style, opacity: clamp((s - at) / 0.25), transform: `translate(${(from.x ?? 0) * (1 - p)}px, ${(from.y ?? 0) * (1 - p)}px) scale(${k + (1 - k) * p})` }}>{children}</div>;
};
const Lined = ({ children }: { children: ReactNode }) => <span className="lined">{children}</span>;
const Head = ({ kicker, title, sub, style, at = 0.1 }: { kicker?: string; title: ReactNode; sub?: ReactNode; style: CSSProperties; at?: number }) => (
  <In at={at} style={{ position: "absolute", ...style }}>
    {kicker && <div className="kicker">{kicker}</div>}
    <h1>{title}</h1>
    {sub && <p className="sub">{sub}</p>}
  </In>
);
// a captured site component in its current state; 60 css px of shadow room surrounds it
const Site = ({ name, states, css, px, x, y, at = 0 }: { name: string; states?: number[]; css: number; px: number; x: number; y: number; at?: number }) => {
  const s = useContext(Time), width = ((css + 120) * px) / css;
  const n = states ? Math.max(0, states.filter(t => s >= t).length - 1) : -1;
  const src = (i: number) => DATA.img[i < 0 ? name : `${name}_${i}`];
  const since = states && n > 0 ? s - states[n - 1] : 1;
  return (
    <In at={at} style={{ position: "absolute", left: x - (60 * px) / css, top: y - (60 * px) / css }}>
      <img className="site" src={src(n)} width={width} />
      {since < 0.2 && <img src={src(n - 1)} width={width} style={{ position: "absolute", left: 0, top: 0, opacity: 1 - since / 0.2 }} />}
    </In>
  );
};
const Pointer = ({ at, x, y, press }: { at: number; x: number; y: number; press: number }) => {
  const s = useContext(Time), down = s >= press && s < press + 0.15;
  return (
    <In at={at} from={{ x: 320, y: 230 }} style={{ position: "absolute", left: x, top: y }}>
      <svg width="58" height="58" viewBox="0 0 24 24" style={{ transform: down ? "scale(.85)" : "none" }}><path d="M5 3l14 8.5-6.2 1.3L9.6 19z" fill="#15171C" stroke="#fff" strokeWidth="1.4" strokeLinejoin="round" /></svg>
    </In>
  );
};

function Invoice({ marks, ring }: { marks?: number[]; ring?: number }) {
  const s = useContext(Time);
  const M = ({ children, n }: { children: ReactNode; n: number }) => marks && s >= marks[n] ? <mark>{children}</mark> : <>{children}</>;
  return (
    <div className="doc">
      <div className="row top"><div><div className="co"><M n={0}>Bright Oak Packaging</M></div><div className="dim">18 Harbour Road</div></div><div className="inv">INVOICE<span>No. 0418</span></div></div>
      <div className="row dim"><div>Bill to: Harbor Lane Freight</div><div>Purchase order <M n={1}>PO-7731</M></div></div>
      <table><thead><tr><th>Item</th><th>Qty</th><th>Amount</th></tr></thead><tbody>
        <tr><td>Pallet wrap, 500 mm</td><td>120</td><td>$4,200.00</td></tr>
        <tr><td>Steel strapping kit</td><td>40</td><td>$4,800.00</td></tr>
        <tr><td>Corner protectors</td><td>900</td><td>$3,480.00</td></tr>
      </tbody></table>
      <div className="row total"><div>Total due</div><div><M n={2}>$12,480.00</M></div>{ring !== undefined && <In at={ring} from={{ scale: 1.2 }} className="ring" />}</div>
    </div>
  );
}

const One = () => (<>
  <Head title={<>Still read<br /><Lined>by hand.</Lined></>} sub="Invoices, claims, statements." style={{ left: 190, top: 340 }} />
  <In className="paper" at={0.15} style={{ left: 1250, top: 210, rotate: "7deg" }} />
  <In className="paper" at={0.25} style={{ left: 950, top: 185, rotate: "-6deg" }} />
  <In className="paper" at={0.4} from={{ y: -220 }} style={{ left: 1100, top: 170 }}><Invoice ring={2.1} /></In>
</>);
const Two = () => (<>
  <Head title={<>Typed again. <Lined>And again.</Lined></>} style={{ left: 0, right: 0, top: 250, textAlign: "center" }} />
  <Site name="inbox" css={320} px={540} x={90} y={470} at={0.2} />
  <Site name="sheet" states={[0, 1.4]} css={320} px={540} x={690} y={470} at={0.45} />
  <Site name="books" states={[0, 2.2]} css={320} px={540} x={1290} y={470} at={0.7} />
</>);
const Three = () => (<>
  <Site name="payables" states={[0, 0.4, 0.6, 0.8, 1.0, 1.2, 2.2]} css={560} px={940} x={150} y={250} />
  <Head title={<>Every line.<br /><Lined>Every time.</Lined></>} style={{ left: 1270, top: 300 }} />
  <In className="note" at={2.35} style={{ left: 1270, top: 560 }}><div>Invoice says <b>$6,405.00</b></div><div>Purchase order says <b>$6,045.00</b></div></In>
</>);
const Four = () => (<>
  <In className="paper small" at={0.15} from={{ x: -90 }} style={{ left: 300, top: 250 }}><Invoice marks={[0.45, 0.65, 0.85]} /></In>
  <In at={0.6} from={{ x: -40 }} style={{ position: "absolute", left: 920, top: 440, fontSize: 80, color: "#1E4FD6" }}>→</In>
  <Site name="read" states={[0, 1.5, 2.3]} css={440} px={760} x={1040} y={250} at={0.7} />
</>);

// lines 5-7: a published result beside the site's own case window
const Proof = ({ kicker, to, format, sub, name, flip }: { kicker: string; to: number; format: (v: number) => string; sub: ReactNode; name: string; flip?: boolean }) => {
  const s = useContext(Time), wipe = 100 - 100 * ease((s - 0.5) / 2);
  return (<>
    <In at={0.1} style={{ position: "absolute", left: flip ? 1280 : 170, top: 290 }}>
      <div className="kicker">{kicker}</div>
      <div className="stat"><Lined>{format(to)}</Lined></div>
      <p className="sub">{sub}</p>
    </In>
    <In className="shotwin" at={0.25} style={{ left: flip ? 130 : 830, top: 170, width: 960 }}>
      <img src={DATA.img[name]} width={960} style={{ clipPath: `inset(0 0 ${wipe * 0.86}% 0)` }} />
    </In>
  </>);
};
const Five = () => <Proof kicker="Document AI" to={80} format={v => `>${v.toFixed(0)}%`} sub={<>less manual review<br />on a document platform</>} name="case-documents" />;
const Six = () => <Proof kicker="AI for insurance" to={2.5} format={v => `~${v.toFixed(1)}x`} sub={<>faster processing for<br />an insurance broker</>} name="case-insurance" flip />;
const Seven = () => <Proof kicker="AI for legal" to={50} format={v => `~${v.toFixed(0)}%`} sub={<>faster review, with<br />citations you can trace</>} name="case-legal" />;

const Eight = () => (<>
  <Site name="approval" states={[0, 2.2]} css={640} px={960} x={150} y={240} />
  <Head kicker="AI agents" title={<>You<br /><Lined>approve.</Lined></>} sub={<>High-stakes actions<br />wait for a person.</>} style={{ left: 1300, top: 310 }} />
  <Pointer at={0.9} x={272} y={518} press={2.2} />
</>);

const Nine = () => {
  const s = useContext(Time), p = ease((s - 1.2) / 2.6);
  return (<>
    <Head kicker="Web3" title={<>We build<br /><Lined>Web3 too.</Lined></>} sub={<>A real-world asset<br />tokenization platform</>} style={{ left: 190, top: 300 }} />
    <In className="card" at={0.5} style={{ left: 920, top: 310, width: 820 }}>
      <div className="stat">{p < 0.5 ? "1" : "2"} <small>month{p < 0.5 ? "" : "s"}</small></div>
      <div className="meter"><i style={{ width: `${p * 100}%` }} /></div>
      <div className="scale"><span>Start</span><span>Month 1</span><span>Month 2</span></div>
    </In>
  </>);
};
const Ten = () => {
  const s = useContext(Time), weeks = Math.round(12 * ease((s - 0.7) / 2.2));
  return (<>
    <Head title={<>First version in <Lined>4–12 weeks.</Lined></>} sub="For a focused scope" style={{ left: 0, right: 0, top: 260, textAlign: "center" }} />
    <In className="weeks" at={0.4} style={{ left: 240, top: 620, width: 1440 }}>
      {Array.from({ length: 12 }, (_, i) => <div key={i} className={i < weeks ? (i < 4 ? "on" : "more") : ""}><i /><span>{i + 1}</span></div>)}
    </In>
  </>);
};
const Eleven = () => {
  const s = useContext(Time), text = "We re-type every invoice", typed = text.slice(0, Math.round(text.length * clamp((s - 0.45) / 1.1)));
  return (<>
    <Head title={<>Tell us what’s <Lined>slowing your team down.</Lined></>} at={0} style={{ left: 0, right: 0, top: 320, textAlign: "center" }} />
    <In className="ask" at={0.2} style={{ left: 460, top: 540 }}>
      <div className={typed ? "input typed" : "input"}>{typed || "What are you building?"}</div><div className="btn">Start the brief</div>
    </In>
  </>);
};
const Twelve = () => (<>
  <In at={0.1} from={{ scale: 0.92 }} style={{ position: "absolute", left: 560, top: 250 }}><img src={DATA.logo} width={800} /></In>
  <In at={0.45} style={{ position: "absolute", left: 0, right: 0, top: 560, display: "flex", justifyContent: "center" }}><div className="btn big">Book a call</div></In>
  <In at={0.7} style={{ position: "absolute", left: 0, right: 0, top: 710, textAlign: "center" }}><div className="url">avinyalabs.co</div><div className="where">Dubai · Bengaluru</div></In>
</>);

const SCENES = [One, Two, Three, Four, Five, Six, Seven, Eight, Nine, Ten, Eleven, Twelve];
const starts = DATA.lines.map((l, i) => (i ? l.start - 0.15 : 0));
const ends = DATA.lines.map((_, i) => starts[i + 1] ?? DATA.total);

// The website's hero symbol field (site.js, symbolField), for a 1920x1080 frame: marks stay clear of content.
const CELL = 22, GLYPHS = "○○○◇◇++01", COLS = Math.ceil(1920 / CELL), ROWS = Math.ceil(1080 / CELL);
const BAYER = [0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5].map(v => v / 16);
const ss = (a: number, b: number, v: number) => { const t = clamp((v - a) / (b - a)); return t * t * (3 - 2 * t); };
const hash = (x: number, y: number) => { const s = Math.sin(127.1 * x + 311.7 * y) * 43758.5453; return s - Math.floor(s); };
function noise(x: number, y: number) {
  const xi = Math.floor(x), yi = Math.floor(y); let u = x - xi, v = y - yi; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v);
  const a = hash(xi, yi), top = a + (hash(xi + 1, yi) - a) * u, c = hash(xi, yi + 1); return top + (c + (hash(xi + 1, yi + 1) - c) * u - top) * v;
}
const fbm = (x: number, y: number) => { let s = 0, amp = .6, f = 1; for (let i = 0; i < 3; i++) { s += amp * noise(x * f, y * f); f *= 2; amp *= .5; } return s; };
const masks: Float32Array[] = [];
// how much room each cell has around everything on screen once scene i has settled
function measure(i: number) {
  const keep: DOMRect[] = [...document.querySelectorAll(".win,.paper,.note,h1,.sub,.kicker,.stat,.shotwin,.card,.weeks,.ask,.btn,.url,.where,.cap,.mark")].map(e => e.getBoundingClientRect());
  document.querySelectorAll("img.site").forEach(e => { const r = e.getBoundingClientRect(); keep.push(new DOMRect(r.left + 60, r.top + 60, r.width - 120, r.height - 120)); });
  const m = new Float32Array(COLS * ROWS);
  for (let row = 0; row < ROWS; row++) for (let col = 0; col < COLS; col++) {
    const x = col * CELL + CELL / 2, y = row * CELL + CELL / 2, wob = noise(.14 * col, .14 * row) - .5;
    let room = Math.max(1 - ss(160, 420, y), ss(.55, .9, x / 1920), ss(820, 1080, y) * .7) * ss(0, .03, x / 1920) * ss(1, .97, x / 1920);
    for (const b of keep) room = Math.min(room, ss(0, 110, Math.hypot(Math.max(b.left - x, 0, x - b.right), Math.max(b.top - y, 0, y - b.bottom)) + 70 * wob));
    m[row * COLS + col] = room;
  }
  masks[i] = m;
}
function field(t: number, i: number) {
  const ctx = (document.getElementById("field") as HTMLCanvasElement).getContext("2d")!;
  ctx.clearRect(0, 0, 1920, 1080); ctx.font = "500 17px Mono"; ctx.textAlign = "center"; ctx.textBaseline = "middle";
  const drift = .24 * t, mix = i ? clamp((t - starts[i]) / 0.5) : 1;
  for (let row = 0; row < ROWS; row++) for (let col = 0; col < COLS; col++) {
    const k = row * COLS + col, room = mix < 1 ? masks[i - 1][k] * (1 - mix) + masks[i][k] * mix : masks[i][k];
    if (room < .02) continue;
    const nx = .07 * col - .955 * drift, ny = .07 * row + .296 * drift, n = fbm(nx, ny), dens = ss(.34, .75, n) * room;
    const dith = BAYER[(row & 3) * 4 + (col & 3)] * .85, on = ss(dith, dith + .14, dens);
    const heat = .7 * ss(.5, 1, ss(0, .11, n - fbm(nx + .107, ny - .033))), a = clamp(dens * on * (.72 + .28 * heat) * 1.15);
    if (a < .08) continue;
    const hot = heat > .45; ctx.fillStyle = hot ? "#16245E" : "#B7ADEB"; ctx.globalAlpha = a;
    ctx.fillText(hot ? "✓" : GLYPHS[Math.floor(hash(.7 * col + 1, .9 * row + 3) * GLYPHS.length)], col * CELL + CELL / 2, row * CELL + CELL / 2);
  }
  ctx.globalAlpha = 1;
}

function Film({ t, i }: { t: number; i: number }) {
  const Scene = SCENES[i], s = t - starts[i], last = i === SCENES.length - 1;
  const leave = last ? 1 : clamp((ends[i] - t) / 0.2);
  const line = DATA.lines.find(l => t >= l.start - 0.1 && t < l.end + 0.2);
  return (<>
    <canvas id="field" width={1920} height={1080} />
    {!last && <img className="mark" src={DATA.logo} />}
    <Time.Provider value={s}><div style={{ position: "absolute", inset: 0, opacity: leave }}><Scene key={i} /></div></Time.Provider>
    {line && line.id !== 12 && <div className="cap" style={{ opacity: clamp((t - line.start + 0.1) / 0.15) }}>{line.text}</div>}
  </>);
}

const root = createRoot(document.getElementById("root")!);
const draw = (t: number, i: number) => flushSync(() => root.render(<Film t={t} i={i} />));
declare global { interface Window { ready: () => Promise<void>; frame: (t: number) => void } }
window.ready = async () => {
  await document.fonts.load("500 17px Mono"); await document.fonts.load("600 40px M");
  await Promise.all([...Object.values(DATA.img), DATA.logo].map(src => { const im = new Image(); im.src = src; return im.decode(); }));
  for (let i = 0; i < SCENES.length; i++) { draw(ends[i] - 0.25, i); await Promise.all([...document.images].map(im => im.decode())); measure(i); }
};
window.frame = t => {
  let i = starts.length - 1; while (i && t < starts[i]) i--;
  draw(t, i); field(t, i);
};
