# Odoo Setup Guide - Gold Tier AI Employee

Complete guide for installing and configuring Odoo Community Edition for AI Employee integration.

---

## Overview

Odoo Community Edition provides:
- **Invoicing**: Create and send customer invoices
- **Accounting**: Track payments, bank transactions
- **CRM**: Manage customer relationships
- **Projects**: Track project progress
- **Reports**: Financial statements (P&L, Balance Sheet)

The AI Employee integrates with Odoo via JSON-RPC API to automate accounting tasks.

---

## Prerequisites

- Docker Desktop installed (Windows/Mac/Linux)
- 4GB RAM available for Odoo container
- 10GB disk space
- Admin access to install Docker containers

---

## Step 1: Start Odoo with Docker

```bash
# Navigate to docker directory
cd "C:\Users\Jawaria Noor\Desktop\Personal-AI-Employee-FTEs\Personal-AI-Employee-FTEs\docker\odoo"

# Start Odoo and PostgreSQL
docker-compose up -d

# Check status (should show 2 containers running)
docker-compose ps

# View logs (optional)
docker-compose logs -f web
```

**Wait 2-3 minutes** for Odoo to fully initialize.

---

## Step 2: Access Odoo Web Interface

1. Open browser: **http://localhost:8069**
2. You'll see the Odoo database creation screen
3. Create master password (use: `master_password_change_me` as configured)
4. Click **"Create Database"**

**Database Creation Form:**
- **Master Password**: `master_password_change_me`
- **Database Name**: `odoo_db`
- **Email**: your-email@example.com
- **Password**: `admin` (CHANGE THIS IMMEDIATELY!)
- **Language**: English (US)
- **Country**: United States
- **Currency**: US Dollar

5. Click **"Create Database"**
6. Wait 1-2 minutes for database creation

---

## Step 3: Install Accounting Modules

After logging in:

1. **Go to Apps** (top menu)
2. **Search and install**:
   - **Invoicing** (free community edition)
   - **Accounting** (if available in community)
   - **CRM** (for customer management)
   - **Projects** (optional, for project tracking)

3. **Click "Install"** on each module
4. Wait for installation to complete

---

## Step 4: Configure Odoo for AI Integration

### 4.1 Generate API Key

1. Click your **Profile Icon** (top right)
2. **My Profile** → **Preferences**
3. Scroll to **API Keys** section
4. Click **"Generate API Key"**
5. **Copy and save** the API key (you'll need it for MCP server)

### 4.2 Create Test Customer

1. Go to **Invoicing** app
2. **Customers** → **Create**
3. Fill in:
   - **Company Name**: Test Client A
   - **Email**: client@example.com
   - **Phone**: +1-234-567-8900
   - **Address**: 123 Business St, City, State 12345
4. Click **Save**

### 4.3 Create Test Product

1. Go to **Invoicing** → **Products** → **Create**
2. Fill in:
   - **Product Name**: Consulting Services
   - **Product Type**: Service
   - **Sales Price**: $150.00
   - **Taxes**: 15% (or your local rate)
3. Click **Save**

### 4.4 Configure Invoice Settings

1. Go to **Invoicing** → **Configuration** → **Settings**
2. Enable:
   - ✅ **Invoice due dates**
   - ✅ **Online payments** (optional)
   - ✅ **Automatic email reminders**
3. Click **Save**

---

## Step 5: Test Manual Invoice Creation

1. Go to **Invoicing** → **Customers** → **Create**
2. Select **Test Client A**
3. Add **Invoice Line**:
   - **Product**: Consulting Services
   - **Quantity**: 10 (hours)
   - **Price**: $150.00
   - **Total**: $1,500.00
4. Set **Due Date**: 30 days from now
5. Click **Confirm**
6. Click **Send & Print** → **Send by Email** (optional test)

---

## Step 6: Configure MCP Odoo Server

### 6.1 Create Configuration File

Create `scripts/mcp-servers/mcp-odoo-server/config.json`:

```json
{
  "odoo_url": "http://localhost:8069",
  "database": "odoo_db",
  "username": "admin",
  "password": "admin",
  "api_key": "YOUR_API_KEY_FROM_STEP_4",
  "timeout": 30,
  "retry_attempts": 3
}
```

**IMPORTANT**: Replace `YOUR_API_KEY_FROM_STEP_4` with actual API key.

### 6.2 Install MCP Server Dependencies

```bash
cd "C:\Users\Jawaria Noor\Desktop\Personal-AI-Employee-FTEs\Personal-AI-Employee-FTEs\scripts\mcp-servers\mcp-odoo-server"
npm install
```

### 6.3 Test MCP Connection

```bash
# Test Odoo connection
node test_connection.js

# Expected output:
# ✓ Connected to Odoo successfully
# ✓ Database: odoo_db
# ✓ User: admin
# ✓ Odoo version: 19.0
```

---

## Step 7: Change Default Password (CRITICAL!)

**SECURITY WARNING**: Default credentials are public knowledge. Change immediately!

1. In Odoo, click **Profile Icon** → **My Profile**
2. Click **Change Password**
3. Enter:
   - **Current Password**: `admin`
   - **New Password**: Choose strong password (12+ chars, mix of upper/lower/numbers)
4. Click **Change Password**
5. **Update config.json** with new password

---

## Step 8: Configure Qwen Code MCP Integration

Add to `%USERPROFILE%\.qwen\mcp.json`:

```json
{
  "mcpServers": {
    "odoo": {
      "command": "node",
      "args": [
        "C:/Users/Jawaria Noor/Desktop/Personal-AI-Employee-FTEs/Personal-AI-Employee-FTEs/scripts/mcp-servers/mcp-odoo-server/index.js"
      ],
      "env": {
        "ODOO_CONFIG_PATH": "C:/Users/Jawaria Noor/Desktop/Personal-AI-Employee-FTEs/Personal-AI-Employee-FTEs/scripts/mcp-servers/mcp-odoo-server/config.json"
      }
    }
  }
}
```

---

## Step 9: Test AI Integration

### Test Invoice Creation via Qwen

```bash
cd "C:\Users\Jawaria Noor\Desktop\Personal-AI-Employee-FTEs\Personal-AI-Employee-FTEs\AI_Employee_Vault"

qwen -p "Create an invoice for Test Client A for $1,500 for January consulting services, due in 30 days"
```

**Expected Flow:**
1. Qwen reads request
2. Calls Odoo MCP server
3. Creates invoice in Odoo
4. Returns invoice number: `INV/2026/0001`
5. Saves PDF to `Accounting/Invoices/`

---

## Step 10: Set Up Bank Synchronization (Optional)

For automatic bank transaction sync:

### 10.1 Configure Bank Account in Odoo

1. Go to **Invoicing** → **Configuration** → **Bank Accounts**
2. Click **Create**
3. Enter:
   - **Account Number**: Your business account
   - **Bank Name**: Your bank
   - **Account Type**: Bank
4. Click **Save**

### 10.2 Import Bank Statements

1. Go to **Invoicing** → **Customers** → **Bank Statements**
2. Click **Import**
3. Upload CSV file from your bank
4. Map columns to Odoo fields
5. Click **Import**
6. **Reconcile transactions** with invoices

---

## Docker Management Commands

### Start Odoo

```bash
docker-compose up -d
```

### Stop Odoo

```bash
docker-compose down
```

### Restart Odoo

```bash
docker-compose restart
```

### View Logs

```bash
# All logs
docker-compose logs -f

# Web container only
docker-compose logs -f web

# Database container only
docker-compose logs -f db
```

### Backup Database

```bash
# Backup PostgreSQL database
docker exec ai_employee_odoo_db pg_dump -U postgres odoo_db > backup_$(date +%Y%m%d).sql

# Backup Odoo filestore
docker cp ai_employee_odoo:/var/lib/odoo ./odoo-filestore-backup
```

### Restore Database

```bash
# Restore PostgreSQL
cat backup_20260327.sql | docker exec -i ai_employee_odoo_db psql -U postgres odoo_db

# Restore filestore
docker cp ./odoo-filestore-backup ai_employee_odoo:/var/lib/odoo
docker-compose restart
```

### Update Odoo

```bash
# Pull latest image
docker-compose pull

# Recreate containers
docker-compose up -d --force-recreate
```

---

## Troubleshooting

### Odoo Won't Start

**Check logs:**
```bash
docker-compose logs web
```

**Common issues:**
- Port 8069 already in use: Change port in docker-compose.yml
- Database not ready: Wait 30 seconds, restart web container
- Memory insufficient: Allocate more RAM to Docker

### Can't Access Web Interface

1. **Check container status:**
   ```bash
   docker-compose ps
   ```

2. **Verify port mapping:**
   ```bash
   docker port ai_employee_odoo
   ```

3. **Try localhost:8069** in different browser

4. **Check firewall** isn't blocking port 8069

### API Connection Fails

1. **Verify credentials** in config.json
2. **Check API key** is correct (regenerate if needed)
3. **Test connection:**
   ```bash
   node test_connection.js
   ```
4. **Ensure Odoo is running:**
   ```bash
   docker-compose ps
   ```

### Database Creation Fails

1. **Delete existing database:**
   ```bash
   docker-compose down -v  # WARNING: Deletes all data!
   ```

2. **Recreate:**
   ```bash
   docker-compose up -d
   ```

3. **Wait 3 minutes** before accessing

---

## Odoo Configuration for AI Employee

### Recommended Settings

**Invoicing Settings:**
- Default payment terms: 30 days
- Invoice numbering: Auto (INV/YYYY/NNNN)
- Email templates: Configure for invoice delivery

**Accounting Settings:**
- Fiscal year: January - December
- Tax configuration: Set your local rates
- Currency: USD (or local currency)

**User Preferences:**
- Timezone: Set to your local timezone
- Date format: MM/DD/YYYY or DD/MM/YYYY
- Language: English

---

## Security Best Practices

1. **Change admin password immediately** (done in Step 7)
2. **Use HTTPS in production** (see Production Deployment section)
3. **Restrict database access** to Odoo container only
4. **Regular backups** (daily recommended)
5. **Rotate API keys** every 90 days
6. **Monitor access logs** for suspicious activity
7. **Keep Odoo updated** (pull new images monthly)

---

## Production Deployment (Optional)

For cloud deployment with HTTPS:

### 1. Add Nginx Reverse Proxy

Create `docker-compose.prod.yml`:

```yaml
version: '3.8'

services:
  nginx:
    image: nginx:alpine
    container_name: odoo_nginx
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
      - ./ssl:/etc/nginx/ssl:ro
    depends_on:
      - web
    networks:
      - odoo_network

  web:
    # ... (same as before)

  db:
    # ... (same as before)
```

### 2. Configure SSL

Use Let's Encrypt for free SSL certificates:

```bash
# Install Certbot
# Follow https://certbot.eff.org/ instructions

# Generate certificate
certbot certonly --standalone -d your-domain.com

# Copy to ssl folder
cp /etc/letsencrypt/live/your-domain.com/fullchain.pem ./ssl/
cp /etc/letsencrypt/live/your-domain.com/privkey.pem ./ssl/
```

### 3. Update DNS

Point your domain to server IP:
- **A Record**: your-domain.com → server-ip

---

## Next Steps

After Odoo is configured:

1. ✅ **MCP Odoo Server**: Create and test
2. ✅ **AI Invoice Creation**: Test via Qwen Code
3. ✅ **Payment Recording**: Configure payment workflow
4. ✅ **Financial Reports**: Set up P&L, Balance Sheet
5. ✅ **CEO Briefing**: Integrate with weekly reports

---

## Resources

- **Odoo Documentation**: https://www.odoo.com/documentation
- **Odoo JSON-RPC API**: https://www.odoo.com/documentation/19.0/developer/reference/external_api.html
- **Odoo Community Forum**: https://www.odoo.com/forum/help-1
- **Docker Documentation**: https://docs.docker.com/

---

**Odoo Setup Complete!** 🎉

*Your AI Employee can now create invoices, record payments, and generate financial reports.*
