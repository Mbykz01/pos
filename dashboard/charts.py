"""
Small pure-Python helpers that compute everything an SVG chart needs (bar
coordinates, pie slice paths) so the templates only have to loop and render
— no JavaScript charting library, no CDN, so this works fully offline.
"""
import math

PIE_COLORS = ['#0F4C3A', '#C8932F', '#1B6B52', '#9C7222', '#5B5448', '#7A8C7E']
OTHER_COLOR = '#C9C2B4'


def build_weekly_trend(daily_rows, chart_width=280, bar_max_height=100, baseline_y=130):
    """
    daily_rows: list of dicts with at least {'label': 'Mon', 'amount': <number>}.
    Returns (rows, max_amount) where each row has pre-computed pixel
    coordinates (x, bar_y, bar_width, bar_height, label_x) added — no
    arithmetic needs to happen inside the template.
    """
    n = len(daily_rows) or 1
    gap = 8
    bar_width = (chart_width - gap * (n - 1)) / n
    amounts = [float(r['amount']) for r in daily_rows]
    max_amount = max(amounts) if amounts else 0

    rows = []
    for i, r in enumerate(daily_rows):
        amount = float(r['amount'])
        if max_amount > 0 and amount > 0:
            height = max((amount / max_amount) * bar_max_height, 4)
        else:
            height = 0
        x = i * (bar_width + gap)
        rows.append({
            **r,
            'x': round(x, 1),
            'bar_y': round(baseline_y - height, 1),
            'bar_width': round(bar_width, 1),
            'bar_height': round(height, 1),
            'label_x': round(x + bar_width / 2, 1),
        })
    return rows, max_amount


def _point_on_circle(cx, cy, r, angle_deg):
    """Point at angle_deg, measured clockwise from 12 o'clock."""
    angle_rad = math.radians(angle_deg)
    x = cx + r * math.sin(angle_rad)
    y = cy - r * math.cos(angle_rad)
    return x, y


def build_pie_slices(items, cx=70, cy=70, r=65):
    """
    items: list of (name, value) tuples, value > 0, already sorted/limited
    by the caller (e.g. top 5 + an 'Other' bucket for the rest).
    Returns (slices, total) — each slice has name/value/pct/color, plus
    either a ready-to-use SVG 'path' (wedge) or 'is_full_circle' for the
    single-product edge case (a wedge path degenerates at exactly 100%).
    """
    total = sum(value for _, value in items)
    if total <= 0:
        return [], 0

    slices = []
    cumulative_deg = 0.0
    for i, (name, value) in enumerate(items):
        pct = (value / total) * 100
        sweep_deg = (value / total) * 360
        color = OTHER_COLOR if name == 'Other' else PIE_COLORS[i % len(PIE_COLORS)]

        if len(items) == 1:
            slices.append({
                'name': name, 'value': value, 'pct': pct, 'color': color,
                'is_full_circle': True, 'cx': cx, 'cy': cy, 'r': r,
            })
        else:
            start_deg = cumulative_deg
            end_deg = cumulative_deg + sweep_deg
            x1, y1 = _point_on_circle(cx, cy, r, start_deg)
            x2, y2 = _point_on_circle(cx, cy, r, end_deg)
            large_arc = 1 if sweep_deg > 180 else 0
            path = f"M {cx},{cy} L {x1:.2f},{y1:.2f} A {r},{r} 0 {large_arc} 1 {x2:.2f},{y2:.2f} Z"
            slices.append({
                'name': name, 'value': value, 'pct': pct, 'color': color,
                'is_full_circle': False, 'path': path,
            })
            cumulative_deg = end_deg

    return slices, total
