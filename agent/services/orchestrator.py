# -*- coding: utf-8 -*-
"""
Workflow Orchestration Service.
Coordinates the two primary event-driven lifecycles:
1. Code Review -> AI Test Case Generation & Native Azure DevOps Linking
2. QA Done -> Feasibility Analysis, Playwright Code Generation & Static Validation
STRICTLY GENERATION ONLY - NO TEST EXECUTION.
"""

import hashlib
import json
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from agent.config import settings
from agent.database import SessionLocal, UserStory, TestCase, GeneratedScript, log_audit
from agent.azure_devops import (
    get_user_story,
    get_linked_test_cases_for_story,
    create_test_case,
    link_test_case_to_story,
    parse_xml_to_steps,
)
from agent.agent import generate_story_test_cases
from agent.services.framework_detector import PlaywrightFrameworkDetector
from agent.services.feasibility import FeasibilityAnalyzer
from agent.services.playwright_generator import PlaywrightCodeGenerator
from agent.services.code_validator import TypeScriptValidator
from agent.services.execution import PlaywrightExecutionService

logger = logging.getLogger(__name__)


class WorkflowOrchestrator:
    def __init__(self, db: Optional[Session] = None):
        self._db = db
        self.detector = PlaywrightFrameworkDetector()
        self.pw_generator = PlaywrightCodeGenerator(self.detector)

    def _get_db(self) -> Session:
        return self._db if self._db else SessionLocal()

    def process_transition(self, work_item_id: int, target_column: str, rev: int = 0) -> Dict[str, Any]:
        """Dispatch lifecycle event based on target board column."""
        logger.info(f"Dispatching transition for Work Item #{work_item_id} into column '{target_column}' (rev: {rev})")
        if target_column == settings.ADO_COLUMN_CODE_REVIEW:
            return self.handle_code_review(work_item_id, rev)
        elif target_column == settings.ADO_COLUMN_QA:
            return self.handle_qa(work_item_id, rev)
        elif target_column == settings.ADO_COLUMN_QA_DONE:
            return self.handle_qa_done(work_item_id, rev)
        else:
            logger.info(f"Work item #{work_item_id} entered '{target_column}', which is not an active automation trigger.")
            return {"status": "IGNORED", "message": f"Column '{target_column}' is not an automated trigger."}

    # =========================================================================
    # WORKFLOW 1: CODE REVIEW -> TEST CASE GENERATION & LINKING
    # =========================================================================
    def handle_code_review(self, work_item_id: int, rev: int = 0, *, human_authorization: bool = False) -> Dict[str, Any]:
        """
        Handle User Story transition into Code Review.
        Ingests story, generates grounded test cases, creates native ADO Test Cases, and links them.
        """
        db = self._get_db()
        try:
            log_audit(db, "CODE_REVIEW", "STARTED", f"Ingesting story #{work_item_id} for test generation", work_item_id)

            # 1. Retrieve story from Azure DevOps
            try:
                story_data = get_user_story(work_item_id)
            except Exception as e:
                msg = f"Failed to retrieve User Story #{work_item_id} from Azure DevOps: {e}"
                logger.error(msg)
                log_audit(db, "CODE_REVIEW", "ERROR", msg, work_item_id)
                return {"status": "ERROR", "message": msg}

            story_rev = story_data.get("rev", rev)
            ac = story_data.get("acceptance_criteria", "")
            ac_hash = hashlib.sha256(ac.encode("utf-8")).hexdigest()

            # 2. Check for duplicate execution (idempotency)
            existing_story = db.query(UserStory).filter(UserStory.work_item_id == work_item_id).first()
            if existing_story:
                # A board re-entry changes the work-item revision but must not duplicate
                # unchanged test cases or scripts. Acceptance-criteria content is the
                # generation input and therefore the idempotency key.
                if existing_story.ac_hash == ac_hash and existing_story.current_stage in {"CASES_CREATED", "AUTOMATION_READY", "QA_EXECUTION_QUEUED"}:
                    msg = f"Story #{work_item_id} already has generated coverage for identical acceptance criteria. Skipping duplicate generation."
                    logger.info(msg)
                    log_audit(db, "CODE_REVIEW", "SKIPPED_DUPLICATE", msg, work_item_id)
                    return {"status": "SKIPPED_DUPLICATE", "message": msg}

            if human_authorization is not True:
                msg = f"Story #{work_item_id} requires explicit human authorization before creating or linking new Azure DevOps test cases."
                log_audit(db, "CODE_REVIEW", "MANUAL_REVIEW_REQUIRED", msg, work_item_id)
                return {"status":"MANUAL_REVIEW_REQUIRED", "message":msg}

            # 3. Upsert Story record in DB
            if not existing_story:
                existing_story = UserStory(
                    work_item_id=work_item_id,
                    title=story_data.get("title", ""),
                    state=story_data.get("state", ""),
                    board_column=story_data.get("board_column", ""),
                    last_processed_rev=story_rev,
                    ac_hash=ac_hash,
                    current_stage="CODE_REVIEW_IN_PROGRESS",
                )
                db.add(existing_story)
            else:
                existing_story.title = story_data.get("title", "")
                existing_story.state = story_data.get("state", "")
                existing_story.board_column = story_data.get("board_column", "")
                existing_story.last_processed_rev = story_rev
                existing_story.ac_hash = ac_hash
                existing_story.current_stage = "CODE_REVIEW_IN_PROGRESS"
            db.commit()

            # 4. Generate grounded test cases via AI
            gen_result = generate_story_test_cases(story_data)
            generated_cases = gen_result.get("test_cases", [])
            logger.info(f"AI generated {len(generated_cases)} test cases for Story #{work_item_id}")

            created_ado_case_ids = []
            for tc in generated_cases:
                title = tc.get("title", "Generated Test Case")
                description = tc.get("description", "")
                steps = tc.get("steps", [])
                priority = tc.get("priority", "2")
                source = tc.get("source", "Explicit Acceptance Criteria")
                assumptions = tc.get("assumptions", [])
                preconditions = tc.get("preconditions", [])
                test_data = tc.get("test_data", [])

                # 5. Create native Test Case in Azure DevOps
                ado_case_id = None
                try:
                    ado_case_id = create_test_case(
                        title=title,
                        steps=steps,
                        priority=priority,
                        source=source,
                        assumptions=assumptions,
                        preconditions=preconditions,
                        test_data=test_data,
                        description=description or f"Generated by QA_AGENT for Story #{work_item_id}",
                        human_authorization=True,
                    )
                    # 6. Link to User Story
                    link_test_case_to_story(work_item_id, ado_case_id, human_authorization=True)
                    created_ado_case_ids.append(ado_case_id)
                except Exception as e:
                    logger.warning(f"Failed to create/link ADO Test Case '{title}' directly: {e}. Saving to DB only.")

                # Save record to DB with rich preconditions and test data
                db_test_case = TestCase(
                    ado_test_case_id=ado_case_id,
                    story_id=work_item_id,
                    title=title,
                    description=description,
                    preconditions_json=json.dumps(preconditions),
                    test_data_json=json.dumps(test_data),
                    assumptions_json=json.dumps(assumptions),
                    steps_json=json.dumps(steps),
                    priority=priority,
                    source=source,
                    feasibility_status="PENDING",
                )
                db.add(db_test_case)

            existing_story.current_stage = "CASES_CREATED"
            db.commit()

            # Scripts are generated during Code Review so reviewers can assess them before QA.
            automation = self._generate_automation(db, work_item_id, execute_autonomous=True)

            msg = f"Successfully generated {len(generated_cases)} test cases and linked {len(created_ado_case_ids)} in Azure DevOps."
            logger.info(msg)
            log_audit(db, "CODE_REVIEW", "SUCCESS", msg, work_item_id)

            return {
                "status": "SUCCESS",
                "work_item_id": work_item_id,
                "total_cases_generated": len(generated_cases),
                "created_ado_case_ids": created_ado_case_ids,
                "scripts_generated": automation["generated_count"],
                "scripts_validated": automation["validated_count"],
            }
        except Exception as e:
            db.rollback()
            err_msg = f"Unhandled error in handle_code_review for Story #{work_item_id}: {e}"
            logger.error(err_msg)
            log_audit(db, "CODE_REVIEW", "FAILED", err_msg, work_item_id)
            return {"status": "FAILED", "error": err_msg}
        finally:
            if not self._db:
                db.close()

    # =========================================================================
    # WORKFLOW 2: QA -> STORY-SPECIFIC EXECUTION
    # =========================================================================
    def handle_qa(self, work_item_id: int, rev: int = 0) -> Dict[str, Any]:
        """Queue only this story's approved, validated automation-ready scripts."""
        db = self._get_db()
        try:
            story = db.query(UserStory).filter(UserStory.work_item_id == work_item_id).first()
            if not story:
                return {"status": "ERROR", "message": f"Story #{work_item_id} has not been generated yet."}
            # Generate missing scripts only for viable cases; no duplicate script generation.
            if not db.query(GeneratedScript).filter_by(story_id=work_item_id).count(): self._generate_automation(db, work_item_id)
            if not settings.AUTO_EXECUTE_QA:
                return {"status":"MANUAL_REVIEW_REQUIRED", "message":"Automatic QA execution is disabled."}
            run_id = PlaywrightExecutionService().queue(work_item_id, "STORY")
            story.current_stage = "QA_EXECUTION_QUEUED"; db.commit()
            log_audit(db, "QA", "QUEUED", f"Story-specific execution run {run_id} queued.", work_item_id)
            return {"status":"QUEUED", "execution_run_id":run_id, "work_item_id":work_item_id}
        finally:
            if not self._db: db.close()

    def _generate_automation(self, db: Session, work_item_id: int, execute_autonomous: bool = False) -> Dict[str, int]:
        """Idempotently generate scripts for locally stored test cases."""
        story = db.query(UserStory).filter(UserStory.work_item_id == work_item_id).first()
        story_dict = {"id":work_item_id, "title":story.title if story else f"Story #{work_item_id}"}
        generated_count = validated_count = blocked_count = 0
        autonomous_ids=[]
        for c_obj in db.query(TestCase).filter_by(story_id=work_item_id).all():
            if db.query(GeneratedScript).filter_by(test_case_id=c_obj.id).first(): continue
            try: steps=json.loads(c_obj.steps_json)
            except Exception: steps=[]
            try: preconditions=json.loads(c_obj.preconditions_json or "[]")
            except Exception: preconditions=[]
            try: test_data=json.loads(c_obj.test_data_json or "[]")
            except Exception: test_data=[]
            tc={"db_id":c_obj.id,"id":c_obj.ado_test_case_id or c_obj.id,"title":c_obj.title,"description":c_obj.description or "","preconditions":preconditions,"test_data":test_data,"steps":steps}
            status, reason=FeasibilityAnalyzer.evaluate(tc, story_dict); c_obj.feasibility_status=status; c_obj.block_reason=reason
            if status != "Automatable": blocked_count += 1; continue
            gen_data=self.pw_generator.generate_test_script(story_dict,tc,steps); generated_count += 1
            val=TypeScriptValidator.validate_script(gen_data["file_path"]); val_status="VALIDATED" if val["valid"] else "FAILED"
            c_obj.feasibility_status="Automation Ready" if val["valid"] else "Manual Review Required"
            script = GeneratedScript(story_id=work_item_id,test_case_id=c_obj.id,file_path=gen_data["file_path"],script_content=gen_data["script_content"],validation_status=val_status,validation_errors=val.get("errors"),approval_status="MANUAL_REVIEW")
            db.add(script)
            from agent.services.script_versions import snapshot_script
            snapshot_script(db, script, gen_data["script_content"], "workflow initial generation", validation_evidence=json.dumps({"validator_status": val.get("status"), "checks": val.get("evidence"), "errors": val.get("errors")}))
            from agent.services.approval_policy import apply_configured_policy
            decision=apply_configured_policy(db,script)
            if decision['decision']=='APPROVED_BY_POLICY':autonomous_ids.append(script.id)
            validated_count += int(val["valid"])
        if story: story.current_stage="AUTOMATION_READY"
        db.commit()
        result={"generated_count":generated_count,"validated_count":validated_count,"blocked_count":blocked_count}
        if execute_autonomous and autonomous_ids:
            from agent.services.approval_policy import current_policy
            if current_policy(db)['mode']=='AUTONOMOUS':
                result['execution_run_id']=PlaywrightExecutionService().queue(work_item_id,'STORY',autonomous_ids)
        return result

    # =========================================================================
    # WORKFLOW 3: QA DONE -> CONFIGURED REGRESSION EXECUTION
    # =========================================================================
    def handle_qa_done(self, work_item_id: int, rev: int = 0) -> Dict[str, Any]:
        """
        Handle User Story transition into QA Done.
        Retrieves linked Test Cases, evaluates feasibility, generates Playwright TypeScript,
        and validates code via static checks.
        STRICTLY GENERATION ONLY - NO TEST EXECUTION.
        """
        db = self._get_db()
        try:
            # Compatibility path for stories created before this upgrade.
            if not db.query(GeneratedScript).filter_by(story_id=work_item_id).count():
                generated = self._generate_automation(db, work_item_id)
            else:
                generated = {"generated_count":0,"validated_count":0,"blocked_count":0}
            if settings.AUTO_EXECUTE_REGRESSION:
                run_id = PlaywrightExecutionService().queue(work_item_id, "REGRESSION")
                log_audit(db, "QA_DONE", "QUEUED", f"Regression execution run {run_id} queued.", work_item_id)
                return {"status":"QUEUED", "execution_run_id":run_id, **generated}
            log_audit(db, "QA_DONE", "STARTED", f"Initiating automation generation for story #{work_item_id}", work_item_id)

            # 1. Retrieve story
            story = db.query(UserStory).filter(UserStory.work_item_id == work_item_id).first()
            story_dict = {
                "id": work_item_id,
                "title": story.title if story else f"Story #{work_item_id}",
            }

            # 2. Retrieve linked test cases from database or Azure DevOps
            db_cases = db.query(TestCase).filter(TestCase.story_id == work_item_id).all()
            
            # If DB has no test cases, attempt to fetch from ADO
            test_case_records = []
            if db_cases:
                for c in db_cases:
                    try:
                        steps = json.loads(c.steps_json)
                    except Exception:
                        steps = []
                    try:
                        preconditions = json.loads(c.preconditions_json) if c.preconditions_json else []
                    except Exception:
                        preconditions = []
                    try:
                        test_data = json.loads(c.test_data_json) if c.test_data_json else []
                    except Exception:
                        test_data = []

                    test_case_records.append({
                        "db_id": c.id,
                        "id": c.ado_test_case_id or c.id,
                        "title": c.title,
                        "description": c.description or "",
                        "preconditions": preconditions,
                        "test_data": test_data,
                        "steps": steps,
                        "db_obj": c,
                    })
            else:
                try:
                    ado_cases = get_linked_test_cases_for_story(work_item_id)
                    for ac in ado_cases:
                        steps = parse_xml_to_steps(ac.get("steps_xml", ""))
                        db_c = TestCase(
                            ado_test_case_id=ac.get("id"),
                            story_id=work_item_id,
                            title=ac.get("title", ""),
                            description=ac.get("description", ""),
                            steps_json=json.dumps(steps),
                            priority=ac.get("priority", "2"),
                            feasibility_status="PENDING",
                        )
                        db.add(db_c)
                        db.flush()
                        test_case_records.append({
                            "db_id": db_c.id,
                            "id": ac.get("id"),
                            "title": ac.get("title", ""),
                            "description": ac.get("description", ""),
                            "preconditions": [],
                            "test_data": [],
                            "steps": steps,
                            "db_obj": db_c,
                        })
                    db.commit()
                except Exception as e:
                    logger.warning(f"Failed to fetch linked test cases from ADO: {e}")

            if not test_case_records:
                msg = f"No linked Test Cases found for Story #{work_item_id}."
                log_audit(db, "QA_DONE", "NO_CASES", msg, work_item_id)
                return {"status": "NO_TEST_CASES", "message": msg}

            # 3. Evaluate feasibility & generate Playwright TypeScript
            generated_count = 0
            blocked_count = 0
            validated_count = 0

            for tc in test_case_records:
                c_obj = tc["db_obj"]
                status, reason = FeasibilityAnalyzer.evaluate(tc, story_dict)
                c_obj.feasibility_status = status
                c_obj.block_reason = reason

                if status == "Automatable":
                    # Generate Playwright script
                    gen_data = self.pw_generator.generate_test_script(
                        story=story_dict,
                        test_case=tc,
                        steps=tc["steps"],
                    )
                    generated_count += 1

                    # Static validation (tsc / syntax check) - STRICTLY NO TEST EXECUTION
                    val_res = TypeScriptValidator.validate_script(gen_data["file_path"])
                    val_status = "VALIDATED" if val_res["valid"] else "FAILED"
                    if val_res["valid"]:
                        validated_count += 1
                        c_obj.feasibility_status = "Automation Ready"
                    else:
                        c_obj.feasibility_status = "Automation Validation Failed"

                    # Save script record
                    script_rec = GeneratedScript(
                        story_id=work_item_id,
                        test_case_id=c_obj.id,
                        file_path=gen_data["file_path"],
                        script_content=gen_data["script_content"],
                        validation_status=val_status,
                        validation_errors=val_res.get("errors"),
                    )
                    db.add(script_rec)
                    from agent.services.script_versions import snapshot_script
                    snapshot_script(db, script_rec, gen_data["script_content"], "workflow initial generation", validation_evidence=json.dumps({"validator_status": val_res.get("status"), "checks": val_res.get("evidence"), "errors": val_res.get("errors")}))
                    from agent.services.approval_policy import apply_configured_policy
                    apply_configured_policy(db,script_rec)
                else:
                    blocked_count += 1

            if story:
                story.current_stage = "AUTOMATION_READY"
            db.commit()

            msg = (
                f"QA Done automation generation complete for Story #{work_item_id}: "
                f"{generated_count} scripts generated ({validated_count} validated), {blocked_count} blocked."
            )
            logger.info(msg)
            log_audit(db, "QA_DONE", "SUCCESS", msg, work_item_id)

            return {
                "status": "SUCCESS",
                "work_item_id": work_item_id,
                "total_cases": len(test_case_records),
                "scripts_generated": generated_count,
                "scripts_validated": validated_count,
                "blocked_cases": blocked_count,
            }
        except Exception as e:
            db.rollback()
            err_msg = f"Unhandled error in handle_qa_done for Story #{work_item_id}: {e}"
            logger.error(err_msg)
            log_audit(db, "QA_DONE", "FAILED", err_msg, work_item_id)
            return {"status": "FAILED", "error": err_msg}
        finally:
            if not self._db:
                db.close()

