#!/usr/bin/env python3
"""使用更大的缓冲区测试MCP服务器"""
import asyncio
import json
import sys
import subprocess

async def test_mcp():
    # 启动MCP服务器
    proc = await asyncio.create_subprocess_exec(
        "node", "data/24633/dist/index.js",
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        limit=10*1024*1024  # 设置10MB缓冲区
    )
    
    try:
        # 初始化
        init_req = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {
                    "name": "test-client",
                    "version": "1.0.0"
                }
            }
        }
        
        proc.stdin.write((json.dumps(init_req) + "\n").encode())
        await proc.stdin.drain()
        
        # 读取初始化响应
        init_line = await proc.stdout.readline()
        print(f"✅ 初始化成功")
        
        # 通知初始化完成
        notif = {
            "jsonrpc": "2.0",
            "method": "notifications/initialized"
        }
        proc.stdin.write((json.dumps(notif) + "\n").encode())
        await proc.stdin.drain()
        
        # 请求工具列表
        tools_req = {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/list"
        }
        proc.stdin.write((json.dumps(tools_req) + "\n").encode())
        await proc.stdin.drain()
        
        # 读取工具列表响应（使用read而不是readline来处理大响应）
        response_data = b""
        while True:
            chunk = await proc.stdout.read(1024)
            if not chunk:
                break
            response_data += chunk
            if b"\n" in response_data:
                break
        
        response_text = response_data.decode()
        tools_data = json.loads(response_text.strip())
        
        if "result" in tools_data and "tools" in tools_data["result"]:
            tool_count = len(tools_data["result"]["tools"])
            print(f"✅ 成功获取工具列表，共 {tool_count} 个工具")
            if tool_count > 0:
                print(f"前3个工具: {[t['name'] for t in tools_data['result']['tools'][:3]]}")
        else:
            print(f"❌ 响应格式错误: {tools_data}")
    
    finally:
        proc.terminate()
        await proc.wait()

if __name__ == "__main__":
    asyncio.run(test_mcp())