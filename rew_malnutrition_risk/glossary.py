"""Plain-language definitions of technical terms, shown as bubbles on the HTML outputs.

One source for the run report (``report.py`` inlines :func:`html_snippet`) and for the
project site (``python -m rew_malnutrition_risk.glossary docs/assets/glossary.js``).

Hovering, focusing or tapping an underlined term opens its definition. Terms are matched
in visible text after the page has rendered; each term is marked once per paragraph,
list item or table cell (once per page on long documents), so pages do not fill up with
underlines.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

# term -> definition. Matched case-sensitively, as whole words.
TERMS: dict[str, str] = {
    # --- malnutrition and the IPC
    "IPC": "Integrated Food Security Phase Classification: the multi-agency standard for "
           "classifying how severe food insecurity or acute malnutrition is in an area.",
    "Cadre Harmonisé": "West Africa's counterpart to the IPC for food and nutrition insecurity, "
                       "run by CILSS with governments twice a year.",
    "Phase 1": "IPC acute malnutrition Phase 1, Acceptable: GAM below 5%.",
    "Phase 2": "IPC acute malnutrition Phase 2, Alert: GAM 5–9.9%.",
    "Phase 3": "IPC acute malnutrition Phase 3, Serious: GAM 10–14.9%.",
    "Phase 3+": "IPC acute malnutrition Phase 3 or worse: GAM of 10% or more.",
    "Phase 3 or worse": "IPC acute malnutrition Phase 3, 4 or 5: GAM of 10% or more.",
    "Phase 4 or worse": "IPC acute malnutrition Phase 4 or 5: GAM of 15% or more, the long-standing "
                        "emergency threshold.",
    "Phase 4": "IPC acute malnutrition Phase 4, Critical: GAM 15–29.9%. 15% is the long-standing "
               "emergency threshold.",
    "Phase 5": "IPC acute malnutrition Phase 5, Extremely critical: GAM of 30% or more.",
    "inadequate evidence": "The IPC did not classify the area because data were too old, too few "
                           "or could not be collected, often where access is restricted.",
    "GAM": "Global acute malnutrition: the share of children 6–59 months who are wasted "
           "(weight-for-height below −2 z-scores) or have nutritional oedema.",
    "SAM": "Severe acute malnutrition: weight-for-height below −3 z-scores, arm circumference "
           "(MUAC) under 115 mm, or nutritional oedema. Life-threatening; treated with RUTF.",
    "MAM": "Moderate acute malnutrition: weight-for-height between −3 and −2 z-scores, or MUAC "
           "115–124 mm.",
    "MUAC": "Mid-upper arm circumference: a quick tape measure of a child's arm used to screen "
            "for acute malnutrition.",
    "weight-for-height": "A child's weight compared with WHO growth standards for children of "
                         "the same height, expressed as a z-score (standard deviations).",
    "z-scores": "Standard deviations from the median of the WHO growth standards.",
    "RUTF": "Ready-to-use therapeutic food: an energy-dense paste used to treat severe acute "
            "malnutrition at home. A carton holds 150 sachets, roughly one child's full treatment.",
    "SMART": "Standardized Monitoring and Assessment of Relief and Transitions: the standard "
             "household survey method for measuring malnutrition and mortality.",
    "NFSS": "Nutrition and Food Security Surveillance: the regular survey round in northeast "
            "Nigeria that feeds the IPC analysis.",
    "LGA": "Local government area: Nigeria's administrative level below the state. There are 774.",
    "LGAs": "Local government area: Nigeria's administrative level below the state. There are 774.",
    "analysis domain": "A group of neighbouring areas that share one survey estimate, because "
                       "the survey was designed to be representative of the group, not of each area.",
    "lean season": "The months before harvest when household food stocks run lowest and "
                   "malnutrition usually peaks; in northern Nigeria roughly May to September.",
    "DHIS2": "District Health Information Software 2: the routine health information system used "
             "by many ministries of health; the usual source of monthly treatment admissions.",
    "GRID3": "Geo-Referenced Infrastructure and Demographic Data for Development: boundary, "
             "population and facility data, produced with CIESIN at the Columbia Climate School.",
    "prevalence": "The share of children malnourished at one point in time, as a survey measures it.",
    "caseload": "The number of children expected to need treatment over a period.",
    "pre-position": "Move supplies close to where they will be needed before the need peaks, "
                    "because procurement and transport take months.",
    "synthetic": "Simulated, not observed: generated to test the method, so the numbers say "
                 "nothing about any real place.",
    "risk outlook": "The estimated range of possible outcomes and the probability of crossing a "
                    "threshold. A range, not a prediction of what will happen.",
    "lead time": "How far ahead an estimate is made, in months: the time a decision needs to "
                 "take effect.",
    "horizon": "Months between when an estimate is issued and the month it is about.",
    "80% range": "The range that should contain the outcome about 8 times in 10, if the model is "
                 "well calibrated. Outcomes outside it are expected 2 times in 10.",
    "90% range": "The range that should contain the outcome about 9 times in 10.",
    "95th percentile": "A planning amount that should be exceeded only about 1 time in 20.",
    "CRPS": "Continuous ranked probability score: the error of a whole probability distribution "
            "against what happened, in the outcome's units (here percentage points). Lower is "
            "better; for a single-number estimate it equals the absolute error.",
    "CRPSS": "CRPS skill score: improvement over a baseline. 0 = no better than the baseline, "
             "1 = perfect, below 0 = worse.",
    "coverage": "The share of outcomes that fell inside a stated range. An 80% range should "
                "cover about 80%.",
    "Coverage": "The share of outcomes that fell inside a stated range. An 80% range should "
                "cover about 80%.",
    "calibration": "Whether stated probabilities match how often things happen: events given 30% "
                   "should happen about 3 times in 10.",
    "Brier score": "The mean squared error of a probability for a yes/no event. 0 is perfect; "
                   "lower is better.",
    "persistence": "A baseline that assumes the last survey value continues unchanged.",
    "Persistence": "A baseline that assumes the last survey value continues unchanged.",
    "unit history": "A baseline that uses each area's own past survey values as the range of "
                    "possibilities.",
    "Unit history": "A baseline that uses each area's own past survey values as the range of "
                    "possibilities.",
    "rolling-origin backtest": "A test that mimics real use: fit the model only on data before "
                               "each test year, score it on that year, then roll forward a year.",
    "backtest": "A test of the model on past periods it was not fitted on, using only information "
                "that would have been available at the time.",
    "quantile regression": "Regression that estimates chosen percentiles of the outcome (for "
                           "example the 10th, 50th and 90th) rather than only the average.",
    "conformal": "Split conformal calibration: widening or narrowing the ranges using errors on "
                 "held-out data, so that an 80% range does cover about 80%.",
    "gradient-boosted": "Gradient boosting: a model built from many small decision trees, each "
                        "correcting the errors of the ones before.",
    "Permutation importance": "How much the error grows when one input is shuffled at random: a "
                              "measure of how much the model relies on it, not of cause and effect.",
    # --- decisions
    "trigger": "A pre-agreed rule: act when the probability of the event reaches a set threshold.",
    "cost-loss ratio": "The cost of acting divided by the loss that acting in time avoids. With "
                       "reliable probabilities, acting pays when the probability exceeds it.",
    "Cost/loss": "The cost of acting divided by the loss that acting in time avoids. With "
                 "reliable probabilities, acting pays when the probability exceeds it.",
    "act-in-vain penalty": "An extra cost for acting when the event does not happen: wasted or "
                           "expired stock, lost credibility.",
    "hit rate": "The share of real events for which the trigger fired in time.",
    "false-alarm ratio": "The share of trigger activations that were followed by no event.",
    "relative economic value": "How much of the possible saving a trigger rule achieves compared "
                               "with always or never acting: 0 = none, 1 = as good as perfect foresight.",
    "incidence factor": "Converts prevalence, a snapshot, into the number of new cases over a "
                        "period. 2.6 is the common global default; local admissions data can "
                        "replace it.",
    # --- column and feature codes in the run report
    "crps_pp": "CRPS in percentage points of prevalence. Lower is better.",
    "mae_median_pp": "Mean absolute error of the median estimate, in percentage points.",
    "cover80": "Share of survey outcomes inside the 80% range (target 0.80).",
    "cover90": "Share of survey outcomes inside the 90% range (target 0.90).",
    "brier15": "Brier score for the event GAM ≥ 15% (Phase 4 or worse). Lower is better.",
    "crpss_vs_persistence": "CRPS skill relative to persistence: 0 = no better, 1 = perfect.",
    "crpss_vs_climatology": "CRPS skill relative to each area's own history: 0 = no better, "
                            "1 = perfect.",
    "gam_q10": "10th percentile of the GAM estimate.",
    "gam_q50": "Median GAM estimate.",
    "gam_q90": "90th percentile of the GAM estimate.",
    "p_gam_ge_15": "Probability that GAM reaches 15% or more (Phase 4 or worse).",
    "p_trigger": "Probability threshold at which the trigger fires.",
    "unit_mean_y": "The area's average prevalence in surveys before the issue date.",
    "last_y": "The area's most recent survey prevalence available at the issue date.",
    "n_prior_obs": "Number of earlier surveys for the area.",
    "price_anom": "Staple food price relative to its usual level for the month.",
    "price_chg_3m": "Change in staple food price over the last three months.",
    "spi1": "Standardized Precipitation Index over 1 month: rainfall relative to normal, in "
            "standard deviations; below 0 is drier than usual.",
    "spi3": "Standardized Precipitation Index over 3 months.",
    "spi12": "Standardized Precipitation Index over 12 months.",
    "ndvi_anom_3m": "Vegetation greenness anomaly from satellites, averaged over 3 months.",
    "conflict_3m": "Conflict events in the area over the last three months.",
    "tgt_lean": "Whether the target month falls in the lean season.",
    "tgt_month_sin": "Seasonal position of the target month (sine part of a yearly cycle).",
    "tgt_month_cos": "Seasonal position of the target month (cosine part of a yearly cycle).",
    "lh_pastoral": "Pastoral livelihood zone (livestock-based livelihoods).",
    "lh_agricultural": "Agricultural livelihood zone (crop-based livelihoods).",
    "months_since_obs": "Months since the area's last survey: the older it is, the less the "
                        "estimate rests on recent evidence.",
}

# regex pattern -> definition, for families of codes
PATTERNS: dict[str, str] = {
    r"U\d{3}": "A simulated administrative area in the synthetic demo data, numbered for "
               "reference. Not a real place.",
}

_JS = r"""(function () {
  var TERMS = __TERMS__, PATTERNS = __PATTERNS__;
  var css = '.gl-term{border-bottom:1.5px dotted currentColor;cursor:help;text-decoration:none}' +
    '.gl-term:focus{outline:2px solid #c9962e;outline-offset:1px;border-radius:2px}' +
    '.gl-bubble{position:fixed;z-index:9999;max-width:min(320px,calc(100vw - 24px));background:#123e4c;' +
    'color:#fff;font:13px/1.45 -apple-system,BlinkMacSystemFont,"Segoe UI",Inter,Roboto,Helvetica,Arial,sans-serif;' +
    'padding:9px 11px;border-radius:8px;box-shadow:0 6px 18px rgba(0,0,0,.22);pointer-events:none;' +
    'opacity:0;transition:opacity .12s;text-align:left;white-space:normal}' +
    '.gl-bubble b{display:block;margin-bottom:2px;color:#f3dfae}.gl-bubble.on{opacity:1}';
  var st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);

  var esc = function (s) { return s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); };
  var keys = Object.keys(TERMS).sort(function (a, b) { return b.length - a.length; });
  var alts = keys.map(esc).concat(Object.keys(PATTERNS));
  var RX = new RegExp('(?<![\\w\\-])(' + alts.join('|') + ')(?![\\w\\-])', 'g');
  var pats = Object.keys(PATTERNS).map(function (p) { return [new RegExp('^' + p + '$'), PATTERNS[p]]; });
  function defOf(t) {
    if (TERMS[t]) return TERMS[t];
    for (var i = 0; i < pats.length; i++) if (pats[i][0].test(t)) return pats[i][1];
    return null;
  }
  var SKIP = /^(A|BUTTON|SCRIPT|STYLE|CODE|PRE|TEXTAREA|SELECT|OPTION|H1|H2|NAV|SVG|TITLE|LABEL)$/;
  var BLOCK = 'p,li,td,th,dd,dt,h3,h4,summary,figcaption,blockquote,.k-l,.k-s,.sub,.lede';

  function scan(root, opts) {
    root = root || document.body; opts = opts || {};
    var perPage = opts.scope === 'page', seenBlock = new WeakMap();
    var walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
      acceptNode: function (n) {
        for (var p = n.parentNode; p && p !== root.parentNode; p = p.parentNode) {
          if (p.nodeType !== 1) continue;
          if (SKIP.test(p.nodeName.toUpperCase()) || p.classList.contains('gl-term') ||
              p.classList.contains('gl-bubble') || p.hasAttribute('data-no-glossary')) return NodeFilter.FILTER_REJECT;
        }
        return RX.test(n.nodeValue) ? (RX.lastIndex = 0, NodeFilter.FILTER_ACCEPT) : NodeFilter.FILTER_SKIP;
      }
    });
    var nodes = []; while (walker.nextNode()) nodes.push(walker.currentNode);
    nodes.forEach(function (n) {
      var block = n.parentNode.closest(BLOCK) || n.parentNode, table = block.closest('table');
      var text = n.nodeValue, out = document.createDocumentFragment(), last = 0, m, used = false;
      RX.lastIndex = 0;
      while ((m = RX.exec(text))) {
        var t = m[1], d = defOf(t);
        if (!d) continue;
        // in table bodies and for area codes: once per table; elsewhere once per block (or page)
        var scopeEl = perPage ? root : ((block.nodeName === 'TD' || !TERMS[t]) && table ? table : block);
        var seen = seenBlock.get(scopeEl);
        if (!seen) { seen = {}; seenBlock.set(scopeEl, seen); }
        if (seen[d]) continue;
        seen[d] = 1;
        out.appendChild(document.createTextNode(text.slice(last, m.index)));
        var s = document.createElement('span');
        s.className = 'gl-term'; s.tabIndex = 0; s.setAttribute('role', 'button');
        s.setAttribute('data-def', d); s.setAttribute('aria-label', t + ': ' + d);
        s.textContent = t; out.appendChild(s);
        last = m.index + t.length; used = true;
      }
      if (!used) return;
      out.appendChild(document.createTextNode(text.slice(last)));
      n.parentNode.replaceChild(out, n);
    });
  }

  var bub = null, cur = null;
  function show(el) {
    if (!bub) { bub = document.createElement('div'); bub.className = 'gl-bubble'; bub.setAttribute('role', 'tooltip'); document.body.appendChild(bub); }
    cur = el;
    bub.innerHTML = ''; var b = document.createElement('b'); b.textContent = el.textContent;
    bub.appendChild(b); bub.appendChild(document.createTextNode(el.getAttribute('data-def')));
    bub.classList.add('on');
    var r = el.getBoundingClientRect(), w = bub.offsetWidth, h = bub.offsetHeight;
    var x = Math.min(Math.max(8, r.left + r.width / 2 - w / 2), window.innerWidth - w - 8);
    var y = r.top - h - 8; if (y < 8) y = r.bottom + 8;
    bub.style.left = x + 'px'; bub.style.top = y + 'px';
  }
  function hide() { if (bub) bub.classList.remove('on'); cur = null; }
  var term = function (e) { return e.target.closest && e.target.closest('.gl-term'); };
  document.addEventListener('mouseover', function (e) { var t = term(e); if (t) show(t); });
  var lastTouch = 0;  // after a tap, phones send synthetic mouse events: ignore the mouseout
  document.addEventListener('touchstart', function () { lastTouch = Date.now(); }, {passive: true});
  document.addEventListener('mouseout', function (e) { if (term(e) && Date.now() - lastTouch > 1000) hide(); });
  document.addEventListener('focusin', function (e) { var t = term(e); if (t) show(t); });
  document.addEventListener('focusout', function (e) { if (term(e)) hide(); });
  document.addEventListener('click', function (e) { var t = term(e); if (t) show(t); else hide(); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') hide(); });
  window.addEventListener('scroll', hide, {passive: true});

  window.glossary = {scan: scan, terms: TERMS};
  function auto() {
    var root = document.querySelector('[data-glossary]');
    if (root) scan(root, {scope: root.getAttribute('data-glossary')});
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', auto); else auto();
})();
"""


def javascript() -> str:
    """The self-contained glossary script."""
    return (_JS.replace("__TERMS__", json.dumps(TERMS, ensure_ascii=False))
               .replace("__PATTERNS__", json.dumps(PATTERNS, ensure_ascii=False)))


def html_snippet() -> str:
    """A <script> element to place at the end of a page's <body>."""
    return "<script>\n" + javascript() + "</script>"


def write_js(path) -> None:
    Path(path).write_text("/* Generated by rew_malnutrition_risk.glossary; edit TERMS there. */\n"
                          + javascript(), encoding="utf-8")


if __name__ == "__main__":
    write_js(sys.argv[1] if len(sys.argv) > 1 else "glossary.js")
    print("wrote", sys.argv[1] if len(sys.argv) > 1 else "glossary.js")
