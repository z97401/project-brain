# Project Brain

A Chinese-language Codex skill for starting, adopting and resuming projects. No prior project data or additional skills are required.

For a quick trial, copy the block in [PROMPT.md](PROMPT.md) and replace the last line with your goal. For repeated use, put the folder containing SKILL.md under ~/.agents/skills/project-brain and restart Codex. Back up any existing installation first.

> $project-brain Plan an offline image compressor. Keep originals intact. Create a board and stop before implementation. Reply in English.

The coordinator reuses existing records or creates project-brain/board.md in the target project. On resumption it checks evidence before closing tasks. In read-only sessions, save the board from chat yourself. Delegation requires explicit authorization and available tools. Otherwise work proceeds sequentially. No background service is included.

## 0.8.0 · Context and review

The coordinator checks for redundant reads, unnecessary polling and rework at milestones. The optional read-only brief.py helper returns bounded Markdown excerpts with revision checks. No background job is required.

## Proactive delegation · 0.7.0

On first actionable startup or upgrade, the coordinator reviews pending tasks and existing owners. Where supported it asks once about project-wide, one-request or single-chat operation. It reuses eligible sessions before branching, reports blockers and verifies delivery. Project-wide consent must remain verifiable. Pausing stops new assignments without canceling work in progress.

## One installation · 0.6.0

All five rule sets load together when the skill starts. Keep the complete folder. You can skip a feature for one task or disable it for a project. The skill checks companion files on first use. Creating conversations, delegation and deletion still require appropriate tools and authorization.

## Project housekeeping · 0.5.0

Ask for a read-only inventory, separate scratch files from deliverables, or refresh a compact handoff while retaining historical records. Optional Python tooling releases only individually registered disposable files after explicit authorization and verification. No scheduled or bulk deletion.

## Coordinator handoff · 0.4.3

Explicitly authorize a new conversation on a real context warning for the current project. When supported, the coordinator notifies you, pauses dispatch, saves a short checkpoint and opens a fresh conversation in the same project. The successor verifies the batch and acknowledges ownership before continuing. If tools, identity checks or shared state are missing, transfer the summary manually. This is an instruction-based workflow, not a background monitor. Automatic handoff is pending client testing.

## Conversation titles

Starting Project Brain in a regular chat makes that chat the coordinator. When supported, it formats default titles and overly long managed titles (over 20 characters by default) as AI出海丨总控室 or AI出海丨筛选海外需求. A manual rename stops automatic renaming for that conversation until you explicitly opt back in. If title origin cannot be verified, the current title stays. This is checked on activation or resumption, with no background monitoring.

[Chinese guide](README.md) · [MIT](LICENSE)
