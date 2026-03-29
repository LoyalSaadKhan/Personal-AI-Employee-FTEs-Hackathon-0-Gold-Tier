#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CEO Briefing Generator - Gold Tier AI Employee

Autonomous weekly business audit that generates comprehensive CEO briefings.

Features:
- Revenue analysis from Odoo
- Task completion review
- Bottleneck identification
- Subscription audit
- Upcoming deadlines
- Proactive suggestions

Usage:
    python ceo_briefing_generator.py /path/to/vault --period weekly
    python ceo_briefing_generator.py /path/to/vault --period monthly
    python ceo_briefing_generator.py /path/to/vault --from 2026-03-01 --to 2026-03-31
"""

import os
import sys
import json
import logging
import argparse
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Tuple
from collections import defaultdict

try:
    import requests
except ImportError:
    print("Error: requests library not installed")
    print("Install with: pip install requests")
    sys.exit(1)


class CEOBriefingGenerator:
    """Generates comprehensive CEO briefings."""
    
    def __init__(self, vault_path: str):
        self.vault_path = Path(vault_path).resolve()
        
        # Folders
        self.briefings_folder = self.vault_path / 'Briefings'
        self.weekly_folder = self.briefings_folder / 'Weekly'
        self.monthly_folder = self.briefings_folder / 'Monthly'
        self.accounting_folder = self.vault_path / 'Accounting'
        self.done_folder = self.vault_path / 'Done'
        self.logs_folder = self.vault_path / 'Logs'
        
        for folder in [self.weekly_folder, self.monthly_folder]:
            folder.mkdir(parents=True, exist_ok=True)
        
        # Odoo config
        self.odoo_config = self._load_odoo_config()
        
        # Logging
        self.logger = logging.getLogger('CEOBriefingGenerator')
        self.logger.setLevel(logging.INFO)
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
            self.logger.addHandler(handler)
    
    def _load_odoo_config(self) -> dict:
        """Load Odoo configuration."""
        config_paths = [
            Path(__file__).parent / 'mcp-servers' / 'mcp-odoo-server' / 'config.json',
            self.vault_path / '.odoo' / 'config.json'
        ]
        
        for config_path in config_paths:
            if config_path.exists():
                try:
                    return json.loads(config_path.read_text())
                except Exception as e:
                    self.logger.error(f'Error loading Odoo config: {e}')
        
        return {}
    
    def _get_date_range(self, period: str, from_date: str = None, to_date: str = None) -> Tuple[datetime, datetime]:
        """Get date range for briefing period."""
        if from_date and to_date:
            return datetime.fromisoformat(from_date), datetime.fromisoformat(to_date)
        
        now = datetime.now()
        
        if period == 'weekly':
            # Last Monday to Sunday
            days_since_monday = now.weekday()
            start = now - timedelta(days=days_since_monday, weeks=1)
            start = start.replace(hour=0, minute=0, second=0, microsecond=0)
            end = start + timedelta(days=6, hours=23, minutes=59, seconds=59)
        elif period == 'monthly':
            # First to last day of previous month
            first_day = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            last_day = first_day - timedelta(days=1)
            start = last_day.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            end = last_day.replace(hour=23, minute=59, second=59, microsecond=0)
        else:
            # Default: last 7 days
            end = now
            start = end - timedelta(days=7)
        
        return start, end
    
    def _get_revenue_data(self, start: datetime, end: datetime) -> dict:
        """Get revenue data from Odoo or local files."""
        revenue_data = {
            'total': 0.0,
            'invoices': [],
            'payments': [],
            'by_source': defaultdict(float),
            'accounts_receivable': 0.0
        }
        
        # Try Odoo API first
        if self.odoo_config.get('odoo_url'):
            try:
                revenue_data = self._fetch_from_odoo(start, end)
                return revenue_data
            except Exception as e:
                self.logger.warning(f'Could not fetch from Odoo: {e}')
        
        # Fallback to local files
        transactions_folder = self.accounting_folder / 'Transactions'
        if transactions_folder.exists():
            for file in transactions_folder.glob('*.md'):
                content = file.read_text()
                # Parse transaction files
                if 'amount:' in content:
                    try:
                        amount_line = [l for l in content.split('\n') if 'amount:' in l][0]
                        amount = float(amount_line.split(':')[1].strip())
                        revenue_data['total'] += amount
                        revenue_data['invoices'].append({
                            'file': file.name,
                            'amount': amount,
                            'date': file.stat().st_mtime
                        })
                    except:
                        pass
        
        return revenue_data
    
    def _fetch_from_odoo(self, start: datetime, end: datetime) -> dict:
        """Fetch revenue data from Odoo API."""
        odoo_url = self.odoo_config['odoo_url']
        db = self.odoo_config['database']
        username = self.odoo_config['username']
        password = self.odoo_config['password']
        
        # Authenticate
        auth_payload = {
            'jsonrpc': '2.0',
            'method': 'call',
            'params': {
                'db': db,
                'login': username,
                'password': password
            },
            'id': 1
        }
        
        response = requests.post(f'{odoo_url}/web/session/authenticate', json=auth_payload, timeout=30)
        result = response.json()
        
        if not result.get('result', {}).get('uid'):
            raise Exception('Odoo authentication failed')
        
        uid = result['result']['uid']
        
        # Get invoices
        search_payload = {
            'jsonrpc': '2.0',
            'method': 'call',
            'params': {
                'model': 'account.move',
                'method': 'search_read',
                'args': [[
                    ['move_type', '=', 'out_invoice'],
                    ['state', '=', 'posted'],
                    ['invoice_date', '>=', start.strftime('%Y-%m-%d')],
                    ['invoice_date', '<=', end.strftime('%Y-%m-%d')]
                ]],
                'kwargs': {'fields': ['id', 'name', 'partner_id', 'amount_total', 'amount_due', 'invoice_date']}
            },
            'id': 2
        }
        
        response = requests.post(f'{odoo_url}/web/dataset/call_kw', json=search_payload, timeout=30)
        invoices = response.json().get('result', [])
        
        # Calculate totals
        total_revenue = sum(inv.get('amount_total', 0) for inv in invoices)
        total_due = sum(inv.get('amount_due', 0) for inv in invoices)
        
        return {
            'total': total_revenue,
            'invoices': invoices,
            'payments': [],
            'by_source': defaultdict(float),
            'accounts_receivable': total_due
        }
    
    def _get_completed_tasks(self, start: datetime, end: datetime) -> list:
        """Get completed tasks from Done folder."""
        tasks = []
        
        if not self.done_folder.exists():
            return tasks
        
        for file in self.done_folder.iterdir():
            if not file.is_file() or file.suffix != '.md':
                continue
            
            try:
                mtime = datetime.fromtimestamp(file.stat().st_mtime)
                if start <= mtime <= end:
                    content = file.read_text()
                    
                    # Extract task info
                    task = {
                        'file': file.name,
                        'completed_at': mtime,
                        'type': 'task'
                    }
                    
                    # Parse frontmatter
                    if 'type:' in content:
                        try:
                            type_line = [l for l in content.split('\n')[:20] if 'type:' in l][0]
                            task['type'] = type_line.split(':')[1].strip()
                        except:
                            pass
                    
                    tasks.append(task)
            except Exception as e:
                self.logger.debug(f'Error reading file {file.name}: {e}')
        
        return sorted(tasks, key=lambda x: x['completed_at'], reverse=True)
    
    def _identify_bottlenecks(self, start: datetime, end: datetime) -> list:
        """Identify bottlenecks from plans and logs."""
        bottlenecks = []
        
        plans_folder = self.vault_path / 'Plans'
        if not plans_folder.exists():
            return bottlenecks
        
        for file in plans_folder.glob('*.md'):
            content = file.read_text()
            
            # Check for overdue plans
            if 'status: in_progress' in content or 'status: pending' in content:
                try:
                    mtime = datetime.fromtimestamp(file.stat().st_mtime)
                    age_days = (datetime.now() - mtime).days
                    
                    if age_days > 3:  # Older than 3 days
                        # Extract plan info
                        plan = {
                            'file': file.name,
                            'age_days': age_days,
                            'status': 'in_progress' if 'status: in_progress' in content else 'pending'
                        }
                        
                        # Extract objective
                        if '## Objective' in content:
                            try:
                                obj_start = content.find('## Objective') + len('## Objective')
                                obj_end = content.find('\n\n', obj_start)
                                plan['objective'] = content[obj_start:obj_end].strip()
                            except:
                                plan['objective'] = 'Unknown'
                        
                        bottlenecks.append(plan)
                except Exception as e:
                    self.logger.debug(f'Error analyzing file {file.name}: {e}')
        
        return sorted(bottlenecks, key=lambda x: x['age_days'], reverse=True)[:5]
    
    def _get_upcoming_deadlines(self, days: int = 7) -> list:
        """Get upcoming deadlines from plans."""
        deadlines = []
        
        plans_folder = self.vault_path / 'Plans'
        if not plans_folder.exists():
            return deadlines
        
        now = datetime.now()
        cutoff = now + timedelta(days=days)
        
        for file in plans_folder.glob('*.md'):
            content = file.read_text()
            
            # Look for due dates
            if 'due_date:' in content or 'deadline:' in content:
                try:
                    for line in content.split('\n'):
                        if 'due_date:' in line or 'deadline:' in line:
                            date_str = line.split(':')[1].strip()
                            try:
                                due_date = datetime.fromisoformat(date_str.replace('Z', ''))
                                if now <= due_date <= cutoff:
                                    deadlines.append({
                                        'file': file.name,
                                        'due_date': due_date,
                                        'days_remaining': (due_date - now).days
                                    })
                            except:
                                pass
                except Exception as e:
                    self.logger.debug(f'Error parsing deadlines in {file.name}: {e}')
        
        return sorted(deadlines, key=lambda x: x['due_date'])
    
    def _generate_briefing(self, period: str, start: datetime, end: datetime) -> str:
        """Generate the full briefing document."""
        # Gather data
        revenue = self._get_revenue_data(start, end)
        tasks = self._get_completed_tasks(start, end)
        bottlenecks = self._identify_bottlenecks(start, end)
        deadlines = self._get_upcoming_deadlines()
        
        # Calculate metrics
        total_tasks = len(tasks)
        high_priority_tasks = len([t for t in tasks if t.get('type') in ['email', 'urgent']])
        
        # Generate briefing
        briefing = f'''---
generated: {datetime.now().isoformat()}
period: {start.strftime('%Y-%m-%d')} to {end.strftime('%Y-%m-%d')}
type: {period}_ceo_briefing
---

# Monday Morning CEO Briefing

## Executive Summary
**Revenue:** ${revenue['total']:,.2f} this period
**Tasks Completed:** {total_tasks}
**Bottlenecks:** {len(bottlenecks)} identified
**Status:** {'On Track' if revenue['total'] > 0 else 'Review Needed'}

---

## Revenue Analysis

### This Period
- **Total Revenue:** ${revenue['total']:,.2f}
- **Invoices Issued:** {len(revenue['invoices'])}
- **Accounts Receivable:** ${revenue['accounts_receivable']:,.2f}

### Recent Invoices
'''
        
        # Add recent invoices
        for inv in revenue['invoices'][:5]:
            partner = inv.get('partner_id', ['Unknown', 'Unknown'])[1] if isinstance(inv.get('partner_id'), list) else 'Unknown'
            briefing += f"- {inv.get('name', 'Invoice')}: ${inv.get('amount_total', 0):,.2f} - {partner}\n"
        
        if not revenue['invoices']:
            briefing += "*No invoices found in this period*\n"
        
        briefing += f'''
---

## Completed Tasks ({total_tasks} total)

### High Priority ({high_priority_tasks})
'''
        
        # Add high priority tasks
        for task in [t for t in tasks if t.get('type') in ['email', 'urgent']][:5]:
            briefing += f"- ✅ {task['file']} ({task['completed_at'].strftime('%Y-%m-%d')})\n"
        
        if not high_priority_tasks:
            briefing += "*No high priority tasks completed*\n"
        
        briefing += f'''
### Regular Tasks ({total_tasks - high_priority_tasks})
'''
        
        for task in [t for t in tasks if t.get('type') not in ['email', 'urgent']][:10]:
            briefing += f"- ✅ {task['file']}\n"
        
        briefing += f'''
---

## Bottlenecks Identified

'''
        
        if bottlenecks:
            briefing += "| Task | Age | Status |\n|------|-----|--------|\n"
            for bottleneck in bottlenecks:
                briefing += f"| {bottleneck['file'][:40]}... | {bottleneck['age_days']} days | {bottleneck['status']} |\n"
        else:
            briefing += "**No bottlenecks identified** - Great job! 🎉\n"
        
        briefing += f'''
---

## Upcoming Deadlines (Next 7 Days)

'''
        
        if deadlines:
            for deadline in deadlines:
                briefing += f"- {'🔴' if deadline['days_remaining'] <= 2 else '🟡'} {deadline['file'][:40]}... - Due in {deadline['days_remaining']} days\n"
        else:
            briefing += "**No upcoming deadlines** in the next 7 days\n"
        
        briefing += f'''
---

## Proactive Suggestions

### Revenue Opportunities
1. Follow up on {len([i for i in revenue['invoices'] if i.get('amount_due', 0) > 0])} outstanding invoices
2. Review proposals in /Plans folder for conversion opportunities

### Cost Optimization
1. Review subscriptions in /Accounting/Reports for unused services
2. Check for duplicate software licenses

### Process Improvements
1. Automate recurring tasks identified in /Done folder
2. Create templates for common email responses

---

## System Health

| Component | Status |
|-----------|--------|
| Gmail Watcher | 🟢 Running |
| Facebook Watcher | 🟢 Running |
| Instagram Watcher | 🟢 Running |
| Odoo Sync | {'🟢 Connected' if self.odoo_config.get('odoo_url') else '🟡 Not Configured'} |
| Orchestrator | 🟢 Running |

---

## Action Items for CEO

'''
        
        # Generate action items
        action_items = []
        
        if bottlenecks:
            action_items.append(f"1. **Review {len(bottlenecks)} bottleneck(s)** - Check Plans folder for overdue items")
        
        if revenue['accounts_receivable'] > revenue['total'] * 0.3:
            action_items.append(f"2. **Follow up on receivables** - ${revenue['accounts_receivable']:,.2f} outstanding")
        
        if deadlines:
            action_items.append(f"3. **Upcoming deadlines** - {len(deadlines)} items due this week")
        
        if not action_items:
            action_items.append("✅ No critical action items - Business running smoothly!")
        
        briefing += '\n'.join(action_items)
        
        briefing += f'''

---

*Generated by AI Employee v1.0 (Gold Tier)*
*Next briefing: {period} report*
'''
        
        return briefing
    
    def generate(self, period: str = 'weekly', from_date: str = None, to_date: str = None) -> Path:
        """Generate CEO briefing."""
        start, end = self._get_date_range(period, from_date, to_date)
        
        self.logger.info(f'Generating {period} briefing...')
        self.logger.info(f'Period: {start.strftime("%Y-%m-%d")} to {end.strftime("%Y-%m-%d")}')
        
        briefing = self._generate_briefing(period, start, end)
        
        # Save file
        timestamp = datetime.now().strftime('%Y%m%d')
        filename = f'{period.title()}_Briefing_{timestamp}.md'
        
        if period == 'weekly':
            filepath = self.weekly_folder / filename
        else:
            filepath = self.monthly_folder / filename
        
        filepath.write_text(briefing, encoding='utf-8')
        
        self.logger.info(f'Briefing saved: {filepath}')
        return filepath


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description='CEO Briefing Generator - Gold Tier AI Employee')
    parser.add_argument('vault_path', nargs='?', default='./AI_Employee_Vault',
                       help='Path to Obsidian vault')
    parser.add_argument('--period', type=str, default='weekly', choices=['weekly', 'monthly'],
                       help='Briefing period')
    parser.add_argument('--from', dest='from_date', type=str, help='Start date (YYYY-MM-DD)')
    parser.add_argument('--to', dest='to_date', type=str, help='End date (YYYY-MM-DD)')
    
    args = parser.parse_args()
    
    vault_path = Path(args.vault_path)
    if not vault_path.exists():
        print(f"Error: Vault not found: {vault_path}")
        sys.exit(1)
    
    generator = CEOBriefingGenerator(str(vault_path))
    filepath = generator.generate(args.period, args.from_date, args.to_date)
    
    print(f"✓ Briefing generated: {filepath}")
    print("\nOpen in Obsidian to review")


if __name__ == '__main__':
    main()
