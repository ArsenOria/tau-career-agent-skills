"""Audit the recorded owner, window, grants and stops for a career agent."""

from career_policy import command, policy_window, show_time


def named(value):
    return f"`{value}`" if value is not None else "Unrecorded"


def date_value(value):
    return named(show_time(value)) if value is not None else "Unrecorded"


def render(review):
    policy = review.policy
    stop = {True: "On", False: "Off", None: "Unrecorded"}[policy.stop_all]
    status = policy_window(policy, review.as_of)
    lines = ["# Career agent scope audit", "", f"Review time: `{show_time(review.as_of)}`", "", "## Policy", "",
             "| Check | Recorded value |", "| --- | --- |", f"| Owner | {named(policy.owner_id)} |",
             f"| Window start | {date_value(policy.valid_from)} |", f"| Window expiry | {date_value(policy.expires_at)} |",
             f"| Window at review time | {status} |", f"| Global stop | {stop} |", "", "## Recorded scope and job stops", ""]
    if policy.grants is None:
        lines.append("- Exact grants: Unrecorded.")
    else:
        lines.append(f"- Exact grants: {len(policy.grants)}.")
        lines.extend(f"  - `{kind}` for `{job}`" for kind, job in sorted(policy.grants))
    if policy.stopped_jobs is None:
        lines.append("- Stopped jobs: Unrecorded.")
    elif policy.stopped_jobs:
        jobs = ", ".join(named(job) for job in sorted(policy.stopped_jobs))
        lines.append(f"- Stopped jobs: {jobs}.")
    else:
        lines.append("- Stopped jobs: None recorded in the supplied empty list.")
    approvals_by_owner = "Unrecorded owner"
    if policy.owner_id is not None:
        own = sum(record.owner_id == policy.owner_id for record in review.approvals.values())
        approvals_by_owner = f"{own} by policy owner · {len(review.approvals) - own} by another owner"
    lines.extend(["", "## Approval inventory", "", f"- Recorded approvals: {len(review.approvals)}.",
                  f"- Owner breakdown: {approvals_by_owner}."])
    stray_approvals = review.approvals.keys() - {proposal.id for proposal in review.proposals}
    if stray_approvals:
        ids = ", ".join(named(value) for value in sorted(stray_approvals))
        lines.append(f"- Approvals without a supplied proposal: {ids}.")
    lines.extend(["", "Use the action preview to check each proposal and its approval."])
    return "\n".join(lines)


if __name__ == "__main__":
    command(__doc__, render)
