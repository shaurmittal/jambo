"""The settings of the realism rebuild: the audited world and what was built to answer the audits.

REBUILT is EVERYTHING (simulate/audit/dice.py, the settings the three reality audits ran) with
the rebuild's own settings on. It is a list for experiments and for the checks, and no dataset
is made from it for training: nothing here was frozen, and both founders decide that.

Each line names the audit finding it answers, by its issue in docs/realism-rebuild/register.
A package that is merged adds its setting here, and scripts/realism_rebuild/run.py takes the
whole list by the name REBUILT.
"""

from dataclasses import replace
from typing import Final

from jambo_ml.simulate.assembly import WorldOptions
from jambo_ml.simulate.audit.dice import EVERYTHING

REBUILT: Final[WorldOptions] = replace(
    EVERYTHING,
    # RB-005, and Agent 3's finding that a tag three times as high changes nobody's asking.
    price_matters=True,
    # RB-014 and RB-015: the owner comes to know some of what was asked for in vain.
    owner_hears=True,
    # RB-001: with stock_multiplier, a deeper stock comes out of the shop's own money.
    stock_is_bought=True,
    # RB-077: under a simple buying rule the owner has a say. Nothing under the owner's own rule.
    advice_adoption=True,
    # RB-067 and Agent 2's F-9: over a counter a few pairs in a hundred come back, not a third.
    returns_as_measured=True,
)
