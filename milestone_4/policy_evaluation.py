"""Equal-budget intention-to-treat policy evaluation for the Criteo experiment."""

import numpy as np
import pandas as pd


def rate_difference(arm_counts):
    """Return the two-arm conversion-rate difference for counts ordered 00, 01, 10, 11."""
    counts = np.asarray(arm_counts)
    control_users = counts[..., 0] + counts[..., 1]
    eligible_users = counts[..., 2] + counts[..., 3]
    if np.any(control_users == 0) or np.any(eligible_users == 0):
        raise ValueError("Every audience needs observations from both randomized arms.")
    return counts[..., 3] / eligible_users - counts[..., 1] / control_users


def audience_sizes(n_users, fractions):
    """Return the number of users targeted at each ascending budget."""
    return np.rint(n_users * np.asarray(fractions)).astype(int)


def audience_levels(scores, row_ids, sizes):
    """Assign each row its first qualifying budget, or len(sizes) if never selected."""
    scores = np.asarray(scores).reshape(-1)
    if len(scores) != len(row_ids) or not np.isfinite(scores).all():
        raise ValueError("Expected one finite score for each user.")
    order = np.lexsort((row_ids, -scores))
    levels = np.full(len(scores), len(sizes), dtype=np.int8)
    start = 0
    for i, stop in enumerate(sizes):
        levels[order[start:stop]] = i
        start = stop
    return levels


def summarize_audience(outcome_codes, selected, target_users):
    """Summarize the two-arm rate contrast and its implied total conversions."""
    counts = np.bincount(outcome_codes[selected], minlength=4)
    difference = rate_difference(counts)
    return {
        "Users targeted": target_users,
        "Control users": counts[0] + counts[1],
        "Eligible users": counts[2] + counts[3],
        "Control conversions": counts[1],
        "Eligible conversions": counts[3],
        "Control rate (%)": 100 * counts[1] / (counts[0] + counts[1]),
        "Eligible rate (%)": 100 * counts[3] / (counts[2] + counts[3]),
        "Lift (pp)": 100 * difference,
        "Incremental conversions": target_users * difference,
    }


def score_quartiles(scores, row_ids, outcome_codes):
    """Disjoint score quartiles, ordered from the highest to the lowest scores."""
    sizes = audience_sizes(len(scores), (0.25, 0.50, 0.75, 1.0))
    levels = audience_levels(scores, row_ids, sizes)
    rows = []
    for level in range(len(sizes)):
        mask = levels == level
        rows.append({
            "Score quartile": ("Highest", "Upper middle", "Lower middle", "Lowest")[level],
            "Mean score (pp)": 100 * scores[mask].mean(),
            **summarize_audience(outcome_codes, mask, int(mask.sum())),
        })
    return pd.DataFrame(rows).drop(columns="Incremental conversions")


def evaluate_policies(policy_levels, outcome_codes, fractions):
    """Calculate policy lift at equal absolute budgets with support counts."""
    sizes = audience_sizes(len(outcome_codes), fractions)
    rows = []
    for policy, levels in policy_levels.items():
        for i, size in enumerate(sizes):
            selected = levels <= i
            if selected.sum() != size:
                raise ValueError(f"{policy} selected the wrong audience size.")
            rows.append({
                "Policy": policy,
                "Audience fraction": fractions[i],
                **summarize_audience(outcome_codes, selected, size),
            })
    return pd.DataFrame(rows)


def paired_bootstrap(policy_levels, outcome_codes, fractions, baseline, n_draws, seed):
    """Bootstrap fixed policy memberships with paired IID test-user resamples.

    Joint cells store every policy membership and the treatment/outcome state.
    A multinomial draw over these cells is equivalent to collecting cell counts
    from a single set of sampled user rows shared across all policy comparisons.
    """
    policies = list(policy_levels)
    sizes = audience_sizes(len(outcome_codes), fractions)
    radix = len(fractions) + 1
    joint_code = outcome_codes.astype(np.int32)
    for levels in policy_levels.values():
        joint_code = radix * joint_code + levels

    observed_codes, frequency = np.unique(joint_code, return_counts=True)
    rng = np.random.default_rng(seed)
    draw_counts = rng.multinomial(len(outcome_codes), frequency / frequency.sum(), size=n_draws)

    # Decode from the last policy back to the outcome and treatment code.
    group_levels = {}
    for policy in reversed(policies):
        group_levels[policy] = observed_codes % radix
        observed_codes = observed_codes // radix
    outcome_group = np.eye(4, dtype=np.int64)[observed_codes]

    totals = {}
    for policy in policies:
        estimates = []
        for i, size in enumerate(sizes):
            membership = group_levels[policy] <= i
            arm_counts = draw_counts @ (outcome_group * membership[:, None])
            estimates.append(size * rate_difference(arm_counts))
        totals[policy] = np.column_stack(estimates)

    rows = []
    for policy in policies:
        absolute = np.quantile(totals[policy], [0.025, 0.975], axis=0)
        paired = np.quantile(totals[policy] - totals[baseline], [0.025, 0.975], axis=0)
        for i, fraction in enumerate(fractions):
            rows.append({
                "Policy": policy,
                "Audience fraction": fraction,
                "Incremental 95% low": absolute[0, i],
                "Incremental 95% high": absolute[1, i],
                "Difference 95% low": paired[0, i],
                "Difference 95% high": paired[1, i],
            })
    return pd.DataFrame(rows)
