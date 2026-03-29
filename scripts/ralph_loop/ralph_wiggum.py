#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ralph Wiggum Persistence Loop - Gold Tier AI Employee

Keeps Qwen Code working autonomously until tasks are complete.

Pattern:
1. Orchestrator creates state file with task prompt
2. Qwen works on task
3. Qwen tries to exit
4. Stop hook checks: Is task file in /Done?
5. If NO → Block exit, re-inject prompt (loop continues)
6. Repeat until complete or max iterations

Usage:
    python ralph_wiggum.py "Task description" --vault ./AI_Employee_Vault
    python ralph_wiggum.py "Process all files" --max-iterations 10
"""

import os
import sys
import subprocess
import json
import logging
import argparse
import time
from pathlib import Path
from datetime import datetime
from typing import Optional, List


class RalphWiggumLoop:
    """Ralph Wiggum Persistence Loop Manager."""
    
    def __init__(self, vault_path: str, max_iterations: int = 10, completion_signal: str = '<DONE>'):
        self.vault_path = Path(vault_path).resolve()
        self.max_iterations = max_iterations
        self.completion_signal = completion_signal
        
        # Folders
        self.done_folder = self.vault_path / 'Done'
        self.plans_folder = self.vault_path / 'Plans'
        self.state_folder = self.vault_path / '.ralph_state'
        
        self.state_folder.mkdir(parents=True, exist_ok=True)
        
        # Logging
        self.logger = logging.getLogger('RalphWiggumLoop')
        self.logger.setLevel(logging.INFO)
        
        if not self.logger.handlers:
            console_handler = logging.StreamHandler()
            console_formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
            console_handler.setFormatter(console_formatter)
            self.logger.addHandler(console_handler)
            
            # File handler
            log_file = self.state_folder / f'{datetime.now().strftime("%Y%m%d")}.log'
            try:
                file_handler = logging.FileHandler(log_file)
                file_formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
                file_handler.setFormatter(file_formatter)
                self.logger.addHandler(file_handler)
            except Exception as e:
                self.logger.warning(f'Could not create log file: {e}')
        
        # State
        self.iteration = 0
        self.start_time = None
        self.task_file = None
    
    def create_state_file(self, prompt: str) -> Path:
        """Create state file for tracking task progress."""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filepath = self.state_folder / f'task_{timestamp}.md'
        
        content = f'''---
task_id: RALPH-{timestamp}
created: {datetime.now().isoformat()}
status: in_progress
iteration: 0
max_iterations: {self.max_iterations}
---

# Ralph Wiggum Task

## Prompt
{prompt}

## Iteration Log
'''
        
        filepath.write_text(content, encoding='utf-8')
        self.task_file = filepath
        
        self.logger.info(f'Created state file: {filepath.name}')
        return filepath
    
    def update_state(self, iteration: int, output: str):
        """Update state file with iteration output."""
        if not self.task_file or not self.task_file.exists():
            return
        
        content = self.task_file.read_text(encoding='utf-8')
        
        # Add iteration log entry
        log_entry = f'''
### Iteration {iteration} - {datetime.now().isoformat()}
```
{output[:500]}...  # Truncated for brevity
```
'''
        
        content += log_entry
        
        # Update iteration count in frontmatter
        content = content.replace('iteration: 0', f'iteration: {iteration}')
        
        self.task_file.write_text(content, encoding='utf-8')
    
    def check_completion(self, qwen_output: str) -> bool:
        """
        Check if task is complete.
        
        Completion criteria:
        1. Task file moved to /Done folder
        2. Completion signal in output
        3. All items in Needs_Action processed
        """
        # Check for completion signal in output
        if self.completion_signal in qwen_output:
            self.logger.info('Completion signal detected in output')
            return True
        
        # Check if all Needs_Action items processed
        needs_action = self.vault_path / 'Needs_Action'
        if needs_action.exists():
            pending_items = [f for f in needs_action.iterdir() 
                           if f.is_file() and not f.name.startswith('.')]
            
            if len(pending_items) == 0:
                self.logger.info('All Needs_Action items processed')
                return True
        
        # Check for task completion markers
        completion_markers = [
            '<COMPLETE>',
            '<TASK_COMPLETE>',
            '✅ Complete',
            'Task completed',
            'All tasks finished'
        ]
        
        for marker in completion_markers:
            if marker.lower() in qwen_output.lower():
                self.logger.info(f'Completion marker detected: {marker}')
                return True
        
        return False
    
    def should_allow_exit(self, qwen_output: str) -> bool:
        """
        Decide whether to allow Qwen to exit.
        
        Returns:
            bool: True to allow exit, False to continue loop
        """
        self.iteration += 1
        
        # Check completion
        if self.check_completion(qwen_output):
            self.logger.info(f'✅ Task complete after {self.iteration} iteration(s)')
            self._update_state_complete()
            return True
        
        # Check max iterations
        if self.iteration >= self.max_iterations:
            self.logger.warning(f'⚠️ Max iterations ({self.max_iterations}) reached')
            self._update_state_max_iterations()
            return True
        
        # Continue loop
        self.logger.info(f'🔄 Task not complete. Iteration {self.iteration}/{self.max_iterations}')
        self.logger.info('Re-injecting prompt...')
        self.update_state(self.iteration, qwen_output)
        
        return False
    
    def _update_state_complete(self):
        """Mark state file as complete."""
        if self.task_file and self.task_file.exists():
            content = self.task_file.read_text(encoding='utf-8')
            content = content.replace('status: in_progress', 'status: completed')
            content += f'\n\n## Completed\n- Finished at: {datetime.now().isoformat()}\n- Total iterations: {self.iteration}\n'
            self.task_file.write_text(content, encoding='utf-8')
    
    def _update_state_max_iterations(self):
        """Mark state file as max iterations reached."""
        if self.task_file and self.task_file.exists():
            content = self.task_file.read_text(encoding='utf-8')
            content = content.replace('status: in_progress', 'status: max_iterations_reached')
            content += f'\n\n## Stopped\n- Max iterations reached at: {datetime.now().isoformat()}\n- Total iterations: {self.iteration}\n'
            self.task_file.write_text(content, encoding='utf-8')
    
    def run(self, prompt: str) -> str:
        """
        Run Ralph Wiggum loop with given prompt.
        
        Args:
            prompt: Task prompt for Qwen Code
            
        Returns:
            str: Final output
        """
        self.start_time = datetime.now()
        self.logger.info('=' * 60)
        self.logger.info('Ralph Wiggum Persistence Loop - Starting')
        self.logger.info('=' * 60)
        self.logger.info(f'Prompt: {prompt[:100]}...')
        self.logger.info(f'Max iterations: {self.max_iterations}')
        self.logger.info(f'Completion signal: {self.completion_signal}')
        self.logger.info('')
        
        # Create state file
        self.create_state_file(prompt)
        
        final_output = ''
        
        while self.iteration < self.max_iterations:
            self.logger.info(f'\n--- Iteration {self.iteration + 1}/{self.max_iterations} ---\n')
            
            # Build Qwen Code command
            # Note: This is a simplified version - actual implementation would
            # need to capture Qwen's output and check for exit attempts
            
            qwen_cmd = f'qwen -p "{prompt}"'
            
            try:
                # Run Qwen Code
                process = subprocess.Popen(
                    qwen_cmd,
                    shell=True,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                    cwd=str(self.vault_path)
                )
                
                # Wait for output (with timeout)
                try:
                    stdout, stderr = process.communicate(timeout=300)
                    final_output = stdout
                    
                    # Log output
                    if stdout:
                        self.logger.info(f'Output: {stdout[:200]}...')
                    if stderr:
                        self.logger.warning(f'Warnings: {stderr[:200]}...')
                    
                    # Check if should continue
                    if self.should_allow_exit(stdout):
                        break
                    
                    # Update prompt for next iteration
                    prompt = f'Continue previous task. Previous output:\n{stdout[-1000:]}\n\nComplete the remaining work.'
                    
                except subprocess.TimeoutExpired:
                    process.kill()
                    self.logger.warning('Qwen iteration timed out after 5 minutes')
                    final_output = 'Timeout - task not completed'
                    break
                    
            except Exception as e:
                self.logger.error(f'Error running Qwen: {e}')
                final_output = f'Error: {e}'
                break
        
        # Final status
        elapsed = datetime.now() - self.start_time
        self.logger.info('')
        self.logger.info('=' * 60)
        self.logger.info('Ralph Wiggum Loop - Finished')
        self.logger.info('=' * 60)
        self.logger.info(f'Total iterations: {self.iteration}')
        self.logger.info(f'Total time: {elapsed}')
        self.logger.info(f'State file: {self.task_file}')
        
        return final_output


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description='Ralph Wiggum Persistence Loop - Gold Tier AI Employee')
    parser.add_argument('prompt', type=str, help='Task prompt for Qwen Code')
    parser.add_argument('--vault', type=str, default='./AI_Employee_Vault',
                       help='Path to Obsidian vault')
    parser.add_argument('--max-iterations', type=int, default=10,
                       help='Maximum iterations before stopping')
    parser.add_argument('--completion-signal', type=str, default='<DONE>',
                       help='Completion signal to look for')
    
    args = parser.parse_args()
    
    vault_path = Path(args.vault)
    if not vault_path.exists():
        print(f"Error: Vault not found: {vault_path}")
        sys.exit(1)
    
    loop = RalphWiggumLoop(
        str(vault_path),
        max_iterations=args.max_iterations,
        completion_signal=args.completion_signal
    )
    
    result = loop.run(args.prompt)
    
    print(f"\n{'='*60}")
    print(f"Ralph Wiggum Loop Complete")
    print(f"{'='*60}")
    print(f"Iterations: {loop.iteration}")
    print(f"State file: {loop.task_file}")
    print(f"Final output: {result[:200] if result else 'None'}...")


if __name__ == '__main__':
    main()
