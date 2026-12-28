"""Optional store-level control for response to advertised price reductions."""

from dataclasses import replace
from random import Random

from .business import Store
from .product import ProductRules, product_rules
from .shopper import Preferences, preferences


def markdown_profile(
    seed: int,
    store: Store,
    *,
    store_product_rules: bool,
    markdown_response_share: float | None = None,
) -> tuple[Preferences, ProductRules | None]:
    """Draw both parts together so their combined response has the requested probability.

    The share concerns a sufficiently deep markdown. Actual purchases still
    depend on traffic, availability, conversion and competing products.
    """
    if type(store_product_rules) is not bool:
        raise ValueError("store_product_rules must be boolean")
    share = markdown_response_share
    if share is not None and (type(share) not in (int, float) or not 0 <= share <= 1):
        raise ValueError("markdown_response_share must be a probability or None")
    policy = preferences(seed, store)
    rules = product_rules(seed, store.store_id) if store_product_rules else None
    if share is None:
        return policy, rules

    # Half the shopper draws have positive sensitivity. With product rules,
    # three of four independent response shapes also allow a price effect.
    usual = 0.375 if store_product_rules else 0.5
    active = policy.markdown_response > 0 and (rules is None or rules.response != "none")
    if share == usual or (active and share > usual) or (not active and share < usual):
        return policy, rules

    key = f"markdown-share-v1/{seed}/{store.store_id}"
    rank = Random(key + "/rank").random()
    if active:
        if rank >= share / usual:
            policy = replace(policy, markdown_response=0.0)
    elif rank < (share - usual) / (1 - usual):
        if not policy.markdown_response:
            policy = replace(policy, markdown_response=Random(key + "/slope").uniform(0.2, 4))
        if rules is not None and rules.response == "none":
            shape = Random(key + "/shape").choice(("linear", "saturating", "threshold"))
            rules = replace(rules, response=shape)
    return policy, rules
