"""Small SVG toolkit for the v79 gap pages (hand-drawn deck style; all coordinates in slide px, 1280 x 720)."""
import html
E = html.escape
HAND = "'Patrick Hand',Caveat,cursive"
SANS = "'Noto Sans SC',system-ui,sans-serif"
INK, PEN, BLUE, ORANGE, RED, GREEN, PURPLE, GREYL = '#22304A', '#6A7385', '#3C78B4', '#D9772B', '#C84A3E', '#2E7D46', '#7B5EA7', '#C9CED6'


def t(x, y, s, size=14, fill=INK, anchor='start', bold=False, font=HAND, extra=''):
    b = ' font-weight="700"' if bold else ''
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-family="{font}"{b}{extra}>{E(s)}</text>'


def ln(x1, y1, x2, y2, col=INK, w=1.6, dash=None, extra=''):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-width="{w}"{d}{extra}/>'


def rc(x, y, w, h, fill='none', stroke='none', sw=1.2, rx=0, extra=''):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{extra}/>'


def circ(cx, cy, r=10, col=ORANGE, w=3, fill='none'):
    return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{fill}" stroke="{col}" stroke-width="{w}"/>'


def qmark(cx, cy, n, col=ORANGE):
    return (f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="9" fill="{col}"/>'
            f'<text x="{cx:.1f}" y="{cy + 4:.1f}" font-size="12" fill="#fff" text-anchor="middle" font-family="sans-serif" font-weight="700">{n}</text>')


def arrow(x1, y1, x2, y2, col=INK, w=1.8, mid='v79ak', dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    return f'<path d="M{x1:.1f} {y1:.1f} L{x2:.1f} {y2:.1f}" fill="none" stroke="{col}" stroke-width="{w}"{d} marker-end="url(#{mid})"/>'


DEFS = ('<defs>' + ''.join(
    f'<marker id="{i}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="{c}"/></marker>'
    for i, c in (('v79ak', INK), ('v79ao', ORANGE), ('v79ab', BLUE), ('v79ag', PEN), ('v79ar', RED))) +
    '<pattern id="v79hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="6" stroke="#9AA3B2" stroke-width="2"/></pattern></defs>')


def svg_open(aria, z=3):
    return (f'<svg viewBox="0 0 1280 720" width="1280" height="720" role="img" aria-label="{E(aria)}" '
            f'style="position:absolute;left:0;top:0;z-index:{z};pointer-events:none;overflow:visible" xmlns="http://www.w3.org/2000/svg">' + DEFS)


def hbar(x, y, w, rows, xmin, xmax, ticks, title, rowh=30, labw=230, refs=(), fmt='{:+.3f}', unit=''):
    """horizontal bars with 95% CI whiskers. rows: dict(label, est, lo, hi, col, note, hl, hatch, sub)
    returns (svg, dict label -> (cx_est, cy))"""
    o = []; pos = {}
    X0 = x + labw; W = w - labw - 70
    def sx(v): return X0 + (v - xmin) / (xmax - xmin) * W
    H = rowh * len(rows)
    o.append(t(x, y - 12, title, 15, INK, bold=True))
    for v in ticks:
        o.append(ln(sx(v), y, sx(v), y + H, '#E3E6EB', 1, '3 4'))
        o.append(t(sx(v), y + H + 15, ('{:.1f}'.format(v) if abs(v * 10 - round(v * 10)) < 1e-9 else '{:.2f}'.format(v)) + unit, 12, PEN, 'middle'))
    for val, lab, col in refs:
        o.append(ln(sx(val), y - 4, sx(val), y + H + 2, col, 1.6, '6 4'))
        o.append(t(sx(val) - 4, y - 1, lab, 12, col, 'end'))
    o.append(ln(sx(0), y - 2, sx(0), y + H, INK, 1.6))
    for i, r in enumerate(rows):
        cy = y + i * rowh + rowh / 2
        o.append(t(x, cy + 4, r['label'], r.get('ls', 13), INK, bold=r.get('bold', False)))
        if r.get('sub'): o.append(t(x, cy + 15, r['sub'], 10.5, PEN))
        e, lo, hi = r['est'], r['lo'], r['hi']
        x0, x1 = sx(min(0, e)), sx(max(0, e))
        fill = 'url(#v79hatch)' if r.get('hatch') else r['col']
        o.append(rc(x0, cy - rowh * 0.3, max(1.5, x1 - x0), rowh * 0.6, fill, r['col'], 1.2, 2, ' fill-opacity="0.85"'))
        if r.get('hatch'): o.append(rc(x0, cy - rowh * 0.3, max(1.5, x1 - x0), rowh * 0.6, r['col'], 'none', 0, 2, ' fill-opacity="0.35"'))
        if lo is not None:
            o.append(ln(sx(lo), cy, sx(hi), cy, INK, 1.5)); o.append(ln(sx(lo), cy - 5, sx(lo), cy + 5, INK, 1.5)); o.append(ln(sx(hi), cy - 5, sx(hi), cy + 5, INK, 1.5))
        lx = sx(max(e, hi if hi is not None else e)) + 6
        o.append(t(lx, cy + 4, r.get('fmt', fmt).format(e) + (r.get('note') or ''), 13, r.get('nc', INK), bold=r.get('hl', False)))
        if r.get('hl'): o.append(circ(sx(e), cy, 11, ORANGE, 3))
        pos[r['label']] = (sx(e), cy)
    return ''.join(o), pos, sx


def linechart(x, y, w, h, xmin, xmax, ymin, ymax, xticks, yticks, series, title, ylab='', bands=(), vlines=(), hlines=(), yfmt='{:.1f}'):
    """series: dict(name, pts [(x, est, lo, hi)], col, dash, w, label_at (x, dy), ci)"""
    o = []
    def sx(v): return x + (v - xmin) / (xmax - xmin) * w
    def sy(v): return y + h - (min(max(v, ymin), ymax) - ymin) / (ymax - ymin) * h
    o.append(t(x - 10, y - 14, title, 15, INK, bold=True))
    for x0, x1, lab, col, op in bands:
        o.append(rc(sx(x0), y, sx(x1) - sx(x0), h, col, 'none', 0, 0, f' fill-opacity="{op}"'))
        o.append(t((sx(x0) + sx(x1)) / 2, y + 13, lab, 12, col, 'middle', True))
    for v in yticks:
        o.append(ln(x, sy(v), x + w, sy(v), '#E3E6EB', 1, '3 4')); o.append(t(x - 6, sy(v) + 4, yfmt.format(v), 12, PEN, 'end'))
    for v in xticks:
        o.append(ln(sx(v), y + h, sx(v), y + h + 5, INK, 1.4)); o.append(t(sx(v), y + h + 18, f'L{v}', 12, PEN, 'middle'))
    for val, lab, col, dash in hlines:
        o.append(ln(x, sy(val), x + w, sy(val), col, 1.4, dash)); o.append(t(x + w + 4, sy(val) + 4, lab, 11.5, col))
    for xv, lab, col, dy in vlines:
        o.append(ln(sx(xv), y, sx(xv), y + h, col, 1.6, '6 4')); o.append(t(sx(xv) + 3, y + dy, lab, 12, col, bold=True))
    o.append(ln(x, y + h, x + w, y + h, INK, 2)); o.append(ln(x, y, x, y + h, INK, 2))
    if ylab: o.append(t(x + 4, y - 2, ylab, 12, PEN))
    for s in series:
        pts = s['pts']
        if s.get('ci', True) and pts and pts[0][2] is not None:
            up = ' '.join(f'{sx(p[0]):.1f},{sy(p[3]):.1f}' for p in pts); dn = ' '.join(f'{sx(p[0]):.1f},{sy(p[2]):.1f}' for p in reversed(pts))
            o.append(f'<polygon points="{up} {dn}" fill="{s["col"]}" fill-opacity="0.18" stroke="none"/>')
        d = ' '.join(f'{sx(p[0]):.1f},{sy(p[1]):.1f}' for p in pts)
        dash = f' stroke-dasharray="{s["dash"]}"' if s.get('dash') else ''
        o.append(f'<polyline points="{d}" fill="none" stroke="{s["col"]}" stroke-width="{s.get("w", 2.4)}"{dash} stroke-linejoin="round"/>')
        for p in pts:
            if s.get('dots', True): o.append(f'<circle cx="{sx(p[0]):.1f}" cy="{sy(p[1]):.1f}" r="2.6" fill="{s["col"]}"/>')
        if s.get('label_at'):
            lx, dy = s['label_at']; pv = [p for p in pts if p[0] == lx][0][1]
            o.append(t(sx(lx) + 6, sy(pv) + dy, s['name'], 13, s['col'], bold=True))
    return ''.join(o), sx, sy


def tokrow(x, y, toks, cw=None, h=24, fills=None, size=12):
    """row of token cells; toks = list of str; fills = list of (fill, stroke) or None. returns svg, list of (x_center, width)"""
    o = []; xs = []; cx = x
    for i, tk in enumerate(toks):
        w = cw if cw else max(20, 6.6 * len(tk) + 9)
        f, s = (fills[i] if fills and fills[i] else ('#FFFFFF', GREYL))
        o.append(rc(cx, y, w - 2, h, f, s, 1.2, 3))
        o.append(t(cx + (w - 2) / 2, y + h / 2 + 4.5, tk, size, INK, 'middle', font=SANS))
        xs.append((cx + (w - 2) / 2, w - 2)); cx += w
    return ''.join(o), xs, cx
