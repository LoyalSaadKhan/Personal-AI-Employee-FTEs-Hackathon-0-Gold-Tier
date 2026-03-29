#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gold Tier Orchestrator - AI Employee

Master orchestrator for Gold Tier AI Employee with:
- Multi-agent coordination
- Error recovery with retry logic
- Comprehensive audit logging
- Multiple watcher management
- MCP server integration

Usage:
    python orchestrator_gold.py /path/to/vault [check_interval_seconds]
"""

import os
import sys
import subprocess
import json
import logging
import time
import signal
from pathlib import Path
from datetime import datetime
from typing import Optional, List, Dict
from concurrent.futures import ThreadPoolExecutor
from functools import wraps

# Import local modules
sys.path.insert(0, str(Path(__file__).parent.parent / 'utils'))

try:
    from audit_logger import AuditLogger
    from retry_handler import with_retry
except ImportError:
    # Define minimal versions if not available
    class AuditLogger:
        def __init__(self, vault_path):
            self.vault_path = Path(vault_path) / 'Logs'
            self.vault_path.mkdir(parents=True, exist_ok=True)

        def log_action(self, data):
            print(f"ACTION: {data}")

    def with_retry(max_attempts=3, base_delay=1):
        def decorator(func):
            @wraps(func)
            def wrapper(*args, **kwargs):
                return func(*args, **kwargs)
            return wrapper
        return decorator


class GoldTierOrchestrator:
    """Gold Tier Orchestrator with multi-agent support."""
    
    def __init__(self, vault_path: str, check_interval: int = 60):
        self.vault_path = Path(vault_path).resolve()
        self.check_interval = check_interval
        
        # Folders
        self.needs_action = self.vault_path / 'Needs_Action'
        self.in_progress = self.vault_path / 'In_Progress'
        self.pending_approval = self.vault_path / 'Pending_Approval'
        self.approved = self.vault_path / 'Approved'
        self.done = self.vault_path / 'Done'
        self.logs = self.vault_path / 'Logs'
        self.dashboard = self.vault_path / 'Dashboard.md'
        
        for folder in [self.needs_action, self.in_progress, self.pending_approval,
                       self.approved, self.done, self.logs]:
            folder.mkdir(parents=True, exist_ok=True)
        
        # Agents
        self.agents = {
            'email_agent': {'status': 'idle', 'last_active': None},
            'social_agent': {'status': 'idle', 'last_active': None},
            'accounting_agent': {'status': 'idle', 'last_active': None},
            'support_agent': {'status': 'idle', 'last_active': None}
        }
        
        # Audit logger
        self.audit_logger = AuditLogger(str(self.vault_path))
        
        # Logging
        self.logger = logging.getLogger('GoldTierOrchestrator')
        self.logger.setLevel(logging.INFO)
        
        if not self.logger.handlers:
            console_handler = logging.StreamHandler()
            console_formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
            console_handler.setFormatter(console_formatter)
            self.logger.addHandler(console_handler)
            
            # File handler
            log_file = self.logs / f'orchestrator_{datetime.now().strftime("%Y%m%d")}.log'
            try:
                file_handler = logging.FileHandler(log_file)
                file_formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
                file_handler.setFormatter(file_formatter)
                self.logger.addHandler(file_handler)
            except Exception as e:
                self.logger.warning(f'Could not create log file: {e}')
        
        # Running processes
        self.watchers = {}
        self.running = False
        
        # Signal handlers
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
    
    def _signal_handler(self, signum, frame):
        """Handle shutdown signals."""
        self.logger.info('Shutdown signal received')
        self.running = False
    
    def count_files(self, folder: Path) -> int:
        """Count files in folder."""
        if not folder.exists():
            return 0
        return len([f for f in folder.iterdir() if f.is_file() and not f.name.startswith('.')])
    
    def update_dashboard(self):
        """Update Dashboard.md with current status."""
        if not self.dashboard.exists():
            self.logger.warning('Dashboard.md not found')
            return
        
        try:
            content = self.dashboard.read_text(encoding='utf-8')
            
            # Count items
            pending_count = self.count_files(self.needs_action)
            approval_count = self.count_files(self.pending_approval)
            approved_count = self.count_files(self.approved)
            done_count = self.count_files(self.done)
            
            # Update timestamp
            now = datetime.now()
            content = content.replace(
                'last_updated: 2026-03-20T00:00:00Z',
                f'last_updated: {now.isoformat()}Z'
            )
            
            # Update status table
            replacements = [
                ('| Pending Actions | 0 |', f'| Pending Actions | {pending_count} |'),
                ('| Awaiting Approval | 0 |', f'| Awaiting Approval | {approval_count} |'),
                ('| Approved | 0 |', f'| Approved | {approved_count} |'),
                ('| Completed Today | 0 |', f'| Completed Today | {done_count} |')
            ]
            
            for old, new in replacements:
                if old in content:
                    content = content.replace(old, new)
            
            # Update agent status
            for agent, info in self.agents.items():
                status_emoji = '🟢' if info['status'] == 'idle' else '🟡'
                agent_status = f'**{agent}:** {status_emoji} {info["status"]}'
                if agent in content:
                    content = content.replace(
                        f'**{agent}:**',
                        agent_status.split(':')[0] + ':'
                    )
            
            self.dashboard.write_text(content, encoding='utf-8')
            self.logger.debug('Dashboard updated')
            
        except Exception as e:
            self.logger.error(f'Error updating dashboard: {e}')
            self.audit_logger.log_error(e, {'action': 'update_dashboard'})
    
    def get_pending_items(self, folder: str = None) -> List[Path]:
        """Get pending items from Needs_Action or specific subfolder."""
        base_folder = self.needs_action / folder if folder else self.needs_action
        
        if not base_folder.exists():
            return []
        
        return [f for f in base_folder.iterdir()
                if f.is_file() and not f.name.startswith('.')]
    
    def claim_item(self, item: Path, agent: str) -> bool:
        """
        Claim an item for processing by moving to In_Progress/<agent>/.
        
        Args:
            item: Item to claim
            agent: Agent claiming the item
            
        Returns:
            bool: True if claimed successfully
        """
        try:
            agent_folder = self.in_progress / agent
            agent_folder.mkdir(parents=True, exist_ok=True)
            
            dest = agent_folder / item.name
            item.rename(dest)
            
            self.agents[agent]['status'] = 'processing'
            self.agents[agent]['last_active'] = datetime.now()
            
            self.logger.info(f'{agent} claimed {item.name}')
            
            self.audit_logger.log_action({
                'action_type': 'item_claimed',
                'actor': agent,
                'item': item.name,
                'result': 'success'
            })
            
            return True
            
        except Exception as e:
            self.logger.error(f'Failed to claim item: {e}')
            return False
    
    def complete_item(self, item: Path, agent: str, result: str = 'success'):
        """
        Mark item as complete by moving to Done.
        
        Args:
            item: Item to complete
            agent: Agent that processed it
            result: Result status
        """
        try:
            dest = self.done / item.name
            item.rename(dest)
            
            self.agents[agent]['status'] = 'idle'
            
            self.audit_logger.log_action({
                'action_type': 'item_completed',
                'actor': agent,
                'item': item.name,
                'result': result
            })
            
            self.logger.info(f'{agent} completed {item.name}')
            
        except Exception as e:
            self.logger.error(f'Failed to complete item: {e}')
    
    @with_retry(max_attempts=3, base_delay=2)
    def trigger_qwen_processing(self, agent: str, item: Path) -> bool:
        """
        Trigger Qwen Code to process an item.

        Args:
            agent: Agent requesting processing
            item: Item to process

        Returns:
            bool: True if processing succeeded
        """
        try:
            # Check if item still exists
            if not item.exists():
                self.logger.warning(f'Item no longer exists: {item.name}')
                return False
            
            # Build prompt based on item type
            content = item.read_text(encoding='utf-8')

            prompt = f'''Process this {item.name} file as {agent}.

File content:
{content[:2000]}  # Truncate for context limits

Actions:
1. Read and understand the content
2. Determine what action is needed
3. If approval required, create file in /Pending_Approval
4. If no approval needed, execute action directly
5. Move processed file to /Done
6. Update Dashboard.md

Respond with <DONE> when complete.
'''

            # Check if qwen command exists
            try:
                qwen_check = subprocess.run(
                    ['qwen', '--version'],
                    capture_output=True,
                    text=True,
                    timeout=10,
                    shell=True
                )
                
                if qwen_check.returncode != 0:
                    self.logger.warning('Qwen Code not available - items will remain in Needs_Action')
                    self.logger.info('Install Qwen Code to process items automatically')
                    return False
                    
            except FileNotFoundError:
                self.logger.warning('Qwen Code command not found - install to enable auto-processing')
                return False

            # Run Qwen Code
            result = subprocess.run(
                f'qwen -p "{prompt}"',
                shell=True,
                capture_output=True,
                text=True,
                timeout=300,
                cwd=str(self.vault_path)
            )

            if result.returncode == 0:
                self.logger.info(f'Qwen processing complete for {item.name}')
                return True
            else:
                self.logger.warning(f'Qwen processing failed: {result.stderr[:200] if result.stderr else "Unknown error"}')
                return False

        except subprocess.TimeoutExpired:
            self.logger.warning(f'Qwen processing timed out for {item.name}')
            raise  # Retry handler will catch this
        except Exception as e:
            self.logger.error(f'Error in Qwen processing: {e}')
            self.audit_logger.log_error(e, {'agent': agent, 'item': item.name})
            return False
    
    def process_approval_requests(self):
        """Process items in Approved folder."""
        approved_items = self.get_pending_items('')  # From root Approved
        
        # Actually get from Approved folder
        if not self.approved.exists():
            return
        
        approved_items = [f for f in self.approved.iterdir()
                         if f.is_file() and not f.name.startswith('.')]
        
        for item in approved_items:
            self.logger.info(f'Processing approved item: {item.name}')
            
            try:
                # Read approval metadata
                content = item.read_text(encoding='utf-8')
                
                # Parse frontmatter for action type
                action_type = 'unknown'
                if 'action:' in content:
                    for line in content.split('\n')[:20]:
                        if 'action:' in line:
                            action_type = line.split(':')[1].strip()
                            break
                
                # Execute based on action type
                if action_type == 'email_send':
                    self._execute_email_send(item)
                elif action_type == 'payment':
                    self._execute_payment(item)
                elif action_type == 'social_post':
                    self._execute_social_post(item)
                else:
                    self.logger.warning(f'Unknown action type: {action_type}')
                
                # Move to Done
                dest = self.done / item.name
                item.rename(dest)
                
                self.audit_logger.log_action({
                    'action_type': f'approved_{action_type}',
                    'result': 'executed'
                })
                
            except Exception as e:
                self.logger.error(f'Failed to process approved item: {e}')
                self.audit_logger.log_error(e, {'item': item.name})
    
    def _execute_email_send(self, item: Path):
        """Execute email send action."""
        # Parse email details from approval file
        content = item.read_text(encoding='utf-8')
        
        to = ''
        subject = ''
        body = ''
        
        for line in content.split('\n'):
            if 'to:' in line:
                to = line.split(':')[1].strip()
            elif 'subject:' in line:
                subject = line.split(':')[1].strip()
        
        # Extract body (after frontmatter)
        body_start = content.find('---', content.find('---') + 3) + 3
        body = content[body_start:].strip()
        
        if to and subject:
            self.logger.info(f'Sending email to {to}')
            # In production: Call MCP email server
            # For now, just log
            self.audit_logger.log_action({
                'action_type': 'email_sent',
                'target': to,
                'subject': subject
            })
    
    def _execute_payment(self, item: Path):
        """Execute payment action."""
        self.logger.info('Payment execution requires Odoo MCP integration')
        # In production: Call Odoo MCP server to record payment
    
    def _execute_social_post(self, item: Path):
        """Execute social media post."""
        self.logger.info('Social post execution requires platform integration')
        # In production: Call Facebook/Instagram/LinkedIn APIs
    
    def run_cycle(self):
        """Run one orchestration cycle."""
        self.logger.debug('Starting orchestration cycle')
        
        # Update dashboard
        self.update_dashboard()
        
        # Process approval requests
        self.process_approval_requests()
        
        # Process items from Needs_Action
        for subfolder in ['email', 'facebook', 'instagram', 'whatsapp', 'files']:
            items = self.get_pending_items(subfolder)
            
            for item in items:
                # Determine appropriate agent
                agent = self._select_agent(item, subfolder)
                
                # Claim item
                if self.claim_item(item, agent):
                    # Process with Qwen
                    try:
                        success = self.trigger_qwen_processing(agent, item)
                        if success:
                            self.complete_item(item, agent)
                        else:
                            self.agents[agent]['status'] = 'idle'
                    except Exception as e:
                        self.logger.error(f'Processing failed: {e}')
                        self.agents[agent]['status'] = 'idle'
        
        self.logger.debug('Orchestration cycle complete')
    
    def _select_agent(self, item: Path, subfolder: str) -> str:
        """Select appropriate agent for item."""
        if subfolder == 'email' or 'email' in item.name.lower():
            return 'email_agent'
        elif subfolder in ['facebook', 'instagram', 'linkedin']:
            return 'social_agent'
        elif 'invoice' in item.name.lower() or 'payment' in item.name.lower():
            return 'accounting_agent'
        else:
            return 'support_agent'
    
    def start_watchers(self):
        """Start all watcher processes."""
        watcher_scripts = [
            ('gmail_watcher', 'watchers/gmail_watcher.py'),
            ('facebook_watcher', 'watchers/facebook_watcher.py'),
            ('instagram_watcher', 'watchers/instagram_watcher.py'),
        ]
        
        scripts_dir = Path(__file__).parent
        
        for name, script in watcher_scripts:
            try:
                cmd = f'python {scripts_dir / script} {self.vault_path} 60'
                process = subprocess.Popen(
                    cmd,
                    shell=True,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE
                )
                self.watchers[name] = process
                self.logger.info(f'Started watcher: {name}')
            except Exception as e:
                self.logger.error(f'Failed to start watcher {name}: {e}')
    
    def stop_watchers(self):
        """Stop all watcher processes."""
        for name, process in self.watchers.items():
            try:
                process.terminate()
                self.logger.info(f'Stopped watcher: {name}')
            except Exception as e:
                self.logger.error(f'Failed to stop watcher {name}: {e}')
    
    def run(self):
        """Main run loop."""
        self.logger.info('=' * 70)
        self.logger.info('Gold Tier Orchestrator Starting')
        self.logger.info('=' * 70)
        self.logger.info(f'Vault: {self.vault_path}')
        self.logger.info(f'Check interval: {self.check_interval}s')
        self.logger.info('Press Ctrl+C to stop')
        self.logger.info('')
        
        self.running = True
        
        # Start watchers
        self.start_watchers()
        
        try:
            while self.running:
                self.run_cycle()
                time.sleep(self.check_interval)
                
        except KeyboardInterrupt:
            self.logger.info('Orchestrator stopped by user')
        finally:
            self.stop_watchers()
            self.logger.info('Gold Tier Orchestrator stopped')


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print("=" * 70)
        print("Gold Tier Orchestrator - AI Employee")
        print("=" * 70)
        print()
        print("Usage: python orchestrator_gold.py <vault_path> [check_interval_seconds]")
        print()
        print("Examples:")
        print("  python orchestrator_gold.py ./AI_Employee_Vault          # 60s interval")
        print("  python orchestrator_gold.py ./AI_Employee_Vault 30       # 30s interval")
        print()
        sys.exit(1)
    
    vault_path = Path(sys.argv[1]).resolve()
    check_interval = 60
    
    if len(sys.argv) > 2:
        try:
            check_interval = int(sys.argv[2])
        except ValueError:
            pass
    
    if not vault_path.exists():
        print(f"Error: Vault not found: {vault_path}")
        sys.exit(1)
    
    orchestrator = GoldTierOrchestrator(str(vault_path), check_interval)
    orchestrator.run()


if __name__ == '__main__':
    main()
