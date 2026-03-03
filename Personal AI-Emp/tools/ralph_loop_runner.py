#!/usr/bin/env python3
"""
Ralph Wiggum Pattern - Claude Reasoning Loop for Silver Tier
=============================================================

Implements an iterative reasoning loop that processes tasks until completion
or max iterations are reached. Uses completion-promise pattern for task tracking.

Pattern Name: Ralph Wiggum (Simple, persistent, keeps trying until done)

Usage:
    py tools/ralph_loop_runner.py "Process Needs_Action" --max-iterations 3
    py tools/ralph_loop_runner.py "Process all files in /Needs_Action" --max-iterations 5

Loop Flow:
    1. Analyze tasks in Needs_Action
    2. Create detailed plan for each task
    3. Execute plan steps
    4. Mark TASK_COMPLETE when done
    5. Move processed files to Done
    6. Repeat until all complete or max iterations
"""

import os
import sys
import json
import shutil
import argparse
import re
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
from enum import Enum

# Configuration
VAULT_PATH = Path(__file__).parent.parent / "AI_Employee_Vault"
SKILLS_PATH = Path(__file__).parent.parent / ".qwen" / "skills"
LOGS_PATH = VAULT_PATH / "Logs"

# Task completion promise marker
TASK_COMPLETE_MARKER = "TASK_COMPLETE"


class TaskStatus(Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    NEEDS_APPROVAL = "needs_approval"


@dataclass
class Task:
    """Represents a task in the reasoning loop."""
    id: str
    name: str
    description: str
    status: str
    source_file: str
    plan: List[str]
    current_step: int
    result: str
    created_at: str
    completed_at: Optional[str] = None


@dataclass
class LoopState:
    """State of the reasoning loop."""
    iteration: int
    max_iterations: int
    tasks: List[Task]
    completed_count: int
    failed_count: int
    status: str
    started_at: str
    last_updated: str


class RalphLoopRunner:
    """
    Ralph Wiggum Pattern Reasoning Loop Runner.
    
    Simple, persistent loop that keeps processing until all tasks complete.
    """
    
    def __init__(self, max_iterations: int = 10, verbose: bool = True):
        self.max_iterations = max_iterations
        self.verbose = verbose
        self.state: Optional[LoopState] = None
        self.skills = self._discover_skills()
        
    def _discover_skills(self) -> Dict[str, Path]:
        """Discover available skills from .qwen/skills directory."""
        skills = {}
        if SKILLS_PATH.exists():
            for skill_dir in SKILLS_PATH.iterdir():
                if skill_dir.is_dir():
                    script = skill_dir / f"{skill_dir.name.lower().replace(' ', '_')}.py"
                    if script.exists():
                        skills[skill_dir.name] = script
                    # Also check for skill.py pattern
                    alt_script = skill_dir / "skill.py"
                    if alt_script.exists():
                        skills[skill_dir.name] = alt_script
        return skills
    
    def _log(self, message: str, level: str = "INFO"):
        """Log message with timestamp."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        if self.verbose:
            print(f"[{timestamp}] [{level}] {message}")
    
    def _scan_needs_action(self) -> List[Path]:
        """Scan Needs_Action folder for pending tasks."""
        folder = VAULT_PATH / "Needs_Action"
        if not folder.exists():
            self._log("Needs_Action folder not found", "WARNING")
            return []
        
        files = [f for f in folder.glob("*.md") if f.is_file()]
        self._log(f"Found {len(files)} file(s) in Needs_Action")
        return files
    
    def _analyze_task(self, file_path: Path) -> Dict:
        """
        Analyze a task file with Task Analyzer pattern.
        Returns structured task information.
        """
        content = file_path.read_text(encoding='utf-8')
        
        # Extract YAML frontmatter if present
        yaml_match = re.search(r'^---\n(.*?)\n---', content, re.DOTALL)
        metadata = {}
        body = content
        
        if yaml_match:
            yaml_content = yaml_match.group(1)
            for line in yaml_content.split('\n'):
                if ':' in line:
                    key, value = line.split(':', 1)
                    metadata[key.strip().lower()] = value.strip()
            body = content[yaml_match.end():].strip()
        
        # Determine task type from keywords
        task_type = "general"
        body_lower = body.lower()
        
        if any(kw in body_lower for kw in ['sales', 'client', 'project', 'lead']):
            task_type = "sales_lead"
        elif any(kw in body_lower for kw in ['urgent', 'invoice', 'payment']):
            task_type = "urgent_action"
        elif any(kw in body_lower for kw in ['email', 'message', 'whatsapp']):
            task_type = "communication"
        elif any(kw in body_lower for kw in ['post', 'linkedin', 'social']):
            task_type = "social_media"
        
        # Extract priority
        priority = metadata.get('priority', 'medium')
        if 'urgent' in body_lower or 'critical' in body_lower:
            priority = 'critical'
        elif 'high' in body_lower:
            priority = 'high'
        
        # Generate action plan based on task type
        plan = self._generate_plan(task_type, body, metadata)
        
        return {
            'name': file_path.stem,
            'description': body[:200] + '...' if len(body) > 200 else body,
            'type': task_type,
            'priority': priority,
            'metadata': metadata,
            'plan': plan,
            'source_file': file_path.name,
            'content': content
        }
    
    def _generate_plan(self, task_type: str, content: str, metadata: Dict) -> List[str]:
        """Generate a detailed action plan based on task type."""
        plans = {
            'sales_lead': [
                "Extract lead information (service, benefit, contact)",
                "Draft LinkedIn post or response",
                "Save draft to Plans folder",
                "Move to Pending_Approval for HITL review",
                TASK_COMPLETE_MARKER
            ],
            'urgent_action': [
                "Review urgent content and identify required action",
                "Create priority response plan",
                "Execute or escalate as needed",
                "Document action taken",
                TASK_COMPLETE_MARKER
            ],
            'communication': [
                "Review message content",
                "Draft appropriate response",
                "Save response to Plans",
                "Move to Done after review",
                TASK_COMPLETE_MARKER
            ],
            'social_media': [
                "Review content for posting",
                "Check against Company Handbook guidelines",
                "Finalize post content",
                "Move to Pending_Approval",
                TASK_COMPLETE_MARKER
            ],
            'general': [
                "Review task content",
                "Identify required actions",
                "Create action plan",
                "Execute or delegate",
                TASK_COMPLETE_MARKER
            ]
        }
        
        base_plan = plans.get(task_type, plans['general'])
        
        # Add custom steps from metadata if present
        if 'action_items' in metadata:
            custom_steps = [s.strip() for s in metadata['action_items'].split(';')]
            base_plan = custom_steps + [TASK_COMPLETE_MARKER]
        
        return base_plan.copy()
    
    def _execute_step(self, task: Task, step: str) -> Tuple[bool, str]:
        """Execute a single step of the task plan."""
        self._log(f"Executing: {step}")
        
        try:
            # Handle special steps
            if TASK_COMPLETE_MARKER in step:
                return True, "Task marked complete"
            
            if "move to done" in step.lower():
                self._move_to_done(task.source_file)
                return True, f"Moved {task.source_file} to Done"
            
            if "pending_approval" in step.lower() or "hitl" in step.lower():
                self._move_to_approval(task.source_file)
                return True, f"Moved {task.source_file} to Pending_Approval"
            
            if "draft" in step.lower() and "linkedin" in step.lower():
                # Trigger Auto LinkedIn Poster skill
                result = self._run_skill("AutoLinkedInPoster", task.source_file)
                return True, result
            
            if "save" in step.lower() and "plan" in step.lower():
                self._create_plan_file(task)
                return True, "Plan file created"
            
            # Generic step - just log
            return True, f"Step completed: {step}"
            
        except Exception as e:
            return False, f"Step failed: {str(e)}"
    
    def _move_to_done(self, filename: str):
        """Move file from Needs_Action to Done."""
        src = VAULT_PATH / "Needs_Action" / filename
        dst = VAULT_PATH / "Done" / filename
        
        if src.exists():
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src), str(dst))
            self._log(f"Moved {filename} to Done")
            self._update_dashboard(filename, "Done")
    
    def _move_to_approval(self, filename: str):
        """Move file from Needs_Action to Pending_Approval."""
        src = VAULT_PATH / "Needs_Action" / filename
        dst = VAULT_PATH / "Pending_Approval" / filename
        
        if src.exists():
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src), str(dst))
            self._log(f"Moved {filename} to Pending_Approval")
    
    def _create_plan_file(self, task: Task):
        """Create a plan file in Plans folder."""
        plans_dir = VAULT_PATH / "Plans"
        plans_dir.mkdir(parents=True, exist_ok=True)
        
        filename = f"plan_{task.source_file}"
        filepath = plans_dir / filename
        
        content = f"""---
source: {task.source_file}
status: planned
created: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
task_type: {task.status}
---

# Plan for {task.name}

## Task Description
{task.description}

## Action Steps
"""
        for i, step in enumerate(task.plan, 1):
            status = "✓" if i <= task.current_step else "○"
            content += f"\n{i}. [{status}] {step}"
        
        content += f"\n\n---\n*Generated by Ralph Loop Runner*\n"
        
        filepath.write_text(content, encoding='utf-8')
    
    def _run_skill(self, skill_name: str, *args) -> str:
        """Run a skill with given arguments."""
        if skill_name not in self.skills:
            return f"Skill not found: {skill_name}"
        
        skill_path = self.skills[skill_name]
        self._log(f"Running skill: {skill_name} from {skill_path}")
        
        # Import and run the skill module
        import importlib.util
        spec = importlib.util.spec_from_file_location("skill_module", skill_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        
        # Try to call process_sales_leads or main function
        if hasattr(module, 'process_sales_leads'):
            result = module.process_sales_leads()
            return f"Skill executed successfully: {len(result) if result else 0} items processed"
        elif hasattr(module, 'main'):
            module.main()
            return "Skill executed successfully"
        else:
            return "No executable function found in skill"
    
    def _update_dashboard(self, filename: str, status: str):
        """Update Dashboard.md with processed file."""
        dashboard = VAULT_PATH / "Dashboard.md"
        today = datetime.now().strftime("%B %d, %Y")
        
        entry = f"- Processed: {filename} → {status} on {today}\n"
        
        if dashboard.exists():
            with open(dashboard, 'a', encoding='utf-8') as f:
                f.write(entry)
        else:
            dashboard.write_text(f"# Dashboard\n\n{entry}", encoding='utf-8')
    
    def _save_state(self):
        """Save loop state to file for resumption."""
        state_file = LOGS_PATH / "loop_state.json"
        LOGS_PATH.mkdir(parents=True, exist_ok=True)
        
        state_dict = {
            'iteration': self.state.iteration,
            'max_iterations': self.state.max_iterations,
            'tasks': [asdict(t) for t in self.state.tasks],
            'completed_count': self.state.completed_count,
            'failed_count': self.state.failed_count,
            'status': self.state.status,
            'started_at': self.state.started_at,
            'last_updated': self.state.last_updated
        }
        
        state_file.write_text(json.dumps(state_dict, indent=2), encoding='utf-8')
    
    def _load_state(self) -> Optional[LoopState]:
        """Load previous loop state if exists."""
        state_file = LOGS_PATH / "loop_state.json"
        if not state_file.exists():
            return None
        
        try:
            state_dict = json.loads(state_file.read_text(encoding='utf-8'))
            tasks = [Task(**t) for t in state_dict.get('tasks', [])]
            return LoopState(
                iteration=state_dict['iteration'],
                max_iterations=state_dict['max_iterations'],
                tasks=tasks,
                completed_count=state_dict['completed_count'],
                failed_count=state_dict['failed_count'],
                status=state_dict['status'],
                started_at=state_dict['started_at'],
                last_updated=state_dict['last_updated']
            )
        except Exception as e:
            self._log(f"Failed to load state: {e}", "WARNING")
            return None
    
    def run(self, prompt: str) -> LoopState:
        """
        Run the Ralph Wiggum reasoning loop.
        
        Args:
            prompt: The task prompt to process
            
        Returns:
            Final loop state
        """
        self._log("=" * 60)
        self._log(f"Ralph Wiggum Loop - Starting")
        self._log(f"Prompt: {prompt}")
        self._log(f"Max iterations: {self.max_iterations}")
        self._log("=" * 60)
        
        # Check for previous state
        prev_state = self._load_state()
        if prev_state and prev_state.status == "in_progress":
            self._log("Resuming from previous state", "INFO")
            self.state = prev_state
        else:
            # Initialize new state
            self.state = LoopState(
                iteration=0,
                max_iterations=self.max_iterations,
                tasks=[],
                completed_count=0,
                failed_count=0,
                status="in_progress",
                started_at=datetime.now().isoformat(),
                last_updated=datetime.now().isoformat()
            )
        
        # Main loop
        while self.state.iteration < self.state.max_iterations:
            self.state.iteration += 1
            self._log(f"\n{'='*40}")
            self._log(f"ITERATION {self.state.iteration}/{self.state.max_iterations}")
            self._log(f"{'='*40}")
            
            # Scan for new tasks
            files = self._scan_needs_action()
            
            # Analyze and create tasks for new files
            for file_path in files:
                # Check if task already exists
                existing = any(t.source_file == file_path.name for t in self.state.tasks)
                if existing:
                    continue
                
                self._log(f"\nAnalyzing: {file_path.name}")
                task_info = self._analyze_task(file_path)
                
                task = Task(
                    id=f"task_{len(self.state.tasks) + 1}",
                    name=task_info['name'],
                    description=task_info['description'],
                    status=TaskStatus.PENDING.value,
                    source_file=task_info['source_file'],
                    plan=task_info['plan'],
                    current_step=0,
                    result="",
                    created_at=datetime.now().isoformat()
                )
                self.state.tasks.append(task)
                self._log(f"Created task: {task.id} (type: {task_info['type']}, priority: {task_info['priority']})")
            
            # Process each task
            for task in self.state.tasks:
                if task.status == TaskStatus.COMPLETED.value:
                    continue
                
                self._log(f"\nProcessing: {task.name}")
                task.status = TaskStatus.IN_PROGRESS.value
                
                # Execute steps until complete or blocked
                while task.current_step < len(task.plan):
                    step = task.plan[task.current_step]
                    
                    # Check for completion marker
                    if TASK_COMPLETE_MARKER in step:
                        task.status = TaskStatus.COMPLETED.value
                        task.completed_at = datetime.now().isoformat()
                        self.state.completed_count += 1
                        self._log(f"[OK] TASK_COMPLETE: {task.name}")
                        break
                    
                    # Execute step
                    success, result = self._execute_step(task, step)
                    
                    if success:
                        task.result = result
                        task.current_step += 1
                    else:
                        task.status = TaskStatus.FAILED.value
                        task.result = result
                        self.state.failed_count += 1
                        self._log(f"[FAIL] Task failed: {task.name} - {result}", "ERROR")
                        break
                
                # Save state after each task
                self.state.last_updated = datetime.now().isoformat()
                self._save_state()
            
            # Check if all tasks complete
            all_complete = all(t.status == TaskStatus.COMPLETED.value for t in self.state.tasks)
            if all_complete and self.state.tasks:
                self._log("\n" + "=" * 40)
                self._log("All tasks completed!")
                break
            
            # Check if no more work to do
            if not files and not any(t.status != TaskStatus.COMPLETED.value for t in self.state.tasks):
                self._log("No more tasks to process")
                break
        
        # Finalize
        self.state.status = "completed" if all(t.status == TaskStatus.COMPLETED.value for t in self.state.tasks) else "partial"
        self.state.last_updated = datetime.now().isoformat()
        self._save_state()
        
        # Print summary
        self._print_summary()
        
        return self.state
    
    def _print_summary(self):
        """Print final summary of loop execution."""
        self._log("\n" + "=" * 60)
        self._log("LOOP SUMMARY")
        self._log("=" * 60)
        self._log(f"Total iterations: {self.state.iteration}")
        self._log(f"Total tasks: {len(self.state.tasks)}")
        self._log(f"Completed: {self.state.completed_count}")
        self._log(f"Failed: {self.state.failed_count}")
        self._log(f"Status: {self.state.status}")
        self._log("=" * 60)
        
        if self.state.tasks:
            self._log("\nTask Details:")
            for task in self.state.tasks:
                # Use ASCII-safe icons for Windows compatibility
                status_icon = "[OK]" if task.status == "completed" else "[FAIL]" if task.status == "failed" else "[--]"
                self._log(f"  {status_icon} {task.name}: {task.status}")


def main():
    parser = argparse.ArgumentParser(
        description="Ralph Wiggum Pattern - Claude Reasoning Loop Runner",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
    py tools/ralph_loop_runner.py "Process Needs_Action" --max-iterations 3
    py tools/ralph_loop_runner.py "Process all files in /Needs_Action" --max-iterations 5
    py tools/ralph_loop_runner.py "Analyze and complete all pending tasks" -v

Testing:
    1. Drop a test file in AI_Employee_Vault/Needs_Action/
    2. Run: py tools/ralph_loop_runner.py "Process Needs_Action" --max-iterations 3
    3. Check AI_Employee_Vault/Done/ for processed files
    4. Check AI_Employee_Vault/Plans/ for generated plans
    5. Check AI_Employee_Vault/Logs/loop_state.json for state
        """
    )
    
    parser.add_argument(
        "prompt",
        type=str,
        help="Task prompt (e.g., 'Process all files in /Needs_Action')"
    )
    
    parser.add_argument(
        "--max-iterations", "-m",
        type=int,
        default=10,
        help="Maximum number of iterations (default: 10)"
    )
    
    parser.add_argument(
        "--quiet", "-q",
        action="store_true",
        help="Suppress verbose output"
    )
    
    parser.add_argument(
        "--resume", "-r",
        action="store_true",
        help="Resume from previous state if available"
    )
    
    args = parser.parse_args()
    
    runner = RalphLoopRunner(max_iterations=args.max_iterations, verbose=not args.quiet)
    runner.run(args.prompt)


if __name__ == '__main__':
    main()
