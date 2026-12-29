# Project Brain

A Chinese-language Codex skill for starting, adopting and resuming projects. No prior project data or additional skills are required.

For a quick trial, copy the block in [PROMPT.md](PROMPT.md) and replace the last line with your goal. For repeated use, put the folder containing SKILL.md under ~/.agents/skills/project-brain and restart Codex. Back up any existing installation first.

> $project-brain Plan an offline image compressor. Keep originals intact. Create a board and stop before implementation. Reply in English.

The coordinator reuses existing records or creates project-brain/board.md in the target project. On resumption it checks evidence before closing tasks. In read-only sessions, save the board from chat yourself. Delegation requires explicit authorization and available tools. Otherwise work proceeds sequentially. No background service is included.

## Conversation titles

Use the project name followed by 丨 and either 总控室 for the coordinator or a short action for each workstream, such as AI出海丨筛选海外需求. Naming applies to new and resumed project conversations only. Existing compliant titles, user-chosen titles and scheduled tasks stay unchanged. If the host cannot rename a conversation, the skill suggests a title instead.

[Chinese guide](README.md) · [MIT](LICENSE)
