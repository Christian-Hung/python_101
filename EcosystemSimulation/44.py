"""
生态系统模拟 - p5.js
===================

这个项目包含一个使用 p5.js 创建的生态系统模拟。

使用方法：
1. 在 VS Code 中安装 "Live Server" 扩展
2. 右键点击 44.html 文件
3. 选择 "Open with Live Server"
4. 浏览器会自动打开并运行模拟

或者使用 Python 内置服务器：
1. 在终端运行: python -m http.server 8000
2. 浏览器访问: http://localhost:8000/44.html

生态系统特性：
- 草：绿色圆点，作为资源自动生长
- 食草动物：绿色三角形，会寻找并吃掉草
- 食肉动物：红色三角形，会捕猎食草动物
- 所有生物都会消耗能量，需要食物维持生命
- 能量足够时可以繁殖，产生具有变异的后代
- 系统会显示实时的种群统计信息
"""

import http.server
import socketserver
import webbrowser
import os
import threading

PORT = 8000

class MyHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
        self.send_header('Pragma', 'no-cache')
        self.send_header('Expires', '0')
        super().end_headers()

def start_server():
    """启动本地 HTTP 服务器"""
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    handler = MyHTTPRequestHandler
    httpd = socketserver.TCPServer(("", PORT), handler)
    print(f"服务器已启动: http://localhost:{PORT}")
    print(f"请在浏览器中打开: http://localhost:{PORT}/44.html")
    print("按 Ctrl+C 停止服务器")
    httpd.serve_forever()

if __name__ == "__main__":
    # 延迟打开浏览器
    def open_browser():
        import time
        time.sleep(1)
        webbrowser.open(f'http://localhost:{PORT}/44.html')
    
    browser_thread = threading.Thread(target=open_browser)
    browser_thread.daemon = True
    browser_thread.start()
    
    try:
        start_server()
    except KeyboardInterrupt:
        print("\n服务器已停止")

