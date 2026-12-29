"""UI styling, diagrams, and HTML components for the Streamlit launcher.

All functions in this module are pure (no Streamlit imports or SSH calls), so
they can be unit-tested directly without spinning up `AppTest`. Dynamic text
is always HTML-escaped, icons are Lucide-style shapes (no emojis), and colors
derive from Streamlit's theme variables with safe `color-mix()` borders so
both dark and light themes preserve legible contrast.

`st.html` removes every `<svg>` in the browser (it keeps HTML only): icons are
masks set by the stylesheet, filled with the text color around them, and the
pipeline is drawn with HTML boxes and borders.
"""

from __future__ import annotations

import html
import re
from typing import Any
from urllib.parse import quote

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


# The icons' drawings: what is inside a 24 x 24 `svg`, stroked.
_ICONS = {
    "check": "<polyline points='20 6 9 17 4 12'/>",
    "alert": "<circle cx='12' cy='12' r='10'/>"
    "<line x1='12' y1='8' x2='12' y2='12'/>"
    "<line x1='12' y1='16' x2='12.01' y2='16'/>",
    "dot": "<circle cx='12' cy='12' r='9' fill='#000'/>",
    "grid": "<rect x='3' y='3' width='7' height='7' rx='1'/>"
    "<rect x='14' y='3' width='7' height='7' rx='1'/>"
    "<rect x='3' y='14' width='7' height='7' rx='1'/>"
    "<rect x='14' y='14' width='7' height='7' rx='1'/>",
}


def _icon(name: str, size: int = 12) -> str:
    """An icon, in the color of the text around it.

    Parameters
    ----------
    name : str
        One of :data:`_ICONS`.
    size : int, optional
        Width and height in pixels (default 12).

    Returns
    -------
    str
        An empty element that the stylesheet's mask (:func:`_icons_css`)
        gives its shape; hidden from screen readers.
    """
    return (
        f'<span class="pw-icon pw-icon-{_esc(name)}" aria-hidden="true" '
        f'style="width:{int(size)}px;height:{int(size)}px;"></span>'
    )


def _icons_css() -> str:
    """The rules that draw the icons.

    Returns
    -------
    str
        One mask per icon, its `svg` percent-encoded in a data URI.
    """
    rules = [
        ".pw-icon {\n"
        "  display: inline-block;\n"
        "  flex-shrink: 0;\n"
        "  vertical-align: -0.12em;\n"
        "  background-color: currentColor;\n"
        "  -webkit-mask: var(--pw-icon) center / contain no-repeat;\n"
        "  mask: var(--pw-icon) center / contain no-repeat;\n"
        "}\n"
    ]
    for name, drawing in _ICONS.items():
        svg = (
            "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' "
            "fill='none' stroke='#000' stroke-width='2.5' "
            f"stroke-linecap='round' stroke-linejoin='round'>{drawing}</svg>"
        )
        rules.append(
            f".pw-icon-{name} {{\n"
            f'  --pw-icon: url("data:image/svg+xml,{quote(svg)}");\n'
            "}\n"
        )
    return "".join(rules)


def theme_css(primary: str | None = None) -> str:
    """Return the global stylesheet injected once at launcher startup.

    Streamlit gives its page no theme custom properties, so the ones used
    here (`--background-color`, `--secondary-background-color`,
    `--text-color`, `--primary-color`) are defined from the text color the
    page inherits, over transparency: both dark and light modes render
    cleanly. Never emits `.st-key-advanced_` selectors so
    `launcher_core.simple_style` remains isolated.

    Parameters
    ----------
    primary : str, optional
        The theme's primary color, `#rrggbb` (default, or if it is not
        one: Streamlit's own).

    Returns
    -------
    str
        A `<style>` block ready for `st.html`.
    """
    if not re.fullmatch(r"#[0-9a-fA-F]{3,8}", primary or ""):
        primary = "#ff4b4b"
    variables = (
        ":root {\n"
        f"  --primary-color: {primary};\n"
        "  --text-color: currentColor;\n"
        "  --background-color: transparent;\n"
        "  --secondary-background-color: "
        "color-mix(in srgb, currentColor 4%, transparent);\n"
        "}\n"
    )
    return (
        f"<style>\n{variables}{_icons_css()}"
        + """
/* Keep live auto-refresh regions crisp instead of dimming while redrawing. */
[data-stale='true'] { opacity: 1 !important; transition: none !important; }

/* Subtle HPC workbench spacing and typography polish. */
.block-container {
  /* Under Streamlit's own toolbar (3.75rem), which hid the header. */
  padding-top: 4.25rem !important;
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

.pw-dag {
  display: flex;
  align-items: center;
  min-width: 17rem;
}

.pw-dag-node {
  flex: 0 1 auto;
  min-width: 0;
  box-sizing: border-box;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 0.28rem 0.5rem;
  border-radius: 6px;
  border: 1.35px solid color-mix(in srgb, var(--text-color) 32%, transparent);
  background: var(--secondary-background-color);
  line-height: 1.25;
}

.pw-dag-title, .pw-dag-sub {
  max-width: 100%;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.pw-dag-title {
  font-size: 0.72rem;
  font-weight: 600;
}

.pw-dag-sub {
  font-size: 0.64rem;
  opacity: 0.72;
}

.pw-dag-link {
  flex: 1 0 8px;
  border-top: 1.5px solid color-mix(in srgb, var(--text-color) 38%, transparent);
}

.pw-dag-rows {
  flex: 0 1 auto;
  min-width: 0;
}

/* A row: its box, a line in and out (the row's own ::before and ::after), and
   its share of the spine that joins the rows (the box's, placed in the row). */
.pw-dag-row {
  position: relative;
  padding: 0.2rem 14px;
}

.pw-dag-row::before, .pw-dag-row::after {
  content: "";
  position: absolute;
  top: calc(50% - 0.75px);
  width: 14px;
  border-top: 1.5px solid color-mix(in srgb, var(--text-color) 38%, transparent);
}

.pw-dag-row::before { left: 0; }
.pw-dag-row::after { right: 0; }

.pw-dag-seg::before, .pw-dag-seg::after {
  content: "";
  position: absolute;
  top: 0;
  bottom: 0;
  border-left: 1.5px solid color-mix(in srgb, var(--text-color) 38%, transparent);
}

.pw-dag-seg::before { left: 0; }
.pw-dag-seg::after { right: 0; }
.pw-dag-row:first-child .pw-dag-seg::before, .pw-dag-row:first-child .pw-dag-seg::after { top: 50%; }
.pw-dag-row:last-child .pw-dag-seg::before, .pw-dag-row:last-child .pw-dag-seg::after { bottom: 50%; }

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

/* v3 slide-over drawer border and hybrid workbench components. */
[data-testid="stSidebar"] {
  border-right: 1px solid color-mix(in srgb, var(--text-color) 14%, transparent) !important;
}

.pw-optical-well {
  padding: 0.45rem;
  border-radius: 9px;
  background: #040812;
  border: 1px solid color-mix(in srgb, var(--text-color) 20%, transparent);
}

.pw-layer-stack {
  display: flex;
  flex-direction: column;
  gap: 0.35rem;
  margin-bottom: 0.65rem;
}

.pw-layer-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.45rem;
  padding: 0.38rem 0.55rem;
  border-radius: 7px;
  border: 1px solid color-mix(in srgb, var(--text-color) 14%, transparent);
  background: color-mix(in srgb, var(--background-color) 70%, var(--secondary-background-color));
  font-size: 0.76rem;
}

.pw-layer-main {
  display: flex;
  align-items: center;
  gap: 0.45rem;
  min-width: 0;
}

.pw-layer-dot {
  width: 9px;
  height: 9px;
  border-radius: 999px;
  flex-shrink: 0;
}

.pw-layer-name {
  font-weight: 600;
  font-family: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.pw-layer-meta {
  display: inline-flex;
  align-items: center;
  gap: 0.3rem;
  flex-shrink: 0;
  font-size: 0.7rem;
  font-family: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
  color: color-mix(in srgb, var(--text-color) 66%, transparent);
}

.pw-occ-card {
  margin: 0.5rem 0 0.75rem;
  padding: 0.65rem 0.8rem;
  border-radius: 8px;
  border: 1px solid color-mix(in srgb, var(--text-color) 14%, transparent);
  background: var(--secondary-background-color);
  display: flex;
  flex-direction: column;
  gap: 0.45rem;
}

.pw-occ-head, .pw-occ-foot {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.4rem;
  font-size: 0.75rem;
}

.pw-occ-foot {
  font-family: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
  font-variant-numeric: tabular-nums;
  color: color-mix(in srgb, var(--text-color) 68%, transparent);
}

.pw-occ-grid {
  display: grid;
  gap: 4px;
}

.pw-occ-cell {
  height: var(--pw-occ-h, 20px);
  border-radius: min(4px, 20%);
  border: 1px solid transparent;
}

.pw-occ-sig {
  background: color-mix(in srgb, #22c55e 26%, var(--background-color));
  border-color: color-mix(in srgb, #22c55e 52%, transparent);
}

.pw-occ-empty {
  background: color-mix(in srgb, var(--text-color) 5%, transparent);
  border-color: color-mix(in srgb, var(--text-color) 12%, transparent);
}

.pw-guardrail {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.5rem;
  padding: 0.48rem 0.72rem;
  margin: 0.4rem 0 0.55rem;
  border-radius: 7px;
  border: 1px solid transparent;
  font-size: 0.78rem;
  font-weight: 500;
}

.pw-job-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
  gap: 0.5rem;
  margin: 0.25rem 0 0.65rem;
}

.pw-job-card {
  padding: 0.55rem 0.72rem;
  border-radius: 8px;
  border: 1px solid color-mix(in srgb, var(--text-color) 14%, transparent);
  background: var(--secondary-background-color);
  display: flex;
  flex-direction: column;
  gap: 0.24rem;
}

/* The whole card is the button: it lies over it, unseen, so clicks, the
   keyboard and screen readers all reach a real one. */
[class*="st-key-pw_job_card_"] {
  position: relative;
}

[class*="st-key-pw_job_card_"] .pw-job-cards {
  margin: 0;
}

[class*="st-key-pw_job_pick_"] {
  position: absolute !important;
  inset: 0;
  width: 100% !important;
  height: 100% !important;
  opacity: 0;
  z-index: 1;
}

[class*="st-key-pw_job_pick_"] * {
  height: 100%;
  width: 100%;
}

[class*="st-key-pw_job_card_"]:hover .pw-job-card {
  border-color: color-mix(in srgb, var(--primary-color) 60%, transparent);
}

[class*="st-key-pw_job_card_"]:focus-within .pw-job-card {
  outline: 2px solid var(--primary-color);
  outline-offset: 2px;
}

.pw-job-card-active {
  border-color: var(--primary-color);
  box-shadow: inset 0 0 0 1px color-mix(in srgb, var(--primary-color) 40%, transparent);
}

.pw-job-card-name {
  font-size: 0.78rem;
  font-weight: 600;
  font-family: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.pw-job-card-meta {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.35rem;
  font-size: 0.7rem;
  color: color-mix(in srgb, var(--text-color) 65%, transparent);
}

.pw-diag-card {
  margin: 0.45rem 0 0.65rem;
  padding: 0.68rem 0.85rem;
  border-radius: 8px;
  border: 1px solid color-mix(in srgb, #ef4444 45%, transparent);
  background: color-mix(in srgb, #ef4444 10%, var(--secondary-background-color));
  display: flex;
  flex-direction: column;
  gap: 0.32rem;
}

.pw-diag-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.4rem;
  font-size: 0.82rem;
  font-weight: 600;
}

.pw-diag-body {
  font-size: 0.76rem;
  color: color-mix(in srgb, var(--text-color) 85%, transparent);
  line-height: 1.4;
}

@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    transition-duration: 0.01ms !important;
    animation-duration: 0.01ms !important;
  }
}
</style>"""
    )


def brand_header_html(
    target: str = "",
    wf_dir: str = "",
    *,
    connected: bool = False,
    n_active: int = 0,
    dataset: str = "",
    gpu_summary: str = "",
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
    dataset : str, optional
        Input dataset path or name to display as a chip.
    gpu_summary : str, optional
        Compact cluster GPU capacity summary to display as a chip.

    Returns
    -------
    str
        HTML markup safe for `st.html`.
    """
    parts = [p for p in (target, wf_dir) if p]
    subtitle = " · ".join(parts) if parts else "Bioimaging HPC workbench"
    ds_name = dataset.strip().rstrip("/").rsplit("/", 1)[-1] if dataset else ""
    dataset_chip = (
        f'<span class="pw-chip pw-chip-neutral pw-num">{_esc(ds_name)}</span>'
        if ds_name
        else ""
    )
    gpu_chip = (
        f'<span class="pw-chip pw-chip-info pw-num">{_esc(gpu_summary)}</span>'
        if gpu_summary
        else ""
    )
    status_chip = (
        f'<span class="pw-chip pw-chip-ok">{_icon("check", 11)}Connected</span>'
        if connected
        else f'<span class="pw-chip pw-chip-neutral">{_icon("dot", 8)}'
        "Not connected</span>"
    )
    active_chip = (
        f'<span class="pw-chip pw-chip-info pw-num">{_icon("dot", 8)}'
        f"{int(n_active)} active</span>"
        if n_active > 0
        else ""
    )
    return (
        '<div class="pw-header" role="banner">'
        '<div class="pw-header-left">'
        f'<div class="pw-logo">{_icon("grid", 18)}</div>'
        '<div style="min-width:0;">'
        '<h1 class="pw-title">patchworks launcher</h1>'
        f'<p class="pw-subtitle">{_esc(subtitle)}</p>'
        "</div>"
        "</div>"
        f'<div class="pw-header-badges">{dataset_chip}{gpu_chip}'
        f"{active_chip}{status_chip}</div>"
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


def _dag_node(title: str, sub: str, kind: str = "", accent: str = "") -> str:
    """One box of the pipeline diagram.

    Parameters
    ----------
    title : str
        Its first line; cut with an ellipsis when too long, and whole in
        the tooltip.
    sub : str
        Its second line, smaller.
    kind : str, optional
        An extra class (default none).
    accent : str, optional
        Its border's color (default: the neutral one).

    Returns
    -------
    str
    """
    style = f' style="border-color:{_esc(accent)};"' if accent else ""
    return (
        f'<div class="pw-dag-node {_esc(kind)}"{style} '
        f'title="{_esc(title)} · {_esc(sub)}">'
        f'<span class="pw-dag-title">{_esc(title)}</span>'
        f'<span class="pw-dag-sub">{_esc(sub)}</span>'
        "</div>"
    )


def pipeline_dag_html(
    shared: dict[str, Any],
    segs: list[dict[str, Any]],
    relations: list[dict[str, Any]],
    *,
    bundle: bool = True,
) -> str:
    """Render a diagram of the configured pipeline's steps.

    HTML boxes joined by borders: `st.html` would remove an `<svg>`.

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
        HTML safe for `st.html`; a screen reader gets it as one image,
        described in words.
    """
    items = segs or [
        {"label_name": "labels", "method": "cellpose", "channel": 0}
    ]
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

    rows, spoken = [], []
    for idx, seg in enumerate(items):
        label = str(seg.get("label_name") or f"seg_{idx}")
        method = str(seg.get("method") or "cellpose")
        ch = int(seg.get("channel") or 0)
        accent = _CHANNEL_COLORS[ch % len(_CHANNEL_COLORS)]
        node = _dag_node(label, method, "pw-dag-seg", accent)
        rows.append(f'<div class="pw-dag-row">{node}</div>')
        spoken.append(f"{label} ({method})")
    aria = (
        f"Pipeline graph: convert to {src_sub}, then {len(items)} "
        f"segmentation(s): {', '.join(spoken)}, then merge ({end_sub})"
    )
    link = '<div class="pw-dag-link"></div>'
    return (
        '<div class="pw-dag-wrap">'
        f'<div class="pw-dag" role="img" aria-label="{_esc(aria)}">'
        + _dag_node("Convert", src_sub)
        + link
        + f'<div class="pw-dag-rows">{"".join(rows)}</div>'
        + link
        + _dag_node("Merge", end_sub, accent="#22c55e")
        + "</div></div>"
    )


def preflight_checklist_html(checks: list[tuple[bool, str]]) -> str:
    """Render a compact preflight checklist with status icons.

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
        icon = _icon("check", 11) if ok else _icon("alert", 11)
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
        "done": ("pw-chip-ok", _icon("check", 11), "done"),
        "active": ("pw-chip-info", _icon("dot", 8), "active"),
        "error": ("pw-chip-err", _icon("alert", 11), "failed"),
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


def layer_stack_html(segs: list[dict[str, Any]]) -> str:
    """Render a Napari-style stack of configured segmentation layers.

    Parameters
    ----------
    segs : list of dict
        Segmentation dicts from the Configure form.

    Returns
    -------
    str
        HTML layer stack safe for `st.html`.
    """
    if not segs:
        return ""
    rows: list[str] = []
    for idx, seg in enumerate(segs):
        label = str(seg.get("label_name") or f"seg_{idx}")
        method = str(seg.get("method") or "cellpose")
        ch = int(seg.get("channel") or 0)
        color = _CHANNEL_COLORS[ch % len(_CHANNEL_COLORS)]
        if method == "cellpose":
            diam = seg.get("cp_diameter")
            dim = "3D" if seg.get("cp_do_3d", True) else "2D"
            detail = (
                f"diam {float(diam):g} px · {dim}"
                if diam not in (None, "", 0, 0.0)
                else f"auto · {dim}"
            )
        elif method == "dog":
            lo = seg.get("dog_low_sigma", 1.0)
            hi = seg.get("dog_high_sigma", 3.0)
            detail = f"σ {float(lo):g}→{float(hi):g}"
        elif method in ("plantseg", "watershed"):
            detail = f"stitch {seg.get('stitch', 'iou')}"
        else:
            detail = method
        rows.append(
            '<div class="pw-layer-row">'
            '<div class="pw-layer-main">'
            f'<span class="pw-layer-dot" style="background:{color};"></span>'
            f'<span class="pw-layer-name">{_esc(label)}</span>'
            "</div>"
            '<div class="pw-layer-meta">'
            f"<span>ch {ch}</span>"
            f'<span class="pw-chip pw-chip-neutral" '
            f'style="padding:0.1rem 0.4rem;font-size:0.68rem;">'
            f"{_esc(method)}</span>"
            f"<span>{_esc(detail)}</span>"
            "</div>"
            "</div>"
        )
    return '<div class="pw-layer-stack" role="list">' + "".join(rows) + "</div>"


# The most cells an occupancy grid may have on a side: check.py sends fewer,
# so a larger one is not its own.
_OCC_MAX_SIDE = 64


def _occupancy_cells(value: Any) -> list[list[bool]] | None:
    """A plan's `occupancy_grid`, if it is one.

    Parameters
    ----------
    value : object
        What the report holds: rows of booleans, or nothing in the report
        of an older workflow.

    Returns
    -------
    list of list of bool or None
        None unless it is a rectangle of booleans of a sane size.
    """
    if not isinstance(value, list) or not 0 < len(value) <= _OCC_MAX_SIDE:
        return None
    if not all(isinstance(row, list) for row in value):
        return None
    width = len(value[0])
    if not 0 < width <= _OCC_MAX_SIDE:
        return None
    if any(len(row) != width for row in value):
        return None
    if not all(isinstance(cell, bool) for row in value for cell in row):
        return None
    return value


def _centered_cells(rows: int, cols: int, share: float) -> list[list[bool]]:
    """Cells lit from the middle out: how many, not where.

    Parameters
    ----------
    rows, cols : int
        The grid's size.
    share : float
        The share of the cells to light, in [0, 1].

    Returns
    -------
    list of list of bool
    """
    cy, cx = (rows - 1) / 2.0, (cols - 1) / 2.0
    order = sorted(
        range(rows * cols),
        key=lambda i: ((i // cols - cy) ** 2 + (i % cols - cx) ** 2, i),
    )
    lit = set(order[: round(rows * cols * share)])
    return [[r * cols + c in lit for c in range(cols)] for r in range(rows)]


def _occupancy_card_html(
    plan: dict[str, Any],
    title: str,
    *,
    empty_threshold: float | None,
    skip_empty: bool,
) -> str:
    """One segmentation's tile occupancy card.

    Parameters
    ----------
    plan : dict
        Its plan, from `check.py`.
    title : str
        The card's heading.
    empty_threshold : float or None
        Configured `empty_threshold` (None means automatic Otsu).
    skip_empty : bool
        Whether empty-tile skipping is enabled.

    Returns
    -------
    str
        HTML, or `""` when *plan* lacks grid/tiles.
    """
    grid = plan.get("grid")
    total = int(plan.get("tiles") or 0)
    if not grid or total <= 0:
        return ""
    if len(grid) >= 2:
        ny, nx = max(1, int(grid[-2])), max(1, int(grid[-1]))
    else:
        ny, nx = 1, max(1, int(grid[0]))
    sig_raw = plan.get("tiles_with_signal")
    if skip_empty and sig_raw is not None:
        sig = max(0, min(total, int(sig_raw)))
    else:
        sig = total
    known = not skip_empty or sig_raw is not None
    # With skipping off every tile runs, wherever the signal is.
    cells = (
        _occupancy_cells(plan.get("occupancy_grid"))
        if skip_empty and sig_raw is not None
        else None
    )
    columns, size = "minmax(0, 1fr)", ""
    if cells is not None:
        # Square cells, smaller the more there are: a map, not a chart.
        px = max(7, min(22, 280 // max(len(cells), len(cells[0]))))
        columns, size = f"{px}px", f"gap:2px;--pw-occ-h:{px}px;"
        # The counts are of tiles; a cell is a column of them, or more.
        grouped = len(cells) < ny or len(cells[0]) < nx
        note = (
            "seen from above: a green cell holds signal in at least one of "
            + ("the neighbouring tiles it groups" if grouped else "its z tiles")
        )
    else:
        rows, cols = min(8, ny), min(12, nx)
        cells = _centered_cells(rows, cols, sig / total if known else 0.0)
        if not known:
            note = "where the signal is is not known yet"
        elif not skip_empty:
            note = "every tile is segmented"
        else:
            note = "how many tiles, not where they are"
    if not skip_empty:
        pill_cls, pill_txt = "pw-chip-neutral", "skip_empty off"
    elif empty_threshold is None:
        pill_cls, pill_txt = "pw-chip-info", "Otsu (auto)"
    else:
        pill_cls, pill_txt = "pw-chip-info", f"thr {empty_threshold:g}"
    skipped = max(0, total - sig)
    pct = round(100 * skipped / total)
    foot = (
        f"<span>{sig:,} / {total:,} signal tiles</span>"
        f"<span>{skipped:,} skipped ({pct}% GPU saved)</span>"
        if known
        else f"<span>{total:,} tiles</span><span>no occupancy map yet</span>"
    )
    return (
        '<div class="pw-occ-card">'
        '<div class="pw-occ-head">'
        f"<strong>{_esc(title)}</strong>"
        f'<span class="pw-chip {pill_cls} pw-num">{_esc(pill_txt)}</span>'
        "</div>"
        f'<div class="pw-occ-grid" role="img" aria-label="{_esc(note)}" '
        f'style="{size}grid-template-columns:repeat({len(cells[0])}, '
        f'{columns});">'
        + "".join(
            '<div class="pw-occ-cell pw-occ-sig"></div>'
            if cell
            else '<div class="pw-occ-cell pw-occ-empty"></div>'
            for row in cells
            for cell in row
        )
        + "</div>"
        f'<div class="pw-occ-foot"><span>{_esc(note)}</span></div>'
        f'<div class="pw-occ-foot">{foot}</div>'
        "</div>"
    )


def tile_occupancy_grid_html(
    plans: list[dict[str, Any]],
    *,
    empty_threshold: float | None = None,
    skip_empty: bool = True,
) -> str:
    """Render a tile occupancy map per plan of a `check.py` report.

    The map is the real one, seen from above, when the plan has an
    `occupancy_grid`; else (an older workflow on the cluster) only the
    share of tiles with signal, drawn from the middle out.

    Parameters
    ----------
    plans : list of dict
        Plan dicts from `check.py`.
    empty_threshold : float or None, optional
        Configured `empty_threshold` (None means automatic Otsu).
    skip_empty : bool, optional
        Whether empty-tile skipping is enabled (default True).

    Returns
    -------
    str
        HTML cards safe for `st.html`, or `""` when *plans* lacks
        grid/tiles.
    """
    title = "Tile occupancy map"
    return "".join(
        _occupancy_card_html(
            plan,
            f"{title}: {plan.get('label_name') or f'segmentation {i}'}"
            if len(plans) > 1
            else title,
            empty_threshold=empty_threshold,
            skip_empty=skip_empty,
        )
        for i, plan in enumerate(plans, 1)
    )


def slurm_guardrail_html(
    problems: list[str],
    info: dict[str, Any] | None,
    fixes: dict[str, str] | None = None,
) -> str:
    """Render a compact `sacctmgr` MaxWall / QOS guardrail status banner.

    Parameters
    ----------
    problems : list of str
        Output of `launcher_core.resource_problems`.
    info : dict or None
        Cluster info dict; returns `""` when None.
    fixes : dict of str to str, optional
        Suggested `{rule: new_qos}` replacements.

    Returns
    -------
    str
        HTML banner safe for `st.html`.
    """
    if info is None:
        return ""
    if not problems:
        return (
            '<div class="pw-guardrail pw-chip-ok" role="status">'
            f"<span>{_icon('check', 12)} sacctmgr MaxWall guardrail: all "
            "partitions, QOS, GPUs and runtimes fit your account.</span>"
            "</div>"
        )
    fix_hint = ""
    if fixes:
        pairs = ", ".join(f"{r} → {q}" for r, q in sorted(fixes.items()))
        fix_hint = f"<span>Suggested: {_esc(pairs)}</span>"
    return (
        '<div class="pw-guardrail pw-chip-err" role="alert">'
        f"<span>{_icon('alert', 12)} {len(problems)} SLURM limit issue(s) "
        "detected</span>"
        f"{fix_hint}"
        "</div>"
    )


def recent_jobs(n_jobs: int, selected_idx: int = 0, limit: int = 4) -> list:
    """Which jobs get a card: the newest, and the selected one if older.

    Parameters
    ----------
    n_jobs : int
        How many jobs there are, newest first.
    selected_idx : int, optional
        Index of the selected one (default 0).
    limit : int, optional
        The most cards (default 4).

    Returns
    -------
    list of int
        Indices.
    """
    indices = list(range(min(limit, n_jobs)))
    if 0 <= selected_idx < n_jobs and selected_idx not in indices:
        indices[-1] = selected_idx
    return indices


def job_cards_html(jobs: list[dict[str, Any]], selected_idx: int = 0) -> str:
    """Render up to 4 recent runs as a compact selection summary strip.

    Parameters
    ----------
    jobs : list of dict
        Registry job entries (newest first).
    selected_idx : int, optional
        Index of the currently selected job (default 0); -1 for none.

    Returns
    -------
    str
        HTML card grid safe for `st.html`, or `""` when *jobs* is empty.
    """
    if not jobs:
        return ""
    cards: list[str] = []
    for idx in recent_jobs(len(jobs), selected_idx):
        job = jobs[idx]
        active = " pw-job-card-active" if idx == selected_idx else ""
        kind = str(job.get("kind") or "run")
        started = str(job.get("started") or "")
        mode = str(job.get("mode") or "")
        cards.append(
            f'<div class="pw-job-card{active}">'
            f'<div class="pw-job-card-name">{_esc(job.get("name", "job"))}</div>'
            '<div class="pw-job-card-meta">'
            f'<span class="pw-chip pw-chip-neutral" '
            f'style="padding:0.08rem 0.4rem;font-size:0.68rem;">'
            f"{_esc(kind)}</span>"
            f"<span>{_esc(started or mode)}</span>"
            "</div>"
            "</div>"
        )
    return '<div class="pw-job-cards">' + "".join(cards) + "</div>"


def failure_diagnostic_html(
    failed: list[dict[str, Any]], advice: list[str]
) -> str:
    """Render a compact diagnostic summary card for failed steps or OOM hints.

    Parameters
    ----------
    failed : list of dict
        Failed step entries (`step`, `error`, `hint`).
    advice : list of str
        Memory advice lines from `memory_advice`.

    Returns
    -------
    str
        HTML diagnostic banner safe for `st.html`, or `""` when empty.
    """
    if not failed and not advice:
        return ""
    blob = " ".join(
        [str(f.get("error") or "") for f in failed] + list(advice)
    ).lower()
    if "out of memory" in blob or "oom" in blob:
        title, badge = "OOM / Memory Limit", "memory"
    elif "lockexception" in blob or "cannot be locked" in blob:
        title, badge = "Snakemake Lock", "lock"
    else:
        title, badge = "Step Failure", f"{len(failed)} step(s)"
    details: list[str] = []
    for item in failed[:2]:
        step = _esc(item.get("step") or "step")
        err = _esc(str(item.get("error") or "")[:140])
        details.append(f"<strong>{step}</strong>: {err}")
    if not details and advice:
        details.append(_esc(str(advice[0])[:180].replace("**", "")))
    return (
        '<div class="pw-diag-card" role="alert">'
        '<div class="pw-diag-head">'
        f"<span>{_icon('alert', 13)} {_esc(title)}</span>"
        f'<span class="pw-chip pw-chip-err">{_esc(badge)}</span>'
        "</div>"
        f'<div class="pw-diag-body">{"<br/>".join(details)}</div>'
        "</div>"
    )


def picture_size(picture: bytes) -> tuple[int, int]:
    """A picture's size.

    Parameters
    ----------
    picture : bytes
        A PNG.

    Returns
    -------
    tuple of int
        Its `(height, width)`, in pixels.
    """
    import io

    from PIL import Image

    with Image.open(io.BytesIO(picture)) as image:
        return image.height, image.width


def _yx(value: Any) -> tuple[float, float]:
    """A size given once, or per axis, per axis.

    Parameters
    ----------
    value : float, tuple of float or None
        One number for y and x, `(y, x)`, or None for 0.

    Returns
    -------
    tuple of float
        `(y, x)`.
    """
    y, x = value if isinstance(value, (tuple, list)) else (value, value)
    return float(y or 0.0), float(x or 0.0)


def composite_channel_image(
    pictures: list[bytes],
    *,
    diameter_px: float | tuple[float, float] | None = None,
    overlap_px: float | tuple[float, float] | None = None,
    voxel_xy_um: float | None = None,
    scale: float | tuple[float, float] = 1.0,
) -> bytes:
    """Blend grayscale channel PNGs into a fluorescence composite PNG.

    Parameters
    ----------
    pictures : list of bytes
        Grayscale PNG bytes, one per channel (up to 4).
    diameter_px : float, tuple of float or None, optional
        Calibrated Cellpose/object diameter circle to draw (top-left overlay),
        in full-resolution pixels: one number, or `(y, x)` when a pyramid
        level is not reduced alike in both.
    overlap_px : float, tuple of float or None, optional
        Calibrated tile overlap halo width to draw around the diameter circle,
        in the same pixels.
    voxel_xy_um : float or None, optional
        Lateral pixel size in µm for drawing a bottom-left scale bar.
    scale : float or tuple of float, optional
        Picture pixels per image pixel, or `(y, x)` (default 1.0): the
        diameter, the overlap and the voxel size are the full-resolution
        image's, and a picture drawn from a coarser pyramid level has fewer
        pixels.

    Returns
    -------
    bytes
        RGB PNG bytes.
    """
    import io

    import numpy as np
    from PIL import Image, ImageDraw

    tints = (
        (56, 189, 248),
        (52, 211, 153),
        (251, 191, 36),
        (251, 113, 133),
    )
    decoded = [
        np.asarray(Image.open(io.BytesIO(p)).convert("L"), dtype=np.float32)
        / 255.0
        for p in pictures[:4]
    ]
    if not decoded:
        raise ValueError("pictures must not be empty")
    h, w = decoded[0].shape
    canvas = np.zeros((h, w, 3), dtype=np.float32)
    canvas[..., 0] = 4.0
    canvas[..., 1] = 8.0
    canvas[..., 2] = 18.0
    for idx, arr in enumerate(decoded):
        if arr.shape != (h, w):
            arr = (
                np.asarray(
                    Image.fromarray((arr * 255).astype(np.uint8)).resize(
                        (w, h)
                    ),
                    dtype=np.float32,
                )
                / 255.0
            )
        r, g, b = tints[idx % len(tints)]
        canvas[..., 0] += arr * r
        canvas[..., 1] += arr * g
        canvas[..., 2] += arr * b
    img = Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8), mode="RGB")
    draw = ImageDraw.Draw(img)

    s_y, s_x = _yx(scale)
    d_y, d_x = _yx(diameter_px)
    ov_y, ov_x = _yx(overlap_px)
    # Half-axes: an ellipse if the picture's pixels are not square.
    r_y, r_x = d_y * s_y / 2.0, d_x * s_x / 2.0
    o_y, o_x = r_y + ov_y * s_y, r_x + ov_x * s_x
    halo = ov_y > 0 and ov_x > 0
    if halo or r_x > 0:
        # In the corner, or centred once it would not fit there: always at
        # its true size, cut by the picture's edge if it must be.
        m_y, m_x = max(o_y, r_y, 12) + 12, max(o_x, r_x, 12) + 12
        cx = int(m_x if 2 * m_x <= w else w / 2)
        cy = int(m_y if 2 * m_y <= h else h / 2)
        if halo:
            draw.ellipse(
                [cx - o_x, cy - o_y, cx + o_x, cy + o_y],
                outline=(244, 63, 94),
                width=2,
            )
        if r_x > 0:
            draw.ellipse(
                [cx - r_x, cy - r_y, cx + r_x, cy + r_y],
                outline=(56, 189, 248),
                width=2,
            )

    if voxel_xy_um and voxel_xy_um > 0:
        target_um = None
        um_per_px = voxel_xy_um / s_x
        for cand in (1, 2, 5, 10, 25, 50, 100, 250, 500, 1000):
            px = cand / um_per_px
            if w * 0.08 <= px <= w * 0.30:
                target_um = cand
                break
        if target_um is not None:
            bar_px = max(1, int(round(target_um / um_per_px)))
            x0, y0 = 14, h - 18
            draw.rectangle([x0, y0, x0 + bar_px, y0 + 3], fill=(248, 250, 252))
            draw.text(
                (x0, max(4, y0 - 14)), f"{target_um} um", fill=(248, 250, 252)
            )

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()
