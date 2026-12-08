"""Project review outcomes for supplied proposals without executing them."""

from career_policy import command, policy_window, show_time


STOPPED = "Stopped"
HELD = "Held"
ELIGIBLE = "Eligible for manual review"


def outcome(review, proposal):
    policy = review.policy
    if policy.stop_all is True:
        return STOPPED, "Global stop is on."
    if policy.stopped_jobs is not None and proposal.job_id in policy.stopped_jobs:
        return STOPPED, "This job has a recorded stop."
    if policy.stop_all is None or policy.stopped_jobs is None:
        return HELD, "Stop status is incomplete."
    if proposal.job_id is None or proposal.revision is None:
        return HELD, "Proposal job or revision is unrecorded."
    if policy.owner_id is None:
        return HELD, "Policy owner is unrecorded."
    window = policy_window(policy, review.as_of)
    if window != "Active":
        return HELD, f"Policy window at review time: {window.lower()}."
    if policy.grants is None:
        return HELD, "Policy grants are unrecorded."
    if (proposal.kind, proposal.job_id) not in policy.grants:
        return HELD, "No exact grant for this review kind and job."
    approval = review.approvals.get(proposal.id)
    if approval is None:
        return HELD, "No approval for this proposal."
    if approval.owner_id != policy.owner_id:
        return HELD, "Approval owner does not match the policy owner."
    if (approval.kind, approval.job_id, approval.revision) != (proposal.kind, proposal.job_id, proposal.revision):
        return HELD, "Approval kind, job or revision does not match."
    if review.as_of < approval.approved_at:
        return HELD, "Approval is dated after the review time."
    if review.as_of >= approval.expires_at:
        return HELD, "Approval has expired."
    return ELIGIBLE, "Active exact grant and matching recorded approval."


def render(review):
    rows = [(proposal, *outcome(review, proposal)) for proposal in review.proposals]
    totals = {state: 0 for state in (STOPPED, HELD, ELIGIBLE)}
    for _, state, _ in rows:
        totals[state] += 1
    lines = ["# Career agent action preview", "", f"Review time: `{show_time(review.as_of)}`", "",
             f"**{totals[STOPPED]} stopped · {totals[HELD]} held · {totals[ELIGIBLE]} eligible for manual review.**", "",
             "| Proposal | Review kind | Job | Status | Reason |", "| --- | --- | --- | --- | --- |"]
    for proposal, state, reason in rows:
        job = f"`{proposal.job_id}`" if proposal.job_id is not None else "Unrecorded"
        lines.append(f"| `{proposal.id}` | `{proposal.kind}` | {job} | {state} | {reason} |")
    lines.extend(["", "Results describe the supplied records at this review time. Any next action remains a human decision."])
    return "\n".join(lines)


if __name__ == "__main__":
    command(__doc__, render)
