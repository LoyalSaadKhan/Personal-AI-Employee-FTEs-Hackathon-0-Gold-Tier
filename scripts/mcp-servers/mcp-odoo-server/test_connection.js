#!/usr/bin/env node
/**
 * Test Connection to Odoo
 * 
 * Usage:
 *   node test_connection.js
 */

const fs = require('fs');
const path = require('path');

const CONFIG_PATH = process.env.ODOO_CONFIG_PATH || path.join(__dirname, 'config.json');

async function testConnection() {
  console.log('Testing Odoo Connection...\n');
  
  // Load config
  let config;
  try {
    const configContent = fs.readFileSync(CONFIG_PATH, 'utf8');
    config = JSON.parse(configContent);
    console.log('✓ Configuration loaded from:', CONFIG_PATH);
  } catch (error) {
    console.error('✗ Error loading config:', error.message);
    console.error('Please copy config.example.json to config.json and fill in your details');
    return false;
  }
  
  console.log('  URL:', config.odoo_url);
  console.log('  Database:', config.database);
  console.log('  Username:', config.username);
  console.log('');
  
  // Test authentication
  try {
    const authPayload = {
      jsonrpc: '2.0',
      method: 'call',
      params: {
        db: config.database,
        login: config.username,
        password: config.password,
        api_key: config.api_key || ''
      },
      id: 1
    };
    
    const response = await fetch(`${config.odoo_url}/web/session/authenticate`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(authPayload),
      timeout: config.timeout || 30000
    });
    
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    
    const result = await response.json();
    
    if (result.error) {
      throw new Error(result.error.message || 'Authentication failed');
    }
    
    if (result.result && result.result.uid) {
      console.log('✓ Authentication successful!');
      console.log('  User ID:', result.result.uid);
      console.log('');
      
      // Test getting partner count
      const partnersPayload = {
        jsonrpc: '2.0',
        method: 'call',
        params: {
          model: 'res.partner',
          method: 'search_count',
          args: [[]],
          kwargs: {}
        },
        id: 2
      };
      
      const partnersResponse = await fetch(`${config.odoo_url}/web/dataset/call_kw`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(partnersPayload),
        timeout: config.timeout || 30000
      });
      
      const partnersResult = await partnersResponse.json();
      
      if (partnersResult.result !== undefined) {
        console.log('✓ API call successful!');
        console.log('  Total partners (customers):', partnersResult.result);
        console.log('');
        console.log('='.repeat(60));
        console.log('✓ Odoo connection test PASSED');
        console.log('='.repeat(60));
        return true;
      }
    }
    
    throw new Error('Unexpected response format');
    
  } catch (error) {
    console.error('✗ Connection test FAILED');
    console.error('  Error:', error.message);
    console.error('');
    console.error('Troubleshooting:');
    console.error('  1. Ensure Odoo is running: docker-compose ps');
    console.error('  2. Check URL is correct (default: http://localhost:8069)');
    console.error('  3. Verify username/password in config.json');
    console.error('  4. Generate API key in Odoo (My Profile → API Keys)');
    console.error('  5. Wait 2-3 minutes after starting Odoo for full initialization');
    console.error('');
    return false;
  }
}

// Run test
testConnection().then(success => {
  process.exit(success ? 0 : 1);
});
