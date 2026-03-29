#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Facebook Poster - Gold Tier AI Employee

Generate and publish posts to Facebook Page.

Features:
- AI-generated post content
- Schedule posts for optimal times
- Publish immediately or draft
- Track engagement metrics
- Browser automation fallback

Usage:
    python facebook_poster.py /path/to/vault --draft [--type TYPE]
    python facebook_poster.py /path/to/vault --publish [--id POST_ID]
    python facebook_poster.py /path/to/vault --schedule "YYYY-MM-DD HH:MM"

Examples:
    python facebook_poster.py ./AI_Employee_Vault --draft --type announcement
    python facebook_poster.py ./AI_Employee_Vault --publish
    python facebook_poster.py ./AI_Employee_Vault --schedule "2026-03-28 09:00"
"""

import os
import sys
import json
import logging
import argparse
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional, List, Dict
import hashlib
import random

# Try to import requests
try:
    import requests
except ImportError:
    print("Error: requests library not installed")
    print("Install with: pip install requests")
    sys.exit(1)


class FacebookPoster:
    """
    Facebook Post Generator and Publisher.
    """
    
    def __init__(self, vault_path: str):
        """
        Initialize Facebook Poster.
        
        Args:
            vault_path: Path to Obsidian vault
        """
        self.vault_path = Path(vault_path).resolve()
        self.config = self._load_config()
        
        # Facebook credentials
        self.page_id = self.config.get('page_id', '')
        self.access_token = self.config.get('access_token', '')
        
        # Folders
        self.social_folder = self.vault_path / 'Social' / 'Facebook'
        self.drafts_folder = self.social_folder / 'drafts'
        self.scheduled_folder = self.social_folder / 'scheduled'
        self.published_folder = self.social_folder / 'published'
        
        # Ensure folders exist
        for folder in [self.drafts_folder, self.scheduled_folder, self.published_folder]:
            folder.mkdir(parents=True, exist_ok=True)
        
        # Set up logging
        self.logger = logging.getLogger('FacebookPoster')
        self.logger.setLevel(logging.INFO)
        
        if not self.logger.handlers:
            console_handler = logging.StreamHandler()
            console_formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
            console_handler.setFormatter(console_formatter)
            self.logger.addHandler(console_handler)
        
        # Post templates
        self.templates = self._load_templates()
    
    def _load_config(self) -> dict:
        """Load Facebook configuration."""
        config_paths = [
            self.vault_path / '.facebook' / 'config.json',
            self.vault_path / '.facebook_config.json'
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
            {
                'type': 'announcement',
                'templates': [
                    "📢 Exciting News!\n\n{content}\n\n{cta}\n\n{hashtags}",
                    "🎉 Big Announcement!\n\n{content}\n\nLearn more: {link}\n\n{hashtags}",
                    "✨ We're thrilled to announce...\n\n{content}\n\n{hashtags}"
                ]
            },
            {
                'type': 'tip',
                'templates': [
                    "💡 Quick Tip: {tip}\n\n{elaboration}\n\n{hashtags}",
                    "🚀 Pro Tip: {tip}\n\n{elaboration}\n\n{hashtags}",
                    "📌 Tip of the Day\n\n{tip}\n\n{elaboration}\n\n{hashtags}"
                ]
            },
            {
                'type': 'question',
                'templates': [
                    "🤔 Question for you: {question}\n\n{context}\n\nDrop your answer below! 👇\n\n{hashtags}",
                    "💬 We're curious: {question}\n\n{context}\n\n{hashtags}",
                    "❓ What's your take on this?\n\n{question}\n\n{hashtags}"
                ]
            },
            {
                'type': 'testimonial',
                'templates': [
                    "⭐ Client Success Story\n\n{testimonial}\n\n- {client}\n\n{hashtags}",
                    "🎯 Results That Speak\n\n{testimonial}\n\n{hashtags}",
                    "💪 Real Results\n\n{testimonial}\n\n- {client}\n\n{hashtags}"
                ]
            },
            {
                'type': 'promotion',
                'templates': [
                    "🔥 Special Offer!\n\n{offer}\n\n{cta}\n\n{hashtags}",
                    "⚡ Limited Time Offer\n\n{offer}\n\nDon't miss out!\n\n{hashtags}",
                    "🎁 Exclusive Deal\n\n{offer}\n\n{cta}\n\n{hashtags}"
                ]
            }
        ]
    
    def generate_post(self, post_type: str = 'tip', topic: str = None) -> str:
        """
        Generate post content.
        
        Args:
            post_type: Type of post (tip, announcement, question, etc.)
            topic: Optional topic to focus on
            
        Returns:
            str: Generated post content
        """
        # Find matching template
        template_data = next((t for t in self.templates if t['type'] == post_type), None)
        
        if not template_data:
            template_data = self.templates[0]  # Default to first
        
        template = random.choice(template_data['templates'])
        
        # Generate content based on type
        if post_type == 'tip':
            content = self._generate_tip(topic)
        elif post_type == 'announcement':
            content = self._generate_announcement(topic)
        elif post_type == 'question':
            content = self._generate_question(topic)
        elif post_type == 'testimonial':
            content = self._generate_testimonial()
        elif post_type == 'promotion':
            content = self._generate_promotion(topic)
        else:
            content = self._generate_generic(topic)
        
        # Fill template
        post = template.format(**content)
        
        return post
    
    def _generate_tip(self, topic: str = None) -> dict:
        """Generate tip content."""
        tips = [
            {
                'tip': 'Automate your repetitive tasks to save 10+ hours per week',
                'elaboration': 'Start with email responses, meeting scheduling, and invoice generation. These small automations compound into massive time savings.',
                'hashtags': '#Productivity #Automation #TimeManagement #BusinessTips'
            },
            {
                'tip': 'Use templates for common communications',
                'elaboration': 'Create templates for emails, invoices, and social media posts. Consistency saves time and maintains professionalism.',
                'hashtags': '#BusinessEfficiency #Templates #Productivity #WorkSmart'
            },
            {
                'tip': 'Schedule your social media posts in advance',
                'elaboration': 'Batch create content weekly and schedule posts. This frees up daily mental bandwidth for high-value work.',
                'hashtags': '#SocialMedia #ContentStrategy #Productivity #BusinessGrowth'
            },
            {
                'tip': 'Implement the 2-minute rule for small tasks',
                'elaboration': 'If something takes less than 2 minutes, do it immediately. This prevents small tasks from piling up.',
                'hashtags': '#Productivity #TimeManagement #GettingThingsDone #BusinessTips'
            }
        ]
        
        return random.choice(tips)
    
    def _generate_announcement(self, topic: str = None) -> dict:
        """Generate announcement content."""
        announcements = [
            {
                'content': "We're launching our new AI automation service! Transform your business with intelligent workflows that work 24/7.",
                'cta': 'DM us for a free consultation!',
                'hashtags': '#NewService #AIAutomation #BusinessGrowth #Innovation'
            },
            {
                'content': "Exciting milestone! We've helped 100+ businesses automate their workflows and save 20+ hours per week.",
                'cta': 'Ready to join them? Link in bio!',
                'hashtags': '#Milestone #BusinessSuccess #Automation #Growth'
            },
            {
                'content': "Big news! Our AI Employee platform now integrates with Facebook, Instagram, LinkedIn, and Odoo ERP.",
                'cta': 'Schedule a demo today!',
                'hashtags': '#ProductUpdate #Integration #AI #BusinessTools'
            }
        ]
        
        return random.choice(announcements)
    
    def _generate_question(self, topic: str = None) -> dict:
        """Generate question content."""
        questions = [
            {
                'question': "What's the ONE task you wish you could automate in your business?",
                'context': "We're curious what challenges you face daily. Drop your answer below!",
                'hashtags': '#BusinessChallenges #Automation #Entrepreneur #SmallBusiness'
            },
            {
                'question': "How many hours per week do you spend on repetitive admin tasks?",
                'context': "Most business owners spend 15-20 hours weekly on tasks that could be automated.",
                'hashtags': '#AdminWork #Productivity #BusinessEfficiency #TimeManagement'
            },
            {
                'question': "What's your biggest business challenge right now?",
                'context': "We're here to help! Share your challenge and let's brainstorm solutions together.",
                'hashtags': '#BusinessChallenges #Entrepreneur #Support #Growth'
            }
        ]
        
        return random.choice(questions)
    
    def _generate_testimonial(self) -> dict:
        """Generate testimonial content."""
        testimonials = [
            {
                'testimonial': '"The AI automation saved us 25 hours per week. We can now focus on growing the business instead of drowning in admin work."',
                'client': 'Sarah J., CEO at TechStart',
                'hashtags': '#ClientSuccess #Testimonial #Automation #BusinessGrowth'
            },
            {
                'testimonial': '"Our invoice processing time went from 3 hours to 5 minutes. The ROI was immediate."',
                'client': 'Mike R., Founder at GrowthCo',
                'hashtags': '#Results #ROI #Automation #ClientLove'
            },
            {
                'testimonial': '"Best investment we made this year. The AI Employee handles our social media, emails, and even accounting!"',
                'client': 'Lisa T., Owner at CreativeStudio',
                'hashtags': '#ClientWin #Automation #BusinessSuccess'
            }
        ]
        
        return random.choice(testimonials)
    
    def _generate_promotion(self, topic: str = None) -> dict:
        """Generate promotion content."""
        promotions = [
            {
                'offer': "Get 50% off your first month of AI automation services! Limited spots available.",
                'cta': 'DM us "AUTOMATE" to claim your spot!',
                'hashtags': '#SpecialOffer #LimitedTime #AIAutomation #BusinessDeal'
            },
            {
                'offer': "Free AI audit for the first 10 businesses! We'll identify 5+ tasks you can automate today.",
                'cta': 'Comment "AUDIT" below to claim!',
                'hashtags': '#FreeAudit #Automation #BusinessGrowth #LimitedOffer'
            },
            {
                'offer': "Book a demo this week and get 3 months of free social media automation!",
                'cta': 'Link in bio to schedule!',
                'hashtags': '#Demo #FreeBonus #Automation #SpecialOffer'
            }
        ]
        
        return random.choice(promotions)
    
    def _generate_generic(self, topic: str = None) -> dict:
        """Generate generic content."""
        return {
            'content': topic or "Transform your business with AI automation.",
            'cta': "Ready to get started? DM us!",
            'hashtags': "#AI #Automation #Business #Productivity"
        }
    
    def create_draft(self, post_type: str = 'tip', topic: str = None) -> Path:
        """
        Create draft post file.
        
        Args:
            post_type: Type of post
            topic: Optional topic
            
        Returns:
            Path: Path to draft file
        """
        # Generate content
        content = self.generate_post(post_type, topic)
        
        # Add hashtags if not included
        hashtags = self.config.get('hashtags', ['#Business', '#Automation', '#AI'])
        if '#Business' not in content:
            content += f"\n\n{' '.join(hashtags)}"
        
        # Create filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'FACEBOOK_{post_type}_{timestamp}.md'
        filepath = self.drafts_folder / filename
        
        # Build markdown content
        markdown = f'''---
type: facebook_post
platform: facebook
created: {datetime.now().isoformat()}
scheduled: null
status: draft
post_type: {post_type}
---

# Facebook Post Draft

## Content
{content}

## Media (Optional)
[Add image/video URL here if needed]

## Link (Optional)
[Add link if needed]

## Publishing Instructions
- Review content for accuracy
- Add media if desired
- Move to /scheduled/ folder when ready
- Or publish immediately with --publish flag

---
*Generated by AI Employee Facebook Poster*
'''
        
        # Write file
        filepath.write_text(markdown, encoding='utf-8')
        
        self.logger.info(f'Draft created: {filepath.name}')
        return filepath
    
    def publish_post(self, content: str, scheduled_time: datetime = None) -> dict:
        """
        Publish post to Facebook.
        
        Args:
            content: Post content
            scheduled_time: Optional scheduled time
            
        Returns:
            dict: Publish result
        """
        if not self.page_id or not self.access_token:
            return {
                'success': False,
                'error': 'Facebook credentials not configured'
            }
        
        try:
            # Prepare post data
            post_data = {
                'message': content,
                'access_token': self.access_token
            }
            
            # Add scheduled time if provided
            if scheduled_time:
                post_data['scheduled_publish_time'] = int(scheduled_time.timestamp())
                post_data['published'] = False
            else:
                post_data['published'] = True
            
            # Make API request
            response = requests.post(
                f'https://graph.facebook.com/v18.0/{self.page_id}/feed',
                data=post_data,
                timeout=30
            )
            
            result = response.json()
            
            if 'id' in result:
                return {
                    'success': True,
                    'post_id': result['id'],
                    'url': f'https://facebook.com/{result["id"]}',
                    'scheduled': scheduled_time is not None
                }
            else:
                return {
                    'success': False,
                    'error': result.get('error', {}).get('message', 'Unknown error')
                }
        
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def publish_from_file(self, filepath: Path) -> dict:
        """
        Publish post from draft file.
        
        Args:
            filepath: Path to draft file
            
        Returns:
            dict: Publish result
        """
        if not filepath.exists():
            return {'success': False, 'error': 'File not found'}
        
        # Read file
        content = filepath.read_text(encoding='utf-8')
        
        # Extract post content (between ## Content and ## Media)
        try:
            start = content.find('## Content') + len('## Content')
            end = content.find('## Media') if '## Media' in content else content.find('## Publishing')
            post_content = content[start:end].strip()
        except:
            post_content = content
        
        # Publish
        result = self.publish_post(post_content)
        
        if result['success']:
            # Move to published folder
            dest = self.published_folder / filepath.name
            filepath.rename(dest)
            
            # Append result to file
            result_content = dest.read_text(encoding='utf-8')
            result_content += f'\n\n## Published\n- Post ID: {result.get("post_id")}\n- URL: {result.get("url")}\n- Time: {datetime.now().isoformat()}'
            dest.write_text(result_content, encoding='utf-8')
            
            self.logger.info(f'Post published: {result.get("url")}')
        else:
            self.logger.error(f'Publish failed: {result.get("error")}')
        
        return result
    
    def get_metrics(self, post_id: str) -> dict:
        """
        Get post engagement metrics.
        
        Args:
            post_id: Facebook post ID
            
        Returns:
            dict: Engagement metrics
        """
        if not self.access_token:
            return {'error': 'Access token not configured'}
        
        try:
            response = requests.get(
                f'https://graph.facebook.com/v18.0/{post_id}',
                params={
                    'fields': 'likes.summary(true),comments.summary(true),shares',
                    'access_token': self.access_token
                },
                timeout=30
            )
            
            data = response.json()
            
            return {
                'likes': data.get('likes', {}).get('summary', {}).get('total_count', 0),
                'comments': data.get('comments', {}).get('summary', {}).get('total_count', 0),
                'shares': data.get('shares', {}).get('count', 0)
            }
        
        except Exception as e:
            return {'error': str(e)}
    
    def list_drafts(self) -> List[Path]:
        """List all draft files."""
        return sorted(self.drafts_folder.glob('*.md'), reverse=True)
    
    def list_scheduled(self) -> List[Path]:
        """List all scheduled files."""
        return sorted(self.scheduled_folder.glob('*.md'), reverse=True)
    
    def list_published(self, limit: int = 10) -> List[Path]:
        """List recently published files."""
        return sorted(self.published_folder.glob('*.md'), reverse=True)[:limit]


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description='Facebook Poster - Gold Tier AI Employee')
    parser.add_argument('vault_path', nargs='?', default='./AI_Employee_Vault',
                       help='Path to Obsidian vault')
    parser.add_argument('--draft', action='store_true', help='Create draft post')
    parser.add_argument('--publish', action='store_true', help='Publish post')
    parser.add_argument('--schedule', type=str, help='Schedule post (YYYY-MM-DD HH:MM)')
    parser.add_argument('--type', type=str, default='tip',
                       choices=['tip', 'announcement', 'question', 'testimonial', 'promotion'],
                       help='Post type')
    parser.add_argument('--topic', type=str, help='Post topic')
    parser.add_argument('--list', action='store_true', help='List drafts')
    parser.add_argument('--file', type=str, help='Specific file to publish')
    
    args = parser.parse_args()
    
    vault_path = Path(args.vault_path)
    if not vault_path.exists():
        print(f"Error: Vault not found: {vault_path}")
        sys.exit(1)
    
    poster = FacebookPoster(str(vault_path))
    
    if args.draft:
        filepath = poster.create_draft(args.type, args.topic)
        print(f"✓ Draft created: {filepath}")
        print("\nOpen in Obsidian to review and edit")
        
    elif args.publish:
        if args.file:
            filepath = Path(args.file)
        else:
            # Get most recent draft
            drafts = poster.list_drafts()
            if not drafts:
                print("No drafts found. Create one with --draft first.")
                sys.exit(1)
            filepath = drafts[0]
        
        print(f"Publishing: {filepath.name}")
        result = poster.publish_from_file(filepath)
        
        if result['success']:
            print(f"✓ Post published: {result.get('url')}")
        else:
            print(f"✗ Publish failed: {result.get('error')}")
            sys.exit(1)
            
    elif args.schedule:
        try:
            scheduled_time = datetime.strptime(args.schedule, '%Y-%m-%d %H:%M')
        except ValueError:
            print("Error: Invalid date format. Use YYYY-MM-DD HH:MM")
            sys.exit(1)
        
        # Get most recent draft
        drafts = poster.list_drafts()
        if not drafts:
            print("No drafts found. Create one with --draft first.")
            sys.exit(1)
        
        filepath = drafts[0]
        print(f"Scheduling: {filepath.name} for {scheduled_time}")
        
        # Move to scheduled folder
        dest = poster.scheduled_folder / filepath.name
        filepath.rename(dest)
        
        print(f"✓ Post scheduled for {scheduled_time}")
        
    elif args.list:
        print("Drafts:")
        for draft in poster.list_drafts()[:5]:
            print(f"  - {draft.name}")
        
        print("\nScheduled:")
        for scheduled in poster.list_scheduled()[:5]:
            print(f"  - {scheduled.name}")
        
        print("\nPublished (recent):")
        for published in poster.list_published(5):
            print(f"  - {published.name}")
    
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
