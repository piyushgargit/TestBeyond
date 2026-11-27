"""Generate missing, context-supported scripts without touching Azure DevOps test cases."""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from agent.database import SessionLocal, GeneratedScript, TestCase, UserStory
from agent.services.playwright_generator import PlaywrightCodeGenerator
from agent.services.code_validator import TypeScriptValidator
from agent.services.script_versions import snapshot_script, replace_current_script
from agent.services.approval_policy import apply_configured_policy, current_policy
from agent.services.execution import PlaywrightExecutionService


def main(story_id: int, replace_ado_case_ids: set[int] | None = None, manual_review_only: bool = False) -> None:
    db = SessionLocal()
    try:
        generator = PlaywrightCodeGenerator()
        story = db.get(UserStory, story_id)
        if not story:
            raise ValueError(f"Story {story_id} is not tracked locally.")
        created = 0
        autonomous_ids = []
        cases = db.query(TestCase).filter_by(story_id=story_id).all()
        print(f"cases={len(cases)}")
        for case in cases:
            existing = db.query(GeneratedScript).filter_by(story_id=story_id, test_case_id=case.id).first()
            has_script = existing is not None
            print(f"case={case.id} ado={case.ado_test_case_id} has_script={has_script}")
            should_replace = bool(replace_ado_case_ids and case.ado_test_case_id in replace_ado_case_ids)
            if has_script and not should_replace:
                continue
            generated = generator.generate_test_script(
                {"id": story_id, "title": story.title},
                {"id": case.ado_test_case_id or case.id, "title": case.title},
                [],
            )
            validation = TypeScriptValidator.validate_script(generated["file_path"])
            evidence = json.dumps({"validator_status": validation.get("status"),
                                   "checks": validation.get("evidence"), "errors": validation.get("errors")})
            if existing:
                script, _, _ = replace_current_script(db, existing.id, generated["script_content"], generated["file_path"],
                                       "VALIDATED" if validation["valid"] else "FAILED",
                                       evidence, "context regeneration")
                print(f"replaced_script={existing.id}")
            else:
                script = GeneratedScript(
                    story_id=story_id, test_case_id=case.id,
                    file_path=generated["file_path"], script_content=generated["script_content"],
                    validation_status="VALIDATED" if validation["valid"] else "FAILED",
                    validation_errors=validation.get("errors"), approval_status="MANUAL_REVIEW",
                )
                db.add(script)
                snapshot_script(db, script, generated["script_content"], "initial generation", validation_evidence=evidence)
                created += 1
            if manual_review_only:
                script.approval_status = 'MANUAL_REVIEW'
            elif apply_configured_policy(db,script)['decision']=='APPROVED_BY_POLICY':
                autonomous_ids.append(script.id)
        db.commit()
        print(f"created={created}")
        if autonomous_ids and current_policy(db)['mode']=='AUTONOMOUS':
            print(f"autonomous_execution_run={PlaywrightExecutionService().queue(story_id,'STORY',autonomous_ids)}")
    finally:
        db.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("story_id", type=int)
    parser.add_argument("--replace-ado-case", type=int, action="append", default=[])
    parser.add_argument("--manual-review-only", action="store_true", help="Never apply an automatic approval policy or queue execution.")
    args = parser.parse_args()
    main(args.story_id, set(args.replace_ado_case), args.manual_review_only)
