"""The run manifest: what is needed to make the same run again.

It is kept apart from the events, so that comparing two runs' events does not trip over
facts about the run itself.
"""

from collections.abc import Mapping
from dataclasses import dataclass


@dataclass(frozen=True)
class RunManifest:
    run_id: str
    # The starting point for the run's own random choices. The runtime makes none yet. A
    # generated store has its own seed, in its settings under "source".
    seed: int
    python_version: str
    code_revision: str  # the git commit of the code that ran, with "-dirty" if it had changes
    scenario: Mapping[str, object]  # the settings of every store in the run
