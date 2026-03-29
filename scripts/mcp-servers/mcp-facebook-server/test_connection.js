#!/usr/bin/env node
/**
 * Test Connection to Facebook
 * 
 * Usage:
 *   node test_connection.js
 */

const fs = require('fs');
const path = require('path');

const CONFIG_PATH = process.env.FACEBOOK_CONFIG_PATH || path.join(__dirname, 'config.json');
const ENV_PATH = process.env.FACEBOOK_ENV_PATH || path.join(__dirname, '..', '..', '..', 'AI_Employee_Vault', '.facebook', '.env');

async function testConnection() {
  console.log('Testing Facebook Connection...\n');
  
  // Load config
  let config = {
    page_id: '',
    access_token: '',
    api_version: 'v18.0'
  };
  
  // Try .env first
  try {
    if (fs.existsSync(ENV_PATH)) {
      const envContent = fs.readFileSync(ENV_PATH, 'utf8');
      const lines = envContent.split('\n');
      for (const line of lines) {
        const [key, value] = line.split('=');
        if (key && value) {
          const cleanKey = key.trim();
          const cleanValue = value.trim().replace(/['"]/g, '');
          if (cleanKey === 'FACEBOOK_PAGE_ID') config.page_id = cleanValue;
          if (cleanKey === 'FACEBOOK_ACCESS_TOKEN') config.access_token = cleanValue;
          if (cleanKey === 'FACEBOOK_API_VERSION') config.api_version = cleanValue;
        }
      }
      console.log('✓ Configuration loaded from .env');
    }
  } catch (error) {
    console.log('⚠ Could not load .env');
  }
  
  // Try config.json
  try {
    if (fs.existsSync(CONFIG_PATH)) {
      const fileConfig = JSON.parse(fs.readFileSync(CONFIG_PATH, 'utf8'));
      config = { ...config, ...fileConfig };
      console.log('✓ Configuration loaded from config.json');
    }
  } catch (error) {
    console.log('⚠ Could not load config.json');
  }
  
  console.log('\nConfiguration:');
  console.log(`  Page ID: ${config.page_id || '(not set)'}`);
  console.log(`  Token Length: ${config.access_token ? config.access_token.length : 0} chars`);
  console.log(`  API Version: ${config.api_version}`);
  console.log('');
  
  if (!config.page_id || !config.access_token) {
    console.error('✗ Missing configuration');
    console.error('Please set FACEBOOK_PAGE_ID and FACEBOOK_ACCESS_TOKEN in .env or config.json');
    return false;
  }
  
  // Test API connection
  try {
    const fetch = require('node-fetch');
    
    // Test 1: Get Page Info
    const url = `https://graph.facebook.com/${config.api_version}/${config.page_id}`;
    const params = new URLSearchParams({
      access_token: config.access_token,
      fields: 'id,name,about'
    });
    
    console.log('Test 1: Getting Page Info...');
    const response = await fetch(`${url}?${params.toString()}`, { timeout: 30000 });
    
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    
    const result = await response.json();
    
    if (result.error) {
      throw new Error(result.error.message);
    }
    
    console.log('✓ Authentication successful!');
    console.log(`✓ Page Name: ${result.name}`);
    console.log(`✓ Page About: ${result.about || 'N/A'}`);
    console.log('');
    
    // Test 2: Get Posts
    console.log('Test 2: Getting Recent Posts...');
    const postsUrl = `https://graph.facebook.com/${config.api_version}/${config.page_id}/posts`;
    const postsParams = new URLSearchParams({
      access_token: config.access_token,
      limit: '5',
      fields: 'id,message'
    });
    
    const postsResponse = await fetch(`${postsUrl}?${postsParams.toString()}`, { timeout: 30000 });
    const postsResult = await postsResponse.json();
    
    if (postsResult.data) {
      console.log(`✓ Retrieved ${postsResult.data.length} posts`);
      if (postsResult.data.length > 0) {
        const firstPost = postsResult.data[0];
        const msgPreview = firstPost.message ? firstPost.message.substring(0, 50) : '[No text]';
        console.log(`  Latest: ${msgPreview}...`);
      }
    }
    
    console.log('');
    console.log('='.repeat(60));
    console.log('✓ Facebook connection test PASSED');
    console.log('='.repeat(60));
    console.log('');
    console.log('Next steps:');
    console.log('  1. Install dependencies: npm install');
    console.log('  2. Start server: node index.js');
    console.log('  3. Add to Qwen MCP configuration');
    console.log('');
    
    return true;
    
  } catch (error) {
    console.error('✗ Connection test FAILED');
    console.error(`  Error: ${error.message}`);
    console.error('');
    console.error('Troubleshooting:');
    console.error('  1. Token may have expired - get new one from:');
    console.error('     https://developers.facebook.com/tools/explorer/');
    console.error('  2. Check Page ID is correct');
    console.error('  3. Ensure token has required permissions');
    console.error('  4. Update AI_Employee_Vault/.facebook/.env');
    console.error('');
    return false;
  }
}

// Run test
testConnection().then(success => {
  process.exit(success ? 0 : 1);
});
