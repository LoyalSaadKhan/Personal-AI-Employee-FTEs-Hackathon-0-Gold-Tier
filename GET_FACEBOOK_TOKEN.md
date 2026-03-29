# How to Get a New Facebook Access Token

## Your Token Expired!

Facebook access tokens from Graph Explorer expire after **1-2 hours**.

---

## ✅ Quick Fix (Takes 2 minutes)

### Step 1: Open Graph API Explorer

Go to: **https://developers.facebook.com/tools/explorer/**

### Step 2: Get New Page Access Token

1. Click **"Get Token"** button (top right)
2. Select **"Get Page Access Token"**
3. Select your page: **"AI Employee Hackathon 0 FTEs"**
4. Click **"Continue"**
5. Click **"Done"**

### Step 3: Copy the Token

A long string will appear in the "Access Token" field at the top.

Click the **copy icon** 📋 next to it.

It looks like:
```
EAAxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx...
```

### Step 4: Update Your .env File

Open: `AI_Employee_Vault/.facebook/.env`

Replace the old token:

```bash
FACEBOOK_ACCESS_TOKEN=PASTE_YOUR_NEW_TOKEN_HERE
```

**Important:** Replace the ENTIRE token (don't just append)

### Step 5: Test It

```bash
python test_facebook_env.py
```

You should see:
```
✓ All Tests Passed!
```

---

## 📅 Get a Long-Lived Token (Lasts 60 Days)

### Option 1: Use Access Token Debugger

1. Go to: https://developers.facebook.com/tools/debug/access_token/
2. Paste your short-lived token
3. Click **"Extend Access Token"**
4. Copy the new long-lived token
5. Update your `.env` file

### Option 2: Use Graph API

1. Go to: https://developers.facebook.com/tools/explorer/
2. Get a page access token (as above)
3. Click on the token in the address bar
4. Click **"Extend Access Token"**
5. Copy the new token (valid for 60 days)

---

## 🔄 Token Expiry Schedule

| Token Type | Expires | When to Refresh |
|------------|---------|-----------------|
| Short-lived (default) | 1-2 hours | Every hour |
| Long-lived | 60 days | Every 2 months |

---

## ⚡ Quick Command to Check Token Status

```bash
python test_facebook_env.py
```

If you see:
- `✓ ACCESS_TOKEN is set` → Token is valid
- `✗ ERROR: Session has expired` → Get new token

---

## 📝 Your Current Configuration

**Page ID:** `989823944224544`  
**Page Name:** AI Employee Hackathon 0 FTEs  
**Token Status:** ⚠️ EXPIRED (needs refresh)

---

## 🚀 After Getting New Token

```bash
# 1. Test connection
python test_facebook_env.py

# 2. Start watcher (detect comments)
python scripts/watchers/facebook_watcher.py ./AI_Employee_Vault 30

# 3. Create a post
python scripts/posters/facebook_poster.py ./AI_Employee_Vault --draft --type tip

# 4. Publish
python scripts/posters/facebook_poster.py ./AI_Employee_Vault --publish
```

---

**Need Help?**

- Token not working? Make sure you copied the ENTIRE token
- Still expired? Get a fresh token from Graph Explorer
- Want 60-day token? Use "Extend Access Token" feature

---

## 🔗 Quick Links

| Resource | URL |
|----------|-----|
| Get Token | https://developers.facebook.com/tools/explorer/ |
| Extend Token | https://developers.facebook.com/tools/debug/access_token/ |
| Check Token | https://developers.facebook.com/tools/debug/accessToken/ |
