"""REW malnutrition risk: probabilistic acute-malnutrition early warning for Rethinking Early Warning (REW).

Estimates the probability distribution of acute malnutrition 1-6 months ahead for
administrative units, converts them into programme caseloads and supply needs, and
evaluates trigger rules against an organisation's own decision. The causal and
empirical basis is set out in docs/SCIENTIFIC_BASIS.md.
"""

__version__ = "0.1.0"

from .schema import PANEL_COLUMNS, validate_panel  # noqa: F401
from .features import FeatureBuilder  # noqa: F401
from .model import QuantileForecaster, QUANTILES  # noqa: F401
from .caseload import caseload_samples, calibrate_incidence_factor  # noqa: F401
from .triggers import DecisionProfile, evaluate_trigger  # noqa: F401
