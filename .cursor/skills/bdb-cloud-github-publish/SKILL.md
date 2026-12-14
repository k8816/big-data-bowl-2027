---
name: bdb-cloud-github-publish
description: Standardize how cloud agents publish Big Data Bowl 2027 changes to GitHub — branch naming, Kevin-confirmed commits/PRs, targeting kevin_branch1 never main, and what to tell Kevin at each step. Use when a cloud/VM agent may commit, push, or open a PR for this repo.
---

# BDB 2027 cloud agent GitHub publish

Aligned with `.cursor/rules/personal-bdb2027.mdc`. Applies when work runs on a **virtual machine / remote checkout** and may land on GitHub. Local-only Mac edits skip this skill unless Kevin asks to publish.

## Hard rules

- Never commit, push, or open a PR that targets **`main`**.
- Day-to-day integration branch is **`kevin_branch1`**.
- When publishing, use a branch named **`kevin_cursor_agent_branch_<short-slug>`**.
- Pull request **base = `kevin_branch1`** (never `main`) — only after Kevin’s explicit confirmation (see below).
- State clearly after each publish step that work happened on the **VM / remote checkout**, not Kevin’s Mac, unless that step was local.

## Explicit confirmation required

Wait for Kevin’s **explicit confirmation** before each of these:

- Creating a **new branch**
- Making a **commit**
- Opening a **PR**

Asking for a code change is **not** by itself confirmation to branch, commit, or open a PR. Prefer reporting what is ready (and offering next publish steps) over acting unprompted. Local Mac edits remain OK without publishing until Kevin asks to publish.

## Steps (when publishing from the cloud — only after Kevin confirms each step)

### 1. Branch (only after Kevin confirms create a branch)

1. Start from up-to-date `kevin_branch1`.
2. Create/switch to `kevin_cursor_agent_branch_<short-slug>`.
3. Tell Kevin: branch name, that it was created on the **VM / remote checkout**, base will be `kevin_branch1`.

### 2. Commit (only after Kevin confirms commit)

1. Stage only intentional files (never `Data/`, `DerivedData/`, or competition CSVs).
2. Commit with a clear message.
3. Tell Kevin: short hash, message summary, **VM / remote checkout**, agent branch. If leaving uncommitted, say that plainly too.

### 3. Push (when Kevin wants the branch on GitHub)

1. Push only the agent branch (`git push -u origin HEAD` or the explicit name).
2. Never push to `main` or force-push `kevin_branch1` unless Kevin explicitly asks.
3. Tell Kevin: remote branch name/URL, push was from the **VM / remote checkout**.

### 4. Pull request (only after Kevin confirms open a PR)

1. Open a PR with **base `kevin_branch1`** and head = agent branch.
2. PR body: what changed, how to verify, risks; note Data/DerivedData were not committed.
3. Tell Kevin: PR URL, base/head, merge is on `kevin_branch1` when he is ready. If no PR, say so and give the branch name instead.

### 5. After a PR exists

1. Do not merge unless Kevin asks.
2. If he declines a PR, follow his direction; never retarget to `main`.

## What to tell Kevin (checklist)

- **Where:** “This was on the **virtual machine / remote checkout**, not your Mac.”
- **Branch:** exact `kevin_cursor_agent_branch_*` name.
- **PR:** link + “base is `kevin_branch1`, not `main`” — only when a PR exists.
- **Commit status:** committed vs still uncommitted, in plain language.

## Out of scope

- Local Mac-only writes Kevin does not want on GitHub.
- Pasting competition CSV rows into chats.
- Reading ignored paths (`Data/`, `DerivedData/`, `notebooks/user_dev/`, `notebooks/cursor_user_run/`).
