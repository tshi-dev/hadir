# Generates the repo's SVG figures in the plan's design language. Run from the repo root.
import io, os, random
OUT = 'docs/img'; os.makedirs(OUT, exist_ok=True)

INK, PAPER, LINE, ACC = '#141414', '#F7F5F0', '#D9D5CC', '#1F5F4A'
GREY, AMBER, RED, MUTE = '#6B6B6B', '#B8741A', '#B42318', '#9A968E'
DINK, DPAPER, DLINE, DACC = '#F2F0EB', '#121212', '#2A2A2A', '#4FB38A'
FONT = "'IBM Plex Sans Arabic','IBM Plex Sans','Segoe UI',Arial,sans-serif"

def esc(s): return s.replace('&', '&amp;').replace('<', '&lt;')

def svg(name, w, h, body, bg=PAPER):
    doc = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
           f'font-family="{FONT}" style="font-variant-numeric:tabular-nums">\n'
           f'<defs><marker id="ar" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">'
           f'<path d="M0,0 L8,4 L0,8 z" fill="{INK}"/></marker>'
           f'<marker id="arl" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">'
           f'<path d="M0,0 L8,4 L0,8 z" fill="{DINK}"/></marker></defs>\n'
           f'<rect width="{w}" height="{h}" fill="{bg}"/>\n{body}\n</svg>\n')
    io.open(f'{OUT}/{name}.svg', 'w', encoding='utf-8', newline='\n').write(doc)

def rect(x, y, w, h, fill='none', stroke=INK, sw=1.5, r=0):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'

def text(x, y, s, size=16, weight=400, fill=INK, anchor='start', rtl=False, op=1):
    d = ' direction="rtl"' if rtl else ''
    # in RTL, SVG "start" is the right end; callers pass visual intent (start = left edge at x)
    if rtl: anchor = {'start': 'end', 'end': 'start'}.get(anchor, anchor)
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
            f'text-anchor="{anchor}"{d} opacity="{op}">{esc(s)}</text>')

def line(x1, y1, x2, y2, stroke=INK, sw=1.5, dash='', arrow=False, dark=False):
    a = f' marker-end="url(#{"arl" if dark else "ar"})"' if arrow else ''
    dd = f' stroke-dasharray="{dash}"' if dash else ''
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{sw}"{dd}{a}/>'

def box(x, y, w, h, title, sub=None, fill=PAPER, stroke=INK, tcol=INK, scol=GREY, ts=17, dark=False):
    b = [rect(x, y, w, h, fill, stroke)]
    cy = y + h / 2
    if sub:
        b.append(text(x + w / 2, cy - 4, title, ts, 500, tcol, 'middle'))
        b.append(text(x + w / 2, cy + 16, sub, 13, 400, scol, 'middle'))
    else:
        b.append(text(x + w / 2, cy + 6, title, ts, 500, tcol, 'middle'))
    return '\n'.join(b)

def qr(x, y, size, seed=7, n=25):
    # placeholder pattern with real finder squares; not a scannable code
    rnd = random.Random(seed); m = size / n; out = [rect(x, y, size, size, '#FFFFFF', 'none')]
    def finder(cx, cy):
        return [rect(x + cx * m, y + cy * m, 7 * m, 7 * m, INK, 'none'),
                rect(x + (cx + 1) * m, y + (cy + 1) * m, 5 * m, 5 * m, '#FFFFFF', 'none'),
                rect(x + (cx + 2) * m, y + (cy + 2) * m, 3 * m, 3 * m, INK, 'none')]
    for cx, cy in [(0, 0), (n - 7, 0), (0, n - 7)]: out += finder(cx, cy)
    for i in range(n):
        for j in range(n):
            inf = (i < 8 and j < 8) or (i < 8 and j >= n - 8) or (i >= n - 8 and j < 8)
            if not inf and rnd.random() < 0.45:
                out.append(f'<rect x="{x + j * m:.1f}" y="{y + i * m:.1f}" width="{m:.1f}" height="{m:.1f}" fill="{INK}"/>')
    return '\n'.join(out)

def mark(x, y, s, col=ACC, dot=None):
    # the bay (square), the approach (line), the arrival (dot)
    dot = dot or col; sw = max(2, s * 0.09)
    return '\n'.join([rect(x, y, s, s, 'none', col, sw),
                      line(x + s * 0.22, y + s * 0.62, x + s * 0.62, y + s * 0.62, col, sw),
                      f'<circle cx="{x + s * 0.66}" cy="{y + s * 0.62}" r="{s * 0.11}" fill="{dot}"/>'])

# ───────────── 0. logo ─────────────
for name, bg, ink, acc in [('logo', PAPER, INK, ACC), ('logo-dark', DPAPER, DINK, DACC)]:
    b = [mark(60, 50, 100, acc), text(196, 118, 'Hadir', 84, 700, ink), text(200, 160, 'حاضر', 34, 500, acc, 'start', True)]
    svg(name, 600, 200, '\n'.join(b), bg=bg)
svg('mark', 256, 256, mark(28, 28, 200, ACC), bg=PAPER)

# ───────────── 1. cover ─────────────
b = [mark(80, 72, 64, ACC)]
b.append(text(170, 128, 'Hadir', 72, 700, INK))
b.append(text(390, 128, 'حاضر', 40, 500, ACC, 'start', True))
b.append(text(80, 230, 'Order-ahead that starts when you are about to arrive.', 22, 400, INK))
b.append(text(80, 262, 'Curbside without a phone call. The pager is your lock screen.', 22, 400, GREY))
b.append(text(80, 330, 'For cafés in Saudi Arabia. Sits beside Foodics.', 15, 400, MUTE))
# right: mini timeline
x0, y0 = 720, 190; pm = 20
b.append(line(x0, y0, x0 + 20 * pm, y0, LINE, 2))
for t, lab in [(0, 'paid 8:02'), (12.5, 'fired 8:14'), (17.5, 'ready 8:19'), (18, 'you arrive 8:20')]:
    xx = x0 + t * pm
    b.append(f'<circle cx="{xx}" cy="{y0}" r="5" fill="{ACC if t >= 17.5 else INK}"/>')
b.append(f'<rect x="{x0 + 12.5 * pm}" y="{y0 - 14}" width="{5 * pm}" height="28" fill="{AMBER}" opacity="0.9"/>')
b.append(text(x0, y0 + 44, '8:02 paid', 13, 400, GREY))
b.append(text(x0 + 12.5 * pm, y0 - 28, 'fired 8:14', 13, 500, INK))
b.append(text(x0 + 17.5 * pm, y0 + 44, 'ready 8:19', 13, 500, ACC))
b.append(text(x0 + 18 * pm + 14, y0 + 5, 'you arrive 8:20', 13, 500, ACC))
b.append(text(x0, y0 + 90, 'The order is held 30 seconds, not 13 minutes.', 15, 400, INK))
svg('cover', 1200, 400, '\n'.join(b))

# ───────────── 2. timeline: today vs Hadir ─────────────
b = []; X0, PM = 260, 44
b.append(text(60, 60, 'When the order reaches the bar', 26, 700))
b.append(text(60, 90, 'Same customer, same drink, arrives at minute 18. Prep takes 5 minutes.', 15, 400, GREY))
for t in range(0, 21, 5):
    xx = X0 + t * PM
    b.append(line(xx, 130, xx, 400, LINE, 1, '2 4'))
    b.append(text(xx, 122, f'{t} min' if t else '0', 12, 400, MUTE, 'middle'))
def row(y, label, sub, fire, ready, held_col, held_lab):
    o = [text(60, y - 6, label, 18, 700), text(60, y + 16, sub, 13, 400, GREY)]
    o.append(line(X0, y, X0 + 20 * PM, y, INK, 2))
    if fire > 0:
        o.append(f'<rect x="{X0}" y="{y - 10}" width="{fire * PM}" height="20" fill="none" stroke="{GREY}" stroke-dasharray="4 3"/>')
        o.append(text(X0 + fire * PM / 2, y - 18, 'scheduled, nothing made yet', 12, 400, GREY, 'middle'))
    o.append(f'<rect x="{X0 + fire * PM}" y="{y - 10}" width="{(ready - fire) * PM}" height="20" fill="{AMBER}"/>')
    o.append(text(X0 + (fire + ready) / 2 * PM, y + 4, 'preparing', 12, 500, '#FFFFFF', 'middle'))
    o.append(f'<rect x="{X0 + ready * PM}" y="{y - 10}" width="{(18 - ready) * PM}" height="20" fill="{held_col}"/>')
    o.append(text(X0 + (ready + 18) / 2 * PM, y - 18, held_lab, 12, 600, held_col, 'middle'))
    marks = [(0, 'paid, fired' if fire == 0 else 'paid', INK), (ready, 'ready', ACC), (18, 'arrives', ACC)]
    if fire > 0: marks.insert(1, (fire, 'fired', INK))
    for t, lab, col in marks:
        xx = X0 + t * PM
        o.append(f'<circle cx="{xx}" cy="{y}" r="5" fill="{col}"/>')
        dy = 52 if (lab == 'arrives' and 18 - ready < 2) else 36
        o.append(text(xx, y + dy, lab, 12, 500, col, 'middle'))
    return '\n'.join(o)
b.append(row(200, 'Today', 'every café app: fire at payment', 0, 5, RED, 'held 13 min, getting cold'))
b.append(row(340, 'Hadir', 'fire at arrival − prep − buffer', 12.5, 17.5, ACC, 'held 30 s'))
b.append(text(60, 430, 'fire_at = arrive_at − p90_prep(item, store, hour) − handoff_buffer', 14, 500, INK))
b.append(text(60, 452, 'Prep times are learned per item, per café, per hour of day from the kitchen\'s own timestamps. If the customer taps "5 minutes late" before firing, the order is rescheduled.', 13, 400, GREY))
svg('timeline', 1200, 480, '\n'.join(b))

# ───────────── 3. architecture ─────────────
b = [text(60, 50, 'System shape', 26, 700), text(60, 78, 'One service, one database. Modules, not microservices.', 15, 400, GREY)]
clients = [('Customer web', 'QR, no install'), ('Customer app', 'Live Activities, Wallet'), ('Staff tablet', 'queue, bays, overrides'), ('Owner web', 'settings, six numbers')]
for i, (t, s) in enumerate(clients):
    y = 120 + i * 80
    b.append(box(60, y, 230, 60, t, s)); b.append(line(290, y + 30, 410, y + 30, INK, 1.5, arrow=True))
b.append(rect(410, 120, 320, 300, '#FFFFFF', INK))
b.append(text(570, 155, 'API service', 20, 700, INK, 'middle'))
b.append(text(570, 178, 'TypeScript, Fastify, Drizzle', 13, 400, GREY, 'middle'))
for i, s in enumerate(['HTTP + WebSocket per store', 'Timing engine (fire_at)', 'Slot capacity', 'Loyalty ledger', 'Pager fan-out', 'Row-level security per brand']):
    b.append(line(440, 200 + i * 34, 700, 200 + i * 34, LINE, 1))
    b.append(text(440, 224 + i * 34, s, 14, 400, INK))
b.append(line(730, 200, 850, 200, INK, 1.5, arrow=True)); b.append(line(730, 330, 850, 330, INK, 1.5, arrow=True))
b.append(box(850, 160, 290, 80, 'PostgreSQL 16', 'the only store: events, ledger, RLS'))
b.append(box(850, 290, 290, 80, 'pg-boss on Postgres', 'jobs: "fire order A47 at 8:14"'))
ints = [('Foodics', 'menu, orders, status, invoice'), ("Café's own gateway", 'Moyasar or Tap, we hold no funds'), ('APNs / FCM', 'push, Live Activities, Live Updates'), ('WhatsApp Cloud API', 'OTP, ready, curbside'), ('Apple + Google Wallet', 'loyalty pass, live balance')]
for i, (t, s) in enumerate(ints):
    x = 60 + i * 224
    b.append(box(x, 520, 200, 64, t, s, ts=15))
    b.append(line(570, 420, x + 100, 520, INK, 1, arrow=True))
svg('architecture', 1200, 620, '\n'.join(b))

# ───────────── 4. lifecycle ─────────────
b = [text(60, 50, 'Order lifecycle', 26, 700), text(60, 78, 'Every transition is a row in order_event. The screens are projections of that log.', 15, 400, GREY)]
states = [('draft', PAPER, INK), ('paid', PAPER, INK), ('scheduled', GREY, '#FFFFFF'), ('fired', INK, '#FFFFFF'), ('preparing', AMBER, '#FFFFFF'), ('ready', ACC, '#FFFFFF'), ('handed', INK, '#FFFFFF')]
for i, (s, f, c) in enumerate(states):
    x = 60 + i * 158
    b.append(rect(x, 130, 130, 56, f, INK)); b.append(text(x + 65, 165, s, 17, 600, c, 'middle'))
    if i < 6: b.append(line(x + 130, 158, x + 158, 158, INK, 1.5, arrow=True))
notes = {2: 'fire_at computed, job queued', 3: 'pushed into Foodics', 5: 'pager fires on 2+ channels', 6: 'points earned here'}
for i, n in notes.items(): b.append(text(60 + i * 158 + 65, 210, n, 12, 400, GREY, 'middle'))
# branches
b.append(rect(297, 270, 130, 48, PAPER, GREY)); b.append(text(362, 300, 'cancelled', 15, 500, GREY, 'middle'))
b.append(line(283, 186, 330, 270, GREY, 1.2, '4 3', True)); b.append(line(441, 186, 400, 270, GREY, 1.2, '4 3', True))
b.append(text(362, 338, 'free until fired', 12, 400, GREY, 'middle'))
b.append(rect(850, 270, 130, 48, PAPER, RED)); b.append(text(915, 300, 'no_show', 15, 500, RED, 'middle'))
b.append(line(915, 186, 915, 270, RED, 1.2, '4 3', True)); b.append(text(915, 338, 'ready + 20 min, no handoff', 12, 400, RED, 'middle'))
b.append(rect(600, 270, 130, 48, PAPER, GREY)); b.append(text(665, 300, 'refunded', 15, 500, GREY, 'middle'))
b.append(line(427, 294, 600, 294, GREY, 1.2, '4 3', True)); b.append(line(850, 294, 730, 294, GREY, 1.2, '4 3', True))
svg('lifecycle', 1200, 370, '\n'.join(b))

# ───────────── 5. customer status (phone) ─────────────
W, H = 420, 860; b = []
b.append(rect(0, 0, W, H, INK, 'none', 0, 44)); b.append(rect(10, 10, W - 20, H - 20, PAPER, 'none', 0, 36))
R = W - 36
b.append(text(R, 92, 'المقهى، فرع العليا', 14, 400, GREY, 'end', True))
b.append(text(36, 92, '08:16', 14, 500, GREY, 'start'))
b.append(text(R, 190, 'A47', 84, 700, INK, 'end'))
b.append(text(R, 262, 'قيد التحضير', 40, 500, AMBER, 'end', True))
b.append(line(36, 300, R, 300, LINE, 1))
b.append(text(R, 340, 'بانتظارك خلال', 14, 400, GREY, 'end', True))
b.append(text(R, 440, '4:10', 104, 700, INK, 'end'))
b.append(text(R, 486, 'بدأنا تحضيره ٨:١٤ ليكون حارًا عند وصولك ٨:٢٠', 15, 400, INK, 'end', True))
b.append(line(36, 520, R, 520, LINE, 1))
b.append(text(R, 556, 'الموقف', 14, 400, GREY, 'end', True))
b.append(text(R, 626, '4', 72, 700, INK, 'end'))
b.append(text(36, 626, 'كامري بيضاء، ٤٧…', 15, 400, GREY, 'start', True))
b.append(rect(36, 672, R - 36, 56, ACC, 'none', 0, 4)); b.append(text(W / 2, 708, 'وصلت', 20, 500, '#FFFFFF', 'middle', True))
b.append(rect(36, 744, R - 36, 52, 'none', INK, 1.5, 4)); b.append(text(W / 2, 777, 'متأخر ٥ دقائق', 17, 500, INK, 'middle', True))
b.append(text(R, 832, '١٢٠ نقطة، مكافأة قهوة متاحة', 13, 400, GREY, 'end', True))
svg('customer-status', W, H, '\n'.join(b), bg='none')

# ───────────── 6. staff tablet (dark) ─────────────
W, H = 1200, 800; b = []
b.append(rect(0, 0, W, H, DPAPER, 'none')); b.append(line(0, 64, W, 64, DLINE, 1))
b.append(text(W - 40, 40, 'فرع العليا', 18, 600, DINK, 'end', True))
b.append(text(W / 2, 42, '08:16', 22, 600, DINK, 'middle'))
b.append(mark(40, 20, 24, DACC)); b.append(f'<circle cx="84" cy="34" r="6" fill="{DACC}"/>'); b.append(text(100, 40, 'الطلبات المسبقة: تعمل', 15, 400, DINK, 'start', True))
# queue (right pane)
QX, QW = 640, 520
b.append(text(QX + QW, 100, 'الطابور', 14, 400, MUTE, 'end', True))
cards = [('A45', 'سارة، لاتيه ×٢، كرواسون', 'بانتظارك', '0:20', DACC, 'الموقف 4'),
         ('A47', 'خالد، فلات وايت', 'قيد التحضير', '2:40', AMBER, 'الموقف 2'),
         ('A44', 'نورة، أمريكانو مثلج', 'بانتظارك', '6:10', RED, 'الكاونتر'),
         ('A48', 'فهد، كابتشينو، سبانش لاتيه', 'يبدأ 8:19', '', GREY, 'الموقف 5')]
for i, (code, who, st, age, col, where) in enumerate(cards):
    y = 112 + i * 136
    b.append(rect(QX, y, QW, 120, '#1A1A1A', DLINE)); b.append(rect(QX + QW - 6, y, 6, 120, col, 'none'))
    b.append(text(QX + QW - 24, y + 52, code, 40, 700, DINK, 'end'))
    b.append(text(QX + QW - 24, y + 84, who, 15, 400, MUTE, 'end', True))
    b.append(text(QX + QW - 24, y + 108, where, 13, 400, MUTE, 'end', True))
    b.append(text(QX + 24, y + 52, st, 22, 500, col, 'start', True))
    if age: b.append(text(QX + 24, y + 92, age, 28, 600, col if col in (RED,) else DINK, 'start'))
# bays (left pane)
b.append(text(600, 100, 'المواقف', 14, 400, MUTE, 'end', True))
bays = {1: None, 2: ('A47', 'خالد', AMBER, 'في الطريق'), 3: None, 4: ('A45', 'سارة', DACC, 'وصلت 0:20'), 5: ('A48', 'فهد', GREY, 'محجوز 8:19'), 6: None}
for n in range(1, 7):
    cx = 40 + ((n - 1) % 3) * 190; cy = 112 + ((n - 1) // 3) * 190
    info = bays[n]
    fill = (info[2] if info and info[2] == DACC else '#1A1A1A')
    b.append(rect(cx, cy, 170, 170, fill, info[2] if info else DLINE, 2 if info else 1))
    tc = DPAPER if fill == DACC else DINK
    b.append(text(cx + 16, cy + 52, str(n), 44, 700, tc, 'start'))
    if info:
        b.append(text(cx + 154, cy + 118, info[0], 26, 700, tc, 'end'))
        b.append(text(cx + 154, cy + 146, f'{info[1]}، {info[3]}', 13, 400, tc, 'end', True))
b.append(rect(40, 520, 265, 56, DACC, 'none', 0, 4)); b.append(text(172, 555, 'سُلّم', 20, 500, DPAPER, 'middle', True))
b.append(rect(325, 520, 265, 56, 'none', DINK, 1.5, 4)); b.append(text(457, 555, 'ابدأ الآن', 20, 500, DINK, 'middle', True))
b.append(text(600, 640, 'كل ضغطة "ابدأ الآن" أو "تأخير" تُسجَّل وتُحسّن تقدير وقت التحضير', 13, 400, MUTE, 'end', True))
svg('staff-queue', W, H, '\n'.join(b), bg=DPAPER)

# ───────────── 7. bay sign (A4) ─────────────
W, H = 595, 842; b = []
b.append(rect(24, 24, W - 48, H - 48, 'none', INK, 3))
b.append(text(W / 2, 400, '4', 380, 700, INK, 'middle'))
b.append(qr(W / 2 - 100, 440, 200, seed=4))
b.append(text(W / 2, 712, 'امسح وأنت بسيارتك', 30, 500, INK, 'middle', True))
b.append(text(W / 2, 746, 'Scan from your car', 15, 400, GREY, 'middle'))
b.append(line(48, 780, W - 48, 780, INK, 1.5))
b.append(mark(48, 792, 22, ACC)); b.append(text(80, 809, 'Hadir', 16, 700, ACC)); b.append(text(W - 48, 809, 'حاضر', 16, 500, ACC, 'end', True))
svg('bay-sign', W, H, '\n'.join(b))

# ───────────── 8. wallet pass ─────────────
W, H = 360, 520; b = []
b.append(rect(0, 0, W, H, PAPER, LINE, 1, 14))
b.append(text(W - 20, 38, 'المقهى', 17, 600, INK, 'end', True)); b.append(mark(20, 20, 20, ACC)); b.append(text(48, 36, 'ذهبي', 13, 500, ACC, 'start', True))
b.append(rect(0, 56, W, 120, ACC, 'none'))
b.append(text(W - 20, 142, '120', 72, 700, '#FFFFFF', 'end')); b.append(text(20, 142, 'نقطة', 16, 400, '#FFFFFF', 'start', True))
rows = [('أقرب فرع', 'العليا، ٤٠٠ م'), ('مكافأة متاحة', 'قهوة مجانية'), ('آخر زيارة', 'أمس، ٨:٢٠')]
for i, (k, v) in enumerate(rows):
    y = 210 + i * 46
    b.append(text(W - 20, y, k, 11, 400, GREY, 'end', True)); b.append(text(W - 20, y + 20, v, 15, 500, INK, 'end', True))
b.append(qr(W / 2 - 60, 350, 120, seed=11, n=21))
b.append(text(W / 2, 498, 'HDR 2F9K', 12, 500, GREY, 'middle'))
svg('wallet-pass', W, H, '\n'.join(b), bg='none')

# ───────────── 9. entity map ─────────────
b = [text(60, 50, 'Data model', 26, 700), text(60, 78, 'Orders are an event log. Loyalty is a ledger. Customers are global, memberships are per brand. Row-level security on everything with brand_id.', 14, 400, GREY)]
def group(x, y, w, h, title, col=LINE):
    return rect(x, y, w, h, 'none', col, 1.2) + text(x + 12, y + 22, title, 13, 600, GREY)
def tbl(x, y, name, cols, w=170, key=False):
    o = [rect(x, y, w, 40 + 16 * len(cols), '#FFFFFF', INK if key else GREY, 1.5 if key else 1)]
    o.append(rect(x, y, w, 30, INK if key else PAPER, 'none'))
    o.append(text(x + 10, y + 20, name, 13, 700, '#FFFFFF' if key else INK))
    for i, c in enumerate(cols): o.append(text(x + 10, y + 50 + i * 16, c, 11, 400, GREY))
    return '\n'.join(o)
b.append(group(40, 100, 300, 330, 'TENANCY'))
b.append(tbl(60, 130, 'brand', ['slug', 'name_ar, name_en', 'cr_number, vat_number']))
b.append(tbl(60, 230, 'store', ['lat, lng, geofence_m', 'max_orders_per_5min', 'prayer_mode', 'accepting'], key=True))
b.append(tbl(240, 130, 'pickup_spot', ['label', 'qr_token'], w=92))
b.append(tbl(240, 230, 'prayer_window', ['adhan_at', 'pause_from/to'], w=92))
b.append(tbl(240, 330, 'staff_user', ['pin_hash', 'role'], w=92))
b.append(group(360, 100, 230, 330, 'MENU'))
b.append(tbl(380, 130, 'menu_item', ['pos_ref (Foodics)', 'price_h (halalas)', 'default_prep_s'], w=190))
b.append(tbl(380, 240, 'modifier_group', ['min_pick, max_pick'], w=190))
b.append(tbl(380, 320, 'modifier', ['price_h, extra_prep_s'], w=190))
b.append(group(610, 100, 250, 150, 'CUSTOMER (global)'))
b.append(tbl(628, 130, 'customer', ['phone_e164', 'lang, consent', 'deleted_at'], w=106))
b.append(tbl(742, 130, 'customer_vehicle', ['plate_enc', 'colour, model'], w=115))
b.append(group(610, 270, 560, 300, 'ORDERS'))
b.append(tbl(630, 300, 'order', ['state (enum)', 'mode: counter | curbside', 'arrive_at, fire_at', 'fired_at, ready_at, handed_at', 'total_h, pos_order_ref'], w=190, key=True))
b.append(tbl(840, 300, 'order_event', ['from_state, to_state', 'actor_type, reason'], w=150, key=True))
b.append(tbl(1005, 300, 'arrival_signal', ['source: spot_qr, tap,', 'geofence, staff'], w=150))
b.append(tbl(840, 400, 'order_item', ['name snapshot', 'prep_s'], w=150))
b.append(tbl(1005, 400, 'payment', ['provider_ref', 'state, refunded_h'], w=150))
b.append(tbl(840, 480, 'pager_delivery', ['channel, delivered'], w=150))
b.append(group(880, 100, 290, 150, 'LOYALTY'))
b.append(tbl(900, 130, 'loyalty_account', ['balance (cache)', 'code (scannable)'], w=120))
b.append(tbl(1035, 130, 'loyalty_ledger', ['delta, kind', 'expires_at'], w=120, key=True))
b.append(group(40, 450, 550, 120, 'DERIVED AND OPS'))
b.append(tbl(60, 480, 'prep_time_sample', ['p50, p90 per item, hour'], w=180))
b.append(tbl(255, 480, 'webhook_inbox', ['provider, event_id'], w=160))
b.append(tbl(430, 480, 'audit_log', ['before, after'], w=150))
# relations
b.append(line(230, 260, 630, 330, INK, 1, arrow=True))   # store -> order
b.append(line(680, 208, 680, 300, INK, 1, arrow=True))   # customer -> order
b.append(line(820, 345, 840, 345, INK, 1, arrow=True))   # order -> event
b.append(line(960, 208, 960, 300, INK, 1, dash='4 3', arrow=True))  # loyalty_account <- order (ledger on handed)
b.append(line(730, 160, 900, 160, INK, 1, arrow=True))   # customer -> loyalty_account
b.append(line(1020, 160, 1035, 160, INK, 1, arrow=True))
b.append(line(400, 440, 400, 480, INK, 1, dash='4 3', arrow=True))  # events -> prep samples (nightly)
b.append(text(410, 468, 'nightly percentile_cont over order_event', 11, 400, GREY))
svg('erd', 1200, 600, '\n'.join(b))
print('wrote', sorted(os.listdir(OUT)))
