"""UI styling, SVG diagrams, and HTML components for the Streamlit launcher.

All functions in this module are pure (no Streamlit imports or SSH calls), so
they can be unit-tested directly without spinning up `AppTest`. Dynamic text
is always HTML-escaped, icons are inline Lucide-style SVGs (no emojis), and
colors derive from Streamlit's theme variables with safe `color-mix()` borders
so both dark and light themes preserve legible contrast.
"""

from __future__ import annotations

import html
from typing import Any

# Fluorescence-inspired channel accent colors for the live DAG nodes.
_CHANNEL_COLORS = ("#38bdf8", "#34d399", "#fbbf24", "#fb7185")


def _esc(value: Any) -> str:
    """Escape *value* for safe insertion into HTML text or attributes.

    Parameters
    ----------
    value : object
        Any value to render as text.

    Returns
    -------
    str
        HTML-escaped string.
    """
    return html.escape(str("" if value is None else value), quote=True)


def _svg_check(size: int = 12) -> str:
    """Inline SVG check icon.

    Parameters
    ----------
    size : int, optional
        Width and height in pixels (default 12).

    Returns
    -------
    str
    """
    return (
        f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
        'stroke="currentColor" stroke-width="2.6" stroke-linecap="round" '
        'stroke-linejoin="round" aria-hidden="true">'
        '<polyline points="20 6 9 17 4 12"/></svg>'
    )


def _svg_alert(size: int = 12) -> str:
    """Inline SVG warning/alert icon.

    Parameters
    ----------
    size : int, optional
        Width and height in pixels (default 12).

    Returns
    -------
    str
    """
    return (
        f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
        'stroke="currentColor" stroke-width="2.4" stroke-linecap="round" '
        'stroke-linejoin="round" aria-hidden="true">'
        '<circle cx="12" cy="12" r="10"/>'
        '<line x1="12" y1="8" x2="12" y2="12"/>'
        '<line x1="12" y1="16" x2="12.01" y2="16"/></svg>'
    )


def _svg_dot(size: int = 10) -> str:
    """Inline SVG status circle icon.

    Parameters
    ----------
    size : int, optional
        Width and height in pixels (default 10).

    Returns
    -------
    str
    """
    return (
        f'<svg width="{size}" height="{size}" viewBox="0 0 12 12" '
        'fill="currentColor" aria-hidden="true">'
        '<circle cx="6" cy="6" r="4.5"/></svg>'
    )


def theme_css() -> str:
    """Return the global stylesheet injected once at launcher startup.

    Uses Streamlit's own theme custom properties (`--background-color`,
    `--secondary-background-color`, `--text-color`, `--primary-color`) so
    both dark and light modes render cleanly. Never emits `.st-key-advanced_`
    selectors so `launcher_core.simple_style` remains isolated.

    Returns
    -------
    str
        A `<style>` block ready for `st.html`.
    """
    return """<style>
/* Keep live auto-refresh regions crisp instead of dimming while redrawing. */
[data-stale='true'] { opacity: 1 !important; transition: none !important; }

/* Subtle HPC workbench spacing and typography polish. */
.block-container {
  padding-top: 1.15rem !important;
  padding-bottom: 2.25rem !important;
  max-width: 1440px !important;
}

code, pre, [data-testid="stCodeBlock"] {
  font-family: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace !important;
}

[data-testid="stMetricValue"], [data-testid="stDataFrame"], .pw-num {
  font-variant-numeric: tabular-nums;
}

[data-testid="stVerticalBlockBorderWrapper"] {
  border-color: color-mix(in srgb, var(--text-color) 14%, transparent) !important;
  border-radius: 10px !important;
  background: color-mix(in srgb, var(--secondary-background-color) 72%, var(--background-color));
}

[data-testid="stMetric"] {
  border: 1px solid color-mix(in srgb, var(--text-color) 14%, transparent);
  border-radius: 8px;
  padding: 0.65rem 0.85rem;
  background: var(--secondary-background-color);
}

[data-testid="stTabs"] [role="tablist"] {
  gap: 0.35rem;
  border-bottom: 1px solid color-mix(in srgb, var(--text-color) 16%, transparent);
}

[data-testid="stTabs"] button[role="tab"] {
  cursor: pointer;
  font-weight: 500;
  padding: 0.45rem 0.85rem;
}

button, [role="tab"], summary {
  cursor: pointer;
}

button:focus-visible, input:focus-visible, textarea:focus-visible, select:focus-visible, [role="tab"]:focus-visible {
  outline: 2px solid var(--primary-color) !important;
  outline-offset: 2px;
}

/* Custom workbench component styles. */
.pw-header {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
  padding: 0.7rem 0.95rem;
  margin-bottom: 0.75rem;
  border-radius: 10px;
  border: 1px solid color-mix(in srgb, var(--text-color) 14%, transparent);
  background: var(--secondary-background-color);
}

.pw-header-left {
  display: flex;
  align-items: center;
  gap: 0.7rem;
  min-width: 0;
}

.pw-logo {
  width: 34px;
  height: 34px;
  border-radius: 8px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  color: var(--primary-color);
  background: color-mix(in srgb, var(--primary-color) 14%, transparent);
  border: 1px solid color-mix(in srgb, var(--primary-color) 48%, transparent);
}

.pw-title {
  margin: 0;
  font-size: 1.2rem;
  font-weight: 600;
  line-height: 1.2;
  letter-spacing: -0.015em;
  color: var(--text-color);
}

.pw-subtitle {
  margin: 0.12rem 0 0;
  font-size: 0.76rem;
  font-family: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
  color: color-mix(in srgb, var(--text-color) 66%, transparent);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  max-width: min(68vw, 760px);
}

.pw-header-badges {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.4rem;
}

.pw-chip {
  display: inline-flex;
  align-items: center;
  gap: 0.35rem;
  padding: 0.2rem 0.55rem;
  border-radius: 6px;
  font-size: 0.75rem;
  font-weight: 600;
  line-height: 1.25;
  white-space: nowrap;
  border: 1px solid transparent;
}

.pw-chip-ok {
  background: color-mix(in srgb, #22c55e 15%, transparent);
  border-color: color-mix(in srgb, #22c55e 45%, transparent);
  color: color-mix(in srgb, #22c55e 82%, var(--text-color));
}

.pw-chip-info {
  background: color-mix(in srgb, #38bdf8 15%, transparent);
  border-color: color-mix(in srgb, #38bdf8 45%, transparent);
  color: color-mix(in srgb, #38bdf8 82%, var(--text-color));
}

.pw-chip-warn {
  background: color-mix(in srgb, #f59e0b 16%, transparent);
  border-color: color-mix(in srgb, #f59e0b 48%, transparent);
  color: color-mix(in srgb, #f59e0b 84%, var(--text-color));
}

.pw-chip-err {
  background: color-mix(in srgb, #ef4444 16%, transparent);
  border-color: color-mix(in srgb, #ef4444 48%, transparent);
  color: color-mix(in srgb, #ef4444 82%, var(--text-color));
}

.pw-chip-neutral {
  background: color-mix(in srgb, var(--text-color) 8%, transparent);
  border-color: color-mix(in srgb, var(--text-color) 18%, transparent);
  color: color-mix(in srgb, var(--text-color) 72%, transparent);
}

.pw-cap-card {
  margin-top: 0.5rem;
  padding: 0.6rem 0.7rem;
  border-radius: 8px;
  border: 1px solid color-mix(in srgb, var(--text-color) 14%, transparent);
  background: color-mix(in srgb, var(--background-color) 65%, var(--secondary-background-color));
  display: flex;
  flex-direction: column;
  gap: 0.45rem;
}

.pw-cap-heading {
  font-size: 0.72rem;
  font-weight: 600;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: color-mix(in srgb, var(--text-color) 62%, transparent);
}

.pw-cap-row {
  display: flex;
  flex-direction: column;
  gap: 0.2rem;
}

.pw-cap-meta {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.35rem;
  font-size: 0.75rem;
  font-family: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
  font-variant-numeric: tabular-nums;
}

.pw-cap-sub {
  font-size: 0.7rem;
  color: color-mix(in srgb, var(--text-color) 60%, transparent);
}

.pw-bar-track {
  height: 6px;
  border-radius: 999px;
  overflow: hidden;
  background: color-mix(in srgb, var(--text-color) 12%, transparent);
}

.pw-bar-fill {
  height: 100%;
  border-radius: 999px;
}

.pw-dag-wrap {
  border-radius: 8px;
  padding: 0.5rem;
  border: 1px solid color-mix(in srgb, var(--text-color) 14%, transparent);
  background: color-mix(in srgb, var(--background-color) 85%, transparent);
  overflow-x: auto;
}

.pw-preflight {
  list-style: none;
  margin: 0.4rem 0 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 0.38rem;
}

.pw-preflight li {
  display: flex;
  align-items: center;
  gap: 0.45rem;
  font-size: 0.78rem;
  line-height: 1.3;
}

.pw-pf-icon {
  width: 18px;
  height: 18px;
  border-radius: 999px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.pw-kpi-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 0.55rem;
  margin: 0.4rem 0 0.75rem;
}

.pw-kpi-card {
  padding: 0.65rem 0.8rem;
  border-radius: 8px;
  border: 1px solid color-mix(in srgb, var(--text-color) 14%, transparent);
  background: var(--secondary-background-color);
}

.pw-kpi-label {
  font-size: 0.74rem;
  color: color-mix(in srgb, var(--text-color) 65%, transparent);
}

.pw-kpi-value {
  margin-top: 0.12rem;
  font-size: 1.05rem;
  font-weight: 600;
  font-family: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
  font-variant-numeric: tabular-nums;
  color: var(--text-color);
}

.pw-kpi-sub {
  margin-top: 0.1rem;
  font-size: 0.72rem;
  color: color-mix(in srgb, var(--text-color) 62%, transparent);
}

.pw-stepper {
  display: grid;
  grid-template-columns: repeat(6, minmax(0, 1fr));
  gap: 0.35rem;
  margin: 0.25rem 0 0.65rem;
}

@media (max-width: 720px) {
  .pw-stepper { grid-template-columns: repeat(3, minmax(0, 1fr)); }
}

.pw-step {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 0.15rem;
  padding: 0.4rem 0.35rem;
  border-radius: 7px;
  font-size: 0.75rem;
  font-weight: 600;
  text-align: center;
  border: 1px solid transparent;
}

.pw-step-top {
  display: inline-flex;
  align-items: center;
  gap: 0.28rem;
  white-space: nowrap;
}

.pw-step-sub {
  font-size: 0.68rem;
  font-weight: 500;
  opacity: 0.85;
}

.pw-seam-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 0.6rem;
  margin-bottom: 0.65rem;
}

.pw-seam-card {
  padding: 0.65rem 0.75rem;
  border-radius: 8px;
  border: 1px solid color-mix(in srgb, var(--text-color) 14%, transparent);
  background: color-mix(in srgb, var(--background-color) 65%, var(--secondary-background-color));
  display: flex;
  flex-direction: column;
  gap: 0.45rem;
}

.pw-seam-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.4rem;
  font-size: 0.78rem;
  font-family: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
}

.pw-seam-axis {
  display: flex;
  flex-direction: column;
  gap: 0.2rem;
}

.pw-seam-axis-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-size: 0.72rem;
  font-family: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
  font-variant-numeric: tabular-nums;
}

.pw-seam-bar-row {
  display: grid;
  grid-template-columns: 38px 1fr 42px;
  align-items: center;
  gap: 0.4rem;
  font-size: 0.7rem;
  font-family: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
  font-variant-numeric: tabular-nums;
}

@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    transition-duration: 0.01ms !important;
    animation-duration: 0.01ms !important;
  }
}
</style>"""


def brand_header_html(
    target: str = "",
    wf_dir: str = "",
    *,
    connected: bool = False,
    n_active: int = 0,
) -> str:
    """Render the compact workbench brand header bar.

    Parameters
    ----------
    target : str, optional
        Connected SSH target (e.g. `user@host`).
    wf_dir : str, optional
        Selected workflow folder on the cluster.
    connected : bool, optional
        Whether an SSH connection is currently active.
    n_active : int, optional
        Number of active/running jobs to highlight in a badge.

    Returns
    -------
    str
        HTML markup safe for `st.html`.
    """
    logo = (
        '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" '
        'stroke="currentColor" stroke-width="2" stroke-linecap="round" '
        'stroke-linejoin="round" aria-hidden="true">'
        '<rect x="3" y="3" width="7" height="7" rx="1"/>'
        '<rect x="14" y="3" width="7" height="7" rx="1"/>'
        '<rect x="3" y="14" width="7" height="7" rx="1"/>'
        '<rect x="14" y="14" width="7" height="7" rx="1"/></svg>'
    )
    parts = [p for p in (target, wf_dir) if p]
    subtitle = " · ".join(parts) if parts else "Bioimaging HPC workbench"
    status_chip = (
        f'<span class="pw-chip pw-chip-ok">{_svg_check(11)}Connected</span>'
        if connected
        else f'<span class="pw-chip pw-chip-neutral">{_svg_dot(8)}'
        "Not connected</span>"
    )
    active_chip = (
        f'<span class="pw-chip pw-chip-info pw-num">{_svg_dot(8)}'
        f"{int(n_active)} active</span>"
        if n_active > 0
        else ""
    )
    return (
        '<div class="pw-header" role="banner">'
        '<div class="pw-header-left">'
        f'<div class="pw-logo">{logo}</div>'
        '<div style="min-width:0;">'
        '<h1 class="pw-title">patchworks launcher</h1>'
        f'<p class="pw-subtitle">{_esc(subtitle)}</p>'
        "</div>"
        "</div>"
        f'<div class="pw-header-badges">{active_chip}{status_chip}</div>'
        "</div>"
    )


def cluster_capacity_html(info: dict[str, Any] | None) -> str:
    """Render a compact sidebar snapshot of cluster partition availability.

    Parameters
    ----------
    info : dict or None
        Parsed output from `launcher_core.parse_cluster_info`.

    Returns
    -------
    str
        HTML card for up to three partitions (GPU partitions first), or `""`
        when *info* has no partitions.
    """
    partitions = (info or {}).get("partitions") or {}
    if not partitions:
        return ""
    ordered = sorted(
        partitions.items(),
        key=lambda kv: (not bool(kv[1].get("gres")), kv[0]),
    )[:3]
    rows_html = []
    for name, meta in ordered:
        cpus = int(meta.get("cpus") or 0)
        idle = int(meta.get("idle_cpus") or 0)
        pct = max(0, min(100, round(100 * idle / cpus))) if cpus > 0 else 0
        gres = ", ".join(meta.get("gres") or ())
        up = bool(meta.get("up", True))
        bar_color = "#22c55e" if gres else "#38bdf8"
        if not up:
            bar_color = "#ef4444"
        sub = f"{gres} · up" if (gres and up) else ("up" if up else "DOWN")
        if gres and not up:
            sub = f"{gres} · DOWN"
        rows_html.append(
            '<div class="pw-cap-row">'
            '<div class="pw-cap-meta">'
            f"<span>{_esc(name)}</span>"
            f"<span>{idle} / {cpus} idle</span>"
            "</div>"
            '<div class="pw-bar-track">'
            f'<div class="pw-bar-fill" style="width:{pct}%;'
            f'background:{bar_color};"></div>'
            "</div>"
            f'<div class="pw-cap-sub">{_esc(sub)}</div>'
            "</div>"
        )
    return (
        '<div class="pw-cap-card">'
        '<div class="pw-cap-heading">Cluster capacity</div>'
        + "".join(rows_html)
        + "</div>"
    )


def pipeline_dag_svg(
    shared: dict[str, Any],
    segs: list[dict[str, Any]],
    relations: list[dict[str, Any]],
    *,
    bundle: bool = True,
) -> str:
    """Render an inline SVG diagram showing the configured pipeline topology.

    Parameters
    ----------
    shared : dict
        Shared image/tiling configuration fields.
    segs : list of dict
        Segmentation entries (uses `label_name`, `method`, and `channel`).
    relations : list of dict
        Relation entries between segmentation labels.
    bundle : bool, optional
        Whether the run packs a zip/iso bundle at the end (default True).

    Returns
    -------
    str
        HTML wrapper containing an accessible inline `<svg>`.
    """
    items = segs or [
        {"label_name": "labels", "method": "cellpose", "channel": 0}
    ]
    n = len(items)
    height = max(142, 48 + n * 42)
    mid_y = height / 2.0
    level = shared.get("level", 0)
    src_sub = f"image.zarr · L{level}" if level else "image.zarr"
    rel_count = len(relations)
    if rel_count and bundle:
        end_sub = f"{rel_count} rel · zip"
    elif rel_count:
        end_sub = f"{rel_count} relation" + ("s" if rel_count > 1 else "")
    elif bundle:
        end_sub = "+ zip bundle"
    else:
        end_sub = "labels"

    nodes = []
    for idx, seg in enumerate(items):
        y = mid_y if n == 1 else 28.0 + idx * ((height - 56.0) / max(1, n - 1))
        label = str(seg.get("label_name") or f"seg_{idx}")[:14]
        method = str(seg.get("method") or "cellpose")[:12]
        ch = int(seg.get("channel") or 0)
        accent = _CHANNEL_COLORS[ch % len(_CHANNEL_COLORS)]
        nodes.append(
            f'<path d="M 102 {mid_y:.1f} C 122 {mid_y:.1f}, 122 {y:.1f}, '
            f'142 {y:.1f}" fill="none" stroke="currentColor" '
            'stroke-opacity="0.35" stroke-width="1.5"/>'
            f'<rect x="142" y="{y - 16:.1f}" width="96" height="32" rx="6" '
            f'fill="var(--secondary-background-color)" stroke="{accent}" '
            'stroke-width="1.35"/>'
            f'<text x="190" y="{y - 2:.1f}" text-anchor="middle" '
            'fill="currentColor" font-size="11" font-weight="600" '
            'font-family="JetBrains Mono, ui-monospace, monospace">'
            f"{_esc(label)}</text>"
            f'<text x="190" y="{y + 10:.1f}" text-anchor="middle" '
            'fill="currentColor" fill-opacity="0.65" font-size="9.5">'
            f"{_esc(method)}</text>"
            f'<path d="M 238 {y:.1f} C 256 {y:.1f}, 256 {mid_y:.1f}, '
            f'274 {mid_y:.1f}" fill="none" stroke="currentColor" '
            'stroke-opacity="0.35" stroke-width="1.5"/>'
        )

    aria = (
        f"Pipeline graph: convert to {len(items)} segmentation(s), then merge"
    )
    return (
        '<div class="pw-dag-wrap">'
        f'<svg viewBox="0 0 368 {height}" width="100%" role="img" '
        f'aria-label="{_esc(aria)}" style="display:block;color:var(--text-color);">'
        f'<rect x="6" y="{mid_y - 18:.1f}" width="96" height="36" rx="6" '
        'fill="var(--secondary-background-color)" stroke="currentColor" '
        'stroke-opacity="0.32" stroke-width="1.2"/>'
        f'<text x="54" y="{mid_y - 2:.1f}" text-anchor="middle" '
        'fill="currentColor" font-size="11" font-weight="600">Convert</text>'
        f'<text x="54" y="{mid_y + 11:.1f}" text-anchor="middle" '
        'fill="currentColor" fill-opacity="0.65" font-size="9.5">'
        f"{_esc(src_sub)}</text>"
        + "".join(nodes)
        + f'<rect x="274" y="{mid_y - 18:.1f}" width="88" height="36" rx="6" '
        'fill="var(--secondary-background-color)" stroke="#22c55e" '
        'stroke-width="1.35"/>'
        f'<text x="318" y="{mid_y - 2:.1f}" text-anchor="middle" '
        'fill="currentColor" font-size="11" font-weight="600">Merge</text>'
        f'<text x="318" y="{mid_y + 11:.1f}" text-anchor="middle" '
        'fill="currentColor" fill-opacity="0.65" font-size="9.5">'
        f"{_esc(end_sub)}</text>"
        "</svg></div>"
    )


def preflight_checklist_html(checks: list[tuple[bool, str]]) -> str:
    """Render a compact preflight checklist with SVG status icons.

    Parameters
    ----------
    checks : list of (bool, str)
        `(passed, label)` pairs describing each readiness check.

    Returns
    -------
    str
        HTML list safe for `st.html`.
    """
    items = []
    for ok, text in checks:
        cls = "pw-chip-ok" if ok else "pw-chip-warn"
        icon = _svg_check(11) if ok else _svg_alert(11)
        items.append(
            "<li>"
            f'<span class="pw-pf-icon {cls}">{icon}</span>'
            f"<span>{_esc(text)}</span>"
            "</li>"
        )
    return '<ul class="pw-preflight">' + "".join(items) + "</ul>"


def plan_kpi_strip_html(plans: list[dict[str, Any]]) -> str:
    """Aggregate segmentation plans into a 4-card KPI summary strip.

    Parameters
    ----------
    plans : list of dict
        Plan dicts as returned by `check.py` (keys such as `grid`, `tiles`,
        `tiles_with_signal`, `gpu_jobs`, `gpu_hours`,
        `labels_bytes_uncompressed`).

    Returns
    -------
    str
        HTML KPI strip, or `""` when *plans* is empty.
    """
    if not plans:
        return ""
    first_grid = plans[0].get("grid")
    grid_str = (
        " × ".join(str(v) for v in first_grid)
        if isinstance(first_grid, (list, tuple)) and first_grid
        else "?"
    )
    total_tiles = sum(int(p.get("tiles") or 0) for p in plans)
    sig_known = [
        p["tiles_with_signal"]
        for p in plans
        if p.get("tiles_with_signal") is not None
    ]
    if sig_known and total_tiles:
        total_sig = sum(int(v) for v in sig_known)
        tile_val = f"{total_sig:,} / {total_tiles:,}"
        skipped = max(0, total_tiles - total_sig)
        pct = round(100 * skipped / total_tiles)
        tile_sub = f"{skipped:,} empty skipped ({pct}%)"
    else:
        tile_val = f"{total_tiles:,}" if total_tiles else "?"
        tile_sub = f"{len(plans)} segmentation" + (
            "s" if len(plans) > 1 else ""
        )

    jobs_known = [
        int(p["gpu_jobs"]) for p in plans if p.get("gpu_jobs") is not None
    ]
    gpu_jobs_str = f"{sum(jobs_known):,} jobs" if jobs_known else "?"
    hours_known = [
        float(p["gpu_hours"]) for p in plans if p.get("gpu_hours") is not None
    ]
    gpu_sub = (
        f"~{sum(hours_known):.1f} GPU h est."
        if hours_known
        else "run GPU sample for ETA"
    )
    total_bytes = sum(
        int(p.get("labels_bytes_uncompressed") or 0) for p in plans
    )
    size_str = f"{total_bytes / (1024**3):.1f} GiB" if total_bytes > 0 else "—"

    cards = [
        ("Tile grid", grid_str, f"{len(plans)} segmentation(s)"),
        ("Tiles with signal", tile_val, tile_sub),
        ("GPU workload", gpu_jobs_str, gpu_sub),
        ("Est. labels (raw)", size_str, "before compression"),
    ]
    return (
        '<div class="pw-kpi-grid">'
        + "".join(
            '<div class="pw-kpi-card">'
            f'<div class="pw-kpi-label">{_esc(label)}</div>'
            f'<div class="pw-kpi-value">{_esc(val)}</div>'
            f'<div class="pw-kpi-sub">{_esc(sub)}</div>'
            "</div>"
            for label, val, sub in cards
        )
        + "</div>"
    )


def pipeline_stepper_html(
    job: dict[str, Any],
    status: dict[str, Any] | None,
    steps: list[dict[str, Any]],
) -> str:
    """Render a 6-stage horizontal pipeline status stepper.

    Parameters
    ----------
    job : dict
        Registry job entry (`kind`, etc.).
    status : dict or None
        Parsed JSON from `scripts/status.py`.
    steps : list of dict
        Parsed workflow steps from the controller log.

    Returns
    -------
    str
        HTML stepper safe for `st.html`.
    """
    st_map = status or {}
    convert_only = job.get("kind") == "convert"
    step_states: dict[str, set[str]] = {}
    for step in steps:
        rule = str(step.get("rule") or "")
        step_states.setdefault(rule, set()).add(str(step.get("state") or ""))

    def _has_fail(rule: str) -> bool:
        """Whether any recorded step for *rule* failed."""
        return "failed" in step_states.get(rule, set())

    converted = bool(st_map.get("converted"))
    convert_st = (
        "done"
        if converted
        else "error"
        if _has_fail("convert")
        else "active"
        if "convert" in step_states
        else "wait"
    )

    if convert_only:
        stages = [
            ("Convert", convert_st),
            ("Prepare", "skip"),
            ("Segment", "skip"),
            ("Merge", "skip"),
            ("Relate", "skip"),
            ("Bundle", "skip"),
        ]
    else:
        segs = st_map.get("segmentations") or []
        seg_failures = any(bool(s.get("failures")) for s in segs)
        any_prep = any(
            s.get("stage") in ("prepared", "segment", "merge", "done")
            or int(s.get("total") or 0) > 0
            for s in segs
        )
        all_done = bool(segs) and all(s.get("stage") == "done" for s in segs)
        any_seg_work = any(
            s.get("stage") in ("segment", "merge", "done")
            or int(s.get("done") or 0) > 0
            for s in segs
        )
        prepare_st = (
            "done"
            if (any_prep or all_done or st_map.get("occupancy"))
            else "error"
            if _has_fail("prepare")
            else "active"
            if converted
            else "wait"
        )
        segment_st = (
            "error"
            if (seg_failures or _has_fail("segment"))
            else "done"
            if all_done
            else "active"
            if any_seg_work
            else "wait"
        )
        merge_st = (
            "error"
            if _has_fail("merge")
            else "done"
            if all_done
            else "active"
            if any(s.get("stage") == "merge" for s in segs)
            else "wait"
        )
        rels = st_map.get("relations") or []
        if not rels:
            relate_st = "skip"
        elif all(r.get("current", bool(r.get("files"))) for r in rels):
            relate_st = "done"
        elif _has_fail("relate"):
            relate_st = "error"
        elif all_done:
            relate_st = "active"
        else:
            relate_st = "wait"

        if "bundle_current" not in st_map:
            bundle_st = "skip"
        elif st_map["bundle_current"]:
            bundle_st = "done"
        elif _has_fail("bundle"):
            bundle_st = "error"
        elif all_done and relate_st in ("done", "skip"):
            bundle_st = "active"
        else:
            bundle_st = "wait"

        stages = [
            ("Convert", convert_st),
            ("Prepare", prepare_st),
            ("Segment", segment_st),
            ("Merge", merge_st),
            ("Relate", relate_st),
            ("Bundle", bundle_st),
        ]

    meta_by_state = {
        "done": ("pw-chip-ok", _svg_check(11), "done"),
        "active": ("pw-chip-info", _svg_dot(8), "active"),
        "error": ("pw-chip-err", _svg_alert(11), "failed"),
        "skip": ("pw-chip-neutral", "", "n/a"),
        "wait": ("pw-chip-neutral", "", "pending"),
    }
    cells = []
    for name, st_name in stages:
        cls, icon, label = meta_by_state[st_name]
        cells.append(
            f'<div class="pw-step {cls}">'
            f'<span class="pw-step-top">{icon}{_esc(name)}</span>'
            f'<span class="pw-step-sub">{_esc(label)}</span>'
            "</div>"
        )
    return (
        '<div class="pw-stepper" role="list" aria-label="Pipeline stages">'
        + "".join(cells)
        + "</div>"
    )


def seam_quality_html(done_segs: list[dict[str, Any]]) -> str:
    """Render paired seam vs interior orphan-rate bars for completed runs.

    Parameters
    ----------
    done_segs : list of dict
        Completed segmentation entries from `status.py`.

    Returns
    -------
    str
        HTML grid of seam diagnostic cards, or `""` when no seam data exists.
    """
    with_seams = [s for s in done_segs if s.get("seams")]
    if not with_seams:
        return ""
    cards = []
    for seg in with_seams:
        name = seg.get("label_name", "labels")
        objs = seg.get("objects")
        obj_txt = f"{int(objs):,} obj" if objs is not None else "—"
        axes_html = []
        for ax, rates in (seg.get("seams") or {}).items():
            seam = 100.0 * float(rates.get("seam_rate") or 0.0)
            inner_raw = rates.get("interior_rate")
            inner = None if inner_raw is None else 100.0 * float(inner_raw)
            warn = inner is not None and inner > 0 and (seam / inner) >= 1.6
            if inner is not None and inner > 0:
                ratio_txt = f"{seam / inner:.2f}×"
                badge = (
                    f'<span class="pw-chip pw-chip-warn">{ratio_txt} check</span>'
                    if warn
                    else f'<span class="pw-chip pw-chip-ok">{ratio_txt} clean</span>'
                )
            else:
                badge = '<span class="pw-chip pw-chip-neutral">no base</span>'
            scale_max = max(seam, inner or 0.0, 5.0)
            seam_w = max(0.0, min(100.0, 100.0 * seam / scale_max))
            seam_color = "#f59e0b" if warn else "#38bdf8"
            inner_row = ""
            if inner is not None:
                inner_w = max(0.0, min(100.0, 100.0 * inner / scale_max))
                inner_row = (
                    '<div class="pw-seam-bar-row">'
                    "<span>inner</span>"
                    '<div class="pw-bar-track">'
                    f'<div class="pw-bar-fill" style="width:{inner_w:.1f}%;'
                    'background:#64748b;"></div>'
                    "</div>"
                    f'<span style="text-align:right;">{inner:.1f}%</span>'
                    "</div>"
                )
            axes_html.append(
                '<div class="pw-seam-axis">'
                '<div class="pw-seam-axis-head">'
                f"<span>{_esc(str(ax).upper())} axis</span>{badge}"
                "</div>"
                '<div class="pw-seam-bar-row">'
                "<span>seam</span>"
                '<div class="pw-bar-track">'
                f'<div class="pw-bar-fill" style="width:{seam_w:.1f}%;'
                f'background:{seam_color};"></div>'
                "</div>"
                f'<span style="text-align:right;">{seam:.1f}%</span>'
                "</div>"
                f"{inner_row}"
                "</div>"
            )
        cards.append(
            '<div class="pw-seam-card">'
            '<div class="pw-seam-head">'
            f"<strong>{_esc(name)}</strong><span>{_esc(obj_txt)}</span>"
            "</div>" + "".join(axes_html) + "</div>"
        )
    return '<div class="pw-seam-grid">' + "".join(cards) + "</div>"


def filter_log_lines(
    text: str, *, severity: str = "ALL", query: str = ""
) -> tuple[str, dict[str, int]]:
    """Filter controller log lines by severity and substring query.

    Parameters
    ----------
    text : str
        Raw log text.
    severity : str, optional
        One of `"ALL"`, `"INFO"`, `"WARN"`, or `"ERROR"`.
    query : str, optional
        Case-insensitive substring filter.

    Returns
    -------
    tuple of (str, dict)
        `(filtered_text, counts)` where `counts` tracks line counts for
        `ALL`, `INFO`, `WARN`, and `ERROR`.
    """
    lines = text.splitlines()
    counts = {"ALL": len(lines), "INFO": 0, "WARN": 0, "ERROR": 0}
    sev_upper = (severity or "ALL").upper()
    needle = (query or "").strip().lower()
    kept: list[str] = []

    for line in lines:
        low = line.lower()
        if any(
            tok in low
            for tok in (
                "error",
                "traceback",
                "exception",
                "out of memory",
                "failed",
            )
        ):
            line_sev = "ERROR"
        elif "warn" in low:
            line_sev = "WARN"
        else:
            line_sev = "INFO"
        counts[line_sev] += 1
        if sev_upper != "ALL" and line_sev != sev_upper:
            continue
        if needle and needle not in low:
            continue
        kept.append(line)

    return "\n".join(kept), counts
