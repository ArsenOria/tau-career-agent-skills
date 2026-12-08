# Career agent review format

Supply one UTF-8 JSON object containing `as_of`, `policy`, `proposals`, and `approvals`. Supply the exact field names listed here. Identifiers use 1–48 ASCII letters, digits, hyphens, and underscores, beginning with a letter or digit. Use aliases for jobs and owners. The three review kinds are `compare_posting`, `review_draft`, and `review_application`. Each names a human review, such as comparing supplied posting notes, reviewing a draft, or inspecting an application summary.

| Record | Required fields |
| --- | --- |
| Review time | `as_of` is an explicit UTC timestamp in the form `YYYY-MM-DDTHH:MM:SSZ` |
| Policy | `owner_id`, `valid_from`, `expires_at`, `grants`, `stop_all`, `stopped_jobs` |
| Grant | `kind`, `job_id` |
| Proposal | `id`, `kind`, `job_id`, `revision` |
| Approval | `proposal_id`, `owner_id`, `kind`, `job_id`, `revision`, `approved_at`, `expires_at` |

`grants` and `stopped_jobs` are arrays or `null`. A grant applies to one exact review kind and job ID. An empty array records that there are no grants or job stops. `null` records an unknown list. `stop_all` is `true`, `false`, or `null` when the setting is unknown. `owner_id`, policy dates, and a proposal's job and revision can be `null` when unrecorded. `proposals` and `approvals` are arrays. Omit an approval record when there is no recorded approval. Store one current record per proposal and assign a new revision ID when its review material changes.

A window includes its start and excludes its expiry. The policy window and approval window are checked independently at `as_of`. An approval recorded before the policy starts can qualify once both windows are active. The scope audit lists the known grants and stops along with the status of the policy window. The preview checks the global or exact job stop first. A known stop wins over approvals. An unknown stop setting, missing policy detail, or missing, stale, future-dated, or expired approval holds the proposal. Eligibility requires the current policy owner, proposal, kind, job, and revision to match the supplied approval, an active policy and approval, and an exact grant. The approval is a supplied record, so it remains the caller's responsibility to verify who recorded it.

Use this repository’s schema to review supplied job-search records locally. NIST's framework offers related background on retaining the ability to override or deactivate an AI system. [NIST AI RMF Core, Manage 2.4](https://airc.nist.gov/airmf-resources/airmf/5-sec-core/)
