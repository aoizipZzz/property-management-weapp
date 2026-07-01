#!/usr/bin/env python3
"""
公建物业多项目管理系统 - 后端启动脚本
用法:
    python run.py              # 默认启动，开启热重载（开发模式）
    python run.py --prod       # 生产模式启动，关闭热重载
    python run.py --host 0.0.0.0 --port 8080
"""
import argparse
import sys
import uvicorn


def main():
    parser = argparse.ArgumentParser(description="Property Management System Backend Server")
    parser.add_argument("--host", default="0.0.0.0", help="监听主机 (默认: 0.0.0.0)")
    parser.add_argument("--port", type=int, default=8000, help="监听端口 (默认: 8000)")
    parser.add_argument("--prod", action="store_true", help="生产模式（关闭热重载）")
    args = parser.parse_args()

    reload = not args.prod
    log_level = "info" if reload else "warning"

    print("[Start] 启动 %s 服务器..." % ("生产" if args.prod else "开发"))
    print("   地址: http://%s:%s" % (args.host, args.port))
    print("   文档: http://%s:%s/docs" % (args.host, args.port))
    print("   热重载: %s" % ("开启" if reload else "关闭"))
    print("-" * 40)

    uvicorn.run(
        "app.main:app",
        host=args.host,
        port=args.port,
        reload=reload,
        log_level=log_level,
    )


if __name__ == "__main__":
    main()
