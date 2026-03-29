#!/usr/bin/env node
/**
 * MCP Facebook Server - Gold Tier AI Employee
 * 
 * Provides Facebook Graph API integration via Model Context Protocol (MCP)
 * 
 * Features:
 * - Get page info
 * - Get posts
 * - Get comments
 * - Get messages
 * - Create posts
 * - Reply to comments
 * - Get insights/analytics
 * 
 * Usage:
 *   node index.js
 * 
 * Configuration:
 *   Create .env or config.json with Facebook credentials
 */

const http = require('http');
const fs = require('fs');
const path = require('path');

// Load configuration
const CONFIG_PATH = process.env.FACEBOOK_CONFIG_PATH || path.join(__dirname, 'config.json');
const ENV_PATH = process.env.FACEBOOK_ENV_PATH || path.join(__dirname, '..', '..', '..', 'AI_Employee_Vault', '.facebook', '.env');

let config = {
  page_id: '',
  access_token: '',
  api_version: 'v18.0'
};

// Try to load .env file
try {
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
  console.log('✓ Loaded configuration from .env');
} catch (error) {
  console.log('⚠ Could not load .env file');
}

// Try to load config.json
try {
  const configContent = fs.readFileSync(CONFIG_PATH, 'utf8');
  const fileConfig = JSON.parse(configContent);
  config = { ...config, ...fileConfig };
  console.log('✓ Loaded configuration from config.json');
} catch (error) {
  console.log('⚠ Could not load config.json');
}

// Facebook Graph API Client
class FacebookClient {
  constructor(config) {
    this.baseUrl = 'https://graph.facebook.com';
    this.apiVersion = config.api_version || 'v18.0';
    this.pageId = config.page_id;
    this.accessToken = config.access_token;
  }

  async makeRequest(endpoint, params = {}, method = 'GET') {
    const url = `${this.baseUrl}/${this.apiVersion}/${endpoint}`;
    const queryParams = new URLSearchParams({
      access_token: this.accessToken,
      ...params
    });
    
    const fullUrl = `${url}?${queryParams.toString()}`;
    
    try {
      const fetch = require('node-fetch');
      const response = await fetch(fullUrl, {
        method: method,
        headers: {
          'Content-Type': 'application/json'
        }
      });
      
      const result = await response.json();
      
      if (result.error) {
        console.error('Facebook API Error:', result.error.message);
        throw new Error(result.error.message);
      }
      
      return result;
    } catch (error) {
      console.error('Facebook request error:', error.message);
      throw error;
    }
  }

  async postRequest(endpoint, data) {
    const url = `${this.baseUrl}/${this.apiVersion}/${endpoint}`;
    const queryParams = new URLSearchParams({
      access_token: this.accessToken
    });
    
    const fullUrl = `${url}?${queryParams.toString()}`;
    
    try {
      const fetch = require('node-fetch');
      const response = await fetch(fullUrl, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(data)
      });
      
      const result = await response.json();
      
      if (result.error) {
        console.error('Facebook API Error:', result.error.message);
        throw new Error(result.error.message);
      }
      
      return result;
    } catch (error) {
      console.error('Facebook POST request error:', error.message);
      throw error;
    }
  }

  // Get Page Info
  async getPageInfo() {
    return await this.makeRequest(this.pageId, {
      fields: 'id,name,about,username,website,emails,phone,description'
    });
  }

  // Get Recent Posts
  async getPosts(limit = 10) {
    return await this.makeRequest(`${this.pageId}/posts`, {
      limit: limit.toString(),
      fields: 'id,message,created_time,permalink_url,shares,likes.summary(true),comments.summary(true)'
    });
  }

  // Get Comments on a Post
  async getComments(postId, limit = 20) {
    return await this.makeRequest(`${postId}/comments`, {
      limit: limit.toString(),
      fields: 'id,from,message,created_time,can_remove,like_count'
    });
  }

  // Get Page Messages
  async getMessages(limit = 20) {
    return await this.makeRequest(`${this.pageId}/conversations`, {
      limit: limit.toString(),
      fields: 'messages{from,message,created_time,attachments},updated_time'
    });
  }

  // Create a Post
  async createPost(message, link = null) {
    const data = {
      message: message,
      published: true
    };
    
    if (link) {
      data.link = link;
    }
    
    return await this.postRequest(`${this.pageId}/feed`, data);
  }

  // Create Post with Image
  async createPostWithImage(caption, imageUrl) {
    // Step 1: Create media container
    const container = await this.postRequest(`${this.pageId}/media`, {
      image_url: imageUrl,
      caption: caption
    });
    
    // Step 2: Publish
    const result = await this.postRequest(`${this.pageId}/media_publish`, {
      creation_id: container.id
    });
    
    return result;
  }

  // Reply to a Comment
  async replyToComment(commentId, message) {
    return await this.postRequest(`${commentId}/comments`, {
      message: message,
      is_private: false
    });
  }

  // Get Post Insights
  async getPostInsights(postId) {
    return await this.makeRequest(postId, {
      fields: 'insights.metric(name,period).values'
    });
  }

  // Get Page Insights
  async getPageInsights(metrics = ['page_impressions', 'page_engaged_users', 'page_post_engagements']) {
    return await this.makeRequest(`${this.pageId}/insights`, {
      metric: metrics.join(',')
    });
  }
}

// Initialize Facebook client
const facebookClient = new FacebookClient(config);

// MCP Server Tools
const tools = {
  facebook_get_page_info: {
    description: 'Get information about your Facebook Page',
    inputSchema: {
      type: 'object',
      properties: {}
    }
  },

  facebook_get_posts: {
    description: 'Get recent posts from your Facebook Page',
    inputSchema: {
      type: 'object',
      properties: {
        limit: {
          type: 'integer',
          description: 'Number of posts to retrieve (default: 10)'
        }
      }
    }
  },

  facebook_get_comments: {
    description: 'Get comments on a specific Facebook post',
    inputSchema: {
      type: 'object',
      properties: {
        post_id: {
          type: 'string',
          description: 'Facebook post ID'
        },
        limit: {
          type: 'integer',
          description: 'Number of comments to retrieve (default: 20)'
        }
      },
      required: ['post_id']
    }
  },

  facebook_get_messages: {
    description: 'Get recent messages from your Facebook Page',
    inputSchema: {
      type: 'object',
      properties: {
        limit: {
          type: 'integer',
          description: 'Number of messages to retrieve (default: 20)'
        }
      }
    }
  },

  facebook_create_post: {
    description: 'Create a new post on your Facebook Page',
    inputSchema: {
      type: 'object',
      properties: {
        message: {
          type: 'string',
          description: 'Post content'
        },
        link: {
          type: 'string',
          description: 'Optional link to share'
        }
      },
      required: ['message']
    }
  },

  facebook_create_post_with_image: {
    description: 'Create a new post with an image on your Facebook Page',
    inputSchema: {
      type: 'object',
      properties: {
        caption: {
          type: 'string',
          description: 'Post caption'
        },
        image_url: {
          type: 'string',
          description: 'URL of the image to post'
        }
      },
      required: ['caption', 'image_url']
    }
  },

  facebook_reply_to_comment: {
    description: 'Reply to a comment on your Facebook Page',
    inputSchema: {
      type: 'object',
      properties: {
        comment_id: {
          type: 'string',
          description: 'Facebook comment ID'
        },
        message: {
          type: 'string',
          description: 'Reply message'
        }
      },
      required: ['comment_id', 'message']
    }
  },

  facebook_get_insights: {
    description: 'Get insights/analytics for your Facebook Page',
    inputSchema: {
      type: 'object',
      properties: {
        metrics: {
          type: 'array',
          items: { type: 'string' },
          description: 'Metrics to retrieve (default: impressions, engagement)'
        }
      }
    }
  }
};

// Tool handlers
async function handleToolCall(name, args) {
  try {
    console.log(`Executing Facebook tool: ${name}`);
    
    switch (name) {
      case 'facebook_get_page_info': {
        const info = await facebookClient.getPageInfo();
        return {
          content: [{
            type: 'text',
            text: JSON.stringify(info, null, 2)
          }]
        };
      }

      case 'facebook_get_posts': {
        const posts = await facebookClient.getPosts(args.limit || 10);
        return {
          content: [{
            type: 'text',
            text: JSON.stringify(posts, null, 2)
          }]
        };
      }

      case 'facebook_get_comments': {
        if (!args.post_id) {
          return {
            content: [{
              type: 'text',
              text: JSON.stringify({ error: 'post_id is required' }, null, 2)
            }],
            isError: true
          };
        }
        const comments = await facebookClient.getComments(args.post_id, args.limit || 20);
        return {
          content: [{
            type: 'text',
            text: JSON.stringify(comments, null, 2)
          }]
        };
      }

      case 'facebook_get_messages': {
        const messages = await facebookClient.getMessages(args.limit || 20);
        return {
          content: [{
            type: 'text',
            text: JSON.stringify(messages, null, 2)
          }]
        };
      }

      case 'facebook_create_post': {
        if (!args.message) {
          return {
            content: [{
              type: 'text',
              text: JSON.stringify({ error: 'message is required' }, null, 2)
            }],
            isError: true
          };
        }
        const result = await facebookClient.createPost(args.message, args.link);
        return {
          content: [{
            type: 'text',
            text: JSON.stringify({
              success: true,
              post_id: result.id,
              url: `https://facebook.com/${result.id}`
            }, null, 2)
          }]
        };
      }

      case 'facebook_create_post_with_image': {
        if (!args.caption || !args.image_url) {
          return {
            content: [{
              type: 'text',
              text: JSON.stringify({ error: 'caption and image_url are required' }, null, 2)
            }],
            isError: true
          };
        }
        const result = await facebookClient.createPostWithImage(args.caption, args.image_url);
        return {
          content: [{
            type: 'text',
            text: JSON.stringify({
              success: true,
              post_id: result.id,
              url: `https://facebook.com/${result.id}`
            }, null, 2)
          }]
        };
      }

      case 'facebook_reply_to_comment': {
        if (!args.comment_id || !args.message) {
          return {
            content: [{
              type: 'text',
              text: JSON.stringify({ error: 'comment_id and message are required' }, null, 2)
            }],
            isError: true
          };
        }
        const result = await facebookClient.replyToComment(args.comment_id, args.message);
        return {
          content: [{
            type: 'text',
            text: JSON.stringify({
              success: true,
              comment_id: result.id
            }, null, 2)
          }]
        };
      }

      case 'facebook_get_insights': {
        const insights = await facebookClient.getPageInsights(args.metrics);
        return {
          content: [{
            type: 'text',
            text: JSON.stringify(insights, null, 2)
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
                name: 'mcp-facebook-server',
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
const PORT = process.env.PORT || 8810;

server.listen(PORT, async () => {
  console.log('='.repeat(60));
  console.log('MCP Facebook Server - Gold Tier AI Employee');
  console.log('='.repeat(60));
  console.log(`Server running on port ${PORT}`);
  console.log(`Facebook Page ID: ${config.page_id}`);
  console.log(`API Version: ${config.api_version}`);
  console.log('');
  console.log('Available tools:');
  Object.keys(tools).forEach(name => {
    console.log(`  - ${name}: ${tools[name].description}`);
  });
  console.log('');
  console.log('Press Ctrl+C to stop');
  console.log('='.repeat(60));
  
  // Test Facebook connection
  try {
    const info = await facebookClient.getPageInfo();
    console.log('✓ Connected to Facebook successfully');
    console.log(`✓ Page: ${info.name}`);
  } catch (error) {
    console.error('✗ Failed to connect to Facebook:', error.message);
    console.error('Please check your .env file and ensure token is valid');
  }
});

// Graceful shutdown
process.on('SIGINT', () => {
  console.log('\nShutting down MCP Facebook Server...');
  server.close(() => {
    console.log('Server closed');
    process.exit(0);
  });
});
