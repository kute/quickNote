"""速记 QuickNote — CLI 入口"""

import sys, os, signal, threading, subprocess, argparse


def cmd_start(args):
    """启动 Flask + 热键守护子进程"""
    from .server import app, init_db
    from .config import load_config

    config = load_config()
    host = config["server_host"]
    port = config["server_port"]
    shortcut_rec = config["shortcut_record"]
    shortcut_mgr = config["shortcut_manager"]

    init_db()

    # Flask 在 daemon 线程
    def _flask():
        app.run(host=host, port=port, debug=args.debug, use_reloader=False)

    threading.Thread(target=_flask, daemon=True).start()

    print(f"""
╔══════════════════════════════════╗
║       ⚡ 速记 QuickNote           ║
║                                  ║
║  {shortcut_rec:>6}  笔记列表        ║
║  {shortcut_mgr:>6}  快捷录入        ║
║                                  ║
║  服务: http://{host}:{port}         ║
║  按 Ctrl+C 退出                   ║
╚══════════════════════════════════╝
""")

    # 启动独立热键守护子进程
    daemon_script = os.path.join(os.path.dirname(__file__), "hotkey_daemon.py")
    hotkey_proc = None
    if not args.no_hotkey:
        try:
            hotkey_proc = subprocess.Popen(
                [sys.executable, daemon_script],
            )
        except Exception as e:
            print(f"  ⚠ 热键启动失败: {e}")

    def _shutdown(sig=None, frame=None):
        if hotkey_proc and hotkey_proc.poll() is None:
            hotkey_proc.terminate()
        print("\n  已退出")
        sys.exit(0)

    signal.signal(signal.SIGINT, _shutdown)
    signal.signal(signal.SIGTERM, _shutdown)

    # 等待 Ctrl+C
    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        _shutdown()


def cmd_config(args):
    from .config import load_config, save_config, DEFAULT_CONFIG
    import json

    config = load_config()
    if args.set:
        key, _, value = args.set.partition("=")
        key, value = key.strip(), value.strip()
        if not key or not value:
            print("用法: quicknote config --set KEY=VALUE")
            sys.exit(1)
        config[key] = value
        save_config(config)
        print(f"✓ {key} = {value}")
        print("  重启服务生效")
    else:
        print(json.dumps(config, indent=2, ensure_ascii=False))


def cmd_init(args):
    from .database import init_db
    init_db()
    print("✓ 数据库初始化完成")


def cmd_open(args):
    import webbrowser
    from .config import load_config
    h, p = load_config()["server_host"], load_config()["server_port"]
    webbrowser.open(f"http://{h}:{p}/{args.what}/")


def main():
    parser = argparse.ArgumentParser(prog="quicknote")
    sub = parser.add_subparsers(dest="command")

    p = sub.add_parser("start", help="启动服务 + 快捷键")
    p.add_argument("--debug", action="store_true")
    p.add_argument("--no-hotkey", action="store_true")

    p = sub.add_parser("config", help="查看/修改配置")
    p.add_argument("--set", type=str, help="--set shortcut_record=cmd+9")

    sub.add_parser("init", help="初始化数据库")
    p = sub.add_parser("open", help="浏览器打开页面")
    p.add_argument("what", choices=["panel", "manager"])

    args = parser.parse_args()
    if args.command in ("start", None):
        cmd_start(args)
    elif args.command == "config":
        cmd_config(args)
    elif args.command == "init":
        cmd_init(args)
    elif args.command == "open":
        cmd_open(args)
