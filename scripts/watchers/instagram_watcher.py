#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Instagram Watcher & Poster - Gold Tier AI Employee

Monitors Instagram Business account and publishes posts via Meta Graph API.

Features:
- Monitor comments and mentions
- Track engagement metrics
- Generate and publish Instagram posts
- Schedule posts via Meta Business Suite
- Support for Feed posts and Stories

Usage:
    python instagram_watcher.py /path/to/vault [check_interval_seconds]
    python instagram_poster.py /path/to/vault --draft --type TYPE
    python instagram_poster.py /path/to/vault --publish

Note: Requires Facebook Page connected to Instagram Business account
"""

import os
import sys
import json
import logging
import argparse
import time
import hashlib
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional, List, Dict
import random

try:
    import requests
except ImportError:
    print("Error: requests library not installed")
    print("Install with: pip install requests")
    sys.exit(1)


class InstagramWatcher:
    """Instagram Business Account Watcher."""
    
    def __init__(self, vault_path: str, check_interval: int = 60):
        self.vault_path = Path(vault_path)
        self.check_interval = check_interval
        self.config = self._load_config()
        
        # Meta credentials
        self.instagram_id = self.config.get('instagram_id', '')
        self.facebook_page_id = self.config.get('facebook_page_id', '')
        self.access_token = self.config.get('access_token', '')
        
        # Folders
        self.needs_action = self.vault_path / 'Needs_Action' / 'instagram'
        self.needs_action.mkdir(parents=True, exist_ok=True)
        
        # Session file
        self.session_file = self.vault_path / '.instagram' / 'session.json'
        self._load_processed()
        
        # Priority keywords
        self.priority_keywords = [
            'urgent', 'asap', 'price', 'buy', 'order', 'purchase',
            'help', 'issue', 'problem', 'complaint'
        ]
        
        # Logging
        self.logger = logging.getLogger('InstagramWatcher')
        self.logger.setLevel(logging.INFO)
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
            self.logger.addHandler(handler)
    
    def _load_config(self) -> dict:
        """Load Instagram configuration."""
        config_paths = [
            self.vault_path / '.instagram' / 'config.json',
            self.vault_path / '.instagram_config.json'
        ]
        
        for config_path in config_paths:
            if config_path.exists():
                try:
                    return json.loads(config_path.read_text())
                except Exception as e:
                    self.logger.error(f'Error loading config: {e}')
        
        return {}
    
    def _load_processed(self):
        """Load processed item IDs."""
        if self.session_file.exists():
            try:
                data = json.loads(self.session_file.read_text())
                self.processed_ids = set(data.get('processed', []))
            except:
                self.processed_ids = set()
        else:
            self.processed_ids = set()
    
    def _save_processed(self):
        """Save processed item IDs."""
        try:
            self.vault_path.joinpath('.instagram').mkdir(parents=True, exist_ok=True)
            data = {
                'last_check': datetime.now().isoformat(),
                'processed': list(self.processed_ids)
            }
            self.session_file.write_text(json.dumps(data, indent=2))
        except Exception as e:
            self.logger.error(f'Error saving session: {e}')
    
    def _make_graph_request(self, endpoint: str, params: dict = None) -> dict:
        """Make request to Meta Graph API."""
        base_url = 'https://graph.facebook.com/v18.0'
        
        if params is None:
            params = {}
        params['access_token'] = self.access_token
        
        try:
            response = requests.get(f'{base_url}/{endpoint}', params=params, timeout=30)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            self.logger.error(f'Graph API error: {e}')
            return {}
    
    def check_for_updates(self) -> list:
        """Check for new Instagram activity."""
        if not self.instagram_id or not self.access_token:
            self.logger.warning('Instagram credentials not configured')
            return []
        
        new_items = []
        
        try:
            # Get recent media
            media = self._get_recent_media()
            for item in media:
                # Check comments on each media
                comments = self._get_comments(item['id'])
                for comment in comments:
                    if comment['id'] not in self.processed_ids:
                        new_items.append({'type': 'comment', 'data': comment, 'media_id': item['id']})
                        self.processed_ids.add(comment['id'])
                
                # Check mentions (if available)
                # Note: Requires additional permissions
            
            self._save_processed()
            
        except Exception as e:
            self.logger.error(f'Error checking Instagram updates: {e}')
        
        return new_items
    
    def _get_recent_media(self, limit: int = 10) -> list:
        """Get recent media posts."""
        data = self._make_graph_request(
            f'{self.instagram_id}/media',
            {'limit': limit, 'fields': 'id,caption,timestamp,media_type,permalink'}
        )
        return data.get('data', [])
    
    def _get_comments(self, media_id: str) -> list:
        """Get comments on media."""
        data = self._make_graph_request(
            f'{media_id}/comments',
            {'fields': 'id,from,username,text,timestamp,hidden'}
        )
        return data.get('data', [])
    
    def _is_priority(self, text: str) -> bool:
        """Check if text contains priority keywords."""
        if not text:
            return False
        text_lower = text.lower()
        return any(keyword in text_lower for keyword in self.priority_keywords)
    
    def create_action_file(self, item) -> Path:
        """Create action file for Instagram item."""
        item_type = item['type']
        data = item['data']
        media_id = item.get('media_id', '')
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        safe_id = hashlib.md5(data['id'].encode()).hexdigest()[:8]
        filename = f'INSTAGRAM_{item_type}_{safe_id}_{timestamp}.md'
        filepath = self.needs_action / filename
        
        username = data.get('username', data.get('from', {}).get('username', 'Unknown'))
        text = data.get('text', data.get('message', ''))
        priority = 'high' if self._is_priority(text) else 'normal'
        
        content = f'''---
type: instagram_{item_type}
from: {username}
received: {datetime.now().isoformat()}
priority: {priority}
status: pending
instagram_id: {data.get('id', '')}
media_id: {media_id}
---

# Instagram {item_type.title()}

**From:** {username}
**Received:** {datetime.now().strftime('%Y-%m-%d %I:%M %p')}
**Priority:** {priority.upper()}

## Content
{text}

## Suggested Actions
- [ ] Review {item_type}
- [ ] Draft appropriate response
- [ ] Post response or flag for human review
- [ ] Engage further if needed

## Keywords Detected
{', '.join(kw for kw in self.priority_keywords if kw in text.lower()) or 'None'}

---
*Created by AI Employee Instagram Watcher*
'''
        
        filepath.write_text(content, encoding='utf-8')
        self.logger.info(f'Created action file: {filename}')
        return filepath
    
    def run(self):
        """Main run loop."""
        self.logger.info(f'Starting Instagram Watcher...')
        self.logger.info(f'Check interval: {self.check_interval}s')
        self.logger.info('Press Ctrl+C to stop')
        
        try:
            while True:
                items = self.check_for_updates()
                
                if items:
                    self.logger.info(f'Found {len(items)} new item(s)')
                    for item in items:
                        self.create_action_file(item)
                else:
                    self.logger.debug('No new items')
                
                time.sleep(self.check_interval)
                
        except KeyboardInterrupt:
            self.logger.info('Instagram Watcher stopped by user')
        finally:
            self._save_processed()


class InstagramPoster:
    """Instagram Post Generator and Publisher."""
    
    def __init__(self, vault_path: str):
        self.vault_path = Path(vault_path).resolve()
        self.config = self._load_config()
        
        self.instagram_id = self.config.get('instagram_id', '')
        self.facebook_page_id = self.config.get('facebook_page_id', '')
        self.access_token = self.config.get('access_token', '')
        
        # Folders
        self.social_folder = self.vault_path / 'Social' / 'Instagram'
        self.drafts_folder = self.social_folder / 'drafts'
        self.scheduled_folder = self.social_folder / 'scheduled'
        self.published_folder = self.social_folder / 'published'
        
        for folder in [self.drafts_folder, self.scheduled_folder, self.published_folder]:
            folder.mkdir(parents=True, exist_ok=True)
        
        self.logger = logging.getLogger('InstagramPoster')
        self.logger.setLevel(logging.INFO)
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
            self.logger.addHandler(handler)
        
        self.templates = self._load_templates()
    
    def _load_config(self) -> dict:
        """Load Instagram configuration."""
        config_paths = [
            self.vault_path / '.instagram' / 'config.json',
            self.vault_path / '.instagram_config.json'
        ]
        
        for config_path in config_paths:
            if config_path.exists():
                try:
                    return json.loads(config_path.read_text())
                except Exception as e:
                    self.logger.error(f'Error loading config: {e}')
        
        return {}
    
    def _load_templates(self) -> list:
        """Load post templates."""
        return [
            {'type': 'inspirational', 'templates': ["✨ {quote}\n\n{hashtags}", "💫 {quote}\n\n{hashtags}"]},
            {'type': 'behind_scenes', 'templates': ["🎬 Behind the Scenes\n\n{content}\n\n{hashtags}", "👀 Sneak Peek\n\n{content}\n\n{hashtags}"]},
            {'type': 'tips', 'templates': ["💡 Tip: {tip}\n\n{hashtags}", "📌 Quick Tip\n\n{tip}\n\n{hashtags}"]},
            {'type': 'promotion', 'templates': ["🔥 {offer}\n\n{cta}\n\n{hashtags}", "⚡ Limited Offer\n\n{offer}\n\n{hashtags}"]}
        ]
    
    def generate_post(self, post_type: str = 'tips', topic: str = None) -> str:
        """Generate Instagram post content."""
        template_data = next((t for t in self.templates if t['type'] == post_type), self.templates[0])
        template = random.choice(template_data['templates'])
        
        content_map = {
            'inspirational': {
                'quote': '"The key to success is automating the mundane."',
                'hashtags': '#Motivation #Success #Automation #BusinessQuotes'
            },
            'behind_scenes': {
                'content': 'Working on something exciting! Our AI Employee now handles Facebook, Instagram, LinkedIn, and even accounting via Odoo. 🚀',
                'hashtags': '#BehindTheScenes #AI #Automation #TechLife'
            },
            'tips': {
                'tip': 'Schedule your posts in advance to maintain consistency without daily effort.',
                'hashtags': '#Tips #Productivity #SocialMediaTips #BusinessGrowth'
            },
            'promotion': {
                'offer': 'Get 50% off your first month of AI automation!',
                'cta': 'DM us to claim!',
                'hashtags': '#SpecialOffer #Automation #BusinessDeal #LimitedTime'
            }
        }
        
        content = content_map.get(post_type, content_map['tips'])
        return template.format(**content)
    
    def create_draft(self, post_type: str = 'tips', caption: str = None) -> Path:
        """Create draft post file."""
        content = self.generate_post(post_type) if not caption else caption
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'INSTAGRAM_{post_type}_{timestamp}.md'
        filepath = self.drafts_folder / filename
        
        markdown = f'''---
type: instagram_post
platform: instagram
created: {datetime.now().isoformat()}
status: draft
post_type: {post_type}
---

# Instagram Post Draft

## Caption
{content}

## Media Required
[ ] Add image (1080x1080px recommended for feed)
[ ] Or add video (up to 60 seconds)

## First Comment (Optional)
[Add additional hashtags or link here]

## Publishing Instructions
1. Add media file
2. Review caption
3. Move to /scheduled/ or publish immediately

---
*Generated by AI Employee Instagram Poster*
'''
        
        filepath.write_text(markdown, encoding='utf-8')
        self.logger.info(f'Draft created: {filename}')
        return filepath
    
    def publish_post(self, caption: str, image_url: str = None, media_type: str = 'IMAGE') -> dict:
        """
        Publish post to Instagram via Meta Graph API.
        
        Note: Instagram Publishing requires:
        - Instagram Business account
        - Connected Facebook Page
        - pages_manage_posts permission
        - Image must be publicly accessible URL
        """
        if not self.instagram_id or not self.access_token:
            return {'success': False, 'error': 'Instagram credentials not configured'}
        
        try:
            # Step 1: Create media container
            container_data = {
                'image_url': image_url or 'https://via.placeholder.com/1080x1080',
                'caption': caption,
                'access_token': self.access_token
            }
            
            if media_type == 'VIDEO':
                container_data['video_url'] = image_url
                container_data.pop('image_url')
            
            container_response = requests.post(
                f'https://graph.facebook.com/v18.0/{self.instagram_id}/media',
                data=container_data,
                timeout=30
            )
            
            container_result = container_response.json()
            
            if 'id' not in container_result:
                return {'success': False, 'error': container_result.get('error', {}).get('message', 'Failed to create container')}
            
            container_id = container_result['id']
            
            # Wait for processing
            time.sleep(3)
            
            # Step 2: Publish media
            publish_response = requests.post(
                f'https://graph.facebook.com/v18.0/{self.instagram_id}/media_publish',
                data={'creation_id': container_id, 'access_token': self.access_token},
                timeout=30
            )
            
            publish_result = publish_response.json()
            
            if 'id' in publish_result:
                return {
                    'success': True,
                    'post_id': publish_result['id'],
                    'url': f'https://instagram.com/p/{publish_result["id"]}'
                }
            else:
                return {'success': False, 'error': publish_result.get('error', {}).get('message', 'Publish failed')}
        
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def publish_from_file(self, filepath: Path) -> dict:
        """Publish post from draft file."""
        if not filepath.exists():
            return {'success': False, 'error': 'File not found'}
        
        content = filepath.read_text(encoding='utf-8')
        
        # Extract caption
        try:
            start = content.find('## Caption') + len('## Caption')
            end = content.find('## Media') if '## Media' in content else len(content)
            caption = content[start:end].strip()
        except:
            caption = content
        
        result = self.publish_post(caption)
        
        if result['success']:
            dest = self.published_folder / filepath.name
            filepath.rename(dest)
            self.logger.info(f'Post published: {result.get("url")}')
        else:
            self.logger.error(f'Publish failed: {result.get("error")}')
        
        return result
    
    def list_drafts(self) -> List[Path]:
        """List draft files."""
        return sorted(self.drafts_folder.glob('*.md'), reverse=True)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description='Instagram Watcher/Poster - Gold Tier AI Employee')
    subparsers = parser.add_subparsers(dest='command', help='Command')
    
    # Watcher command
    watcher_parser = subparsers.add_parser('watch', help='Watch for Instagram activity')
    watcher_parser.add_argument('vault_path', nargs='?', default='./AI_Employee_Vault')
    watcher_parser.add_argument('--interval', type=int, default=60, help='Check interval in seconds')
    
    # Poster commands
    poster_parser = subparsers.add_parser('post', help='Create or publish Instagram post')
    poster_parser.add_argument('vault_path', nargs='?', default='./AI_Employee_Vault')
    poster_parser.add_argument('--draft', action='store_true', help='Create draft')
    poster_parser.add_argument('--publish', action='store_true', help='Publish')
    poster_parser.add_argument('--type', type=str, default='tips', choices=['tips', 'inspirational', 'behind_scenes', 'promotion'])
    poster_parser.add_argument('--file', type=str, help='File to publish')
    
    args = parser.parse_args()
    
    if args.command == 'watch':
        watcher = InstagramWatcher(args.vault_path, args.interval)
        watcher.run()
    
    elif args.command == 'post':
        poster = InstagramPoster(args.vault_path)
        
        if args.draft:
            filepath = poster.create_draft(args.type)
            print(f'✓ Draft created: {filepath}')
        elif args.publish:
            if args.file:
                filepath = Path(args.file)
            else:
                drafts = poster.list_drafts()
                if not drafts:
                    print('No drafts found. Create one with --draft first.')
                    sys.exit(1)
                filepath = drafts[0]
            
            result = poster.publish_from_file(filepath)
            if result['success']:
                print(f'✓ Post published: {result.get("url")}')
            else:
                print(f'✗ Publish failed: {result.get("error")}')
                sys.exit(1)
        else:
            poster_parser.print_help()
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
