/* motion-graphics-codigo · motor de canvas determinista.
 * Todo se dibuja como función pura del tiempo: MG.renderScene(i, lt).
 * Sin Math.random() ni Date: cada fotograma sale idéntico siempre.
 */
(function () {
  const MG = (window.MG = {});
  const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  const lerp = (a, b, t) => a + (b - a) * t;
  const E = {
    out: (t) => 1 - Math.pow(1 - clamp(t), 3),
    in: (t) => Math.pow(clamp(t), 3),
    inOut: (t) => { t = clamp(t); return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; },
    back: (t) => { t = clamp(t); const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2); },
  };
  const seg = (lt, start, dur) => clamp((lt - start) / dur);
  function rng(seed) { let a = seed >>> 0; return () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  MG.E = E; MG.seg = seg;

  // Tiempos comunes (segundos)
  const T = { TIN: 0.45, TOUT: 0.4, TEXT_AT: 0.18, TEXT_STEP: 0.14, KEY_AT: 0.62, VIS_AT: 0.35, VIS_STEP: 0.12 };
  MG.T = T;
  const speedOf = (d) => Math.max(1, 1.45 / (d - T.TOUT));
  MG.speedOf = speedOf;

  function rr(ctx, x, y, w, h, r) {
    r = Math.min(r, w / 2, h / 2);
    ctx.beginPath(); ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r);
    ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath();
  }
  const norm = (s) => s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[^a-z0-9ñ]/g, '');

  // ---------- Iconos vectoriales ----------
  function icon(ctx, name, cx, cy, s, col, lw) {
    ctx.save(); ctx.translate(cx, cy); ctx.strokeStyle = col; ctx.fillStyle = col;
    ctx.lineWidth = lw || s * 0.09; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; const h = s / 2;
    const P = (fn) => { ctx.beginPath(); fn(); };
    switch (name) {
      case 'play': P(() => { ctx.moveTo(-h * 0.5, -h * 0.7); ctx.lineTo(h * 0.75, 0); ctx.lineTo(-h * 0.5, h * 0.7); ctx.closePath(); }); ctx.fill(); break;
      case 'check': P(() => { ctx.moveTo(-h * 0.7, 0); ctx.lineTo(-h * 0.2, h * 0.55); ctx.lineTo(h * 0.75, -h * 0.55); }); ctx.stroke(); break;
      case 'x': P(() => { ctx.moveTo(-h * 0.6, -h * 0.6); ctx.lineTo(h * 0.6, h * 0.6); ctx.moveTo(h * 0.6, -h * 0.6); ctx.lineTo(-h * 0.6, h * 0.6); }); ctx.stroke(); break;
      case 'clock': P(() => ctx.arc(0, 0, h * 0.8, 0, 7)); ctx.stroke(); P(() => { ctx.moveTo(0, -h * 0.45); ctx.lineTo(0, 0); ctx.lineTo(h * 0.35, h * 0.2); }); ctx.stroke(); break;
      case 'eye': P(() => { ctx.moveTo(-h * 0.9, 0); ctx.quadraticCurveTo(0, -h * 0.95, h * 0.9, 0); ctx.quadraticCurveTo(0, h * 0.95, -h * 0.9, 0); }); ctx.stroke(); P(() => ctx.arc(0, 0, h * 0.28, 0, 7)); ctx.fill(); break;
      case 'eyeClosed': P(() => { ctx.moveTo(-h * 0.9, -h * 0.1); ctx.quadraticCurveTo(0, h * 0.7, h * 0.9, -h * 0.1); }); ctx.stroke();
        for (const k of [-0.55, 0, 0.55]) P(() => { ctx.moveTo(h * k, h * (0.28 + 0.1 * (1 - Math.abs(k)))); ctx.lineTo(h * k * 1.12, h * 0.62); }), ctx.stroke(); break;
      case 'star': P(() => { for (let i = 0; i < 10; i++) { const r = i % 2 ? h * 0.38 : h * 0.9, a = -Math.PI / 2 + (i * Math.PI) / 5; ctx[i ? 'lineTo' : 'moveTo'](Math.cos(a) * r, Math.sin(a) * r); } ctx.closePath(); }); ctx.fill(); break;
      case 'bolt': P(() => { ctx.moveTo(h * 0.2, -h * 0.9); ctx.lineTo(-h * 0.5, h * 0.1); ctx.lineTo(0, h * 0.1); ctx.lineTo(-h * 0.2, h * 0.9); ctx.lineTo(h * 0.55, -h * 0.2); ctx.lineTo(0, -h * 0.2); ctx.closePath(); }); ctx.fill(); break;
      case 'heart': P(() => { ctx.moveTo(0, h * 0.75); ctx.bezierCurveTo(-h * 1.3, -h * 0.1, -h * 0.5, -h * 0.95, 0, -h * 0.3); ctx.bezierCurveTo(h * 0.5, -h * 0.95, h * 1.3, -h * 0.1, 0, h * 0.75); }); ctx.fill(); break;
      case 'arrow': P(() => { ctx.moveTo(-h * 0.8, 0); ctx.lineTo(h * 0.8, 0); ctx.moveTo(h * 0.2, -h * 0.55); ctx.lineTo(h * 0.8, 0); ctx.lineTo(h * 0.2, h * 0.55); }); ctx.stroke(); break;
      case 'cursor': P(() => { ctx.moveTo(-h * 0.5, -h * 0.8); ctx.lineTo(-h * 0.5, h * 0.7); ctx.lineTo(-h * 0.1, h * 0.35); ctx.lineTo(h * 0.35, h * 0.8); ctx.lineTo(h * 0.55, h * 0.65); ctx.lineTo(h * 0.15, h * 0.2); ctx.lineTo(h * 0.7, h * 0.15); ctx.closePath(); }); ctx.fill(); break;
      case 'search': P(() => ctx.arc(-h * 0.15, -h * 0.15, h * 0.6, 0, 7)); ctx.stroke(); P(() => { ctx.moveTo(h * 0.3, h * 0.3); ctx.lineTo(h * 0.85, h * 0.85); }); ctx.stroke(); break;
      case 'chat': rr(ctx, -h * 0.85, -h * 0.7, h * 1.7, h * 1.15, h * 0.3); ctx.stroke(); P(() => { ctx.moveTo(-h * 0.3, h * 0.45); ctx.lineTo(-h * 0.5, h * 0.9); ctx.lineTo(h * 0.1, h * 0.45); }); ctx.stroke(); break;
      case 'bell': P(() => { ctx.moveTo(-h * 0.7, h * 0.4); ctx.quadraticCurveTo(-h * 0.5, h * 0.3, -h * 0.5, -h * 0.2); ctx.arc(0, -h * 0.2, h * 0.5, Math.PI, 0); ctx.quadraticCurveTo(h * 0.5, h * 0.3, h * 0.7, h * 0.4); ctx.closePath(); }); ctx.stroke(); P(() => ctx.arc(0, h * 0.65, h * 0.15, 0, 7)); ctx.fill(); break;
      case 'chart': for (let i = 0; i < 3; i++) { const bh = h * (0.7 + i * 0.55); rr(ctx, -h * 0.8 + i * h * 0.6, h * 0.8 - bh, h * 0.42, 5); ctx.fill(); } break;
      default: P(() => ctx.arc(0, 0, h * 0.5, 0, 7)); ctx.fill();
    }
    ctx.restore();
  }
  MG.icon = icon;

  // ---------- Estilos ----------
  const styles = (MG.styles = {});
  const FONT = {
    head: '700 {s}px "MG-Outfit"', body: '400 {s}px "MG-OutfitR"', is: '700 {s}px "MG-InstrSans"', serifI: 'italic 400 {s}px "MG-InstrSerifI"',
    work: '700 {s}px "MG-WorkSans"', brut: '700 {s}px "MG-Bricolage"',
    doodle: '600 {s}px "MG-Fredoka"', cartoon: '400 {s}px "MG-Luckiest"',
  };
  const F = (k, s) => FONT[k].replace('{s}', Math.round(s));

  // Fondo con papel (precalculado una vez)
  let paper = null;
  function paperTex(W, H) {
    if (paper && paper.width === W) return paper;
    paper = document.createElement('canvas'); paper.width = W; paper.height = H; const c = paper.getContext('2d'); const r = rng(7);
    for (let i = 0; i < W * H / 900; i++) { c.fillStyle = `rgba(90,70,40,${0.02 + r() * 0.05})`; c.fillRect(r() * W, r() * H, 1 + r() * 2, 1 + r() * 2); }
    return paper;
  }
  function star(ctx, x, y, r, pts, col, rot) {
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot || 0); ctx.fillStyle = col; ctx.beginPath();
    for (let i = 0; i < pts * 2; i++) { const rad = i % 2 ? r * 0.28 : r, a = (i * Math.PI) / pts - Math.PI / 2; ctx[i ? 'lineTo' : 'moveTo'](Math.cos(a) * rad, Math.sin(a) * rad); }
    ctx.closePath(); ctx.fill(); ctx.restore();
  }

  // ===== 1. youtube-clean =====
  styles['youtube-clean'] = {
    pal: { bg: '#FFFFFF', grid: '#EDEDED', surface: '#F2F2F2', text: '#0F0F0F', accent: '#FF0000', border: '#E5E5E5', side: '#D6D6D6' },
    defaultVisual: (i) => ['card', 'icons', 'feed', 'bars'][i % 4],
    bg(ctx, t, W, H, P) {
      ctx.fillStyle = P.bg; ctx.fillRect(0, 0, W, H); ctx.strokeStyle = P.grid; ctx.lineWidth = 2; const g = W / 12, ox = (t * 6) % g;
      ctx.beginPath(); for (let x = -g + ox; x < W + g; x += g) { ctx.moveTo(x, 0); ctx.lineTo(x, H); } for (let y = -g + ox; y < H + g; y += g) { ctx.moveTo(0, y); ctx.lineTo(W, y); } ctx.stroke();
    },
    wordFont: (isKey, s) => F('head', s), textColor: (k, P) => (k ? P.accent : P.text), lineH: 1.08,
    enterLine: (p, i) => ({ dy: (1 - E.out(p)) * 70, a: E.out(p * 1.6), s: 1, r: 0 }),
    keyDeco(ctx, b, p, t, P) { const w = b.w * E.out(seg(p, 0.2, 0.8)); ctx.fillStyle = P.accent; rr(ctx, b.x, b.y + b.h * 0.9, w, Math.max(6, b.h * 0.07), 4); ctx.fill(); },
    panel(ctx, x, y, w, h, o, P, tt) {
      const d = (o && o.depth) || 1, th = 10 * d, par = Math.sin((tt || 0) * 1.2 + d) * 6 * d;
      ctx.save(); ctx.translate(par, 0);
      ctx.fillStyle = 'rgba(0,0,0,0.10)'; rr(ctx, x + 6, y + th + 22, w, h, 26); ctx.fill();
      ctx.fillStyle = P.side; rr(ctx, x, y + th, w, h, 26); ctx.fill();
      ctx.fillStyle = (o && o.fill) || P.surface; rr(ctx, x, y, w, h, 26); ctx.fill(); ctx.strokeStyle = P.border; ctx.lineWidth = 3; ctx.stroke(); ctx.restore();
    },
    tile: (i, P) => [P.accent, P.text, '#888'][i % 3],
    trans: {
      clip(ctx, ph, p, W, H) { const e = E.inOut(p); ctx.beginPath(); if (ph === 'in') ctx.rect(0, 0, W * e, H); else ctx.rect(W * e, 0, W * (1 - e), H); ctx.clip(); },
      overlay(ctx, ph, p, W, H, P) { const e = E.inOut(p); if (p <= 0 || p >= 1) return; ctx.fillStyle = P.accent; ctx.fillRect(W * e - 5, 0, 10, H); ctx.fillRect(0, H * 0.93, W * e, 16); },
    },
    cueKey: 'pop',
  };

  // ===== 2. editorial-collage =====
  styles['editorial-collage'] = {
    pal: { bg: '#F4EFE6', text: '#1E1E1E', accent: '#D9622B', accent2: '#B4472E', surface: '#FFFFFF', line: '#1E1E1E' },
    defaultVisual: (i) => ['card', 'icons', 'card', 'bars'][i % 4],
    bg(ctx, t, W, H, P, sc) {
      ctx.fillStyle = P.bg; ctx.fillRect(0, 0, W, H); ctx.drawImage(paperTex(W, H), 0, 0);
      if (sc && sc.key) { ctx.save(); ctx.globalAlpha = 0.06; ctx.fillStyle = P.text; ctx.font = F('serifI', W * 0.42); ctx.textAlign = 'center'; ctx.fillText(sc.key.toLowerCase(), W / 2 + Math.sin(t * 0.4) * 20, H * 0.62); ctx.restore(); }
      ctx.strokeStyle = P.line; ctx.lineWidth = 3; ctx.globalAlpha = 0.55; ctx.beginPath(); ctx.moveTo(-20, H * 0.18 + Math.sin(t * 0.5) * 8); ctx.lineTo(W * 0.62, -20); ctx.moveTo(W * 0.38, H + 20); ctx.lineTo(W + 20, H * 0.8 + Math.sin(t * 0.5) * 8); ctx.stroke(); ctx.globalAlpha = 1;
      ctx.save(); ctx.translate(W * 0.84, H * 0.12); ctx.strokeStyle = P.accent; ctx.lineWidth = 3; ctx.setLineDash([10, 12]); ctx.beginPath(); ctx.ellipse(0, 0, W * 0.16, W * 0.07, -0.5 + t * 0.15, 0, 7); ctx.stroke(); ctx.setLineDash([]); ctx.restore();
      star(ctx, W * 0.9, H * 0.2, 34 + Math.sin(t * 2) * 4, 4, P.accent, t * 0.5); star(ctx, W * 0.1, H * 0.86, 26, 4, P.accent2, -t * 0.4); star(ctx, W * 0.16, H * 0.1, 16, 8, P.text, t * 0.3);
    },
    wordFont: (k, s) => (k ? F('serifI', s * 1.18) : F('is', s)), textColor: (k, P) => (k ? P.accent2 : P.text), lineH: 1.05,
    enterLine: (p, i) => ({ dx: -(1 - E.out(p)) * 120, a: E.out(p * 1.5), r: -(1 - E.out(p)) * 0.05, s: 1 }),
    keyDeco(ctx, b, p, t, P) { ctx.save(); ctx.strokeStyle = P.accent; ctx.lineWidth = 7; ctx.lineCap = 'round'; const w = b.w * E.out(seg(p, 0.3, 0.7)); ctx.beginPath(); ctx.moveTo(b.x, b.y + b.h * 0.95); ctx.quadraticCurveTo(b.x + w / 2, b.y + b.h * 1.05, b.x + w, b.y + b.h * 0.93); ctx.stroke(); ctx.restore(); },
    panel(ctx, x, y, w, h, o, P) {
      const r = rng(Math.round(x + y * 3 + w)), jag = (n) => { const a = []; for (let i = 0; i <= n; i++) a.push((r() - 0.5) * 10); return a; };
      const n = Math.max(8, Math.round(w / 40)), top = jag(n), bot = jag(n);
      ctx.save(); ctx.translate(x + w / 2, y + h / 2); ctx.rotate(((o && o.rot) || 0) * 0.02 + (r() - 0.5) * 0.03); ctx.translate(-w / 2, -h / 2);
      const path = () => { ctx.beginPath(); for (let i = 0; i <= n; i++) ctx.lineTo((i / n) * w, top[i]); for (let i = n; i >= 0; i--) ctx.lineTo((i / n) * w, h + bot[i]); ctx.closePath(); };
      ctx.shadowColor = 'rgba(30,30,30,0.25)'; ctx.shadowBlur = 24; ctx.shadowOffsetY = 12; ctx.fillStyle = (o && o.fill) || P.surface; path(); ctx.fill(); ctx.shadowColor = 'transparent';
      ctx.strokeStyle = 'rgba(30,30,30,0.35)'; ctx.lineWidth = 2; ctx.stroke(); ctx.restore();
    },
    tile: (i, P) => [P.accent, P.accent2, P.text][i % 3],
    trans: {
      clip(ctx, ph, p, W, H) {
        const e = E.inOut(p), r = rng(11), base = lerp(-0.2 * W, 1.25 * W, e); ctx.beginPath();
        const pts = []; for (let y = 0; y <= H; y += H / 24) pts.push([base + (y - H / 2) * 0.22 + (r() - 0.5) * 50, y]);
        if (ph === 'in') { ctx.moveTo(-W, 0); pts.forEach(([x, y]) => ctx.lineTo(x, y)); ctx.lineTo(-W, H); } else { ctx.moveTo(W * 2, 0); pts.forEach(([x, y]) => ctx.lineTo(x, y)); ctx.lineTo(W * 2, H); }
        ctx.closePath(); ctx.clip();
      },
      overlay(ctx, ph, p, W, H, P) {
        if (p <= 0 || p >= 1) return; const e = E.inOut(p), r = rng(11), base = lerp(-0.2 * W, 1.25 * W, e);
        for (const [off, col, wd] of [[0, P.accent2, 46], [34, P.accent, 30]]) { ctx.beginPath(); for (let y = 0; y <= H; y += H / 24) { const x = base + (y - H / 2) * 0.22 + (r() - 0.5) * 50 + (ph === 'in' ? off : -off); ctx[y ? 'lineTo' : 'moveTo'](x, y); } ctx.strokeStyle = col; ctx.lineWidth = wd; ctx.lineJoin = 'round'; ctx.stroke(); }
      },
    },
    cueKey: 'pop',
  };

  // ===== 3. dark-glass =====
  styles['dark-glass'] = {
    pal: { bg: '#0A0B12', text: '#F5F7FF', accent: '#4DE3FF', accent2: '#8B5CF6', accent3: '#FF4D6D', surface: '#FFFFFF' },
    defaultVisual: (i) => ['icons', 'card', 'bars', 'icons'][i % 4], textPanel: true,
    bg(ctx, t, W, H, P) {
      ctx.fillStyle = P.bg; ctx.fillRect(0, 0, W, H);
      for (const [cx, cy, r, col, ph] of [[0.2, 0.25, 0.7, P.accent2, 0], [0.85, 0.75, 0.65, P.accent, 2]]) { const g = ctx.createRadialGradient(W * cx + Math.sin(t * 0.3 + ph) * 60, H * cy, 0, W * cx, H * cy, W * r); g.addColorStop(0, col + '55'); g.addColorStop(1, col + '00'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); }
      const r = rng(3); for (let i = 0; i < 40; i++) { const x = r() * W, y = ((r() * H + t * 14 * (0.4 + r())) % H), s = 1 + r() * 2.5; ctx.fillStyle = `rgba(255,255,255,${0.15 + r() * 0.35})`; ctx.beginPath(); ctx.arc(x, y, s, 0, 7); ctx.fill(); }
    },
    wordFont: (k, s) => F('head', s), textColor: (k, P) => (k ? P.accent : P.text), lineH: 1.1, glow: true,
    enterLine: (p, i) => ({ dy: (1 - E.out(p)) * 40, a: E.out(p * 1.4), s: lerp(1.06, 1, E.out(p)), r: 0 }),
    keyDeco(ctx, b, p, t, P) { /* el brillo ya hace de énfasis */ },
    panel(ctx, x, y, w, h, o, P) {
      ctx.save(); const g = ctx.createLinearGradient(x, y, x + w, y + h); g.addColorStop(0, 'rgba(255,255,255,0.14)'); g.addColorStop(1, 'rgba(255,255,255,0.07)');
      ctx.shadowColor = 'rgba(77,227,255,0.18)'; ctx.shadowBlur = 40; ctx.fillStyle = g; rr(ctx, x, y, w, h, 34); ctx.fill(); ctx.shadowColor = 'transparent';
      ctx.strokeStyle = 'rgba(255,255,255,0.28)'; ctx.lineWidth = 2.5; ctx.stroke();
      const hg = ctx.createLinearGradient(x, y, x, y + h * 0.35); hg.addColorStop(0, 'rgba(255,255,255,0.12)'); hg.addColorStop(1, 'rgba(255,255,255,0)'); ctx.fillStyle = hg; rr(ctx, x + 3, y + 3, w - 6, h * 0.35, 30); ctx.fill(); ctx.restore();
    },
    tile: (i, P) => [P.accent, P.accent2, P.accent3][i % 3],
    trans: {
      clip(ctx, ph, p, W, H) { ctx.globalAlpha = ph === 'in' ? E.out(p) : 1 - E.in(p); },
      overlay(ctx, ph, p, W, H, P) { if (p <= 0 || p >= 1) return; const e = E.inOut(p), x = lerp(-W * 0.3, W * 1.3, e), g = ctx.createLinearGradient(x - 160, 0, x + 160, 0); g.addColorStop(0, 'rgba(77,227,255,0)'); g.addColorStop(0.5, 'rgba(77,227,255,0.35)'); g.addColorStop(1, 'rgba(139,92,246,0)'); ctx.fillStyle = g; ctx.fillRect(x - 160, 0, 320, H); },
    },
    cueKey: 'ding',
  };

  // ===== 4. bento-grid =====
  styles['bento-grid'] = {
    pal: { bg: '#F4F4F2', text: '#111111', accent: '#2F5BFF', accent2: '#C6F432', surface: '#FFFFFF' },
    defaultVisual: (i) => ['tiles', 'icons', 'bars', 'tiles'][i % 4], textPanel: true,
    bg(ctx, t, W, H, P) { ctx.fillStyle = P.bg; ctx.fillRect(0, 0, W, H); },
    wordFont: (k, s) => F('work', s), textColor: (k, P) => (k ? P.accent : P.text), lineH: 1.06,
    enterLine: (p, i) => ({ a: E.out(p * 1.8), s: lerp(0.86, 1, E.back(p)), dy: 0, r: 0 }),
    keyBox(ctx, b, p, P) { ctx.fillStyle = P.accent2; rr(ctx, b.x - 8, b.y + b.h * 0.02, (b.w + 16) * E.out(seg(p, 0, 0.7)), b.h * 0.95, 18); ctx.fill(); },
    keyDeco() {},
    panel(ctx, x, y, w, h, o, P) { ctx.save(); ctx.shadowColor = 'rgba(17,17,17,0.10)'; ctx.shadowBlur = 30; ctx.shadowOffsetY = 10; ctx.fillStyle = (o && o.fill) || P.surface; rr(ctx, x, y, w, h, 40); ctx.fill(); ctx.restore(); },
    tile: (i, P) => [P.accent, '#111111', P.accent][i % 3],
    trans: {
      clip(ctx, ph, p, W, H) {
        const cols = 6, rows = Math.ceil((H / W) * cols), cw = W / cols, ch = H / rows; ctx.beginPath();
        for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) { const d = (c + r) / (cols + rows), q = clamp((ph === 'in' ? p : 1 - p) * 1.6 - d * 0.6), s = E.out(q); if (s <= 0) continue; const w = cw * s + 1, h = ch * s + 1; ctx.rect(c * cw + (cw - w) / 2, r * ch + (ch - h) / 2, w, h); }
        ctx.clip();
      },
      overlay() {},
    },
    cueKey: 'pop',
  };

  // ===== 5. neo-brutal =====
  styles['neo-brutal'] = {
    pal: { bg: '#FFFDF5', text: '#000000', accent: '#FFD60A', accent2: '#FF5FA2', accent3: '#33D1FF', accent4: '#7CF2B0', surface: '#FFFFFF' },
    defaultVisual: (i) => ['icons', 'card', 'bars', 'icons'][i % 4],
    bg(ctx, t, W, H, P) { ctx.fillStyle = P.bg; ctx.fillRect(0, 0, W, H); ctx.fillStyle = 'rgba(0,0,0,0.12)'; const g = W / 18; for (let y = g / 2; y < H; y += g) for (let x = g / 2; x < W; x += g) { ctx.beginPath(); ctx.arc(x, y, 2.4, 0, 7); ctx.fill(); } },
    wordFont: (k, s) => F('brut', s), textColor: (k, P) => P.text, lineH: 1.05,
    enterLine: (p, i) => ({ dy: -(1 - E.back(p)) * 220, a: E.out(p * 3), s: 1, r: 0 }),
    keyBox(ctx, b, p, P) { if (p <= 0) return; const s = lerp(1.9, 1, E.back(clamp(p * 1.4))); ctx.save(); ctx.globalAlpha *= E.out(p * 5); ctx.translate(b.x + b.w / 2, b.y + b.h / 2); ctx.rotate(-0.05 * E.out(p)); ctx.scale(s, s); const w = b.w + 26, h = b.h * 1.0; ctx.fillStyle = '#000'; rr(ctx, -w / 2 + 12, -h / 2 + 12, w, h, 10); ctx.fill(); ctx.fillStyle = P.accent; rr(ctx, -w / 2, -h / 2, w, h, 10); ctx.fill(); ctx.strokeStyle = '#000'; ctx.lineWidth = 8; ctx.stroke(); ctx.restore(); },
    keyDeco() {},
    panel(ctx, x, y, w, h, o, P) { ctx.fillStyle = '#000'; rr(ctx, x + 14, y + 14, w, h, 14); ctx.fill(); ctx.fillStyle = (o && o.fill) || P.surface; rr(ctx, x, y, w, h, 14); ctx.fill(); ctx.strokeStyle = '#000'; ctx.lineWidth = 8; ctx.stroke(); },
    tile: (i, P) => [P.accent, P.accent2, P.accent3, P.accent4][i % 4],
    trans: {
      clip(ctx, ph, p, W, H) { const e = E.inOut(p); ctx.beginPath(); if (ph === 'in') ctx.rect(0, H * (1 - e), W, H * e); else ctx.rect(0, 0, W, H * (1 - e)); ctx.clip(); },
      overlay(ctx, ph, p, W, H, P) { if (p <= 0 || p >= 1) return; const e = E.inOut(p), y = ph === 'in' ? H * (1 - e) : H * (1 - e); ctx.fillStyle = '#000'; ctx.fillRect(0, y - 8, W, 16); ctx.fillStyle = P.accent2; ctx.fillRect(0, y - 8 - 46, W, 38); ctx.fillStyle = '#000'; ctx.fillRect(0, y - 8 - 54, W, 8); },
    },
    cueKey: 'impact',
  };

  // ===== 6. doodle-pastel =====
  // Dibujado a mano: tinta temblorosa (\"line boil\" a 8 dibujos por segundo), rellenos pastel, letra de cómic con contorno.
  const BOIL = 8;
  function wobblePath(ctx, x, y, w, h, r, seed, amp) {
    r = Math.min(r, w / 2, h / 2); const rnd = rng(seed), L = 2 * (w + h - 4 * r) + 2 * Math.PI * r, n = Math.max(48, Math.round(L / 10)), pts = [], f1 = 2 + Math.floor(rnd() * 3), f2 = 6 + Math.floor(rnd() * 4), a1 = rnd() * 6.28, a2 = rnd() * 6.28, a3 = rnd() * 6.28;
    for (let i = 0; i < n; i++) {
      let u = (i / n) * L, px, py; const sw = w - 2 * r, sh = h - 2 * r, q = (Math.PI * r) / 2;
      const segs = [[sw, (d) => [x + r + d, y]], [q, (d) => { const a = -Math.PI / 2 + d / r; return [x + w - r + Math.cos(a) * r, y + r + Math.sin(a) * r]; }], [sh, (d) => [x + w, y + r + d]], [q, (d) => { const a = d / r; return [x + w - r + Math.cos(a) * r, y + h - r + Math.sin(a) * r]; }],
        [sw, (d) => [x + w - r - d, y + h]], [q, (d) => { const a = Math.PI / 2 + d / r; return [x + r + Math.cos(a) * r, y + h - r + Math.sin(a) * r]; }], [sh, (d) => [x, y + h - r - d]], [q, (d) => { const a = Math.PI + d / r; return [x + r + Math.cos(a) * r, y + r + Math.sin(a) * r]; }]];
      for (let j = 0; j < 8; j++) { const [len, f] = segs[j]; if (u <= len || j === 7) { [px, py] = f(Math.min(u, len)); break; } u -= len; }
      const ph = (i / n) * Math.PI * 2; pts.push([px + amp * (Math.sin(ph * f1 + a1) * 0.6 + Math.sin(ph * f2 + a2) * 0.3), py + amp * (Math.sin(ph * f1 + a3) * 0.6 + Math.cos(ph * f2 + a2) * 0.3)]);
    }
    ctx.beginPath(); pts.forEach(([a, b], i) => ctx[i ? 'lineTo' : 'moveTo'](a, b)); ctx.closePath();
  }
  function sparkle(ctx, x, y, s, col, rot) { // estrella de 4 puntas dibujada a mano
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot || 0); ctx.fillStyle = col; ctx.beginPath();
    ctx.moveTo(0, -s); ctx.quadraticCurveTo(s * 0.12, -s * 0.12, s, 0); ctx.quadraticCurveTo(s * 0.12, s * 0.12, 0, s); ctx.quadraticCurveTo(-s * 0.12, s * 0.12, -s, 0); ctx.quadraticCurveTo(-s * 0.12, -s * 0.12, 0, -s); ctx.fill(); ctx.restore();
  }
  function irisPath(ctx, W, H, rad, p) {
    ctx.beginPath(); for (let k = 0; k <= 160; k++) { const a = (k / 160) * Math.PI * 2, rr2 = Math.max(0, rad * (1 + 0.045 * Math.sin(a * 7 + p * 5) + 0.025 * Math.sin(a * 13 - p * 3))); ctx[k ? 'lineTo' : 'moveTo'](W / 2 + Math.cos(a) * rr2, H / 2 + Math.sin(a) * rr2); } ctx.closePath();
  }
  const irisR = (ph, p, W, H) => { const R = Math.hypot(W, H) * 0.56, e = E.inOut(p); return ph === 'in' ? R * e : R * (1 - e); };
  styles['doodle-pastel'] = {
    pal: { bg: '#F7F1E3', text: '#2D2A32', accent: '#FFC93C', accent2: '#B9A8F5', accent3: '#F7A1B5', accent4: '#9DDCC8', surface: '#FFFCF4' },
    defaultVisual: (i) => ['card', 'icons', 'bars', 'feed'][i % 4],
    bg(ctx, t, W, H, P) {
      ctx.fillStyle = P.bg; ctx.fillRect(0, 0, W, H); ctx.drawImage(paperTex(W, H), 0, 0);
      const r = rng(21), f = Math.floor(t * BOIL), u = W / 1080;
      for (let i = 0; i < 16; i++) {
        const x = (r() < 0.5 ? 0.03 + r() * 0.13 : 0.84 + r() * 0.13) * W, y = (0.03 + r() * 0.94) * H, kind = r(), s = (10 + r() * 16) * u, ph = r() * 6, jr = rng(i * 97 + f), tw = 0.75 + 0.25 * Math.sin(t * 2.4 + ph);
        ctx.save(); ctx.globalAlpha = 0.5; ctx.translate((jr() - 0.5) * 2 * u, (jr() - 0.5) * 2 * u);
        if (kind < 0.55) sparkle(ctx, x, y, s * tw, P.text, (jr() - 0.5) * 0.15);
        else if (kind < 0.8) { ctx.strokeStyle = P.text; ctx.lineWidth = 3 * u; ctx.lineCap = 'round'; const k = s * 0.45 * tw; ctx.beginPath(); ctx.moveTo(x - k, y - k); ctx.lineTo(x + k, y + k); ctx.moveTo(x + k, y - k); ctx.lineTo(x - k, y + k); ctx.stroke(); }
        else { ctx.fillStyle = [P.accent, P.accent2, P.accent3, P.accent4][i % 4]; ctx.globalAlpha = 0.9; ctx.beginPath(); ctx.arc(x, y, s * 0.35 * tw, 0, 7); ctx.fill(); }
        ctx.restore();
      }
    },
    wordFont: (k, s) => (k ? F('cartoon', s * 1.04) : F('doodle', s)), textColor: (k, P) => (k ? P.accent : P.text), lineH: 1.12,
    inkWord: (k) => k,
    enterLine: (p, i) => ({ dy: (1 - E.back(p)) * 90, a: E.out(p * 2.2), s: lerp(0.62, 1, E.back(p)), r: (1 - E.out(p)) * (i % 2 ? 0.09 : -0.09) }),
    keyDeco(ctx, b, p, t, P) {
      if (p <= 0) return; const f = Math.floor(t * BOIL), jr = rng(f * 13 + Math.round(b.x)), w = b.w * E.out(seg(p, 0.15, 0.6)), y0 = b.y + b.h * 1.02, n = Math.max(6, Math.round(b.w / 38));
      ctx.save(); ctx.strokeStyle = P.accent3; ctx.lineWidth = Math.max(5, b.h * 0.07); ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.beginPath();
      for (let k = 0; k <= n; k++) { const x = b.x + (k / n) * w, y = y0 + (k % 2 ? b.h * 0.05 : -b.h * 0.02) + (jr() - 0.5) * 3; ctx[k ? 'lineTo' : 'moveTo'](x, y); } ctx.stroke();
      for (const [dx, dy, s, d] of [[1.04, -0.02, 0.17, 0.35], [1.12, 0.22, 0.1, 0.45], [-0.06, 0.02, 0.11, 0.55]]) { const q = E.back(seg(p, d, 0.35)); if (q > 0) sparkle(ctx, b.x + b.w * dx, b.y + b.h * dy, b.h * s * q * (0.9 + 0.1 * Math.sin(t * 6 + d * 9)), P.text, (jr() - 0.5) * 0.2); }
      ctx.restore();
    },
    panel(ctx, x, y, w, h, o, P, tt) {
      const u = MG.W / 1080, f = Math.floor((tt || 0) * BOIL), base = Math.round(x * 7 + y * 3 + w), pastel = [P.accent2, P.accent3, P.accent4, P.accent], fill = (o && o.fill) || (o && o.rot != null ? pastel[(((o.rot + 1) % 4) + 4) % 4] : P.surface);
      ctx.save(); ctx.translate(x + w / 2, y + h / 2); ctx.rotate(((o && o.rot) || 0) * 0.012); ctx.translate(-(x + w / 2), -(y + h / 2));
      wobblePath(ctx, x + 10 * u, y + 12 * u, w, h, 30 * u, base + f, 4 * u); ctx.fillStyle = 'rgba(45,42,50,0.16)'; ctx.fill();
      wobblePath(ctx, x, y, w, h, 30 * u, base + f, 5 * u); ctx.fillStyle = fill; ctx.fill(); ctx.strokeStyle = P.text; ctx.lineWidth = 5.5 * u; ctx.lineJoin = 'round'; ctx.stroke();
      wobblePath(ctx, x + 2 * u, y - 1 * u, w, h, 30 * u, base + f + 500, 6 * u); ctx.lineWidth = 1.8 * u; ctx.globalAlpha *= 0.6; ctx.stroke(); ctx.restore();
    },
    tile: (i, P) => [P.accent, P.accent2, P.accent3, P.accent4][i % 4],
    iconCol: (k, P) => P.text, onAccent: (P) => P.text, barStroke: true, labelFont: 'doodle', numFont: 'cartoon',
    trans: {
      clip(ctx, ph, p, W, H) { irisPath(ctx, W, H, irisR(ph, p, W, H), p); ctx.clip(); },
      overlay(ctx, ph, p, W, H, P) { if (p <= 0 || p >= 1) return; const rad = irisR(ph, p, W, H), u = W / 1080; irisPath(ctx, W, H, rad + 14 * u, p); ctx.strokeStyle = P.accent; ctx.lineWidth = 26 * u; ctx.stroke(); irisPath(ctx, W, H, rad, p); ctx.strokeStyle = P.text; ctx.lineWidth = 9 * u; ctx.stroke(); },
    },
    cueKey: 'pop',
  };

  // ---------- Inicialización ----------
  MG.init = function (spec) {
    MG.spec = spec; const c = (MG.canvas = document.getElementById('c')); MG.W = c.width = spec.W; MG.H = c.height = spec.H; MG.ctx = c.getContext('2d');
    MG.S = styles[spec.style]; if (!MG.S) throw new Error('Estilo desconocido: ' + spec.style);
    MG.P = Object.assign({}, MG.S.pal, spec.colors || {}); MG.scenes = spec.scenes; MG.portrait = spec.H >= spec.W;
    return true;
  };

  function zones(sc, hasVis) {
    const W = MG.W, H = MG.H;
    if (MG.portrait) { const mx = W * 0.08; return hasVis ? { text: { x: mx, y: H * 0.1, w: W - 2 * mx, h: H * 0.34 }, vis: { x: mx, y: H * 0.47, w: W - 2 * mx, h: H * 0.35 } } : { text: { x: mx, y: H * 0.22, w: W - 2 * mx, h: H * 0.5 }, vis: null }; }
    const mx = W * 0.06; return hasVis ? { text: { x: mx, y: H * 0.14, w: W * 0.44, h: H * 0.72 }, vis: { x: W * 0.54, y: H * 0.14, w: W * 0.4, h: H * 0.72 } } : { text: { x: mx, y: H * 0.2, w: W - 2 * mx, h: H * 0.6 }, vis: null };
  }
  function visualOf(sc, i) { const v = sc.visual && sc.visual !== 'auto' ? sc.visual : MG.S.defaultVisual(i); return v === 'none' ? null : v; }

  // Composición del texto en reposo (sirve para dibujar y para el autochequeo)
  function layoutText(sc, zone) {
    const ctx = MG.ctx, S = MG.S, lines = (Array.isArray(sc.text) ? sc.text : String(sc.text).split('\n')).filter(Boolean), keys = norm(sc.key || '').length ? (sc.key || '').split(/\s+/).map(norm) : [];
    let size = MG.portrait ? MG.W * 0.14 : MG.W * 0.07, out, minS = MG.portrait ? MG.W * 0.05 : MG.W * 0.028;
    for (;;) {
      let used = false; const L = lines.map((ln) => ({ words: ln.split(/\s+/).filter(Boolean).map((w) => { const isKey = keys.includes(norm(w)); ctx.font = S.wordFont(isKey, size); return { t: w, isKey, w: ctx.measureText(w).width }; }) }));
      ctx.font = S.wordFont(false, size); const sp = ctx.measureText(' ').width;
      L.forEach((l) => { l.w = l.words.reduce((a, b) => a + b.w, 0) + sp * (l.words.length - 1); });
      const maxW = Math.max(...L.map((l) => l.w)), totH = L.length * size * S.lineH;
      if ((maxW <= zone.w - (S.keyBox ? size * 0.55 : 0) && totH <= zone.h) || size < minS) { out = { size, L, sp, totH }; break; }
      size *= 0.93;
    }
    let y = zone.y + (zone.h - out.totH) / 2; out.boxes = [];
    out.L.forEach((l, i) => { l.x = zone.x + (zone.w - l.w) / 2; l.y = y + i * out.size * S.lineH; let cx = l.x; l.words.forEach((w) => { w.x = cx; cx += w.w + out.sp; out.boxes.push({ line: i, text: w.t, x: w.x, y: l.y, w: w.w, h: out.size * S.lineH }); }); });
    return out;
  }

  // Visuales ----------------------------------------------------
  function drawVisual(ctx, v, sc, i, lt, z, tt) {
    const S = MG.S, P = MG.P, pv = (k) => E.back(seg(lt, T.VIS_AT + k * T.VIS_STEP, 0.6)), pa = (k) => E.out(seg(lt, T.VIS_AT + k * T.VIS_STEP, 0.5));
    const cols = (k) => S.tile(k, P), float = Math.sin(tt * 1.7) * 7;
    const panel = (x, y, w, h, o, k) => { ctx.save(); const p = pv(k); ctx.translate(x + w / 2, y + h / 2 + (1 - pa(k)) * 80 + float * ((o && o.depth) || 1)); ctx.scale(lerp(0.85, 1, p), lerp(0.85, 1, p)); ctx.translate(-(x + w / 2), -(y + h / 2)); ctx.globalAlpha *= pa(k); S.panel(ctx, x, y, w, h, o, P, tt); return () => ctx.restore(); };
    if (v === 'card') {
      const w = Math.min(z.w * 0.92, z.h * 1.6), h = w * 0.56, x = z.x + (z.w - w) / 2, y = z.y + (z.h - h) / 2, end = panel(x, y, w, h, { depth: 1.4, rot: -1 }, 0);
      const g = ctx.createLinearGradient(x, y, x + w, y + h * 0.7); g.addColorStop(0, cols(0)); g.addColorStop(1, cols(1)); ctx.save(); rr(ctx, x + 14, y + 14, w - 28, h * 0.66, 18); ctx.clip(); ctx.fillStyle = g; ctx.globalAlpha *= 0.9; ctx.fillRect(x, y, w, h); ctx.restore();
      ctx.fillStyle = 'rgba(255,255,255,0.92)'; ctx.beginPath(); ctx.arc(x + w / 2, y + h * 0.39, h * 0.15, 0, 7); ctx.fill(); icon(ctx, 'play', x + w / 2 + 4, y + h * 0.39, h * 0.17, '#111');
      ctx.fillStyle = P.text; ctx.globalAlpha *= 0.85; rr(ctx, x + 28, y + h * 0.78, w * 0.62, h * 0.06, 10); ctx.fill(); rr(ctx, x + 28, y + h * 0.88, w * 0.4, h * 0.05, 10); ctx.fill(); end();
      if (sc.visualText) { ctx.save(); ctx.globalAlpha = pa(1); ctx.fillStyle = '#111'; ctx.font = F('head', h * 0.11); ctx.textAlign = 'center'; ctx.fillText(sc.visualText, x + w / 2, y + h * 0.62); ctx.restore(); }
    } else if (v === 'feed') {
      const c = MG.portrait ? 3 : 4, r = MG.portrait ? 3 : 3, gap = 22, cw = (z.w - gap * (c - 1)) / c, chh = Math.min(cw * 0.6, (z.h - gap * (r - 1)) / r), hero = sc.hero != null ? sc.hero : 4; let k = 0;
      for (let ry = 0; ry < r; ry++) for (let cx = 0; cx < c; cx++, k++) { const x = z.x + cx * (cw + gap), y = z.y + (z.h - (r * chh + (r - 1) * gap)) / 2 + ry * (chh + gap), isH = k === hero, end = panel(x, y, cw, chh, { depth: isH ? 1.4 : 0.6, fill: isH ? P.surface : undefined }, k * 0.5); ctx.fillStyle = isH ? cols(0) : 'rgba(128,128,128,0.35)'; rr(ctx, x + 10, y + 10, cw - 20, chh * 0.58, 10); ctx.fill(); ctx.fillStyle = 'rgba(128,128,128,0.45)'; rr(ctx, x + 10, y + chh * 0.74, cw * 0.6, chh * 0.08, 6); ctx.fill(); if (isH) icon(ctx, 'play', x + cw / 2, y + chh * 0.4, chh * 0.3, '#fff'); end(); }
    } else if (v === 'counter') {
      const val = sc.value && sc.value.to != null ? sc.value : null; if (!val) return drawVisual(ctx, 'icons', sc, i, lt, z, tt);
      const end = panel(z.x + z.w * 0.08, z.y + z.h * 0.08, z.w * 0.84, z.h * 0.84, { depth: 1.2 }, 0), n = Math.round(val.to * E.out(seg(lt, T.VIS_AT + 0.1, 1.2)));
      ctx.fillStyle = cols(0); ctx.font = F(S.numFont || (MG.S === styles['editorial-collage'] ? 'is' : 'head'), z.h * 0.46); ctx.textAlign = 'center'; { const ns = (val.prefix || '') + n + (val.suffix || ''), nx = z.x + z.w / 2, ny = z.y + z.h * 0.6; if (S.inkWord) { ctx.save(); ctx.lineJoin = 'round'; ctx.strokeStyle = P.text; ctx.lineWidth = z.h * 0.035; ctx.fillStyle = P.text; ctx.fillText(ns, nx + z.h * 0.02, ny + z.h * 0.025); ctx.strokeText(ns, nx + z.h * 0.02, ny + z.h * 0.025); ctx.strokeText(ns, nx, ny); ctx.restore(); } ctx.fillText(ns, nx, ny); } if (val.label) { ctx.fillStyle = P.text; ctx.font = F('head', z.h * 0.1); ctx.globalAlpha *= 0.7; ctx.fillText(val.label, z.x + z.w / 2, z.y + z.h * 0.8); } end();
    } else if (v === 'bars') {
      const data = sc.bars || [{ v: 0.35 }, { v: 0.55 }, { v: 0.42 }, { v: 0.8 }, { v: 1 }], end = panel(z.x + z.w * 0.04, z.y + z.h * 0.04, z.w * 0.92, z.h * 0.92, { depth: 1.1 }, 0), bw = (z.w * 0.92 * 0.8) / data.length, gx = (z.w * 0.92 * 0.2) / (data.length + 1);
      data.forEach((d, k) => { const hh = z.h * 0.62 * d.v * E.out(seg(lt, T.VIS_AT + 0.15 + k * 0.09, 0.55)), x = z.x + z.w * 0.04 + gx * (k + 1) + bw * k, y = z.y + z.h * 0.78 - hh; ctx.fillStyle = cols(k === data.length - 1 ? 0 : 1); if (k < data.length - 1 && MG.S !== styles['dark-glass']) ctx.globalAlpha *= 0.55; rr(ctx, x, y, bw, hh, 14); ctx.fill(); ctx.globalAlpha = 1; if (MG.S === styles['neo-brutal']) { ctx.strokeStyle = '#000'; ctx.lineWidth = 6; ctx.stroke(); } else if (S.barStroke) { ctx.strokeStyle = P.text; ctx.lineWidth = 5; ctx.lineJoin = 'round'; ctx.stroke(); } if (d.label) { ctx.fillStyle = P.text; ctx.font = F('head', z.h * 0.06); ctx.textAlign = 'center'; ctx.fillText(d.label, x + bw / 2, z.y + z.h * 0.86); } });
      ctx.strokeStyle = P.text; ctx.globalAlpha = 0.4; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(z.x + z.w * 0.08, z.y + z.h * 0.78); ctx.lineTo(z.x + z.w * 0.92, z.y + z.h * 0.78); ctx.stroke(); ctx.globalAlpha = 1; end();
    } else if (v === 'tiles') {
      const g = 24, w2 = (z.w - g) / 2, hh = (z.h - g) / 2, t = [[0, 0, w2 * 1.15, hh, 'icon'], [w2 * 1.15 + g, 0, z.w - w2 * 1.15 - g, hh, 'num'], [0, hh + g, w2 * 0.85, hh, 'bars'], [w2 * 0.85 + g, hh + g, z.w - w2 * 0.85 - g, hh, 'icon2']];
      const ic = sc.icons || ['play', 'check', 'star']; t.forEach(([dx, dy, ww, h2, kind], k) => { const x = z.x + dx, y = z.y + dy, end = panel(x, y, ww, h2, { fill: k === 0 ? P.accent : k === 3 ? P.accent2 : undefined, depth: 0.8 }, k);
        if (kind === 'icon') icon(ctx, ic[0], x + ww / 2, y + h2 / 2, Math.min(ww, h2) * 0.5, S.onAccent ? S.onAccent(P) : '#fff', Math.min(ww, h2) * 0.05);
        else if (kind === 'icon2') icon(ctx, ic[1] || 'check', x + ww / 2, y + h2 / 2, Math.min(ww, h2) * 0.5, '#111');
        else if (kind === 'num') { ctx.fillStyle = P.text; ctx.font = F('work', h2 * 0.5); ctx.textAlign = 'center'; ctx.fillText(String(i + 1).padStart(2, '0'), x + ww / 2, y + h2 * 0.64); }
        else { for (let b = 0; b < 4; b++) { const bh = h2 * 0.5 * (0.35 + 0.22 * b) * E.out(seg(lt, T.VIS_AT + 0.3 + b * 0.1, 0.6)); ctx.fillStyle = b === 3 ? P.accent : 'rgba(17,17,17,0.18)'; rr(ctx, x + ww * 0.14 + b * ww * 0.2, y + h2 * 0.8 - bh, ww * 0.13, bh, 8); ctx.fill(); } } end(); });
    } else { // icons
      const names = sc.icons && sc.icons.length ? sc.icons : ['play', 'check', 'star'], n = names.length, gap = 24, sz = Math.min((z.w - gap * (n - 1)) / n, z.h * 0.78), tw = n * sz + (n - 1) * gap, labels = sc.labels || [];
      names.forEach((nm, k) => { const x = z.x + (z.w - tw) / 2 + k * (sz + gap), y = z.y + (z.h - sz) / 2 - (labels[k] ? sz * 0.08 : 0), end = panel(x, y, sz, sz, { fill: S.textPanel && MG.S === styles['bento-grid'] && k === 0 ? P.accent : undefined, depth: 1 + k * 0.2, rot: k - 1 }, k);
        const white = MG.S === styles['bento-grid'] && k === 0; icon(ctx, nm, x + sz / 2, y + sz / 2, sz * 0.46, white ? '#fff' : S.iconCol ? S.iconCol(k, P) : cols(k), sz * 0.045); end();
        if (labels[k]) { ctx.save(); ctx.globalAlpha = pa(k); ctx.fillStyle = P.text; ctx.font = F(S.labelFont || (MG.S === styles['neo-brutal'] ? 'brut' : 'head'), sz * 0.16); ctx.textAlign = 'center'; ctx.fillText(labels[k], x + sz / 2, y + sz + sz * 0.26); ctx.restore(); } });
    }
  }

  // ---------- Dibujo de una escena ----------
  MG.renderScene = function (i, lt) {
    const sc = MG.scenes[i], ctx = MG.ctx, S = MG.S, P = MG.P, W = MG.W, H = MG.H, d = sc.dur, tt = sc.start + lt, last = i === MG.scenes.length - 1, noExit = last && MG.spec.noExitEnd;
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.clearRect(0, 0, W, H); S.bg(ctx, tt, W, H, P, sc);
    const inP = seg(lt, 0, T.TIN), outP = noExit ? 0 : seg(lt, d - T.TOUT, T.TOUT); lt = lt * speedOf(d);
    ctx.save();
    if (inP < 1) S.trans.clip(ctx, 'in', inP, W, H); else if (outP > 0) S.trans.clip(ctx, 'out', outP, W, H);
    const v = visualOf(sc, i), full = v === 'feed' && sc.fullFrame, zn = zones(sc, !!v && !full), z = full ? { text: { x: W * 0.08, y: H * 0.3, w: W * 0.84, h: H * 0.4 }, vis: { x: -W * 0.05, y: -H * 0.02, w: W * 1.1, h: H * 1.04 } } : zn;
    if (v) drawVisual(ctx, v, sc, i, lt, z.vis, tt);
    const L = layoutText(sc, z.text);
    if (S.textPanel || full) { const pad = L.size * 0.4, bx = z.text.x - pad * 0.4, bw = z.text.w + pad * 0.8, by = z.text.y + (z.text.h - L.totH) / 2 - pad * 0.6, bh = L.totH + pad * 1.2; ctx.save(); const pp = E.out(seg(lt, 0.05, 0.5)); ctx.globalAlpha = pp * (full ? 0.96 : 1); S.panel(ctx, bx, by, bw, bh, { depth: 1.2, fill: full ? P.surface : undefined }, P, tt); ctx.restore(); }
    L.L.forEach((l, li) => {
      const p = seg(lt, T.TEXT_AT + li * T.TEXT_STEP, 0.55), m = S.enterLine(p, li, L.L.length), cx = l.x + l.w / 2, cy = l.y + L.size * 0.8;
      ctx.save(); ctx.translate(cx + (m.dx || 0), cy + (m.dy || 0)); ctx.rotate(m.r || 0); ctx.scale(m.s || 1, m.s || 1); ctx.translate(-cx, -cy); ctx.globalAlpha *= m.a;
      const kp = seg(lt, T.KEY_AT, 0.7), bx = (w) => ({ x: w.x, y: l.y + L.size * 0.1, w: w.w, h: L.size * 0.95 });
      if (S.keyBox) l.words.forEach((w) => { if (w.isKey) S.keyBox(ctx, bx(w), kp, P); });
      l.words.forEach((w) => {
        ctx.font = S.wordFont(w.isKey, L.size); ctx.textBaseline = 'alphabetic'; const box = bx(w);
        if (S.glow) { ctx.shadowColor = w.isKey ? P.accent : 'rgba(77,227,255,0.45)'; ctx.shadowBlur = w.isKey ? 38 : 22; }
        if (S.inkWord && S.inkWord(w.isKey)) { const by2 = l.y + L.size * 0.82, o2 = L.size * 0.055; ctx.save(); ctx.lineJoin = 'round'; ctx.strokeStyle = P.text; ctx.lineWidth = L.size * 0.12; ctx.fillStyle = P.text; ctx.fillText(w.t, w.x + o2, by2 + o2); ctx.strokeText(w.t, w.x + o2, by2 + o2); ctx.strokeText(w.t, w.x, by2); ctx.restore(); }
        ctx.fillStyle = S.textColor(w.isKey, P); ctx.fillText(w.t, w.x, l.y + L.size * 0.82); ctx.shadowBlur = 0; ctx.shadowColor = 'transparent';
        if (w.isKey && S.keyDeco) S.keyDeco(ctx, box, kp, tt, P);
      }); ctx.restore();
    });
    ctx.restore();
    ctx.save(); if (inP < 1) S.trans.overlay(ctx, 'in', inP, W, H, P); else if (outP > 0) S.trans.overlay(ctx, 'out', outP, W, H, P); ctx.restore();
  };

  // Informe de texto para el autochequeo
  MG.report = function () {
    return MG.scenes.map((sc, i) => {
      const v = visualOf(sc, i), full = v === 'feed' && sc.fullFrame, z = full ? { text: { x: MG.W * 0.08, y: MG.H * 0.3, w: MG.W * 0.84, h: MG.H * 0.4 } } : zones(sc, !!v), L = layoutText(sc, z.text);
      const safe = MG.portrait ? { x0: MG.W * 0.05, x1: MG.W * 0.95, y0: MG.H * 0.06, y1: MG.H * 0.82 } : { x0: MG.W * 0.04, x1: MG.W * 0.96, y0: MG.H * 0.06, y1: MG.H * 0.94 };
      const out = L.boxes.filter((b) => b.x < safe.x0 || b.x + b.w > safe.x1 || b.y < safe.y0 || b.y + b.h > safe.y1);
      return { id: sc.id, lines: L.L.map((l) => l.words.map((w) => w.t).join(' ')), fontSize: Math.round(L.size), outsideSafe: out.length, maxWordsPerLine: Math.max(...L.L.map((l) => l.words.length)), visual: v || 'none' };
    });
  };

  // Lista de cues de sonido (se calcula con los mismos tiempos de la animación)
  MG.cues = function () {
    const out = [];
    MG.scenes.forEach((sc, i) => {
      const t0 = sc.start, v = visualOf(sc, i), k = speedOf(sc.dur);
      out.push({ t: +(t0 + 0.05).toFixed(2), type: 'whoosh', scene: sc.id, why: 'entrada de escena' });
      if (sc.key) out.push({ t: +(t0 + (T.KEY_AT + 0.1) / k).toFixed(2), type: MG.S.cueKey, scene: sc.id, why: 'palabra clave «' + sc.key + '»' });
      if (v) out.push({ t: +(t0 + (T.VIS_AT + 0.12) / k).toFixed(2), type: 'click', scene: sc.id, why: 'aparece el elemento visual (' + v + ')' });
      if (v === 'counter' && sc.value) out.push({ t: +(t0 + (T.VIS_AT + 1.3) / k).toFixed(2), type: 'ding', scene: sc.id, why: 'el contador termina' });
    });
    return out;
  };
})();
