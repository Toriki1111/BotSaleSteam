from steam_api import get_top_deals
from notifier import send_to_discord
from dotenv import load_dotenv

# Nạp biến môi trường từ file .env (If running on Local)
load_dotenv()


def select_deals(deals):
    selected = []
    for deal in deals:
        if not isinstance(deal, dict):
            continue
        if any(not str(deal.get(key) or "").strip() for key in ("title", "steamAppID")):
            continue
        if any(deal.get(key) in (None, "") for key in ("normalPrice", "salePrice")):
            continue
        try:
            savings = float(deal["savings"])
        except (KeyError, TypeError, ValueError, OverflowError):
            continue
        if 90 <= savings <= 100:
            selected.append((savings, deal))
    selected.sort(key=lambda item: item[0], reverse=True)
    return [deal for _, deal in selected]


def main():
    print("🚀 Bắt đầu quy trình quét deal Steam...")
    all_deals = get_top_deals()
    if not all_deals:
        print("❌ Không tìm thấy deal nào hoặc lỗi API.")
        return

    hot_deals = select_deals(all_deals)
    print(f"📊 Tìm thấy {len(hot_deals)} deal giảm từ 90% trở lên.")

    if hot_deals:
        send_to_discord(hot_deals)
        print("✅ Đã xử lý xong và gửi lệnh đến Discord.")
    else:
        print("ℹ️ Hôm nay không có deal nào đạt mốc 90%. Hẹn ngày mai!")


if __name__ == "__main__":
    main()
