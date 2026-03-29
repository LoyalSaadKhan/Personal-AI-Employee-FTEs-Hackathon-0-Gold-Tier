#!/usr/bin/env node
/**
 * MCP Odoo Server - Gold Tier AI Employee
 * 
 * Provides Odoo ERP integration via Model Context Protocol (MCP)
 * Supports Odoo 19+ Community Edition via JSON-RPC API
 * 
 * Features:
 * - Create invoices
 * - Record payments
 * - Get financial reports
 * - Sync bank transactions
 * - Manage customers/products
 * 
 * Usage:
 *   node index.js
 * 
 * Configuration:
 *   Create config.json with Odoo connection details
 */

const http = require('http');
const fs = require('fs');
const path = require('path');

// Load configuration
const CONFIG_PATH = process.env.ODOO_CONFIG_PATH || path.join(__dirname, 'config.json');
let config;

try {
  const configContent = fs.readFileSync(CONFIG_PATH, 'utf8');
  config = JSON.parse(configContent);
} catch (error) {
  console.error('Error loading config:', error.message);
  console.error('Please create config.json with Odoo connection details');
  process.exit(1);
}

// Odoo JSON-RPC Client
class OdooClient {
  constructor(config) {
    this.url = config.odoo_url || 'http://localhost:8069';
    this.db = config.database || 'odoo_db';
    this.username = config.username || 'admin';
    this.password = config.password || 'admin';
    this.apiKey = config.api_key || '';
    this.timeout = config.timeout || 30000;
    this.uid = null;
  }

  async jsonRpcRequest(endpoint, params) {
    const url = `${this.url}${endpoint}`;
    
    const payload = {
      jsonrpc: '2.0',
      method: 'call',
      params: params,
      id: Math.floor(Math.random() * 1000000)
    };

    try {
      const response = await fetch(url, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(payload),
        timeout: this.timeout
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const result = await response.json();
      
      if (result.error) {
        throw new Error(result.error.message || 'Odoo RPC Error');
      }

      return result.result;
    } catch (error) {
      console.error('Odoo RPC Error:', error.message);
      throw error;
    }
  }

  async authenticate() {
    try {
      const result = await this.jsonRpcRequest('/web/session/authenticate', {
        db: this.db,
        login: this.username,
        password: this.password,
        api_key: this.apiKey
      });

      if (result && result.uid) {
        this.uid = result.uid;
        console.log(`✓ Authenticated as user ID: ${this.uid}`);
        return true;
      } else {
        throw new Error('Authentication failed');
      }
    } catch (error) {
      console.error('Authentication error:', error.message);
      throw error;
    }
  }

  async execute(model, method, args = [], kwargs = {}) {
    if (!this.uid) {
      await this.authenticate();
    }

    const result = await this.jsonRpcRequest('/web/dataset/call_kw', {
      model: model,
      method: method,
      args: args,
      kwargs: kwargs
    });

    return result;
  }

  // Search and read records
  async searchRead(model, domain, fields = [], limit = 80) {
    return await this.execute(model, 'search_read', [domain], {
      fields: fields,
      limit: limit
    });
  }

  // Create invoice
  async createInvoice(partnerId, invoiceLines, invoiceDate = null, dueDate = null) {
    const today = new Date().toISOString().split('T')[0];
    
    const invoiceData = {
      move_type: 'out_invoice',
      partner_id: partnerId,
      invoice_date: invoiceDate || today,
      invoice_date_due: dueDate || today,
      invoice_line_ids: invoiceLines.map(line => [0, 0, {
        product_id: line.product_id,
        name: line.name || 'Service',
        quantity: line.quantity || 1,
        price_unit: line.price_unit || 0,
      }])
    };

    const invoiceId = await this.execute('account.move', 'create', [invoiceData]);
    
    // Confirm the invoice
    await this.execute('account.move', 'action_post', [[invoiceId]]);
    
    return invoiceId;
  }

  // Get invoice by ID
  async getInvoice(invoiceId) {
    const result = await this.searchRead(
      'account.move',
      [['id', '=', invoiceId]],
      ['id', 'name', 'partner_id', 'amount_total', 'amount_due', 'state', 'invoice_date', 'invoice_date_due']
    );
    
    return result[0] || null;
  }

  // Record payment
  async recordPayment(invoiceId, amount, paymentDate = null, paymentMethod = 'manual') {
    const today = new Date().toISOString().split('T')[0];
    
    // Create payment register
    const paymentData = {
      move_ids: [[invoiceId]],
      payment_date: paymentDate || today,
      amount: amount,
      payment_method_line_id: paymentMethod
    };

    const result = await this.execute('account.payment.register', 'create', [paymentData]);
    
    // Create payment
    await this.execute('account.payment.register', 'create_payments', [result]);
    
    return { success: true, amount: amount, invoice_id: invoiceId };
  }

  // Get financial report
  async getFinancialReport(reportType = 'profit_loss', period = 'month') {
    // Simplified financial report
    const invoices = await this.searchRead(
      'account.move',
      [['move_type', '=', 'out_invoice'], ['state', '=', 'posted']],
      ['id', 'name', 'amount_total', 'amount_due', 'invoice_date']
    );

    const payments = await this.searchRead(
      'account.payment',
      [['state', '=', 'posted']],
      ['id', 'amount', 'date']
    );

    const totalRevenue = invoices.reduce((sum, inv) => sum + (inv.amount_total || 0), 0);
    const totalReceived = payments.reduce((sum, pay) => sum + (pay.amount || 0), 0);
    const accountsReceivable = totalRevenue - totalReceived;

    return {
      report_type: reportType,
      period: period,
      generated_at: new Date().toISOString(),
      revenue: {
        total: totalRevenue,
        invoices_count: invoices.length
      },
      payments: {
        total: totalReceived,
        payments_count: payments.length
      },
      accounts_receivable: accountsReceivable
    };
  }

  // Find or create partner (customer)
  async findOrCreatePartner(name, email = null) {
    // Search for existing partner
    const domain = email ? [['email', '=', email]] : [['name', '=', name]];
    const existing = await this.searchRead('res.partner', domain, ['id', 'name', 'email'], 1);
    
    if (existing.length > 0) {
      return existing[0];
    }

    // Create new partner
    const partnerData = {
      name: name,
      email: email,
      company_type: 'person'
    };

    const partnerId = await this.execute('res.partner', 'create', [partnerData]);
    return { id: partnerId, name: name, email: email };
  }

  // Find product
  async findProduct(name) {
    const products = await this.searchRead(
      'product.product',
      [['name', 'ilike', name]],
      ['id', 'name', 'list_price'],
      1
    );
    
    return products[0] || null;
  }

  // Get recent transactions
  async getRecentTransactions(limit = 50) {
    return await this.searchRead(
      'account.move',
      [],
      ['id', 'name', 'partner_id', 'amount_total', 'amount_due', 'state', 'invoice_date'],
      limit
    );
  }
}

// Initialize Odoo client
const odooClient = new OdooClient(config);

// MCP Server Tools
const tools = {
  odoo_create_invoice: {
    description: 'Create a new customer invoice in Odoo',
    inputSchema: {
      type: 'object',
      properties: {
        partner_name: {
          type: 'string',
          description: 'Customer name or company name'
        },
        partner_email: {
          type: 'string',
          description: 'Customer email address'
        },
        amount: {
          type: 'number',
          description: 'Invoice total amount'
        },
        description: {
          type: 'string',
          description: 'Invoice line description'
        },
        quantity: {
          type: 'number',
          description: 'Quantity (default: 1)'
        },
        due_date: {
          type: 'string',
          description: 'Due date (YYYY-MM-DD), default: 30 days'
        }
      },
      required: ['partner_name', 'amount']
    }
  },

  odoo_record_payment: {
    description: 'Record a payment received for an invoice',
    inputSchema: {
      type: 'object',
      properties: {
        invoice_id: {
          type: 'integer',
          description: 'Odoo invoice ID'
        },
        amount: {
          type: 'number',
          description: 'Payment amount'
        },
        payment_date: {
          type: 'string',
          description: 'Payment date (YYYY-MM-DD), default: today'
        },
        payment_method: {
          type: 'string',
          description: 'Payment method (manual, bank, cash)'
        }
      },
      required: ['invoice_id', 'amount']
    }
  },

  odoo_get_financial_report: {
    description: 'Get financial report (revenue, payments, receivables)',
    inputSchema: {
      type: 'object',
      properties: {
        report_type: {
          type: 'string',
          description: 'Report type: profit_loss, balance_sheet, cash_flow'
        },
        period: {
          type: 'string',
          description: 'Period: day, week, month, year'
        }
      }
    }
  },

  odoo_find_partner: {
    description: 'Find or create a customer (partner) in Odoo',
    inputSchema: {
      type: 'object',
      properties: {
        name: {
          type: 'string',
          description: 'Customer name or company name'
        },
        email: {
          type: 'string',
          description: 'Customer email address'
        }
      },
      required: ['name']
    }
  },

  odoo_get_invoices: {
    description: 'Get list of invoices with optional filters',
    inputSchema: {
      type: 'object',
      properties: {
        partner_name: {
          type: 'string',
          description: 'Filter by customer name'
        },
        state: {
          type: 'string',
          description: 'Invoice state: draft, posted, paid, canceled'
        },
        limit: {
          type: 'integer',
          description: 'Maximum number of results (default: 50)'
        }
      }
    }
  },

  odoo_get_recent_transactions: {
    description: 'Get recent accounting transactions',
    inputSchema: {
      type: 'object',
      properties: {
        limit: {
          type: 'integer',
          description: 'Number of transactions (default: 50)'
        }
      }
    }
  }
};

// Tool handlers
async function handleToolCall(name, args) {
  try {
    console.log(`Executing Odoo tool: ${name}`);
    
    switch (name) {
      case 'odoo_create_invoice': {
        // Find or create partner
        const partner = await odooClient.findOrCreatePartner(args.partner_name, args.partner_email);
        
        // Create invoice lines
        const invoiceLines = [{
          product_id: 1, // Default product (can be enhanced)
          name: args.description || 'Services',
          quantity: args.quantity || 1,
          price_unit: args.amount
        }];
        
        // Calculate due date (default: 30 days)
        let dueDate = args.due_date;
        if (!dueDate) {
          const date = new Date();
          date.setDate(date.getDate() + 30);
          dueDate = date.toISOString().split('T')[0];
        }
        
        // Create invoice
        const invoiceId = await odooClient.createInvoice(partner.id, invoiceLines, null, dueDate);
        
        // Get invoice details
        const invoice = await odooClient.getInvoice(invoiceId);
        
        return {
          content: [{
            type: 'text',
            text: JSON.stringify({
              success: true,
              invoice_id: invoiceId,
              invoice_number: invoice.name,
              partner: partner.name,
              amount: invoice.amount_total,
              due_date: invoice.invoice_date_due,
              state: invoice.state
            }, null, 2)
          }]
        };
      }

      case 'odoo_record_payment': {
        const result = await odooClient.recordPayment(
          args.invoice_id,
          args.amount,
          args.payment_date,
          args.payment_method
        );
        
        return {
          content: [{
            type: 'text',
            text: JSON.stringify(result, null, 2)
          }]
        };
      }

      case 'odoo_get_financial_report': {
        const report = await odooClient.getFinancialReport(args.report_type, args.period);
        
        return {
          content: [{
            type: 'text',
            text: JSON.stringify(report, null, 2)
          }]
        };
      }

      case 'odoo_find_partner': {
        const partner = await odooClient.findOrCreatePartner(args.name, args.email);
        
        return {
          content: [{
            type: 'text',
            text: JSON.stringify(partner, null, 2)
          }]
        };
      }

      case 'odoo_get_invoices': {
        let domain = [];
        
        if (args.partner_name) {
          const partners = await odooClient.searchRead(
            'res.partner',
            [['name', 'ilike', args.partner_name]],
            ['id'],
            10
          );
          if (partners.length > 0) {
            domain.push(['partner_id', 'in', partners.map(p => p.id)]);
          }
        }
        
        if (args.state) {
          domain.push(['state', '=', args.state]);
        }
        
        const invoices = await odooClient.searchRead(
          'account.move',
          domain,
          ['id', 'name', 'partner_id', 'amount_total', 'amount_due', 'state', 'invoice_date'],
          args.limit || 50
        );
        
        return {
          content: [{
            type: 'text',
            text: JSON.stringify(invoices, null, 2)
          }]
        };
      }

      case 'odoo_get_recent_transactions': {
        const transactions = await odooClient.getRecentTransactions(args.limit || 50);
        
        return {
          content: [{
            type: 'text',
            text: JSON.stringify(transactions, null, 2)
          }]
        };
      }

      default:
        throw new Error(`Unknown tool: ${name}`);
    }
  } catch (error) {
    console.error('Tool execution error:', error);
    return {
      content: [{
        type: 'text',
        text: JSON.stringify({ error: error.message }, null, 2)
      }],
      isError: true
    };
  }
}

// MCP Server HTTP Handler
const server = http.createServer(async (req, res) => {
  // Set CORS headers
  res.setHeader('Content-Type', 'application/json');
  res.setHeader('Access-Control-Allow-Origin', '*');
  res.setHeader('Access-Control-Allow-Methods', 'POST, OPTIONS');
  res.setHeader('Access-Control-Allow-Headers', 'Content-Type');

  // Handle preflight
  if (req.method === 'OPTIONS') {
    res.writeHead(200);
    res.end();
    return;
  }

  // Handle POST requests
  if (req.method === 'POST') {
    let body = '';
    
    req.on('data', chunk => {
      body += chunk.toString();
    });

    req.on('end', async () => {
      try {
        const message = JSON.parse(body);
        
        // Handle different message types
        if (message.method === 'initialize') {
          // MCP initialization
          res.writeHead(200);
          res.end(JSON.stringify({
            jsonrpc: '2.0',
            id: message.id,
            result: {
              protocolVersion: '2024-11-05',
              capabilities: {
                tools: {}
              },
              serverInfo: {
                name: 'mcp-odoo-server',
                version: '1.0.0'
              }
            }
          }));
        } else if (message.method === 'tools/list') {
          // List available tools
          res.writeHead(200);
          res.end(JSON.stringify({
            jsonrpc: '2.0',
            id: message.id,
            result: {
              tools: Object.keys(tools).map(name => ({
                name: name,
                description: tools[name].description,
                inputSchema: tools[name].inputSchema
              }))
            }
          }));
        } else if (message.method === 'tools/call') {
          // Call a tool
          const { name, arguments: args } = message.params;
          const result = await handleToolCall(name, args);
          
          res.writeHead(200);
          res.end(JSON.stringify({
            jsonrpc: '2.0',
            id: message.id,
            result: result
          }));
        } else {
          res.writeHead(404);
          res.end(JSON.stringify({
            jsonrpc: '2.0',
            id: message.id,
            error: {
              code: -32601,
              message: 'Method not found'
            }
          }));
        }
      } catch (error) {
        console.error('Server error:', error);
        res.writeHead(500);
        res.end(JSON.stringify({
          jsonrpc: '2.0',
          id: message?.id || null,
          error: {
            code: -32603,
            message: error.message
          }
        }));
      }
    });
  } else {
    res.writeHead(405);
    res.end(JSON.stringify({ error: 'Method not allowed' }));
  }
});

// Start server
const PORT = process.env.PORT || 8809;

server.listen(PORT, async () => {
  console.log('='.repeat(60));
  console.log('MCP Odoo Server - Gold Tier AI Employee');
  console.log('='.repeat(60));
  console.log(`Server running on port ${PORT}`);
  console.log(`Odoo URL: ${config.odoo_url}`);
  console.log(`Database: ${config.database}`);
  console.log('');
  console.log('Available tools:');
  Object.keys(tools).forEach(name => {
    console.log(`  - ${name}: ${tools[name].description}`);
  });
  console.log('');
  console.log('Press Ctrl+C to stop');
  console.log('='.repeat(60));
  
  // Test Odoo connection
  try {
    await odooClient.authenticate();
    console.log('✓ Connected to Odoo successfully');
  } catch (error) {
    console.error('✗ Failed to connect to Odoo:', error.message);
    console.error('Please check your config.json and ensure Odoo is running');
  }
});

// Graceful shutdown
process.on('SIGINT', () => {
  console.log('\nShutting down MCP Odoo Server...');
  server.close(() => {
    console.log('Server closed');
    process.exit(0);
  });
});
