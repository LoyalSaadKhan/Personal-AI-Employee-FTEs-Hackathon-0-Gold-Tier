# Facebook MCP Server - Complete Guide

## ✅ Installation Complete!

Your Facebook MCP Server is now set up and ready to use.

---

## 📦 What Was Created

```
scripts/mcp-servers/mcp-facebook-server/
├── index.js                 # Main MCP server
├── package.json             # Node.js dependencies
├── config.example.json      # Configuration template
├── test_connection.js       # Connection test script
├── README.md                # Setup guide
└── FACEBOOK_MCP_SERVER.md   # This file
```

---

## 🚀 Quick Start

### 1. Start the Server

```bash
cd "C:\Users\Jawaria Noor\Desktop\Personal-AI-Employee-FTEs\Personal-AI-Employee-FTEs\scripts\mcp-servers\mcp-facebook-server"

node index.js
```

**Server will run on port 8810**

### 2. Test Connection

```bash
node test_connection.js
```

**Expected output:**
```
✓ Authentication successful!
✓ Page Name: AI Employee Hackathon 0 FTEs
✓ Retrieved 3 posts
✓ Facebook connection test PASSED
```

### 3. Add to Qwen MCP Config

Add to `%USERPROFILE%\.qwen\mcp.json`:

```json
{
  "mcpServers": {
    "facebook": {
      "command": "node",
      "args": [
        "C:/Users/Jawaria Noor/Desktop/Personal-AI-Employee-FTEs/Personal-AI-Employee-FTEs/scripts/mcp-servers/mcp-facebook-server/index.js"
      ]
    }
  }
}
```

---

## 🛠️ Available Tools

| Tool | Description |
|------|-------------|
| `facebook_get_page_info` | Get your Facebook Page info |
| `facebook_get_posts` | Get recent posts |
| `facebook_get_comments` | Get comments on a post |
| `facebook_get_messages` | Get page messages |
| `facebook_create_post` | Create a text post |
| `facebook_create_post_with_image` | Create post with image |
| `facebook_reply_to_comment` | Reply to comment |
| `facebook_get_insights` | Get analytics |

---

## 💬 Usage Examples

### Via Qwen Code

```bash
qwen "Get my Facebook page information"
qwen "Show me recent Facebook posts"
qwen "Get comments on my latest Facebook post"
qwen "Create a Facebook post about AI automation"
qwen "Reply to the latest Facebook comment"
```

### Example Qwen Session

```
You: Get my Facebook page info

Qwen (via MCP):
{
  "id": "989823944224544",
  "name": "AI Employee Hackathon 0 FTEs",
  "about": "Building autonomous AI employees"
}

You: Create a Facebook post saying "Hello from AI Employee!"

Qwen (via MCP):
{
  "success": true,
  "post_id": "989823944224544_122093455430845507",
  "url": "https://facebook.com/989823944224544_122093455430845507"
}
```

---

## 📊 How It Works

```
┌─────────────────────────────────────────────────────────────┐
│                    Qwen Code                                 │
│                      │                                       │
│                      │ MCP Protocol                          │
│                      ▼                                       │
│  ┌──────────────────────────────────────────────────────┐   │
│  │           MCP Facebook Server (port 8810)             │   │
│  │                                                        │   │
│  │  Tools:                                                │   │
│  │  • facebook_get_page_info                             │   │
│  │  • facebook_get_posts                                 │   │
│  │  • facebook_create_post                               │   │
│  │  • etc...                                             │   │
│  └──────────────────────────────────────────────────────┘   │
│                      │                                       │
│                      │ HTTP Requests                         │
│                      ▼                                       │
└─────────────────────────────────────────────────────────────┘
         │
         │ Facebook Graph API
         ▼
┌─────────────────────────────────────────────────────────────┐
│              Facebook Graph API v18.0                        │
│  https://graph.facebook.com/v18.0/{page-id}/{endpoint}      │
└─────────────────────────────────────────────────────────────┘
```

---

## 🔧 Configuration

### Credentials Location

Server loads from (in order):
1. `AI_Employee_Vault/.facebook/.env` ✅ (you have this)
2. `config.json` (optional)

### Your Current Config

```
Page ID: 989823944224544
Page Name: AI Employee Hackathon 0 FTEs
API Version: v18.0
Token: ✓ Valid (242 chars)
```

---

## 🧪 Testing

### Test Each Tool

```bash
# Using MCP client
python scripts/mcp-client.py call -u http://localhost:8810 \
  -t facebook_get_page_info -p '{}'

# Get posts
python scripts/mcp-client.py call -u http://localhost:8810 \
  -t facebook_get_posts -p '{"limit": 5}'

# Create post
python scripts/mcp-client.py call -u http://localhost:8810 \
  -t facebook_create_post -p '{"message": "Test post from MCP!"}'
```

---

## 📁 Integration with AI Employee

### Workflow

```
1. Facebook Watcher detects new comment
   ↓
2. Creates action file in Needs_Action/facebook/
   ↓
3. Orchestrator processes file
   ↓
4. Creates response plan
   ↓
5. Calls MCP Facebook Server to reply
   ↓
6. Logs action and moves to Done/
```

### Example Code

```python
# In your orchestrator or poster scripts
import requests

def reply_to_facebook_comment(comment_id, message):
    """Use MCP server to reply to comment"""
    
    mcp_request = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {
            "name": "facebook_reply_to_comment",
            "arguments": {
                "comment_id": comment_id,
                "message": message
            }
        }
    }
    
    response = requests.post(
        'http://localhost:8810',
        json=mcp_request
    )
    
    result = response.json().get('result', {})
    return result
```

---

## 🔐 Security

### Token Management

- **Current token expires:** 1-2 hours (short-lived)
- **Get long-lived token:** https://developers.facebook.com/tools/debug/access_token/
- **Long-lived expires:** 60 days

### Best Practices

1. ✅ Never commit .env file
2. ✅ Use local server only (don't expose to internet)
3. ✅ Rotate tokens regularly
4. ✅ Use HTTPS in production

---

## 🐛 Troubleshooting

### "Token Expired"

```
Error: Session has expired

Fix:
1. Go to: https://developers.facebook.com/tools/explorer/
2. Get new Page Access Token
3. Update AI_Employee_Vault/.facebook/.env
4. Restart server: node index.js
```

### "Port 8810 already in use"

```bash
# Use different port
PORT=8811 node index.js

# Update Qwen config with new port
```

### "Module not found"

```bash
npm install
```

---

## 📚 Resources

| Resource | URL |
|----------|-----|
| MCP Server Code | `scripts/mcp-servers/mcp-facebook-server/index.js` |
| Setup Guide | `scripts/mcp-servers/mcp-facebook-server/README.md` |
| Graph API Docs | https://developers.facebook.com/docs/graph-api |
| Get Token | https://developers.facebook.com/tools/explorer/ |

---

## ✅ Checklist

- [x] MCP Facebook Server created
- [x] Dependencies installed
- [x] Connection tested successfully
- [x] Server can start
- [ ] Add to Qwen MCP config
- [ ] Test with Qwen Code
- [ ] Integrate with orchestrator

---

**Next Steps:**

1. **Start server:** `node index.js`
2. **Add to Qwen config:** See above
3. **Test with Qwen:** `qwen "Get my Facebook page info"`

---

**Server Status:** ✅ Ready to use!
