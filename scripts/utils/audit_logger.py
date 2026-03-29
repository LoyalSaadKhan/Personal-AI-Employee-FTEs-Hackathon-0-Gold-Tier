#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Audit Logger - Gold Tier AI Employee

Comprehensive audit logging for all AI Employee actions.

Features:
- Action logging with full context
- Error logging with stack traces
- Metrics aggregation
- 90-day retention with archiving
- Search and retrieval

Usage:
    logger = AuditLogger(vault_path)
    logger.log_action({...})
    logger.get_logs(date_from='2026-03-01')
"""

import os
import sys
import json
import logging
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional, List, Dict
import traceback


class AuditLogger:
    """Comprehensive audit logger for AI Employee."""
    
    def __init__(self, vault_path: str):
        self.vault_path = Path(vault_path).resolve()
        
        # Log folders
        self.logs_base = self.vault_path / 'Logs'
        self.actions_folder = self.logs_base / 'actions'
        self.errors_folder = self.logs_base / 'errors'
        self.metrics_folder = self.logs_base / 'metrics'
        self.archive_folder = self.logs_base / 'archive'
        
        # Create folders
        for folder in [self.actions_folder, self.errors_folder, self.metrics_folder, self.archive_folder]:
            folder.mkdir(parents=True, exist_ok=True)
        
        # Retention days
        self.retention_days = 90
        
        # Set up logging
        self.logger = logging.getLogger('AuditLogger')
        self.logger.setLevel(logging.INFO)
        
        if not self.logger.handlers:
            console_handler = logging.StreamHandler()
            console_handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
            self.logger.addHandler(console_handler)
    
    def log_action(self, action_data: dict) -> dict:
        """
        Log an action with full context.
        
        Args:
            action_data: Action details
            
        Returns:
            dict: Complete log entry
        """
        # Build log entry
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'date': datetime.now().strftime('%Y-%m-%d'),
            'timestamp_unix': int(datetime.now().timestamp()),
            **action_data
        }
        
        # Ensure required fields
        if 'action_type' not in log_entry:
            log_entry['action_type'] = 'unknown'
        if 'actor' not in log_entry:
            log_entry['actor'] = 'ai_employee'
        if 'result' not in log_entry:
            log_entry['result'] = 'success'
        
        # Write to daily log file
        log_file = self.actions_folder / f"{log_entry['date']}.json"
        
        try:
            # Load existing logs
            logs = []
            if log_file.exists():
                logs = json.loads(log_file.read_text(encoding='utf-8'))
            
            # Append new entry
            logs.append(log_entry)
            
            # Write back
            log_file.write_text(json.dumps(logs, indent=2), encoding='utf-8')
            
            self.logger.debug(f'Action logged: {log_entry["action_type"]}')
            
        except Exception as e:
            self.logger.error(f'Error writing action log: {e}')
        
        return log_entry
    
    def log_error(self, error: Exception, context: dict = None) -> dict:
        """
        Log an error with stack trace.
        
        Args:
            error: Exception object
            context: Additional context
            
        Returns:
            dict: Error log entry
        """
        error_entry = {
            'timestamp': datetime.now().isoformat(),
            'date': datetime.now().strftime('%Y-%m-%d'),
            'error_type': error.__class__.__name__,
            'error_message': str(error),
            'stack_trace': traceback.format_exc(),
            'context': context or {}
        }
        
        # Write to error log
        log_file = self.errors_folder / f"{error_entry['date']}.json"
        
        try:
            logs = []
            if log_file.exists():
                logs = json.loads(log_file.read_text(encoding='utf-8'))
            
            logs.append(error_entry)
            log_file.write_text(json.dumps(logs, indent=2), encoding='utf-8')
            
            self.logger.error(f'Error logged: {error_entry["error_message"]}')
            
        except Exception as e:
            self.logger.error(f'Failed to write error log: {e}')
        
        return error_entry
    
    def log_metric(self, metric_name: str, value: float, metadata: dict = None):
        """
        Log a metric for aggregation.
        
        Args:
            metric_name: Metric name
            value: Metric value
            metadata: Additional metadata
        """
        metric_entry = {
            'timestamp': datetime.now().isoformat(),
            'date': datetime.now().strftime('%Y-%m-%d'),
            'metric_name': metric_name,
            'value': value,
            'metadata': metadata or {}
        }
        
        # Write to monthly metrics file
        month = datetime.now().strftime('%Y-%m')
        metrics_file = self.metrics_folder / f"metrics_{month}.json"
        
        try:
            metrics = []
            if metrics_file.exists():
                metrics = json.loads(metrics_file.read_text(encoding='utf-8'))
            
            metrics.append(metric_entry)
            metrics_file.write_text(json.dumps(metrics, indent=2), encoding='utf-8')
            
        except Exception as e:
            self.logger.error(f'Error writing metric: {e}')
    
    def get_logs(self, date_from: str, date_to: str = None, 
                 action_type: str = None, filter_func = None) -> List[dict]:
        """
        Retrieve logs for date range.
        
        Args:
            date_from: Start date (YYYY-MM-DD)
            date_to: End date (YYYY-MM-DD), default: today
            action_type: Filter by action type
            filter_func: Custom filter function
            
        Returns:
            list: Matching log entries
        """
        if not date_to:
            date_to = datetime.now().strftime('%Y-%m-%d')
        
        from_date = datetime.fromisoformat(date_from)
        to_date = datetime.fromisoformat(date_to)
        
        logs = []
        
        # Iterate through date range
        current = from_date
        while current <= to_date:
            date_str = current.strftime('%Y-%m-%d')
            log_file = self.actions_folder / f"{date_str}.json"
            
            if log_file.exists():
                try:
                    daily_logs = json.loads(log_file.read_text(encoding='utf-8'))
                    
                    for entry in daily_logs:
                        # Apply filters
                        if action_type and entry.get('action_type') != action_type:
                            continue
                        
                        if filter_func and not filter_func(entry):
                            continue
                        
                        logs.append(entry)
                
                except Exception as e:
                    self.logger.debug(f'Error reading {date_str}: {e}')
            
            current += timedelta(days=1)
        
        return logs
    
    def get_metrics(self, metric_name: str, month: str = None) -> List[dict]:
        """
        Get metrics for specific metric name.
        
        Args:
            metric_name: Name of metric
            month: Month (YYYY-MM), default: current
            
        Returns:
            list: Metric entries
        """
        if not month:
            month = datetime.now().strftime('%Y-%m')
        
        metrics_file = self.metrics_folder / f"metrics_{month}.json"
        
        if not metrics_file.exists():
            return []
        
        try:
            metrics = json.loads(metrics_file.read_text(encoding='utf-8'))
            return [m for m in metrics if m['metric_name'] == metric_name]
        except:
            return []
    
    def aggregate_metrics(self, metric_name: str, month: str = None) -> dict:
        """
        Get aggregated metrics.
        
        Args:
            metric_name: Name of metric
            month: Month (YYYY-MM)
            
        Returns:
            dict: Aggregated statistics
        """
        metrics = self.get_metrics(metric_name, month)
        
        if not metrics:
            return {'count': 0}
        
        values = [m['value'] for m in metrics]
        
        return {
            'count': len(values),
            'sum': sum(values),
            'avg': sum(values) / len(values) if values else 0,
            'min': min(values),
            'max': max(values)
        }
    
    def cleanup_old_logs(self, days: int = None):
        """
        Archive logs older than retention period.
        
        Args:
            days: Days to retain (default: self.retention_days)
        """
        if days is None:
            days = self.retention_days
        
        cutoff = datetime.now() - timedelta(days=days)
        
        # Process action logs
        for log_file in self.actions_folder.glob('*.json'):
            try:
                file_date = datetime.strptime(log_file.stem, '%Y-%m-%d')
                if file_date < cutoff:
                    # Move to archive
                    archive_file = self.archive_folder / log_file.name
                    log_file.rename(archive_file)
                    self.logger.info(f'Archived: {log_file.name}')
            except Exception as e:
                self.logger.debug(f'Error processing {log_file.name}: {e}')
    
    def get_summary(self, date_from: str, date_to: str = None) -> dict:
        """
        Get summary of actions for period.
        
        Args:
            date_from: Start date
            date_to: End date
            
        Returns:
            dict: Summary statistics
        """
        logs = self.get_logs(date_from, date_to)
        
        if not logs:
            return {'total_actions': 0}
        
        # Count by type
        by_type = {}
        by_result = {}
        by_actor = {}
        
        for log in logs:
            action_type = log.get('action_type', 'unknown')
            result = log.get('result', 'unknown')
            actor = log.get('actor', 'unknown')
            
            by_type[action_type] = by_type.get(action_type, 0) + 1
            by_result[result] = by_result.get(result, 0) + 1
            by_actor[actor] = by_actor.get(actor, 0) + 1
        
        return {
            'total_actions': len(logs),
            'by_type': by_type,
            'by_result': by_result,
            'by_actor': by_actor,
            'success_rate': by_result.get('success', 0) / len(logs) * 100 if logs else 0
        }


# Global logger instance
_logger = None

def get_logger(vault_path: str) -> AuditLogger:
    """Get or create global logger instance."""
    global _logger
    if _logger is None:
        _logger = AuditLogger(vault_path)
    return _logger


def log_action(vault_path: str, action_data: dict) -> dict:
    """Convenience function to log action."""
    logger = get_logger(vault_path)
    return logger.log_action(action_data)


def log_error(vault_path: str, error: Exception, context: dict = None) -> dict:
    """Convenience function to log error."""
    logger = get_logger(vault_path)
    return logger.log_error(error, context)


if __name__ == '__main__':
    # Test the logger
    vault_path = Path('./AI_Employee_Vault')
    vault_path.mkdir(exist_ok=True)
    
    logger = AuditLogger(str(vault_path))
    
    # Test action logging
    logger.log_action({
        'action_type': 'email_send',
        'actor': 'test_agent',
        'target': 'test@example.com',
        'result': 'success'
    })
    
    # Test error logging
    try:
        raise ValueError('Test error')
    except Exception as e:
        logger.log_error(e, {'test': 'context'})
    
    # Test metrics
    logger.log_metric('task_duration', 123.45)
    
    print('✓ Audit logger test complete')
