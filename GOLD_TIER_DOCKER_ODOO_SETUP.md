# Gold Tier: Docker + Odoo Configuration Guide

Complete setup guide for running Odoo ERP with Docker for AI Employee Gold Tier.

---

## 📋 Overview

This guide walks you through setting up Odoo Community Edition 19.0 using Docker, which is required for the Gold Tier AI Employee implementation.

**What You'll Get:**
- Odoo ERP running locally via Docker
- PostgreSQL database for data storage
- MCP server integration for AI Employee
- Automated invoice creation and payment tracking
- Financial reporting capabilities

---

## 🚀 Quick Start (5 Minutes)

### Step 1: Verify Prerequisites

```bash
# Check Docker is installed
docker --version
# Should show: Docker version 24.x or higher

docker-compose --version
# Should show: Docker Compose version 2.x or higher
```

### Step 2: Start Odoo

```bash
# Navigate to Docker Odoo folder
cd "C:\Users\Jawaria Noor\Desktop\Personal-AI-Employee-FTEs\Personal-AI-Employee-FTEs\docker\odoo"

# Quick start (use the batch file)
start-odoo.bat

# Or manually:
docker-compose up -d
```

### Step 3: Access Odoo

1. Open browser: **http://localhost:8069**
2. Wait 2-3 minutes for first startup
3. Create database:
   - **Master Password**: `master_admin_secure_456`
   - **Database Name**: `odoo_db`
   - **Email**: `admin`
   - **Password**: `admin`
   - **Language**: English (US)
   - **Country**: United States
   - **Currency**: US Dollar

### Step 4: Install Accounting Modules

1. Go to **Apps** (top menu)
2. Search and install:
   - **Invoicing**
   - **Accounting** (if available)
   - **CRM** (optional)
3. Wait for installation

### Step 5: Change Admin Password

⚠️ **CRITICAL SECURITY STEP**

1. Click **Profile Icon** (top right)
2. **My Profile** → **Preferences**
3. Change password from `admin` to a strong password
4. Save the new password

### Step 6: Generate API Key

1. Still in **My Profile** → **Preferences**
2. Scroll to **API Keys** section
3. Click **Generate API Key**
4. **Copy and save** the API key

---

## 🔧 Configure MCP Odoo Server

### Update Configuration

Edit `scripts/mcp-servers/mcp-odoo-server/config.json`:

```json
{
  "odoo_url": "http://localhost:8069",
  "database": "odoo_db",
  "username": "admin",
  "password": "YOUR_NEW_PASSWORD",
  "api_key": "YOUR_GENERATED_API_KEY",
  "timeout": 30000,
  "retry_attempts": 3
}
```

### Test Connection

```bash
cd "C:\Users\Jawaria Noor\Desktop\Personal-AI-Employee-FTEs\Personal-AI-Employee-FTEs\scripts\mcp-servers\mcp-odoo-server"
node test_connection.js
```

**Expected Output:**
```
✓ Connected to Odoo successfully
✓ Database: odoo_db
✓ User: admin
✓ Odoo version: 19.0
```

---

## 📁 File Structure

```
Personal-AI-Employee-FTEs/
├── docker/
│   └── odoo/
│       ├── docker-compose.yml          # Docker configuration
│       ├── init.sql                    # Database initialization
│       ├── .env                        # Environment variables
│       ├── .env.example                # Example environment file
│       ├── README.md                   # Detailed documentation
│       ├── start-odoo.bat              # Quick start script
│       ├── stop-odoo.bat               # Stop script
│       ├── .gitignore                  # Git ignore rules
│       └── odoo-config/
│           └── odoo.conf               # Odoo server configuration
│
├── scripts/
│   └── mcp-servers/
│       └── mcp-odoo-server/
│           ├── index.js                # MCP server implementation
│           ├── package.json            # Node dependencies
│           ├── config.json             # Your configuration
│           ├── config.example.json     # Example configuration
│           └── test_connection.js      # Connection test
│
└── AI_Employee_Vault/
    └── .odoo/
        └── config.json                 # Vault Odoo configuration
```

---

## 🧪 Test AI Employee Integration

### Test 1: Create Invoice via Qwen Code

```bash
cd "C:\Users\Jawaria Noor\Desktop\Personal-AI-Employee-FTEs\Personal-AI-Employee-FTEs\AI_Employee_Vault"

qwen -p "Create an invoice for Test Client A for $1,500 for consulting services, due in 30 days"
```

**Expected Flow:**
1. Qwen reads your request
2. Calls Odoo MCP server
3. Creates invoice in Odoo
4. Returns: `Invoice INV/2026/0001 created successfully`

### Test 2: Verify in Odoo

1. Open http://localhost:8069
2. Log in with your credentials
3. Go to **Invoicing** → **Customers** → **Invoices**
4. Verify the invoice was created

### Test 3: Generate Financial Report

```bash
qwen -p "Get the profit and loss statement for this month from Odoo"
```

---

## 🛠️ Docker Management

### Start Odoo

```bash
cd docker/odoo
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

# Last 50 lines
docker-compose logs --tail=50 web
```

### Check Status

```bash
docker-compose ps
```

### Access Database

```bash
# PostgreSQL CLI
docker exec -it ai_employee_odoo_db psql -U postgres -d odoo_db

# Exit database
\q
```

---

## 🗄️ Backup & Restore

### Backup Database

```bash
cd docker/odoo

# Backup database
docker exec ai_employee_odoo_db pg_dump -U postgres odoo_db > backup_$(date +%Y%m%d_%H%M%S).sql

# Backup filestore
docker cp ai_employee_odoo:/var/lib/odoo ./odoo-filestore-backup
```

### Restore Database

```bash
# Stop Odoo
docker-compose down

# Restore database
cat backup_20260328_120000.sql | docker exec -i ai_employee_odoo_db psql -U postgres odoo_db

# Restore filestore
docker cp ./odoo-filestore-backup ai_employee_odoo:/var/lib/odoo

# Restart Odoo
docker-compose up -d
```

---

## 🔐 Security Checklist

- [ ] Changed admin password from default `admin`
- [ ] Updated `.env` file with strong passwords
- [ ] Generated new API key in Odoo
- [ ] Updated MCP server config with new credentials
- [ ] Not committing `.env` or `config.json` to Git
- [ ] Firewall allows only localhost:8069

---

## 🐛 Troubleshooting

### Odoo Won't Start

**Check logs:**
```bash
docker-compose logs web
```

**Common issues:**

1. **Port 8069 in use:**
   ```bash
   # Find process using port 8069
   netstat -ano | findstr :8069
   
   # Or change port in docker-compose.yml
   ports:
     - "8070:8069"  # Use 8070 instead
   ```

2. **Database not ready:**
   ```bash
   # Wait 30 seconds, then restart
   docker-compose restart web
   ```

3. **Insufficient memory:**
   - Open Docker Desktop
   - Settings → Resources
   - Increase memory to 4GB minimum

### Can't Access Web Interface

1. **Check container status:**
   ```bash
   docker-compose ps
   ```
   Both containers should show "Up"

2. **Try incognito/private browsing**

3. **Clear browser cache**

4. **Check firewall:**
   ```bash
   netsh advfirewall firewall show rule name=all | findstr 8069
   ```

### MCP Connection Fails

1. **Verify Odoo is running:**
   ```bash
   docker-compose ps
   ```

2. **Check config.json credentials:**
   - URL: `http://localhost:8069`
   - Database: `odoo_db`
   - Username: `admin`
   - Password: Your changed password
   - API Key: Generated in Odoo

3. **Test connection:**
   ```bash
   node test_connection.js
   ```

---

## 📊 Resource Requirements

| Resource | Minimum | Recommended |
|----------|---------|-------------|
| RAM | 2GB | 4GB |
| CPU | 2 cores | 4 cores |
| Disk | 10GB | 20GB SSD |

### Monitor Resources

```bash
docker stats ai_employee_odoo ai_employee_odoo_db
```

---

## 🔄 Update Odoo

### Pull Latest Image

```bash
docker-compose pull
```

### Recreate Containers

```bash
docker-compose up -d --force-recreate
```

### Backup First!

```bash
docker exec ai_employee_odoo_db pg_dump -U postgres odoo_db > backup_before_update.sql
```

---

## 📚 Next Steps

After Odoo is configured:

1. ✅ **Test Invoice Creation** - Create invoices via Qwen Code
2. ✅ **Configure Payment Recording** - Set up payment workflow
3. ✅ **Set Up CEO Briefing** - Integrate Odoo data with weekly reports
4. ✅ **Configure Bank Synchronization** - Import bank statements
5. ✅ **Set Up CRM** - Manage customer relationships

---

## 📖 Additional Resources

- **Odoo Documentation**: https://www.odoo.com/documentation
- **Odoo JSON-RPC API**: https://www.odoo.com/documentation/19.0/developer/reference/external_api.html
- **Docker Documentation**: https://docs.docker.com/
- **PostgreSQL Documentation**: https://www.postgresql.org/docs/

---

## 🎯 Gold Tier Checklist

| Task | Status |
|------|--------|
| Docker installed | ☐ |
| Odoo running via Docker | ☐ |
| Database created | ☐ |
| Accounting modules installed | ☐ |
| Admin password changed | ☐ |
| API key generated | ☐ |
| MCP server configured | ☐ |
| Connection tested | ☐ |
| First invoice created | ☐ |

---

**🎉 Odoo Setup Complete!**

*Your AI Employee can now:*
- ✅ Create invoices automatically
- ✅ Record payments
- ✅ Generate financial reports
- ✅ Track customer relationships
- ✅ Sync bank transactions

**Access Odoo: http://localhost:8069**
