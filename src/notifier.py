import os
import requests
import pytz
from datetime import datetime
from dotenv import load_dotenv

# Nạp biến môi trường từ .env (cho máy local)
load_dotenv()

BATCH_SIZE = 10


def send_to_discord(deals):
    if not deals:
        print("ℹ️ No deal today")
        return

    # 1. Lấy Webhook URL từ GitHub Secrets hoặc .env
    webhook_url = os.getenv("DISCORD_WEBHOOK_URL", "").strip()
    if not webhook_url:
        webhook_url = os.getenv("DISCORD_WEBHOOK", "").strip()

    if not webhook_url:
        raise RuntimeError("Missing Discord webhook configuration")

    # 2. Lấy ngày hiện tại theo múi giờ Việt Nam (ICT)
    vietnam_tz = pytz.timezone('Asia/Ho_Chi_Minh')
    now = datetime.now(vietnam_tz)
    date_str = now.strftime("%d/%m/%Y")

    print(f"📡 Prepare to send {len(deals)} deal onto Discord...")

    # 3. KỸ THUẬT CHIA NHÓM: Cứ 10 deal gửi 1 tin nhắn (Giới hạn của Discord)
    # range(start, stop, step) -> nhảy bước 10
    total_parts = (len(deals) + BATCH_SIZE - 1) // BATCH_SIZE
    for part_number, i in enumerate(range(0, len(deals), BATCH_SIZE), start=1):
        chunk = deals[i:i + BATCH_SIZE]
        embeds = []

        for deal in chunk:
            # Tạo khung hiển thị (Embed) cho từng game
            embed = {
                "title": deal['title'],
                "url": f"https://store.steampowered.com/app/{deal['steamAppID']}",
                "color": 15158332, # Màu đỏ rực rỡ
                "fields": [
                    {"name": "Original Price", "value": f"${deal['normalPrice']}", "inline": True},
                    {"name": "Sale Price", "value": f"${deal['salePrice']}", "inline": True},
                    {"name": "Discount", "value": f"📉 {deal['savings']}%", "inline": True}
                ],
                "image": {"url": f"https://cdn.cloudflare.steamstatic.com/steam/apps/{deal['steamAppID']}/header.jpg"},
                "footer": {"text": "Deals via CheapShark"}
            }
            embeds.append(embed)

        # 4. Gom nhóm vào Payload
        # Nếu là nhóm đầu tiên (i=0) thì hiện tiêu đề to, các nhóm sau hiện tiêu đề phụ

        content_msg = f"📢 **STEAM DEALS - {date_str} (Part {part_number}/{total_parts})** 📢\nCheck out today's deals!" if i == 0 else f"--- Next (Part {part_number}/{total_parts}) ---"

        payload = {
            "content": content_msg,
            "embeds": embeds
        }

        # 5. Thực hiện gửi request
        try:
            response = requests.post(
                webhook_url, json=payload, timeout=15, allow_redirects=False
            )
        except requests.RequestException:
            raise RuntimeError(f"Discord request failed for part {part_number}") from None

        if not 200 <= response.status_code < 300:
            raise RuntimeError(f"Discord part {part_number}: HTTP {response.status_code}")
        print(f"✅ Sent complete part {part_number}")
