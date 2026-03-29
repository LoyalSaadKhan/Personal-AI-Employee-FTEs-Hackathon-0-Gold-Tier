#!/usr/bin/env python3
"""
Facebook MCP Client - Quick Commands
Usage: python facebook_mcp_client.py <command> [args]
"""

import sys
import json
import requests

MCP_URL = "http://localhost:8810"

def call_mcp_tool(tool_name, args=None):
    """Call an MCP tool and return result"""
    
    request = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {
            "name": tool_name,
            "arguments": args or {}
        }
    }
    
    try:
        response = requests.post(MCP_URL, json=request, timeout=30)
        result = response.json()
        
        if 'result' in result:
            content = result['result'].get('content', [{}])[0].get('text', '')
            return json.loads(content) if content else {}
        elif 'error' in result:
            print(f"Error: {result['error'].get('message', 'Unknown error')}")
            return None
        else:
            return result
            
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to MCP server")
        print("   Make sure server is running: node index.js")
        return None
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def print_result(result, title="Result"):
    """Pretty print result"""
    print(f"\n{'='*60}")
    print(f"📋 {title}")
    print('='*60)
    if isinstance(result, dict):
        print(json.dumps(result, indent=2))
    else:
        print(result)
    print('='*60)

# Commands
commands = {
    'page_info': {
        'tool': 'facebook_get_page_info',
        'args': {},
        'title': 'Facebook Page Info'
    },
    'posts': {
        'tool': 'facebook_get_posts',
        'args': {'limit': 5},
        'title': 'Recent Facebook Posts'
    },
    'messages': {
        'tool': 'facebook_get_messages',
        'args': {'limit': 10},
        'title': 'Recent Facebook Messages'
    },
    'insights': {
        'tool': 'facebook_get_insights',
        'args': {},
        'title': 'Facebook Page Insights'
    }
}

def main():
    if len(sys.argv) < 2:
        print("="*60)
        print("Facebook MCP Client - Quick Commands")
        print("="*60)
        print()
        print("Usage: python facebook_mcp_client.py <command> [args]")
        print()
        print("Commands:")
        print("  page_info              - Get page information")
        print("  posts                  - Get recent posts")
        print("  comments <post_id>     - Get comments on a post")
        print("  messages               - Get recent messages")
        print("  create <message>       - Create a text post")
        print("  reply <comment_id> <message> - Reply to comment")
        print("  insights               - Get page analytics")
        print()
        print("Examples:")
        print("  python facebook_mcp_client.py page_info")
        print("  python facebook_mcp_client.py posts")
        print('  python facebook_mcp_client.py create "Hello World!"')
        print()
        return
    
    command = sys.argv[1]
    
    if command == 'page_info':
        result = call_mcp_tool('facebook_get_page_info')
        print_result(result, 'Facebook Page Info')
        
    elif command == 'posts':
        result = call_mcp_tool('facebook_get_posts', {'limit': 5})
        print_result(result, 'Recent Facebook Posts')
        
    elif command == 'comments':
        if len(sys.argv) < 3:
            print("❌ Usage: python facebook_mcp_client.py comments <post_id>")
            return
        post_id = sys.argv[2]
        result = call_mcp_tool('facebook_get_comments', {'post_id': post_id})
        print_result(result, f'Comments on Post {post_id}')
        
    elif command == 'messages':
        result = call_mcp_tool('facebook_get_messages', {'limit': 10})
        print_result(result, 'Recent Facebook Messages')
        
    elif command == 'create':
        if len(sys.argv) < 3:
            print("❌ Usage: python facebook_mcp_client.py create <message>")
            return
        message = ' '.join(sys.argv[2:])
        result = call_mcp_tool('facebook_create_post', {'message': message})
        if result and result.get('success'):
            print("\n✅ Post created successfully!")
            print(f"   Post ID: {result.get('post_id')}")
            print(f"   URL: {result.get('url')}")
        else:
            print("\n❌ Failed to create post")
            print_result(result, 'Error')
            
    elif command == 'reply':
        if len(sys.argv) < 4:
            print("❌ Usage: python facebook_mcp_client.py reply <comment_id> <message>")
            return
        comment_id = sys.argv[2]
        message = ' '.join(sys.argv[3:])
        result = call_mcp_tool('facebook_reply_to_comment', {
            'comment_id': comment_id,
            'message': message
        })
        if result and result.get('success'):
            print("\n✅ Reply posted successfully!")
            print(f"   Comment ID: {result.get('comment_id')}")
        else:
            print("\n❌ Failed to reply")
            print_result(result, 'Error')
            
    elif command == 'insights':
        result = call_mcp_tool('facebook_get_insights')
        print_result(result, 'Facebook Page Insights')
        
    else:
        print(f"❌ Unknown command: {command}")
        print("Run without arguments to see help")

if __name__ == '__main__':
    main()
