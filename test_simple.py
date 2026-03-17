#!/usr/bin/env python3
"""简单测试脚本，验证MCP服务器能正常返回工具列表"""
import asyncio
import json
import subprocess
import sys

async def test_mcp():
    proc = await asyncio.create_subprocess_exec(
        sys.executable, "-c",
        """
import asyncio
import json

async def main():
    proc = await asyncio.create_subprocess_exec(
        "node", "data/24633/dist/index.js",
        stdin=asyncio.subprocess.PIPE,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE
    )
    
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
    
    proc.stdin.write((json.dumps(init_req) + "\\n").encode())
    await proc.stdin.drain()
    
    # 读取初始化响应
    init_line = await proc.stdout.readline()
    print(f"Init response: {init_line.decode()[:200]}")
    
    # 通知初始化完成
    notif = {
        "jsonrpc": "2.0",
        "method": "notifications/initialized"
    }
    proc.stdin.write((json.dumps(notif) + "\\n").encode())
    await proc.stdin.drain()
    
    # 请求工具列表
    tools_req = {
        "jsonrpc": "2.0",
        "id": 2,
        "method": "tools/list"
    }
    proc.stdin.write((json.dumps(tools_req) + "\\n").encode())
    await proc.stdin.drain()
    
    # 读取工具列表响应
    tools_line = await proc.stdout.readline()
    tools_data = json.loads(tools_line.decode())
    
    if "result" in tools_data and "tools" in tools_data["result"]:
        tool_count = len(tools_data["result"]["tools"])
        print(f"✅ 成功获取工具列表，共 {tool_count} 个工具")
        print(f"前5个工具: {[t['name'] for t in tools_data['result']['tools'][:5]]}")
    else:
        print(f"❌ 响应格式错误: {tools_data}")
    
    proc.terminate()
    await proc.wait()

asyncio.run(main())
        """,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE
    )
    
    stdout, stderr = await proc.communicate()
    if proc.returncode == 0:
        print(stdout.decode())
    else:
        print(f"Error: {stderr.decode()}")

asyncio.run(test_mcp())
