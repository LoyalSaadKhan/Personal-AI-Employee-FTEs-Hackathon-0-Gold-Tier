# Odoo Docker Setup - AI Employee Gold Tier

Complete Docker configuration for running Odoo Community Edition 19.0 for AI Employee integration.

---

## 📋 Quick Start

### 1. Start Odoo

```bash
cd "C:\Users\Jawaria Noor\Desktop\Personal-AI-Employee-FTEs\Personal-AI-Employee-FTEs\docker\odoo"

# Start Odoo and PostgreSQL containers
docker-compose up -d

# Wait 2-3 minutes for Odoo to initialize
# Check status
docker-compose ps
```

### 2. Access Odoo

Open browser: **http://localhost:8069**

**Default Credentials:**
- **Email**: admin
- **Password**: admin

⚠️ **CHANGE PASSWORD IMMEDIATELY AFTER FIRST LOGIN!**

### 3. Create Database

On first access:
1. Enter master password: `master_admin_secure_456` (or from `.env`)
2. Database name: `odoo_db`
3. Email: `admin`
4. Password: `admin` (change this in Odoo settings!)
5. Language: English (US)
6. Country: United States
7. Currency: US Dollar

### 4. Install Accounting Modules

After login:
1. Go to **Apps**
2. Search and install: **Invoicing**, **Accounting**, **CRM**
3. Wait for installation to complete

---

## 📁 File Structure

```
docker/odoo/
├── docker-compose.yml          # Main Docker Compose configuration
├── init.sql                    # PostgreSQL initialization script
├── .env                        # Environment variables (CHANGE ME!)
├── .env.example                # Example environment file
├── odoo-config/
│   └── odoo.conf               # Odoo server configuration
└── README.md                   # This file
```

---

## 🔧 Configuration

### Environment Variables (.env)

| Variable | Default | Description |
|----------|---------|-------------|
| `ODOO_DB_PASSWORD` | `odoo_password_secure_123` | PostgreSQL database password |
| `ODOO_ADMIN_PASSWORD` | `master_admin_secure_456` | Odoo master password for DB management |

**To change passwords:**
1. Edit `.env` file
2. Run: `docker-compose down` then `docker-compose up -d`

### Odoo Configuration (odoo-config/odoo.conf)

Key settings:
- **Admin password**: `master_password_change_me`
- **Database**: `odoo_db`
- **Port**: `8069`
- **Workers**: `2` (adjust based on CPU cores)
- **Timeout**: `60` seconds

---

## 🚀 Docker Commands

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

# Last 100 lines
docker-compose logs --tail=100 web
```

### Check Status

```bash
docker-compose ps
```

### Access Container Shell

```bash
# Odoo container
docker exec -it ai_employee_odoo bash

# PostgreSQL container
docker exec -it ai_employee_odoo_db bash
```

### Database Access

```bash
# Access PostgreSQL CLI
docker exec -it ai_employee_odoo_db psql -U postgres -d odoo_db
```

---

## 🗄️ Backup & Restore

### Backup Database

```bash
# Backup PostgreSQL database
docker exec ai_employee_odoo_db pg_dump -U postgres odoo_db > backup_$(date +%Y%m%d_%H%M%S).sql

# Backup Odoo filestore (data directory)
docker cp ai_employee_odoo:/var/lib/odoo ./odoo-filestore-backup
```

### Restore Database

```bash
# Stop Odoo
docker-compose down

# Restore PostgreSQL
cat backup_20260328_120000.sql | docker exec -i ai_employee_odoo_db psql -U postgres odoo_db

# Restore filestore
docker cp ./odoo-filestore-backup ai_employee_odoo:/var/lib/odoo

# Restart Odoo
docker-compose up -d
```

### Automated Backups (Optional)

Create a backup script:

```bash
#!/bin/bash
# backup_odoo.sh
BACKUP_DIR="/path/to/backups"
DATE=$(date +%Y%m%d_%H%M%S)

# Backup database
docker exec ai_employee_odoo_db pg_dump -U postgres odoo_db > "$BACKUP_DIR/db_$DATE.sql"

# Backup filestore
docker cp ai_employee_odoo:/var/lib/odoo "$BACKUP_DIR/filestore_$DATE"

# Keep only last 7 backups
find "$BACKUP_DIR" -name "db_*.sql" -mtime +7 -delete
find "$BACKUP_DIR" -name "filestore_*" -mtime +7 -delete
```

Run daily via cron/Task Scheduler:
```bash
0 2 * * * /path/to/backup_odoo.sh  # Daily at 2 AM
```

---

## 🔐 Security Best Practices

### 1. Change Default Passwords

```bash
# Edit .env file with strong passwords
# Use at least 16 characters with mixed case, numbers, symbols
```

### 2. Enable HTTPS (Production)

For production deployment, add Nginx reverse proxy:

```yaml
# docker-compose.prod.yml
services:
  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
      - ./ssl:/etc/nginx/ssl:ro
    depends_on:
      - web
```

### 3. Restrict Database Access

The `db_filter` in `odoo.conf` restricts to only `odoo_db`:
```
db_filter = ^odoo_db$
```

### 4. Regular Updates

```bash
# Pull latest Odoo image
docker-compose pull

# Recreate containers
docker-compose up -d --force-recreate
```

### 5. Monitor Access Logs

```bash
# Check Odoo access logs
docker-compose logs web | grep "POST\|GET"

# Check for failed login attempts
docker-compose logs web | grep "Authentication failed"
```

---

## 🔗 MCP Odoo Server Integration

After Odoo is running, configure the MCP server:

### 1. Generate API Key in Odoo

1. Log in to Odoo
2. Click **Profile Icon** → **My Profile** → **Preferences**
3. Scroll to **API Keys**
4. Click **Generate API Key**
5. Copy and save the key

### 2. Configure MCP Server

Edit `scripts/mcp-servers/mcp-odoo-server/config.json`:

```json
{
  "odoo_url": "http://localhost:8069",
  "database": "odoo_db",
  "username": "admin",
  "password": "your_odoo_password",
  "api_key": "your_generated_api_key",
  "timeout": 30,
  "retry_attempts": 3
}
```

### 3. Test Connection

```bash
cd scripts/mcp-servers/mcp-odoo-server
node test_connection.js
```

Expected output:
```
✓ Connected to Odoo successfully
✓ Database: odoo_db
✓ User: admin
✓ Odoo version: 19.0
```

---

## 🧪 Testing Odoo Integration

### Test Invoice Creation

1. **Via Odoo Web Interface:**
   - Go to **Invoicing** → **Customers** → **Create Invoice**
   - Add customer and invoice lines
   - Confirm and send

2. **Via Qwen Code (with MCP):**
   ```bash
   cd AI_Employee_Vault
   qwen -p "Create an invoice for Test Client for $1,500, due in 30 days"
   ```

3. **Verify in Odoo:**
   - Open http://localhost:8069
   - Go to **Invoicing** → **Customers** → **Invoices**
   - Verify invoice was created

### Test Financial Reports

```bash
# Via Qwen Code
qwen -p "Get the profit and loss statement for this month from Odoo"
```

---

## 🐛 Troubleshooting

### Odoo Won't Start

**Check logs:**
```bash
docker-compose logs web
```

**Common issues:**

1. **Port 8069 already in use:**
   ```bash
   # Find process using port 8069
   netstat -ano | findstr :8069
   
   # Change port in docker-compose.yml
   ports:
     - "8070:8069"  # Use 8070 instead
   ```

2. **Database not ready:**
   ```bash
   # Wait 30 seconds, then restart
   docker-compose restart web
   ```

3. **Insufficient memory:**
   ```bash
   # Check Docker memory allocation
   # Increase in Docker Desktop settings (Settings → Resources)
   ```

### Can't Access Web Interface

1. **Verify container status:**
   ```bash
   docker-compose ps
   ```
   Both `web` and `db` should show "Up"

2. **Check port mapping:**
   ```bash
   docker port ai_employee_odoo
   ```

3. **Try different browser** or incognito mode

4. **Clear browser cache**

5. **Check firewall:**
   ```bash
   # Windows Firewall
   netsh advfirewall firewall show rule name=all | findstr 8069
   ```

### API Connection Fails

1. **Verify credentials** in `config.json`

2. **Check API key** is correct (regenerate if needed)

3. **Test connection:**
   ```bash
   node test_connection.js
   ```

4. **Ensure Odoo is running:**
   ```bash
   docker-compose ps
   ```

### Database Errors

**Reset database (WARNING: Deletes all data!):**
```bash
docker-compose down -v
docker-compose up -d
# Wait 3 minutes, then recreate database
```

**Check database status:**
```bash
docker exec ai_employee_odoo_db psql -U postgres -c "\l"
```

---

## 📊 Resource Requirements

| Resource | Minimum | Recommended |
|----------|---------|-------------|
| RAM | 2GB | 4GB |
| CPU | 2 cores | 4 cores |
| Disk | 10GB | 20GB SSD |
| Network | 10 Mbps | 100 Mbps |

### Monitor Resource Usage

```bash
# Check container resource usage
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
# Always backup before updating
docker exec ai_employee_odoo_db pg_dump -U postgres odoo_db > backup_before_update.sql
```

---

## 📚 Additional Resources

- **Odoo Documentation**: https://www.odoo.com/documentation
- **Odoo JSON-RPC API**: https://www.odoo.com/documentation/19.0/developer/reference/external_api.html
- **Odoo Community Forum**: https://www.odoo.com/forum/help-1
- **Docker Documentation**: https://docs.docker.com/
- **PostgreSQL Documentation**: https://www.postgresql.org/docs/

---

## 🎯 Next Steps

After Odoo is configured:

1. ✅ **Configure MCP Odoo Server** - Connect AI Employee to Odoo
2. ✅ **Test Invoice Creation** - Create first invoice via Qwen Code
3. ✅ **Set Up Payment Recording** - Configure payment workflow
4. ✅ **Generate Financial Reports** - Test P&L, Balance Sheet
5. ✅ **Integrate with CEO Briefing** - Add Odoo data to weekly reports

---

**Odoo Docker Setup Complete!** 🎉

*Your AI Employee can now:*
- ✅ Create invoices automatically
- ✅ Record payments
- ✅ Generate financial reports
- ✅ Sync bank transactions
- ✅ Track customer relationships

**Access Odoo at: http://localhost:8069**
