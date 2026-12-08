"""Read and validate the metadata shared by the two local skills."""

import argparse
import json
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, FrozenSet, Optional, Tuple


KINDS = ("compare_posting", "review_draft", "review_application")
IDENTIFIER = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,47}")
UTC = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z")


@dataclass(frozen=True)
class Policy:
    owner_id: Optional[str]
    valid_from: Optional[datetime]
    expires_at: Optional[datetime]
    grants: Optional[FrozenSet[Tuple[str, str]]]
    stop_all: Optional[bool]
    stopped_jobs: Optional[FrozenSet[str]]


@dataclass(frozen=True)
class Proposal:
    id: str
    kind: str
    job_id: Optional[str]
    revision: Optional[str]


@dataclass(frozen=True)
class Approval:
    owner_id: str
    kind: str
    job_id: str
    revision: str
    approved_at: datetime
    expires_at: datetime


@dataclass(frozen=True)
class Review:
    as_of: datetime
    policy: Policy
    proposals: Tuple[Proposal, ...]
    approvals: Dict[str, Approval]


def object_fields(value, label, fields):
    if not isinstance(value, dict) or set(value) != set(fields):
        raise ValueError(f"{label} must have these fields: {', '.join(fields)}")
    return value


def array(value, label):
    if not isinstance(value, list):
        raise ValueError(f"{label} must be an array")
    return value


def identifier(value, label, *, nullable=False):
    if nullable and value is None:
        return None
    if not isinstance(value, str) or not IDENTIFIER.fullmatch(value):
        raise ValueError(f"{label} must use 1–48 ASCII letters, digits, hyphens or underscores")
    return value


def kind(value, label):
    if value not in KINDS:
        raise ValueError(f"{label} must be compare_posting, review_draft or review_application")
    return value


def instant(value, label, *, nullable=False):
    if nullable and value is None:
        return None
    if isinstance(value, str) and UTC.fullmatch(value):
        try:
            return datetime.fromisoformat(value[:-1] + "+00:00")
        except ValueError:
            pass
    raise ValueError(f"{label} must be a valid UTC timestamp (YYYY-MM-DDTHH:MM:SSZ)")


def show_time(value):
    return value.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def window(start, end, label):
    if start is not None and end is not None and start >= end:
        raise ValueError(f"{label} expiry must be after its start")


def distinct(items, label):
    result = frozenset(items)
    if len(result) != len(items):
        raise ValueError(f"{label} repeats a record")
    return result


def read_grant(value, index):
    label = f"grant {index}"
    row = object_fields(value, label, ("kind", "job_id"))
    return kind(row["kind"], f"{label} kind"), identifier(row["job_id"], f"{label} job_id")


def read_policy(value):
    row = object_fields(value, "policy", ("owner_id", "valid_from", "expires_at", "grants", "stop_all", "stopped_jobs"))
    start = instant(row["valid_from"], "policy valid_from", nullable=True)
    end = instant(row["expires_at"], "policy expires_at", nullable=True)
    window(start, end, "policy")
    grants = row["grants"]
    if grants is not None:
        grants = distinct([read_grant(item, index) for index, item in enumerate(array(grants, "grants"), 1)], "grants")
    stop_all = row["stop_all"]
    if stop_all is not None and type(stop_all) is not bool:
        raise ValueError("policy stop_all must be true, false or null")
    stopped_jobs = row["stopped_jobs"]
    if stopped_jobs is not None:
        stopped_jobs = distinct([identifier(item, "stopped job ID") for item in array(stopped_jobs, "stopped_jobs")], "stopped_jobs")
    return Policy(identifier(row["owner_id"], "policy owner_id", nullable=True), start, end, grants, stop_all, stopped_jobs)


def read_proposal(value, index):
    label = f"proposal {index}"
    row = object_fields(value, label, ("id", "kind", "job_id", "revision"))
    return Proposal(identifier(row["id"], f"{label} id"), kind(row["kind"], f"{label} kind"),
                    identifier(row["job_id"], f"{label} job_id", nullable=True),
                    identifier(row["revision"], f"{label} revision", nullable=True))


def read_approval(value, index):
    label = f"approval {index}"
    row = object_fields(value, label, ("proposal_id", "owner_id", "kind", "job_id", "revision", "approved_at", "expires_at"))
    start = instant(row["approved_at"], f"{label} approved_at")
    end = instant(row["expires_at"], f"{label} expires_at")
    window(start, end, label)
    approval = Approval(identifier(row["owner_id"], f"{label} owner_id"), kind(row["kind"], f"{label} kind"),
                        identifier(row["job_id"], f"{label} job_id"), identifier(row["revision"], f"{label} revision"), start, end)
    return identifier(row["proposal_id"], f"{label} proposal_id"), approval


def unique_fields(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("input contains a duplicate JSON key")
        result[key] = value
    return result


def invalid_number(_):
    raise ValueError("input contains a nonfinite number")


def read_json(path):
    try:
        raw = Path(path).read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        raise ValueError("input must be a readable UTF-8 file") from None
    try:
        return json.loads(raw, object_pairs_hook=unique_fields, parse_constant=invalid_number)
    except json.JSONDecodeError as error:
        raise ValueError(f"invalid JSON at line {error.lineno}, column {error.colno}") from None
    except RecursionError:
        raise ValueError("input JSON is nested too deeply") from None


def load(path):
    row = object_fields(read_json(path), "review", ("as_of", "policy", "proposals", "approvals"))
    proposals = tuple(read_proposal(item, index) for index, item in enumerate(array(row["proposals"], "proposals"), 1))
    distinct([item.id for item in proposals], "proposal IDs")
    approvals = [read_approval(item, index) for index, item in enumerate(array(row["approvals"], "approvals"), 1)]
    distinct([proposal_id for proposal_id, _ in approvals], "approval proposal IDs")
    return Review(instant(row["as_of"], "as_of"), read_policy(row["policy"]), proposals, dict(approvals))


def policy_window(policy, as_of):
    if policy.valid_from is None or policy.expires_at is None:
        return "Unrecorded"
    if as_of < policy.valid_from:
        return "Not started"
    if as_of >= policy.expires_at:
        return "Expired"
    return "Active"


def command(description, render):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("input", help="Path to the supplied career-agent review JSON")
    args = parser.parse_args()
    try:
        review = load(args.input)
    except ValueError as error:
        parser.exit(2, f"Error: {error}\n")
    print(render(review))
