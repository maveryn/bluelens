"""Explore an offline practice case or inspect an archived verdict."""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evaluation"))

from example_desk import Desk
from review import judge_inputs, replay
from verify import FEATURED, GPT, files


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=sorted(FEATURED))
    parser.add_argument("--data", type=Path, default=Path("data/baselines"))
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--replay", choices=sorted(GPT), help="Recount a published Codex attempt"
    )
    mode.add_argument(
        "--packet",
        type=Path,
        help="Write a new completed practice case for manual review",
    )
    args = parser.parse_args()
    if not args.data.is_dir():
        parser.error(
            "Download the release with python3 scripts/verify.py --save data/baselines first"
        )
    files(args.data)
    case = json.loads((args.data / (args.case + ".json")).read_bytes())
    if args.replay:
        run = case["runs"][args.replay]
        print(
            json.dumps(
                dict(
                    case=args.case,
                    model=args.replay,
                    executed=run["executed"],
                    **replay(case, args.replay),
                    checks=[
                        dict(c, passed=run["votes"][c["id"]]) for c in case["rubric"]
                    ],
                ),
                indent=2,
            )
        )
        return
    desk = Desk(case)
    print(
        json.dumps(
            {
                "practice": True,
                "assignment": desk.assignment,
                "methods": desk.methods,
                "remaining_calls": 60,
            }
        ),
        flush=True,
    )
    for line in sys.stdin:
        try:
            call = json.loads(line)
            if (
                type(call) is not dict
                or call.keys() != {"method", "args"}
                or not isinstance(call["method"], str)
            ):
                raise ValueError
        except ValueError:
            parser.error("Expected one JSON object per line with method and args")
        reply = desk.call(call["method"], call["args"])
        print(json.dumps(reply, ensure_ascii=False), flush=True)
        if desk.done or desk.used >= 60:
            break
    if not desk.done:
        print(json.dumps({"complete": False}))
        return
    votes = desk.machine_votes()
    print(
        json.dumps(
            {"complete": True, "machine_votes": votes, "report_review_required": True}
        )
    )
    if args.packet:
        catalog = json.loads((args.data / "catalog.json").read_bytes())
        with args.packet.open("x", encoding="utf-8") as f:
            json.dump(
                {
                    "practice": True,
                    "case": args.case,
                    "machine_votes": votes,
                    "review": judge_inputs(
                        case["rubric"],
                        catalog["instructions"],
                        desk.assignment,
                        desk.submission,
                        desk.observations,
                    ),
                },
                f,
                indent=2,
            )


if __name__ == "__main__":
    run()
