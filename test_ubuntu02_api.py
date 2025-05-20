import httpx
import time
import asyncio

# 虚拟机 FastAPI 服务 IP
BASE_URL = "http://192.168.16.129:8001"

# 需要测试的接口路径列表
ENDPOINTS = [
    "/api/payment/payment_total_amount",
    "/api/payment/payment_top_ten_merchant",
    "/api/payment/payment_top_ten_country",
    "/api/payment/recent_payment",
    "/api/payment/payment_top_ten_payment_method",
    "/api/payment/get_payment_data_per_month",
    "/api/payment/get_all_merchant",
    "/api/payment/get_payment_list?page=1000&limit=20",
    "/api/payment/payment_top_ten_payment_currency",
    "/api/payment/payment_data_quarterly",
    "/api/payment/get_merchant_amount_by_date?merchant_account=NoceraECOM&start_date=1728143999000&end_date=1741190399000",
    "/api/payment/get_merchant_amount?merchant_account=NoceraECOM&start_date=1730736000000&end_date=1741190399000",
    "/api/payment/payment_data_quarterly",
    "/api/payment/get_merchant_amount_by_date?merchant_account=NoceraECOM&start_date=1728143999000&end_date=1741190399000",
    "/api/payment/get_merchant_amount?merchant_account=NoceraECOM&start_date=1730736000000&end_date=1741190399000"
]


async def fetch(client, url):
    start_time = time.perf_counter()
    try:
        response = await client.get(url, timeout=10.0)
        duration = time.perf_counter() - start_time
        print(f"{url} -> {response.status_code} in {duration:.2f}s")
    except Exception as e:
        print(f"{url} -> ERROR: {e}")


async def main():
    async with httpx.AsyncClient(base_url=BASE_URL) as client:
        tasks = [fetch(client, endpoint) for endpoint in ENDPOINTS]
        await asyncio.gather(*tasks)


if __name__ == "__main__":
    asyncio.run(main())
