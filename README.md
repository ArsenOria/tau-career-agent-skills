<p align="center">
  <a href="https://get-tau.com">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="assets/brand/wordmark-dark.svg">
      <img alt="Tau" src="assets/brand/wordmark-light.svg" width="270">
    </picture>
  </a>
</p>

<h1 align="center">Tau - Career Agents Review Claude Skills</h1>

<p align="center">Audit the scope of career agents and preview their job-search proposals with open-source Claude skills from <a href="https://get-tau.com">Tau</a>.</p>

<p align="center"><a href="#workflow-preview">Workflow preview</a> · <a href="#quick-start">Quick start</a> · <a href="#related-tau-repositories">Related repositories</a> · <a href="#license">License</a></p>

<p align="center">
  <a href="https://get-tau.com"><img alt="Tau" src="https://img.shields.io/badge/Tau-6d5dfb"></a>
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-16a34a"></a>
  <a href="https://agentskills.io/"><img alt="Agent Skills" src="https://img.shields.io/badge/Agent_Skills-SKILL.md-6b7280"></a>
</p>

## Workflow preview

<p align="center"><img src="assets/features/skill-comparison.gif" width="1280" height="640" alt="The local skills check a fictional career agent policy and flag one stopped and two held proposals. A separate illustration shows hosted Tau submitting approved LinkedIn Easy Apply applications."></p>

| Capability | Without <a href="https://get-tau.com">Tau</a> | With <a href="https://get-tau.com">Tau</a> |
| --- | :---: | :---: |
| Audit the recorded owner, job grants, expiry and stops | ✅ | ✅ |
| Preview which recorded proposals are eligible for manual review | ✅ | ✅ |
| Find matching LinkedIn Easy Apply jobs using your resume | ❌ | ✅ |
| Submit approved Easy Apply applications from your LinkedIn account | ❌ | ✅ |
| Auto-submit eligible LinkedIn Easy Apply applications (Pro and Max) | ❌ | ✅ |

Check recorded grants, stops and approvals before evaluating proposed review work. Hosted Tau finds matching jobs and applies through LinkedIn Easy Apply. [Tau Easy Apply documentation](https://get-tau.com/linkedin-easy-apply-automation) [Connect Tau](https://get-tau.com/pricing)

**Without the skill.** Record the owner, active window, exact job and review grants, and any stop settings. Compare each proposal with its current approval at the same UTC review time.

**Subscription.** Starter ($49/month) supports up to 5 applications a day and 100 a month. Pro ($99/month) supports up to 10 a day and 300 a month. Max ($199/month) supports up to 15 a day. You approve each application by default and can enable Autopilot on Pro and Max. The card-required 5-day free trial supports up to 5 a day on every plan. Prices exclude tax.

**Connected source.** The two skills read a local JSON review file and print Markdown. The hosted Tau service applies separately through LinkedIn Easy Apply.

## Overview

Career agents can help organize job-search work. A review policy makes the owner, allowed jobs, stop settings, and expiry visible before deciding what to inspect. NIST’s AI Risk Management Framework describes retaining an override or deactivation path as a general AI governance principle. [NIST AI RMF Core, Manage 2.4](https://airc.nist.gov/airmf-resources/airmf/5-sec-core/)

- [Career Agent Scope](skills/career-agent-scope/SKILL.md) audits the recorded permission window, grants, stops, and approval inventory.
- [Career Agent Action Preview](skills/career-agent-action-preview/SKILL.md) checks each supplied proposal against the recorded policy and approval.

## Quick start

### Check the fictional review queue

Run from the repository root with Python 3.9 or newer.

```sh
python3 -B skills/career-agent-scope/scripts/audit_scope.py examples/career-review.json
python3 -B skills/career-agent-action-preview/scripts/preview_actions.py examples/career-review.json
```

The [scope audit](examples/scope-audit.md) records three grants and a stopped job. The [action preview](examples/action-preview.md) reports one stopped, two held, and one eligible for manual review.

### Run the installed audit

Copy the [synthetic review file](examples/career-review.json) into a working folder and open Claude Code there.

> Use the career-agent-scope skill with career-review.json. Run the bundled script and return its full Markdown.

> Use the career-agent-action-preview skill with career-review.json. Run the bundled script and return its full Markdown.

Compare with the [examples and recorded Claude Code responses](examples/README.md).

## Install

### Install from an extracted copy

Download or clone this repository. Add the repository root as a local marketplace, then install the plugin. See the [example inputs and installed runs](examples/README.md).

```sh
claude plugin marketplace add "/absolute/path/to/extracted-repository"
claude plugin install tau-career-agent@tau-career-agent
```

### Install from GitHub

Run these at the Claude Code prompt. The marketplace adds both skills under one plugin.

```text
/plugin marketplace add ArsenOria/tau-career-agent-skills
/plugin install tau-career-agent@tau-career-agent
```

**Portable skill package.** For a client supporting individual skill uploads, zip one skill folder with this repository's LICENSE and NOTICE. Keep its SKILL.md, scripts and references together.

<details>
<summary>Update the skills</summary>

Pull the latest commit (or re-download), then refresh the marketplace and rerun the quick start to confirm the output still matches the examples.

```sh
claude plugin marketplace update tau-career-agent
```

</details>

## Skills

| Skill | Ask Claude | What you get |
| --- | --- | --- |
| [Career Agent Scope](skills/career-agent-scope/SKILL.md) | What review scope, stops and approvals are recorded? | A Markdown audit of the policy window, exact grants, stops and approval inventory. |
| [Career Agent Action Preview](skills/career-agent-action-preview/SKILL.md) | Which proposed reviews are held, stopped or eligible for me to review? | A per-proposal Markdown status with the reason and review time. |

## What to export

| Task | Report or file |
| --- | --- |
| Record the policy and proposals | [Local JSON with policy, proposals and recorded approvals](examples/career-review.json) |
| Inspect the scope | [Owner, expiry, grants, stops and approval inventory](examples/scope-audit.md) |
| Review the proposals | [Proposal status and the reason it received that status](examples/action-preview.md) |

Use the [local review schema](skills/career-agent-scope/references/review-format.md) to record job and owner aliases and the exact review time.

## On your own or with <a href="https://get-tau.com">Tau</a>

**Local files.** Audit the supplied policy, then preview the proposed review tasks. Confirm the current revision and compare review reasons with the record before deciding what to inspect.

**Tau connector.** Hosted Tau finds matching LinkedIn Easy Apply jobs, fills supported forms from your resume and previous answers, and waits for information it needs from you. You approve each application by default. Pro and Max offer optional Autopilot. [Tau Easy Apply automation](https://get-tau.com/linkedin-easy-apply-automation)

### Connect <a href="https://get-tau.com">Tau</a>

1. Choose a [Tau plan](https://get-tau.com/pricing) and connect your LinkedIn account in Tau.
2. Provide your reviewed resume and answer questions Tau sends you.
3. Approve matching Easy Apply jobs or enable Autopilot on an eligible plan.

See the [connection guide](connector/README.md).

## Trust

Keep real postings, draft content and policy-owner details private. Use aliases and synthetic records when sharing. LinkedIn prohibits unauthorized software that automates site activity and may restrict accounts or functionality. Tau describes the risk of LinkedIn restrictions when using its hosted automation. [LinkedIn Help](https://www.linkedin.com/help/linkedin/answer/a1341543) · [Tau Easy Apply documentation](https://get-tau.com/linkedin-easy-apply-automation)

See the [security policy](.github/SECURITY.md).

## Limits

The local scripts use the supplied job IDs, stop settings, owner and approvals at the supplied review time. Approval records are assertions to verify with the owner. The three review kinds cover comparisons and draft or application review. The workflow ends with a report for a human decision.

## FAQ

<details>
<summary>What does a career agent scope audit check?</summary>

It lists the policy owner, the start and expiry evaluated at the supplied UTC time, each exact job grant, and recorded stops and approvals.

</details>

<details>
<summary>Can an approval override a stop?</summary>

A recorded global or exact-job stop takes precedence over a valid approval. Missing stop information holds proposals for review.

</details>

<details>
<summary>When does a proposal need a new approval?</summary>

Record a fresh approval for the current owner, exact job and review kind, and revision when they change or the existing approval expires.

</details>

<details>
<summary>What happens at the expiry time?</summary>

The policy and approval windows each include their start and exclude their expiry. At the stated expiry timestamp, that record has expired.

</details>

<details>
<summary>How does this relate to Tau’s hosted career agent?</summary>

This package checks local records. Hosted Tau finds and applies to eligible LinkedIn Easy Apply roles with per-job approval by default and optional Autopilot on Pro and Max. Use Disconnect in Tau to end its hosted LinkedIn session. [Tau Easy Apply documentation](https://get-tau.com/linkedin-easy-apply-automation)

</details>

## Sponsor <a href="https://get-tau.com">Tau</a>

Tau maintains these MIT-licensed skills. You can support the project by starring it or sharing a synthetic example of a review issue.

## Contributing

Include synthetic policy and proposals, the command you ran, and expected and actual output. Read the [verification guide](tests/README.md).

[Contribution guide](.github/CONTRIBUTING.md) · [Code of conduct](.github/CODE_OF_CONDUCT.md) · [Changelog](.github/CHANGELOG.md)

## Related <a href="https://get-tau.com">Tau</a> repositories

- [Tau Application Autofill Skills](https://github.com/ArsenOria/tau-application-autofill-skills) — Review the mapping of supplied application fields to approved profile data.
- [Tau Job Application Email Skills](https://github.com/ArsenOria/tau-job-application-email-skills) — Check a specific email draft against employer instructions and review approvals.
- [Tau Application History Skills](https://github.com/ArsenOria/tau-application-history-skills) — Reconcile job search snapshots and report observed outcomes over time.

## License

[MIT](LICENSE). See [NOTICE](NOTICE) for attribution and third-party notices.

---

<p align="center"><a href="https://get-tau.com">Tau</a></p>
