import aiohttp
import asyncio

# 设置API URL
url = "http://192.168.110.13:8000/api/merchant/{merchant_id}/transactions/{system_order_id}/refund"
headers = {
    "Authorization": "Bearer 48040d758ba0429394819f22c628401f"  # 添加 Bearer Token
}

# 发送请求的异步函数
async def send_refund_request(session, merchant_id, system_order_id, refund_amount):
    # 根据订单号构造不同的退款金额
    refund_data = {
        "data": {
            "refund_amount": refund_amount,
            "refund_reason": "requested_by_customer",
            "refund_reason_note": "nostrud aliquip eiusmod irure"
        }
    }
    try:
        async with session.post(url.format(merchant_id=merchant_id, system_order_id=system_order_id),
                                json=refund_data, headers=headers) as response:
            print(f"Status Code: {response.status}, Response: {await response.json()}")
    except Exception as e:
        print(f"Error during request: {e}")

# 使用asyncio模拟并发请求
async def simulate_multiple_requests():
    # 将 system_order_ids 和对应的退款金额绑定在一起
    system_orders = [
        {'system_order_id': 'pi_ImL1A6aDcOLmuA9uNQSuMzly', 'refund_amount': '1000'},
        {'system_order_id': 'pi_r4Tz3uH0lqJElAbuoKkF6sxm', 'refund_amount': '900'},
        {'system_order_id': 'pi_mUFAVJvr8WbBx3Le7dM2dXmC', 'refund_amount': '1200'},
        {'system_order_id': 'pi_841dGDhW4pAscIaVgyolsHZQ', 'refund_amount': '1500'},
        {'system_order_id': 'pi_dDGQuHmMuhfIXiRehR1MYbZN', 'refund_amount': '800'},
        {'system_order_id': 'pi_Eck35vCcJlJdXotR3DwS2smU', 'refund_amount': '1000'},
        {'system_order_id': 'pi_RIHKyxStABnDTqnZniaBuCKF', 'refund_amount': '1100'},
        {'system_order_id': 'pi_eXLikJUtWyQOlHb6gHiS8V8a', 'refund_amount': '950'},
        {'system_order_id': 'pi_ilVRouQ4CHLvcr9PicScWLmB', 'refund_amount': '1250'},
        {'system_order_id': 'pi_6vgE2S98uMsZPUGd6Mviacgb', 'refund_amount': '1350'}
    ]

    async with aiohttp.ClientSession() as session:
        tasks = []
        # 为每个订单号创建请求
        for order in system_orders:
            merchant_id = "1"
            system_order_id = order['system_order_id']
            refund_amount = order['refund_amount']
            tasks.append(send_refund_request(session, merchant_id, system_order_id, refund_amount))
            print(f"退款单号：{system_order_id}，退款金额：{refund_amount}")
        # 并发执行所有请求
        await asyncio.gather(*tasks)

if __name__ == "__main__":
    asyncio.run(simulate_multiple_requests())
