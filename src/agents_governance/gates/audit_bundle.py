"""Print the complete public semantic inventory of the governance bundle.

Copyright (c) 2026 Datacosmos. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import sys

from agents_governance import GovernanceBundle, catalog_resources
from agents_governance.gates.checkout import checkout_root


def main() -> None:
    """Load the public facade once and write its inventory and capsule budget."""
    bundle = GovernanceBundle.load(checkout_root())
    resources = catalog_resources(bundle)
    delivery = bundle.delivery
    budget = (
        delivery.contract.capsule_budget_chars
        - delivery.contract.restore_list_reserve_chars
    )
    sys.stdout.write(
        f"{len(bundle.skills)} skills, {len(bundle.commands)} commands, "
        f"{len(bundle.agents)} agents, {len(bundle.rules)} rules\n"
        f"{len(resources)} authenticated neutral catalog resources\n"
        f"capsule {delivery.total_chars} chars (prelude {delivery.prelude_chars} + "
        f"rules {delivery.rule_summary_chars} + skills {delivery.skill_index_chars}), "
        f"headroom {delivery.headroom_chars}/{budget}\n"
    )


if __name__ == "__main__":
    main()
