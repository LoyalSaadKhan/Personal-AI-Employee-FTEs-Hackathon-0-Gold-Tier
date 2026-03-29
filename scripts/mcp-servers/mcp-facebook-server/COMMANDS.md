# Facebook MCP Server - Command Reference

Complete list of all commands with examples.

---

## 🚀 Start Server

```bash
cd "C:\Users\Jawaria Noor\Desktop\Personal-AI-Employee-FTEs\Personal-AI-Employee-FTEs\scripts\mcp-servers\mcp-facebook-server"

node index.js
```

**Server runs on port 8810**

---

## 📋 All Available Commands

### 1. Get Page Information

**Via Qwen:**
```bash
qwen "Get my Facebook page information"
```

**Via Python Client:**
```bash
python facebook_mcp_client.py page_info
```

**Via MCP Protocol:**
```bash
curl -X POST http://localhost:8810 \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 1,
    "method": "tools/call",
    "params": {
      "name": "facebook_get_page_info",
      "arguments": {}
    }
  }'
```

**Expected Response:**
```json
{
  "id": "989823944224544",
  "name": "AI Employee Hackathon 0 FTEs",
  "about": "Building autonomous AI employees"
}
```

---

### 2. Get Recent Posts

**Via Qwen:**
```bash
qwen "Show me my recent Facebook posts"
```

**Via Python Client:**
```bash
python facebook_mcp_client.py posts
```

**Via MCP Protocol:**
```bash
curl -X POST http://localhost:8810 \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 1,
    "method": "tools/call",
    "params": {
      "name": "facebook_get_posts",
      "arguments": {"limit": 10}
    }
  }'
```

**Expected Response:**
```json
{
  "data": [
    {
      "id": "989823944224544_122093455430845507",
      "message": "📌 Tip of the Day - Automate your tasks!",
      "created_time": "2026-03-27T15:29:00+0000"
    }
  ]
}
```

---

### 3. Get Comments on a Post

**Via Qwen:**
```bash
qwen "Get comments on Facebook post 989823944224544_122093455430845507"
```

**Via Python Client:**
```bash
python facebook_mcp_client.py comments 989823944224544_122093455430845507
```

**Via MCP Protocol:**
```bash
curl -X POST http://localhost:8810 \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 1,
    "method": "tools/call",
    "params": {
      "name": "facebook_get_comments",
      "arguments": {
        "post_id": "989823944224544_122093455430845507"
      }
    }
  }'
```

**Expected Response:**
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

---

### 4. Get Page Messages

**Via Qwen:**
```bash
qwen "Get my recent Facebook messages"
```

**Via Python Client:**
```bash
python facebook_mcp_client.py messages
```

**Via MCP Protocol:**
```bash
curl -X POST http://localhost:8810 \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 1,
    "method": "tools/call",
    "params": {
      "name": "facebook_get_messages",
      "arguments": {"limit": 10}
    }
  }'
```

---

### 5. Create a Text Post

**Via Qwen:**
```bash
qwen "Create a Facebook post saying 'Hello from AI Employee!'"
```

**Via Python Client:**
```bash
python facebook_mcp_client.py create "Hello from AI Employee!"
```

**Via MCP Protocol:**
```bash
curl -X POST http://localhost:8810 \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 1,
    "method": "tools/call",
    "params": {
      "name": "facebook_create_post",
      "arguments": {
        "message": "Hello from AI Employee!"
      }
    }
  }'
```

**Expected Response:**
```json
{
  "success": true,
  "post_id": "989823944224544_122093455430845507",
  "url": "https://facebook.com/989823944224544_122093455430845507"
}
```

---

### 6. Create Post with Image

**Via Qwen:**
```bash
qwen "Create a Facebook post with image https://example.com/image.jpg and caption 'Check this out!'"
```

**Via MCP Protocol:**
```bash
curl -X POST http://localhost:8810 \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 1,
    "method": "tools/call",
    "params": {
      "name": "facebook_create_post_with_image",
      "arguments": {
        "caption": "Check this out!",
        "image_url": "https://example.com/image.jpg"
      }
    }
  }'
```

---

### 7. Reply to a Comment

**Via Qwen:**
```bash
qwen "Reply to Facebook comment comment_123456 with 'Thanks for your interest!'"
```

**Via Python Client:**
```bash
python facebook_mcp_client.py reply comment_123456 "Thanks for your interest!"
```

**Via MCP Protocol:**
```bash
curl -X POST http://localhost:8810 \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 1,
    "method": "tools/call",
    "params": {
      "name": "facebook_reply_to_comment",
      "arguments": {
        "comment_id": "comment_123456",
        "message": "Thanks for your interest!"
      }
    }
  }'
```

**Expected Response:**
```json
{
  "success": true,
  "comment_id": "reply_789012"
}
```

---

### 8. Get Page Insights (Analytics)

**Via Qwen:**
```bash
qwen "Show me my Facebook page insights"
```

**Via Python Client:**
```bash
python facebook_mcp_client.py insights
```

**Via MCP Protocol:**
```bash
curl -X POST http://localhost:8810 \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 1,
    "method": "tools/call",
    "params": {
      "name": "facebook_get_insights",
      "arguments": {}
    }
  }'
```

---

## 🧪 Quick Test Script

Run this to test all commands:

```bash
# Test connection
python facebook_mcp_client.py page_info

# Test posts
python facebook_mcp_client.py posts

# Test messages
python facebook_mcp_client.py messages
```

---

## 📝 Complete Workflow Example

### Scenario: Respond to Customer Inquiry

```bash
# Step 1: Get recent posts
python facebook_mcp_client.py posts

# Step 2: Get comments on latest post
python facebook_mcp_client.py comments 989823944224544_122093455430845507

# Step 3: Reply to a comment
python facebook_mcp_client.py reply comment_123456 "Thanks for asking! Check your DM for details."

# Step 4: Create a new post with announcement
python facebook_mcp_client.py create "📢 Exciting news! Our AI Employee now supports Facebook integration. #Automation #AI"
```

---

## 🔧 Troubleshooting

### "Cannot connect to MCP server"

```bash
# Make sure server is running
node index.js

# Check server is listening
curl http://localhost:8810
```

### "Token expired"

```bash
# Update your .env file
# AI_Employee_Vault/.facebook/.env
FACEBOOK_ACCESS_TOKEN=new_token_here

# Restart server
# Ctrl+C to stop, then:
node index.js
```

### "Command not found"

Make sure you're in the right directory:
```bash
cd "C:\Users\Jawaria Noor\Desktop\Personal-AI-Employee-FTEs\Personal-AI-Employee-FTEs\scripts\mcp-servers\mcp-facebook-server"
```

---

## 📚 Quick Reference Card

| Command | Qwen | Python Client | MCP Tool |
|---------|------|---------------|----------|
| **Page Info** | `qwen "Get page info"` | `page_info` | `facebook_get_page_info` |
| **Posts** | `qwen "Get posts"` | `posts` | `facebook_get_posts` |
| **Comments** | `qwen "Get comments on <id>"` | `comments <id>` | `facebook_get_comments` |
| **Messages** | `qwen "Get messages"` | `messages` | `facebook_get_messages` |
| **Create Post** | `qwen "Create post..."` | `create "msg"` | `facebook_create_post` |
| **Reply** | `qwen "Reply to comment..."` | `reply <id> "msg"` | `facebook_reply_to_comment` |
| **Insights** | `qwen "Get insights"` | `insights` | `facebook_get_insights` |

---

**Ready to use!** 🚀

Start server: `node index.js`  
Then use any command above!
