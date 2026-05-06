from flask import Flask, request, redirect, render_template_string
import requests

app = Flask(__name__)

# --- 配置你的 App 信息 ---
CLIENT_ID = "xxxxx"
CLIENT_SECRET = "xxxxx"
REDIRECT_URI = "http://localhost:5000/auth/callback"
SCOPES = "read_files,write_files"

# 简易 HTML 模板
HTML_PAGE = """
<!DOCTYPE html>
<html>
<head><title>Shopify Token Getter</title></head>
<body style="font-family: sans-serif; text-align: center; padding-top: 50px;">
    <h2>Shopify OAuth 可视化获取工具</h2>
    {% if not token %}
        <form action="/auth">
            <input type="text" name="shop" placeholder="输入店铺域名 (如: xxx.myshopify.com)" style="width: 300px; padding: 10px;">
            <button type="submit" style="padding: 10px 20px; cursor: pointer;">开始授权</button>
        </form>
    {% else %}
        <div style="background: #f4f4f4; padding: 20px; display: inline-block; border-radius: 8px;">
            <p><strong>✅ 成功获取 Access Token:</strong></p>
            <code style="font-size: 1.2em; color: #d63384;">{{ token }}</code>
            <p style="color: #666; font-size: 0.8em;">(请立即复制保存，此 Token 不会再次显示)</p>
        </div>
    {% endif %}
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_PAGE)

@app.route('/auth')
def auth():
    shop = request.args.get('shop')
    if not shop:
        return "请输入店铺域名", 400
    
    # 构造授权 URL
    auth_url = (
        f"https://{shop}/admin/oauth/authorize?"
        f"client_id={CLIENT_ID}&"
        f"scope={SCOPES}&"
        f"redirect_uri={REDIRECT_URI}"
    )
    return redirect(auth_url)

@app.route('/auth/callback')
def callback():
    shop = request.args.get('shop')
    code = request.args.get('code')
    
    if not code:
        return "未能获取到 Code", 400

    # 换取 Access Token
    access_token_url = f"https://{shop}/admin/oauth/access_token"
    payload = {
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "code": code
    }
    
    response = requests.post(access_token_url, json=payload)
    res_data = response.json()
    
    token = res_data.get("access_token")
    if token:
        return render_template_string(HTML_PAGE, token=token)
    else:
        return f"获取失败: {res_data}", 400

if __name__ == '__main__':
    print("服务已启动，请访问: http://localhost:5000")
    app.run(port=5000)
