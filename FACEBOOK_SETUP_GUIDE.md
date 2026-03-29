# Facebook Integration Setup Guide

## Quick Setup for Facebook Page Integration

### Step 1: Get Your Facebook Page ID

1. Go to your Facebook Page
2. Click **About** in the left menu
3. Scroll down to find **Page ID** (it's a number like 123456789012345)
4. Copy this number

**Alternative method:**
- Go to: https://findmyfbid.in/
- Select your page
- Copy the Page ID

### Step 2: Get Facebook Access Token

#### Option A: Using Graph API Explorer (Recommended for Testing)

1. Go to: https://developers.facebook.com/tools/explorer/

2. Click **Get Token** → **Get Page Access Token**

3. Select your page from the list

4. Click **Continue** and grant permissions

5. Required permissions:
   - `pages_manage_posts` - Create and manage posts
   - `pages_read_engagement` - Read comments and messages
   - `pages_read_user_content` - Read page content

6. Copy the **Access Token** (long string starting with "EAA...")

#### Option B: Using Meta Business Suite

1. Go to: https://business.facebook.com/

2. Select your business account

3. Go to **Settings** → **System Users**

4. Click **Add** → Create new system user

5. Assign permissions for your page

6. Generate access token with required permissions

### Step 3: Configure config.json

Edit `AI_Employee_Vault/.facebook/config.json`:

```json
{
  "page_id": "123456789012345",
  "access_token": "EAAxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
  "check_interval": 60,
  "priority_keywords": ["urgent", "asap", "invoice", "payment", "pricing", "buy"]
}
```

### Step 4: Test Connection

```bash
python scripts/watchers/facebook_watcher.py ./AI_Employee_Vault 60
```

You should see:
```
Facebook Watcher - Gold Tier AI Employee
Page ID: 123456789012345
Check interval: 60s
Press Ctrl+C to stop
```

---

## Important Notes

### Token Expiration

- **Short-lived tokens** (from Graph Explorer) expire in ~1 hour
- **Long-lived tokens** expire in ~60 days

### Getting Long-Lived Token

1. Go to: https://developers.facebook.com/tools/debug/access_token/

2. Paste your short-lived token

3. Click **Extend Access Token**

4. Copy the new long-lived token

### Token Permissions Required

| Permission | Purpose |
|------------|---------|
| `pages_manage_posts` | Create and publish posts |
| `pages_read_engagement` | Read comments, reactions |
| `pages_read_user_content` | Read page messages |
| `pages_show_list` | List pages you manage |

---

## Alternative: Use Environment Variables

Instead of config.json, you can use environment variables:

### Windows (PowerShell)

```powershell
$env:FACEBOOK_PAGE_ID="123456789012345"
$env:FACEBOOK_ACCESS_TOKEN="EAAxxxxxxxxx"

python scripts/watchers/facebook_watcher.py ./AI_Employee_Vault 60
```

### Windows (Command Prompt)

```cmd
set FACEBOOK_PAGE_ID=123456789012345
set FACEBOOK_ACCESS_TOKEN=EAAxxxxxxxxx

python scripts/watchers/facebook_watcher.py ./AI_Employee_Vault 60
```

---

## Troubleshooting

### "Invalid Page ID"

- Make sure Page ID is a number (no quotes needed in JSON)
- Verify you're admin of the page

### "Invalid Access Token"

- Token may have expired - get a new one
- Check token has required permissions
- Ensure token wasn't copied with extra spaces

### "Permissions Error"

- Token missing required permissions
- Re-authorize with all required permissions
- Check page hasn't restricted your access

### "Rate Limit Exceeded"

- Facebook limits API calls
- Increase check_interval to 120 or more
- Wait 1 hour and try again

---

## For Production Use

For a production setup, consider:

1. **Facebook App**: Create a proper Facebook App
2. **App Secret**: Store securely in environment variables
3. **Token Refresh**: Implement automatic token refresh
4. **Webhooks**: Use webhooks instead of polling for real-time

### Create Facebook App

1. Go to: https://developers.facebook.com/

2. Click **My Apps** → **Create App**

3. Select **Business** as app type

4. Fill in app details

5. Add **Facebook Login** product

6. Configure OAuth redirect URI

7. Get App ID and App Secret

---

## Testing Without Real Credentials

For testing the watcher without Facebook credentials:

```bash
# Create a test action file manually
echo "---
type: facebook_message
from: Test User
received: 2026-03-27T10:30:00Z
priority: high
status: pending
---

# Test Facebook Message

**From:** Test User
**Message:** This is a test message for AI Employee

## Suggested Actions
- [ ] Reply to message
" > AI_Employee_Vault/Needs_Action/facebook/TEST_FACEBOOK_001.md
```

Then run the orchestrator to process it:

```bash
python scripts/orchestrators/orchestrator_gold.py ./AI_Employee_Vault 60
```

---

**Next Steps:**
1. Get your Page ID and Access Token
2. Update config.json
3. Run the Facebook watcher
4. Monitor Needs_Action/facebook/ for new items
