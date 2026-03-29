# Facebook Auto-Posting & Comment Detection - Complete Guide

## 🎯 Overview

Your AI Employee can:
1. **Detect new comments** on your Facebook posts automatically
2. **Auto-post content** to your Facebook page
3. **Respond to messages** from your page

All using Facebook Graph API (no Playwright needed).

---

## 📋 How It Works

### Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    AI Employee System                        │
│                                                               │
│  ┌──────────────┐         ┌──────────────┐                  │
│  │   WATCHER    │         │    POSTER    │                  │
│  │  (READ)      │         │   (WRITE)    │                  │
│  │              │         │              │                  │
│  │ • Get posts  │         │ • Create post│                  │
│  │ • Get comments│        │ • Upload image│                 │
│  │ • Get messages│        │ • Publish    │                  │
│  └──────┬───────┘         └──────┬───────┘                  │
│         │                        │                           │
└─────────┼────────────────────────┼───────────────────────────┘
          │                        │
          ▼                        ▼
┌─────────────────────────────────────────────────────────────┐
│              Facebook Graph API v18.0                        │
│  https://graph.facebook.com/v18.0/{page-id}/{endpoint}      │
└─────────────────────────────────────────────────────────────┘
```

---

## 🔍 Part 1: Detect Latest Comments (Watcher)

### How It Works

```
Every 30 seconds:
1. Call Facebook Graph API
2. Get recent posts from your page
3. For each post, get comments
4. Check if comment is new (not seen before)
5. Create action file for new comments
```

### API Calls Made

#### 1. Get Recent Posts
```
GET https://graph.facebook.com/v18.0/989823944224544/posts
    ?access_token=YOUR_TOKEN
    &limit=10
    &fields=id,message,created_time
```

**What you get back:**
```json
{
  "data": [
    {
      "id": "989823944224544_122093455430845507",
      "message": "Exciting AI Employee update!",
      "created_time": "2026-03-27T15:29:00+0000"
    }
  ]
}
```

#### 2. Get Comments on Each Post
```
GET https://graph.facebook.com/v18.0/989823944224544_122093455430845507/comments
    ?access_token=YOUR_TOKEN
    &fields=id,from,message,created_time
```

**What you get back:**
```json
{
  "data": [
    {
      "id": "comment_123456",
      "from": {"name": "John Smith"},
      "message": "This is amazing! How do I get started?",
      "created_time": "2026-03-27T15:35:00+0000"
    }
  ]
}
```

### Action File Created

For each NEW comment, creates:

```markdown
---
type: facebook_comment
from: John Smith
received: 2026-03-27T15:35:00
priority: high
facebook_id: comment_123456
post_url: https://facebook.com/...
---

# Facebook Comment

**From:** John Smith
**Message:** This is amazing! How do I get started?

## Suggested Actions
- [ ] Reply to comment
- [ ] Provide helpful information
```

### Run the Watcher

```bash
cd "C:\Users\Jawaria Noor\Desktop\Personal-AI-Employee-FTEs\Personal-AI-Employee-FTEs"

# Load .env and run watcher
python scripts/watchers/facebook_watcher.py ./AI_Employee_Vault 30
```

**What happens:**
- Checks every 30 seconds
- Creates files in: `AI_Employee_Vault/Needs_Action/facebook/`
- Tracks seen comments (won't create duplicates)

---

## ✍️ Part 2: Auto-Posting to Facebook (Poster)

### How It Works

```
1. Generate post content (AI or template)
2. If image: Upload to Facebook
3. Publish to page feed
4. Get post ID back
```

### API Calls Made

#### For Text Posts
```
POST https://graph.facebook.com/v18.0/989823944224544/feed
    ?access_token=YOUR_TOKEN
    &message=Your post content here
    &published=true
```

**Response:**
```json
{
  "id": "989823944224544_122093455430845507"
}
```

#### For Image Posts
```
Step 1: Create media container
POST https://graph.facebook.com/v18.0/989823944224544/media
    ?access_token=YOUR_TOKEN
    &image_url=https://example.com/image.jpg
    &caption=Post caption here

Step 2: Publish
POST https://graph.facebook.com/v18.0/989823944224544/media_publish
    ?access_token=YOUR_TOKEN
    &creation_id=CONTAINER_ID_FROM_STEP_1
```

### Post Templates Available

```python
# Tip Post
💡 Quick Tip: Automate your repetitive tasks

Start with email responses, meeting scheduling, and invoice generation.

#Automation #Productivity #BusinessTips

# Question Post
🤔 Question for you: What's the ONE task you wish you could automate?

Drop your answer below! 👇

#BusinessChallenges #Automation #Entrepreneur

# Announcement Post
📢 Exciting News!

We're launching our new AI automation service!

DM us for a free consultation!

#NewService #AI #Automation
```

### Run the Poster

```bash
# Create a draft
python scripts/posters/facebook_poster.py ./AI_Employee_Vault --draft --type tip

# Review draft (opens in editor)
# File created: AI_Employee_Vault/Social/Facebook/drafts/FACEBOOK_tip_*.md

# Publish
python scripts/posters/facebook_poster.py ./AI_Employee_Vault --publish
```

---

## 🔧 Step-by-Step Setup

### Step 1: Verify Your `.env` File

Your `.env` file should have:

```bash
# AI_Employee_Vault/.facebook/.env

FACEBOOK_PAGE_ID=989823944224544
FACEBOOK_ACCESS_TOKEN=EAALGArUltjIBREbBJ2aBwj52uy8wpzrJ9iTsmF9MZC3UcRuoxYzAzcseKwVZAbWsUwzKizaZBsOCTgFpvCSz5oRJLMISRuE5oCzz6ubEZBqPwtTA4ZCRVnO3TWkoIIV28SZB4GE86vFedBHfudJUzgZCHmegZCfdl4nhHYgnjF0cP8csgogxcR0nN4tPZB3lnzWqJmjCv2uA01Ql9g02MfK1eZA98t3zbuA5ZBTR0TNqrGV
FACEBOOK_API_VERSION=v18.0
FACEBOOK_CHECK_INTERVAL=30
```

### Step 2: Test Connection

```bash
cd "C:\Users\Jawaria Noor\Desktop\Personal-AI-Employee-FTEs\Personal-AI-Employee-FTEs"

python test_facebook_api.py
```

**Expected output:**
```
============================================================
Facebook Graph API Connection Test
============================================================

Test 1: Getting Page Info...
Status: 200
✓ Page Name: AI Employee Hackathon 0 FTEs
✓ Username: N/A

Test 2: Getting Recent Posts...
Status: 200
✓ Retrieved 1 posts
  1. [No text]...

============================================================
Test Complete
============================================================
```

### Step 3: Start Watcher (Detect Comments)

```bash
python scripts/watchers/facebook_watcher.py ./AI_Employee_Vault 30
```

**What to expect:**
- Runs continuously
- Checks every 30 seconds
- Creates action files when new comments found
- Press `Ctrl+C` to stop

### Step 4: Test Auto-Posting

```bash
# Create draft post
python scripts/posters/facebook_poster.py ./AI_Employee_Vault --draft --type tip

# Check the draft
type AI_Employee_Vault\Social\Facebook\drafts\FACEBOOK_tip_*.md

# Publish it
python scripts/posters/facebook_poster.py ./AI_Employee_Vault --publish
```

**Expected output:**
```
✓ Post published: https://facebook.com/989823944224544_122093455430845507
```

---

## 📊 Complete Workflow Example

### Scenario: Customer asks about pricing

```
1. Customer comments on your post:
   "What are your pricing plans?"

2. Watcher detects it (within 30 seconds):
   - Creates: Needs_Action/facebook/FACEBOOK_comment_*.md
   - Priority: HIGH (contains "pricing")

3. Orchestrator processes it:
   - Reads comment
   - Creates response plan
   - Creates approval request

4. You review and approve:
   - Move file to Approved/

5. Auto-reply posted:
   "Hi! Thanks for your interest. We offer custom plans starting at $500/month. 
    DM us for a free consultation!"
```

---

## 🔐 Permissions Required

### For Reading Comments (Watcher)

| Permission | What it does | Status |
|------------|--------------|--------|
| `pages_read_engagement` | Read posts & comments | ✅ Auto-approved |
| `pages_read_user_content` | Read messages | ⚠️ Review needed |

### For Posting (Poster)

| Permission | What it does | Status |
|------------|--------------|--------|
| `pages_manage_posts` | Create posts | ⚠️ Review needed |
| `publish_to_groups` | Post to groups | ⚠️ Review needed |

### Your Current Token

Your token has these permissions (as page admin):
- ✅ Read posts
- ✅ Read comments  
- ✅ Create posts
- ✅ Read messages

**Note:** As page admin, you can use all permissions without Facebook review!

---

## 🛠️ Helper Scripts

### 1. Test Connection
```bash
python test_facebook_api.py
```

### 2. Get Page Info
```bash
python -c "
from facebook_graph_api import FacebookClient
client = FacebookClient.from_env()
print(f'Page: {client.get_page_info()}')
"
```

### 3. Check Recent Comments
```bash
python -c "
from facebook_graph_api import FacebookClient
client = FacebookClient.from_env()
comments = client.get_recent_comments(limit=10)
for c in comments:
    print(f'{c[\"from\"][\"name\"]}: {c[\"message\"][:50]}')
"
```

### 4. Post Test Message
```bash
python -c "
from facebook_graph_api import FacebookClient
client = FacebookClient.from_env()
result = client.post_message('Test post from AI Employee')
print(f'Posted: {result[\"url\"]}')
"
```

---

## 📁 File Structure

```
AI_Employee_Vault/
├── .facebook/
│   ├── .env                    # Your credentials
│   ├── config.json             # Settings
│   └── session.json            # Processed items
│
├── Needs_Action/
│   └── facebook/               # New comments/messages
│       ├── FACEBOOK_comment_*.md
│       └── FACEBOOK_message_*.md
│
├── Social/
│   └── Facebook/
│       ├── drafts/             # Posts to review
│       ├── scheduled/          # Posts to publish later
│       └── published/          # Already posted
│
└── Logs/
    └── facebook_*.log          # Activity logs
```

---

## 🚀 Quick Start Commands

### Start Everything

```bash
# Terminal 1: Start watcher (detect comments)
python scripts/watchers/facebook_watcher.py ./AI_Employee_Vault 30

# Terminal 2: Start orchestrator (process comments)
python scripts/orchestrators/orchestrator_gold.py ./AI_Employee_Vault 60
```

### Create & Post Content

```bash
# Generate AI post
python scripts/posters/facebook_poster.py ./AI_Employee_Vault --draft --type tip

# Review and publish
python scripts/posters/facebook_poster.py ./AI_Employee_Vault --publish
```

### Monitor Activity

```bash
# Check new comments
dir AI_Employee_Vault\Needs_Action\facebook

# Check published posts
dir AI_Employee_Vault\Social\Facebook\published
```

---

## ❓ Troubleshooting

### "Token Expired"
```bash
# Get new token from:
https://developers.facebook.com/tools/explorer/

# Update .env file
FACEBOOK_ACCESS_TOKEN=new_token_here
```

### "No Comments Found"
- Make sure posts have comments
- Check token has `pages_read_engagement`
- Run: `python test_facebook_api.py`

### "Post Failed"
- Check token has `pages_manage_posts`
- Image URL must be publicly accessible
- Post content can't be empty

---

## 📚 Resources

| Resource | URL |
|----------|-----|
| Graph API Explorer | https://developers.facebook.com/tools/explorer/ |
| API Documentation | https://developers.facebook.com/docs/graph-api |
| Your Page | https://facebook.com/989823944224544 |
| Access Token Debugger | https://developers.facebook.com/tools/debug/access_token/ |

---

**Need Help?**

1. Check `.env` file has correct values
2. Run `python test_facebook_api.py`
3. Check logs in `AI_Employee_Vault/Logs/`
