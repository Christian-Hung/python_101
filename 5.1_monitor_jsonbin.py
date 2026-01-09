import requests
import time
import json

# 配置 (与 jsonbin.py 保持一致)
BIN_ID = "6938d665ae596e708f8f1792"  # 注意：去掉了末尾空格
ACCESS_KEY = "693a199b43b1c97be9e59b0fa"  # 使用与 jsonbin.py 相同的密钥
URL = f"https://api.jsonbin.io/v3/b/{BIN_ID}/latest"
HEADERS = {"X-Access-Key": ACCESS_KEY}

print(f"🎧 开始监听 JSONBin ({BIN_ID})...")
print("按 Ctrl+C 停止")
print("-" * 30)

last_text = None

try:
    while True:
        try:
            # 1. 获取最新数据
            response = requests.get(URL, headers=HEADERS)
            
            if response.status_code == 200:
                data = response.json().get("record", {})
                current_text = data.get("text")
                is_read = data.get("read")
                timestamp = data.get("timestamp")

                # 2. 如果内容变了，或者是新生成的未读消息，就打印
                if current_text != last_text:
                    print(f"\n[新消息] {timestamp}")
                    print(f"内容: {current_text}")
                    print(f"状态: {'已读' if is_read else '未读'}")
                    print("-" * 30)
                    last_text = current_text
            else:
                # 详细错误信息
                error_detail = response.text if hasattr(response, 'text') else "无详细信息"
                print(f"❌ 获取失败: HTTP {response.status_code}")
                print(f"   错误详情: {error_detail}")
                print(f"   请检查:")
                print(f"   1. BIN_ID 是否正确: {BIN_ID}")
                print(f"   2. ACCESS_KEY 是否有 READ 权限")
                print(f"   3. 网络连接是否正常")

        except requests.exceptions.RequestException as e:
            print(f"❌ 网络请求错误: {e}")
        except json.JSONDecodeError as e:
            print(f"❌ JSON 解析错误: {e}")
            print(f"   响应内容: {response.text[:200] if 'response' in locals() else 'N/A'}")
        except Exception as e:
            print(f"❌ 发生未知错误: {e}")
            import traceback
            traceback.print_exc()
            
        # 3. 每2秒查一次
        time.sleep(2)

except KeyboardInterrupt:
    print("\n🛑 停止监听")

