"""Optional helper for an empty project directory. Python 3.9+."""
import argparse
from pathlib import Path

def initialize(root, goal):
    root = Path(root).resolve(strict=True)
    goal = goal.strip()
    if not goal or len(goal.splitlines()) != 1:
        raise ValueError("Provide a single non-empty goal.")
    if any(p.name not in {".git", ".gitignore", "AGENTS.md"} for p in root.iterdir()):
        raise ValueError("Existing project or board. Inspect and adopt or resume it.")
    template = Path(__file__).resolve().parents[1] / "templates" / "board.md"
    body = template.read_text(encoding="utf-8").replace("- 目标\n", "- 目标　" + goal + "\n", 1)
    body = body.replace("- 下次从哪里开始", "- 下次从哪里开始　核对 T01 的验收条件")
    body = body.replace("## 待用户决定", "| T01 | 确定首个可验证成果 | 总控室 | 看板 | 无 | 待办 | — | 明确验收条件 |\n\n## 待用户决定").replace("---|\n\n| T01", "---|\n| T01")
    folder = root / "project-brain"
    folder.mkdir()
    board = folder / "board.md"
    with board.open("x", encoding="utf-8") as output:
        output.write(body)
    return board

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root")
    parser.add_argument("goal")
    args = parser.parse_args()
    try:
        print(initialize(args.root, args.goal))
    except (OSError, ValueError) as error:
        parser.error(str(error))
