# MCP Facebook Server - Setup Guide

Complete guide for setting up Facebook MCP server for your AI Employee.

---

## Overview

The MCP Facebook Server provides these tools via Model Context Protocol:

| Tool | Description |
|------|-------------|
| `facebook_get_page_info` | Get your Facebook Page information |
| `facebook_get_posts` | Get recent posts from your page |
| `facebook_get_comments` | Get comments on a specific post |
| `facebook_get_messages` | Get recent page messages |
| `facebook_create_post` | Create a new text post |
| `facebook_create_post_with_image` | Create a post with an image |
| `facebook_reply_to_comment` | Reply to a comment |
| `facebook_get_insights` | Get page analytics/insights |

---

## Installation

### Step 1: Install Dependencies

```bash
cd "C:\Users\Jawaria Noor\Desktop\Personal-AI-Employee-FTEs\Personal-AI-Employee-FTEs\scripts\mcp-servers\mcp-facebook-server"

npm install
```

### Step 2: Configure Credentials

The server automatically loads credentials from:
1. `AI_Employee_Vault/.facebook/.env` (recommended)
2. `config.json` (alternative)

Your `.env` should have:
```bash
FACEBOOK_PAGE_ID=989823944224544
FACEBOOK_ACCESS_TOKEN=YOUR_TOKEN_HERE
FACEBOOK_API_VERSION=v18.0
```

### Step 3: Test Connection

```bash
node test_connection.js
```

**Expected output:**
```
✓ Configuration loaded from .env
✓ Authentication successful!
✓ Page Name: AI Employee Hackathon 0 FTEs
✓ Retrieved 1 posts
✓ Facebook connection test PASSED
```

### Step 4: Start Server

```bash
node index.js
```

**Expected output:**
```
============================================================
MCP Facebook Server - Gold Tier AI Employee
============================================================
Server running on port 8810
Facebook Page ID: 989823944224544
API Version: v18.0

Available tools:
  - facebook_get_page_info: Get information about your Facebook Page
  - facebook_get_posts: Get recent posts from your Facebook Page
  - facebook_get_comments: Get comments on a specific Facebook post
  - facebook_get_messages: Get recent messages from your Facebook Page
  - facebook_create_post: Create a new post on your Facebook Page
  - facebook_create_post_with_image: Create a new post with an image...
  - facebook_reply_to_comment: Reply to a comment on your Facebook Page
  - facebook_get_insights: Get insights/analytics for your Facebook Page

✓ Connected to Facebook successfully
✓ Page: AI Employee Hackathon 0 FTEs
```

---

## Add to Qwen Code Configuration

Add to your `%USERPROFILE%\.qwen\mcp.json`:

```json
{
  "mcpServers": {
    "facebook": {
      "command": "node",
      "args": [
        "C:/Users/Jawaria Noor/Desktop/Personal-AI-Employee-FTEs/Personal-AI-Employee-FTEs/scripts/mcp-servers/mcp-facebook-server/index.js"
      ],
      "env": {
        "FACEBOOK_CONFIG_PATH": "C:/Users/Jawaria Noor/Desktop/Personal-AI-Employee-FTEs/Personal-AI-Employee-FTEs/scripts/mcp-servers/mcp-facebook-server/config.json",
        "FACEBOOK_ENV_PATH": "C:/Users/Jawaria Noor/Desktop/Personal-AI-Employee-FTEs/Personal-AI-Employee-FTEs/AI_Employee_Vault/.facebook/.env"
      }
    }
  }
}
```

---

## Usage Examples

### Via Qwen Code

Once configured, you can use Facebook tools via Qwen:

```bash
qwen "Get my Facebook page info"
qwen "Show me recent Facebook posts"
qwen "Get comments on my latest Facebook post"
qwen "Create a Facebook post saying 'Hello from AI Employee!'"
qwen "Reply to Facebook comment with 'Thanks for your interest!'"
```

### Via MCP Client

```bash
# List available tools
python scripts/mcp-client.py call -u http://localhost:8810 -t tools/list

# Get page info
python scripts/mcp-client.py call -u http://localhost:8810 \
  -t facebook_get_page_info -p '{}'

# Get posts
python scripts/mcp-client.py call -u http://localhost:8810 \
  -t facebook_get_posts -p '{"limit": 5}'

# Create post
python scripts/mcp-client.py call -u http://localhost:8810 \
  -t facebook_create_post -p '{"message": "Hello from AI Employee!"}'
```

---

## Tool Reference

### facebook_get_page_info

Get your Facebook Page information.

**Parameters:** None

**Returns:**
```json
{
  "id": "989823944224544",
  "name": "AI Employee Hackathon 0 FTEs",
  "about": "Building autonomous AI employees",
  "username": "aiemployee",
  "website": "https://example.com"
}
```

### facebook_get_posts

Get recent posts from your page.

**Parameters:**
- `limit` (optional): Number of posts (default: 10)

**Example:**
```json
{
  "limit": 5
}
```

### facebook_get_comments

Get comments on a specific post.

**Parameters:**
- `post_id` (required): Facebook post ID
- `limit` (optional): Number of comments (default: 20)

**Example:**
```json
{
  "post_id": "989823944224544_122093455430845507",
  "limit": 10
}
```

### facebook_create_post

Create a new text post.

**Parameters:**
- `message` (required): Post content
- `link` (optional): URL to share

**Example:**
```json
{
  "message": "Exciting news about our AI Employee! #Automation #AI"
}
```

### facebook_create_post_with_image

Create a post with an image.

**Parameters:**
- `caption` (required): Post caption
- `image_url` (required): Public URL of image

**Example:**
```json
{
  "caption": "Check out our new feature!",
  "image_url": "https://example.com/image.jpg"
}
```

### facebook_reply_to_comment

Reply to a comment.

**Parameters:**
- `comment_id` (required): Facebook comment ID
- `message` (required): Reply message

**Example:**
```json
{
  "comment_id": "122093455430845507_122093520850845407",
  "message": "Thanks for your interest! DM us for details."
}
```

---

## Troubleshooting

### "Token Expired"

```
Error: Session has expired

Fix:
1. Go to: https://developers.facebook.com/tools/explorer/
2. Get new Page Access Token
3. Update AI_Employee_Vault/.facebook/.env
4. Restart server
```

### "Module node-fetch not found"

```bash
npm install
```

### "Port 8810 already in use"

Set different port:
```bash
PORT=8811 node index.js
```

### "Page not found"

- Check PAGE_ID is correct
- Ensure token has page admin access

---

## Server Management

### Start Server

```bash
node index.js
```

### Start in Background (Windows)

```bash
start /B node index.js
```

### Stop Server

Find PID:
```bash
tasklist | findstr node
```

Kill:
```bash
taskkill /F /PID <PID>
```

### Check Server Status

```bash
curl http://localhost:8810
```

---

## Security Notes

1. **Never commit .env file** - Contains sensitive token
2. **Token expires** - Refresh every 1-2 hours (or use 60-day token)
3. **Local development only** - Don't expose server to internet
4. **Use HTTPS in production** - When deploying to cloud

---

## Resources

| Resource | URL |
|----------|-----|
| Graph API Explorer | https://developers.facebook.com/tools/explorer/ |
| API Documentation | https://developers.facebook.com/docs/graph-api |
| Access Token Debugger | https://developers.facebook.com/tools/debug/access_token/ |

---

**Next Steps:**

1. ✅ Install: `npm install`
2. ✅ Test: `node test_connection.js`
3. ✅ Start: `node index.js`
4. ✅ Add to Qwen MCP config
5. ✅ Use via Qwen Code
