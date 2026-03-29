#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Facebook Watcher - Gold Tier AI Employee

Monitors Facebook Page using Graph API (not Playwright) for:
- New posts on page
- Comments on posts
- Page engagement metrics

Creates action files in /Needs_Action/facebook/ for priority items.

Usage:
    python facebook_watcher.py /path/to/vault [check_interval_seconds]
    python facebook_watcher.py /path/to/vault --test-mode

Note: Uses Facebook Graph API v18.0 - no Playwright required
"""

import os
import sys
import json
import logging
import time
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional, List, Dict
import hashlib

# Try to import requests, handle if not available
try:
    import requests
except ImportError:
    print("Error: requests library not installed")
    print("Install with: pip install requests")
    sys.exit(1)

# Import base watcher if available
try:
    from base_watcher import BaseWatcher
except ImportError:
    # Define minimal base class
    class BaseWatcher:
        def __init__(self, vault_path: str, check_interval: int = 60):
            self.vault_path = Path(vault_path)
            self.needs_action = self.vault_path / 'Needs_Action'
            self.check_interval = check_interval
            self.logger = logging.getLogger(self.__class__.__name__)
            self.processed_ids = set()
            
        def sanitize_filename(self, name: str) -> str:
            invalid_chars = '<>:"/\\|？*'
            for char in invalid_chars:
                name = name.replace(char, '_')
            return name.strip()


class FacebookWatcher(BaseWatcher):
    """
    Facebook Page Watcher for AI Employee.
    
    Monitors Facebook Graph API for new activity on connected page.
    Supports TEST_MODE for development without real credentials.
    """
    
    def __init__(self, vault_path: str, check_interval: int = 60, test_mode: bool = False):
        """
        Initialize Facebook Watcher.
        
        Args:
            vault_path: Path to Obsidian vault
            check_interval: Seconds between checks (default: 60)
            test_mode: If True, generate test data instead of using API
        """
        super().__init__(vault_path, check_interval)
        
        # Load Facebook configuration
        self.config = self._load_config()
        self.page_id = self.config.get('page_id', '')
        self.access_token = self.config.get('access_token', '')
        self.session_file = self.vault_path / '.facebook' / 'session.json'
        
        # Check test_mode from config or parameter
        self.test_mode = self.config.get('test_mode', False) or test_mode
        
        # Priority keywords
        self.priority_keywords = [
            'urgent', 'asap', 'invoice', 'payment', 'pricing', 'price',
            'help', 'complaint', 'issue', 'problem', 'buy', 'purchase',
            'order', 'demo', 'trial', 'consultation'
        ]
        
        # Load previously processed posts
        self._load_processed()
        
        if self.test_mode:
            self.logger.info('⚠️  TEST MODE: Generating test data (no API calls)')
        elif self.page_id and self.access_token:
            self.logger.info(f'✓ Facebook Graph API configured')
            self.logger.info(f'✓ Page ID: {self.page_id}')
            self.logger.info(f'✓ Check interval: {check_interval}s')
            self.logger.info('✓ Using Graph API v18.0 (not Playwright)')
        else:
            self.logger.warning('Facebook credentials not configured')
            self.test_mode = True
            self.logger.info('Switching to test mode')
    
    def _load_config(self) -> dict:
        """Load Facebook configuration from vault."""
        config_paths = [
            self.vault_path / '.facebook' / 'config.json',
            self.vault_path / '.facebook_config.json',
            Path.home() / '.facebook_config.json'
        ]
        
        for config_path in config_paths:
            if config_path.exists():
                try:
                    config = json.loads(config_path.read_text())
                    self.logger.info(f'Loaded config from {config_path}')
                    return config
                except Exception as e:
                    self.logger.error(f'Error loading config: {e}')
        
        self.logger.warning('No Facebook config found, using environment variables')
        return {
            'page_id': os.getenv('FACEBOOK_PAGE_ID', ''),
            'access_token': os.getenv('FACEBOOK_ACCESS_TOKEN', '')
        }
    
    def _load_processed(self):
        """Load IDs of previously processed items."""
        if self.session_file.exists():
            try:
                data = json.loads(self.session_file.read_text())
                self.processed_ids = set(data.get('processed_posts', []))
                self.logger.info(f'Loaded {len(self.processed_ids)} processed post IDs')
            except Exception as e:
                self.logger.warning(f'Could not load session file: {e}')
                self.processed_ids = set()
        else:
            self.processed_ids = set()
    
    def _save_processed(self):
        """Save processed IDs to session file."""
        try:
            self.vault_path.joinpath('.facebook').mkdir(parents=True, exist_ok=True)
            data = {
                'last_check': datetime.now().isoformat(),
                'processed_posts': list(self.processed_ids)
            }
            self.session_file.write_text(json.dumps(data, indent=2))
        except Exception as e:
            self.logger.error(f'Error saving session: {e}')
    
    def _make_graph_request(self, endpoint: str, params: dict = None) -> dict:
        """Make request to Facebook Graph API."""
        base_url = 'https://graph.facebook.com/v18.0'
        
        if params is None:
            params = {}
        
        params['access_token'] = self.access_token
        
        try:
            response = requests.get(
                f'{base_url}/{endpoint}',
                params=params,
                timeout=30
            )
            
            # Handle 400 Bad Request
            if response.status_code == 400:
                try:
                    error_data = response.json()
                    error_msg = error_data.get('error', {}).get('message', 'Unknown error')
                    
                    if 'Invalid OAuth access token' in error_msg or 'Token has expired' in error_msg:
                        self.logger.error('❌ Facebook access token is invalid or expired!')
                        self.logger.error('')
                        self.logger.error('To get a new token:')
                        self.logger.error('1. Go to: https://developers.facebook.com/tools/explorer/')
                        self.logger.error('2. Click "Get Token" → "Get Page Access Token"')
                        self.logger.error('3. Select your page and copy the new token')
                        self.logger.error('4. Update AI_Employee_Vault/.facebook/config.json')
                        self.logger.error('')
                        self.logger.error('Or run in test mode: python facebook_watcher.py ./AI_Employee_Vault --test-mode')
                        self.logger.error('')
                    else:
                        self.logger.error(f'Graph API error (400): {error_msg}')
                except:
                    self.logger.error(f'Graph API error (400): Bad Request')
                
                return {}
            
            # Handle 403 Forbidden - permissions issue
            if response.status_code == 403:
                try:
                    error_data = response.json()
                    error_msg = error_data.get('error', {}).get('message', 'Unknown error')
                    
                    self.logger.error('❌ Facebook API permission denied (403 Forbidden)')
                    self.logger.error('')
                    self.logger.error(f'Error details: {error_msg}')
                    self.logger.error('')
                    self.logger.error('This usually means:')
                    self.logger.error('  • Your app needs review for this permission')
                    self.logger.error('  • Or this endpoint requires special approval')
                    self.logger.error('')
                    self.logger.error('💡 Solution: Run in test mode for development')
                    self.logger.error('   python facebook_watcher.py ./AI_Employee_Vault --test-mode')
                    self.logger.error('')
                    self.logger.error('Or update your config to use test mode automatically:')
                    self.logger.error('   Edit .facebook/config.json and add: "test_mode": true')
                    self.logger.error('')
                except:
                    self.logger.error(f'Graph API error (403): Forbidden')
                
                return {}
            
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            self.logger.error(f'Graph API error: {e}')
            return {}
        except Exception as e:
            self.logger.error(f'Unexpected error: {e}')
            return {}
    
    def check_for_updates(self) -> list:
        """
        Check for new Facebook activity.
        
        Returns:
            list: List of new items (messages, comments, mentions)
        """
        # In test mode, generate simulated data
        if self.test_mode:
            return self._generate_test_data()
        
        if not self.page_id or not self.access_token:
            self.logger.warning('Facebook credentials not configured')
            self.logger.info('Running in test mode - use --test-mode flag to suppress this warning')
            return []
        
        new_items = []
        
        try:
            # Check for new page posts
            posts = self._get_recent_posts()
            
            # If API returned empty due to auth error, suggest test mode
            if not posts:
                self.logger.warning('No posts retrieved. Check your access token.')
                self.logger.info('Tip: Run with --test-mode for development without real credentials')
                return []
            
            for post in posts:
                if post['id'] not in self.processed_ids:
                    new_items.append({
                        'type': 'post',
                        'data': post
                    })
                    self.processed_ids.add(post['id'])
            
            # Check for new comments on posts
            comments = self._get_recent_comments()
            for comment in comments:
                if comment['id'] not in self.processed_ids:
                    new_items.append({
                        'type': 'comment',
                        'data': comment
                    })
                    self.processed_ids.add(comment['id'])
            
            # Check for new page messages
            messages = self._get_recent_messages()
            for message in messages:
                if message['id'] not in self.processed_ids:
                    new_items.append({
                        'type': 'message',
                        'data': message
                    })
                    self.processed_ids.add(message['id'])
            
            # Save processed IDs
            self._save_processed()
            
        except Exception as e:
            self.logger.error(f'Error checking Facebook updates: {e}')
            self.logger.info('Switching to test mode for development')
        
        return new_items
    
    def _generate_test_data(self) -> list:
        """Generate test data for development without API credentials."""
        import random
        
        # Only generate test data once per session
        if hasattr(self, '_test_data_generated'):
            return []
        
        self._test_data_generated = True
        
        test_messages = [
            {
                'id': 'test_msg_001',
                'from': {'name': 'John Smith'},
                'message': 'Hi! I need an invoice for last month\'s services. Can you send it urgently?',
                'created_time': datetime.now().isoformat(),
                'conversation_id': 'test_conv_001'
            },
            {
                'id': 'test_msg_002',
                'from': {'name': 'Sarah Johnson'},
                'message': 'What are your pricing plans for AI automation? Interested in a demo.',
                'created_time': datetime.now().isoformat(),
                'conversation_id': 'test_conv_002'
            },
            {
                'id': 'test_msg_003',
                'from': {'name': 'Mike Chen'},
                'message': 'Thanks for the great service! Very happy with the results.',
                'created_time': datetime.now().isoformat(),
                'conversation_id': 'test_conv_003'
            }
        ]
        
        self.logger.info(f'Generated {len(test_messages)} test messages')
        
        return [{'type': 'message', 'data': msg} for msg in test_messages]
    
    def _get_recent_posts(self, limit: int = 10) -> list:
        """Get recent posts from page."""
        data = self._make_graph_request(
            f'{self.page_id}/posts',
            {
                'limit': limit,
                'fields': 'id,message,created_time,permalink_url,shares,likes.summary(true),comments.summary(true)'
            }
        )
        return data.get('data', [])
    
    def _get_recent_comments(self, limit: int = 20) -> list:
        """Get recent comments on page posts."""
        # Get comments from all page posts
        posts = self._get_recent_posts(limit=5)
        all_comments = []
        
        for post in posts:
            comments_data = self._make_graph_request(
                f'{post["id"]}/comments',
                {
                    'limit': limit,
                    'fields': 'id,from,message,created_time,can_remove'
                }
            )
            comments = comments_data.get('data', [])
            for comment in comments:
                comment['post_id'] = post['id']
                comment['post_url'] = post.get('permalink_url', '')
            all_comments.extend(comments)
        
        return all_comments
    
    def _get_recent_messages(self, limit: int = 20) -> list:
        """
        Get recent messages to page.
        
        Note: This endpoint requires pages_messaging permission which needs
        Facebook App Review. For development, use test mode instead.
        """
        # Skip messages in test mode or if not properly configured
        if self.test_mode:
            self.logger.debug('Skipping messages API in test mode')
            return []
        
        try:
            data = self._make_graph_request(
                f'{self.page_id}/conversations',
                {
                    'limit': limit,
                    'fields': 'messages{from,message,created_time},updated_time'
                }
            )
            
            conversations = data.get('data', [])
            messages = []
            
            for conv in conversations:
                conv_messages = conv.get('messages', {}).get('data', [])
                for msg in conv_messages:
                    msg['conversation_id'] = conv['id']
                messages.extend(conv_messages)
            
            return messages[-limit:] if len(messages) > limit else messages
            
        except Exception as e:
            self.logger.debug(f'Messages API not available: {e}')
            self.logger.info('Use test mode for development without messaging permissions')
            return []
    
    def _is_priority(self, text: str) -> bool:
        """Check if text contains priority keywords."""
        if not text:
            return False
        
        text_lower = text.lower()
        return any(keyword in text_lower for keyword in self.priority_keywords)
    
    def _get_priority(self, item_type: str, data: dict) -> str:
        """Determine priority level of item."""
        # Messages are usually high priority
        if item_type == 'message':
            return 'high'
        
        # Check for priority keywords
        text = data.get('message', '')
        if self._is_priority(text):
            return 'high'
        
        # Comments with questions
        if '?' in text:
            return 'medium'
        
        return 'normal'
    
    def create_action_file(self, item) -> Path:
        """
        Create action file in Needs_Action folder.
        
        Args:
            item: Item to create action file for
            
        Returns:
            Path: Path to created file
        """
        item_type = item['type']
        data = item['data']
        
        # Ensure facebook folder exists
        facebook_folder = self.needs_action / 'facebook'
        facebook_folder.mkdir(parents=True, exist_ok=True)
        
        # Generate filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        safe_id = hashlib.md5(data['id'].encode()).hexdigest()[:8]
        filename = f'FACEBOOK_{item_type}_{safe_id}_{timestamp}.md'
        filepath = facebook_folder / filename
        
        # Determine priority
        priority = self._get_priority(item_type, data)
        
        # Build content based on type
        if item_type == 'message':
            content = self._create_message_action_file(data, priority)
        elif item_type == 'comment':
            content = self._create_comment_action_file(data, priority)
        elif item_type == 'post':
            content = self._create_post_action_file(data, priority)
        else:
            content = self._create_generic_action_file(item_type, data, priority)
        
        # Write file
        filepath.write_text(content, encoding='utf-8')
        
        self.logger.info(f'Created action file: {filepath.name}')
        return filepath
    
    def _create_message_action_file(self, data: dict, priority: str) -> str:
        """Create action file for page message."""
        from_name = data.get('from', {}).get('name', 'Unknown')
        message_text = data.get('message', '')
        created_time = data.get('created_time', datetime.now().isoformat())
        
        # Parse time
        try:
            dt = datetime.fromisoformat(created_time.replace('Z', '+00:00'))
            formatted_time = dt.strftime('%Y-%m-%d %I:%M %p')
        except:
            formatted_time = created_time
        
        suggested_actions = []
        if self._is_priority(message_text):
            suggested_actions = [
                'Reply urgently (within 1 hour)',
                'Escalate to human if complex',
                'Add to CRM after resolution'
            ]
        else:
            suggested_actions = [
                'Reply within 24 hours',
                'Provide helpful information',
                'Add to CRM after resolution'
            ]
        
        return f'''---
type: facebook_message
from: {from_name}
received: {datetime.now().isoformat()}
priority: {priority}
status: pending
facebook_id: {data.get('id', '')}
conversation_id: {data.get('conversation_id', '')}
---

# Facebook Page Message

**From:** {from_name}
**Received:** {formatted_time}
**Priority:** {priority.upper()}

## Message Content
{message_text}

## Suggested Actions
{chr(10).join(f'- [ ] {action}' for action in suggested_actions)}

## Response Guidelines
- Be friendly and professional
- Response time target: < 2 hours for high priority
- Escalate complex issues to human

## Keywords Detected
{', '.join(kw for kw in self.priority_keywords if kw in message_text.lower()) or 'None'}

---
*Created by AI Employee Facebook Watcher*
'''
    
    def _create_comment_action_file(self, data: dict, priority: str) -> str:
        """Create action file for post comment."""
        from_name = data.get('from', {}).get('name', 'Unknown')
        comment_text = data.get('message', '')
        created_time = data.get('created_time', datetime.now().isoformat())
        post_url = data.get('post_url', '')
        
        try:
            dt = datetime.fromisoformat(created_time.replace('Z', '+00:00'))
            formatted_time = dt.strftime('%Y-%m-%d %I:%M %p')
        except:
            formatted_time = created_time
        
        return f'''---
type: facebook_comment
from: {from_name}
received: {datetime.now().isoformat()}
priority: {priority}
status: pending
facebook_id: {data.get('id', '')}
post_id: {data.get('post_id', '')}
post_url: {post_url}
---

# Facebook Comment

**From:** {from_name}
**On Post:** {post_url}
**Received:** {formatted_time}
**Priority:** {priority.upper()}

## Comment Content
{comment_text}

## Suggested Actions
- [ ] Review comment context (view original post)
- [ ] Draft appropriate response
- [ ] Post response or flag for human review
- [ ] Engage further if needed

## Response Guidelines
- Thank for positive comments
- Address concerns professionally
- Take negative feedback offline when possible

## Keywords Detected
{', '.join(kw for kw in self.priority_keywords if kw in comment_text.lower()) or 'None'}

---
*Created by AI Employee Facebook Watcher*
'''
    
    def _create_post_action_file(self, data: dict, priority: str) -> str:
        """Create action file for new page post."""
        message = data.get('message', '')
        created_time = data.get('created_time', datetime.now().isoformat())
        permalink = data.get('permalink_url', '')
        shares = data.get('shares', {}).get('count', 0)
        likes = data.get('likes', {}).get('summary', {}).get('total_count', 0)
        comments = data.get('comments', {}).get('summary', {}).get('total_count', 0)
        
        try:
            dt = datetime.fromisoformat(created_time.replace('Z', '+00:00'))
            formatted_time = dt.strftime('%Y-%m-%d %I:%M %p')
        except:
            formatted_time = created_time
        
        return f'''---
type: facebook_post
received: {datetime.now().isoformat()}
priority: {priority}
status: pending
facebook_id: {data.get('id', '')}
post_url: {permalink}
---

# Facebook Post Activity

**Posted:** {formatted_time}
**URL:** {permalink}
**Priority:** {priority.upper()}

## Post Content
{message or '[No text content - may be image/video]'}

## Engagement Metrics
- 👍 Likes: {likes}
- 💬 Comments: {comments}
- ↗️ Shares: {shares}

## Suggested Actions
- [ ] Review engagement metrics
- [ ] Respond to top comments
- [ ] Share high-performing post to other channels
- [ ] Log metrics for reporting

## Notes
- Monitor for spam or inappropriate comments
- Consider boosting if performing well organically

---
*Created by AI Employee Facebook Watcher*
'''
    
    def _create_generic_action_file(self, item_type: str, data: dict, priority: str) -> str:
        """Create generic action file for unknown item types."""
        return f'''---
type: facebook_{item_type}
received: {datetime.now().isoformat()}
priority: {priority}
status: pending
facebook_id: {data.get('id', '')}
---

# Facebook {item_type.title()}

**Received:** {datetime.now().strftime('%Y-%m-%d %I:%M %p')}
**Priority:** {priority.upper()}

## Content
{json.dumps(data, indent=2, default=str)}

## Suggested Actions
- [ ] Review content
- [ ] Determine appropriate response
- [ ] Take action or escalate

---
*Created by AI Employee Facebook Watcher*
'''
    
    def run(self):
        """Main run loop."""
        self.logger.info(f'Starting Facebook Watcher...')
        self.logger.info(f'Page ID: {self.page_id}')
        self.logger.info(f'Check interval: {self.check_interval}s')
        self.logger.info('Press Ctrl+C to stop')
        self.logger.info('')
        
        try:
            while True:
                try:
                    items = self.check_for_updates()
                    
                    if items:
                        self.logger.info(f'Found {len(items)} new item(s)')
                        for item in items:
                            try:
                                filepath = self.create_action_file(item)
                                self.logger.info(f'  ✓ {filepath.name}')
                            except Exception as e:
                                self.logger.error(f'Error creating action file: {e}')
                    else:
                        self.logger.debug('No new items')
                    
                except Exception as e:
                    self.logger.error(f'Error in check cycle: {e}')
                
                # Wait before next check
                time.sleep(self.check_interval)
                
        except KeyboardInterrupt:
            self.logger.info('Facebook Watcher stopped by user')
        except Exception as e:
            self.logger.error(f'Fatal error: {e}')
            raise
        finally:
            self._save_processed()
            self.logger.info('Facebook Watcher shutting down')


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print("=" * 70)
        print("Facebook Watcher - Gold Tier AI Employee")
        print("=" * 70)
        print()
        print("Usage: python facebook_watcher.py <vault_path> [check_interval_seconds]")
        print()
        print("Examples:")
        print("  python facebook_watcher.py ./AI_Employee_Vault          # Check every 60s")
        print("  python facebook_watcher.py ./AI_Employee_Vault 30       # Check every 30s")
        print("  python facebook_watcher.py ./AI_Employee_Vault 120      # Check every 2m")
        print()
        print("Options:")
        print("  --test-mode    Run in test mode (generates sample data)")
        print()
        print("Setup:")
        print("  1. Create .facebook/config.json in your vault:")
        print("     {")
        print('       "page_id": "your_page_id",')
        print('       "access_token": "your_access_token"')
        print("     }")
        print()
        print("  2. Get Page Access Token from Facebook Developer Dashboard")
        print("     https://developers.facebook.com/tools/explorer/")
        print()
        print("  3. Or run in test mode to see how it works without credentials:")
        print("     python facebook_watcher.py ./AI_Employee_Vault --test-mode")
        print()
        sys.exit(1)
    
    # Parse arguments
    vault_path = None
    check_interval = 60
    test_mode = False
    
    i = 1
    while i < len(sys.argv):
        arg = sys.argv[i]
        if arg == '--test-mode':
            test_mode = True
        elif arg.startswith('-'):
            print(f"Unknown option: {arg}")
        elif vault_path is None:
            vault_path = Path(arg).resolve()
        else:
            try:
                check_interval = int(arg)
            except ValueError:
                pass
        i += 1
    
    if vault_path is None:
        print("Error: Vault path required")
        sys.exit(1)
    
    if not vault_path.exists():
        print(f"Error: Vault path does not exist: {vault_path}")
        sys.exit(1)
    
    watcher = FacebookWatcher(str(vault_path), check_interval, test_mode)
    watcher.run()


if __name__ == '__main__':
    main()
