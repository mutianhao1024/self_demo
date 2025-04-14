from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field, model_validator, EmailStr
from typing import Optional, Literal, Dict, Any
import stripe
import requests
from dotenv import load_dotenv
import os
import logging
from datetime import datetime

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 加载环境变量
load_dotenv()
# logger.info(f"STRIPE_SECRET_KEY: {os.getenv('STRIPE_SECRET_KEY')}")
# logger.info(f"STRIPE_ACCOUNT_ID: {os.getenv('STRIPE_ACCOUNT_ID')}")

app = FastAPI(
    title="Stripe Payment API",
    description="使用 FastAPI 和 Stripe 实现的支付与退款服务",
    version="1.0.0",
)

# 设置 Stripe 配置
# stripe.api_key = os.getenv("STRIPE_SECRET_KEY")
# account_id = os.getenv("STRIPE_ACCOUNT_ID")
STRIPE_API_KEY = os.getenv("STRIPE_SECRET_KEY")
STRIPE_ACCOUNT_ID = os.getenv("STRIPE_ACCOUNT_ID")
# 从环境变量中获取 Stripe 签名密钥
STRIPE_WEBHOOK_SECRET = os.getenv("STRIPE_WEBHOOK_SECRET")
BASE_URL = "https://api.stripe.com/v1"
HEADERS = {
    "Authorization": f"Bearer {STRIPE_API_KEY}",
    "Content-Type": "application/x-www-form-urlencoded"
}
if STRIPE_ACCOUNT_ID:
    HEADERS["Stripe-Account"] = STRIPE_ACCOUNT_ID


# 模型定义
class BaseModelWithTrim(BaseModel):
    @model_validator(mode="before")
    def trim_strings(cls, values):
        for key, value in values.items():
            if isinstance(value, str):
                values[key] = value.strip()
        return values


class DeviceInfoSchema(BaseModelWithTrim):
    color_depth: Optional[int] = Field(None)
    screen_height: Optional[int] = Field(None)
    screen_width: Optional[int] = Field(None)
    time_zone_offset: Optional[int] = Field(None)
    device_token_id: Optional[str] = Field(None)
    device_language: Optional[str] = Field(None)


class BrowserInfoSchema(BaseModelWithTrim):
    user_agent: str = Field(...)
    accept_header: Optional[str] = Field(None)
    java_enabled: Optional[bool] = Field(False)
    java_script_enabled: Optional[bool] = Field(False)
    language: Optional[str] = Field(None)

    @model_validator(mode="before")
    def validate_required_fields(cls, values):
        required_fields = ["user_agent"]
        for field in required_fields:
            if not values.get(field) or not str(values[field]).strip():
                raise ValueError(f"{field} 不能为空或空字符串")
        return values


class EnvSchema(BaseModelWithTrim):
    terminal_type: Literal["WEB", "MOBILE", "APP", "MINI_APP"] = Field(...)
    client_ip: str = Field(...)
    browser_info: BrowserInfoSchema = Field(...)
    device_info: Optional[DeviceInfoSchema] = Field(None)

    @model_validator(mode="before")
    def validate_required_fields(cls, values):
        if not values.get("terminal_type") or not values.get("client_ip"):
            raise ValueError("terminal_type 和 client_ip 为必填字段")
        return values


class GoodsSchema(BaseModelWithTrim):
    goods_id: str = Field(...)
    goods_name: str = Field(...)
    goods_category: str = Field(...)
    goods_quantity: int = Field(...)
    goods_url: str = Field(...)
    goods_img_url: Optional[str] = Field(None)
    goods_price: int = Field(...)
    delivery_method_type: Literal['PHYSICAL', 'DIGITAL'] = Field(...)

    @model_validator(mode="before")
    def validate_required_fields(cls, values):
        required_fields = ["goods_id", "goods_name", "goods_category", "goods_url", "delivery_method_type",
                           "goods_price", "goods_quantity"]
        for field in required_fields:
            if not values.get(field) or not str(values[field]).strip():
                raise ValueError(f"{field} 不能为空或空字符串")
        return values


class ShippingAddressSchema(BaseModelWithTrim):
    country: str = Field(..., max_length=2)
    state: str = Field(..., max_length=32)
    city: str = Field(..., max_length=32)
    address1: str = Field(..., max_length=256)
    address2: Optional[str] = Field(None, max_length=256)
    zip_code: str = Field(..., max_length=32)


class ShippingNameSchema(BaseModelWithTrim):
    first_name: str = Field(..., max_length=32)
    last_name: str = Field(..., max_length=32)
    full_name: str = Field(..., max_length=128)


class ShippingSchema(BaseModelWithTrim):
    shipping_name: ShippingNameSchema
    shipping_address: ShippingAddressSchema
    email: EmailStr = Field(..., max_length=64)
    phone: str = Field(..., max_length=25)
    carrier: Optional[str] = Field(None, max_length=50)


class PaymentDataSchema(BaseModelWithTrim):
    card_number: str = Field(..., description="银行卡号", pattern=r"^\d{13,19}$")
    expiry_year: str = Field(..., max_length=2, description="银行卡的到期年份 (两位数字，如 '24')", pattern=r"^\d{2}$")
    expiry_month: str = Field(..., max_length=2, description="银行卡的过期月份 (01-12)", pattern=r"^(0[1-9]|1[0-2])$")
    cvv: str = Field(..., min_length=3, max_length=4, description="银行卡的 CVV 码（3-4 位）", pattern=r"^\d{3,4}$")
    requires_3ds: Optional[bool] = Field(None, description="是否需要 3DS 验证")
    country: str = Field(..., max_length=2, description="订单国家")
    card_holder_name: ShippingNameSchema
    billing_address: ShippingAddressSchema

    @model_validator(mode="before")
    def validate_expiry_date(cls, values):
        if "expiry_year" in values and "expiry_month" in values:
            try:
                expiry_year = int("20" + values["expiry_year"])
                expiry_month = int(values["expiry_month"])
                now = datetime.now()
                if expiry_year < now.year or (expiry_year == now.year and expiry_month < now.month):
                    raise ValueError("银行卡已过期！")
            except ValueError:
                raise ValueError("无效的到期年月！")
        return values


class PaymentMethodSchema(BaseModelWithTrim):
    payment_type: str = Field(..., description="支付方式类型")
    payment_data: PaymentDataSchema


class PaymentAmountSchema(BaseModelWithTrim):
    currency: str = Field(..., max_length=3, description="币种代码")
    value: int = Field(..., description="金额值，最小货币单位")


class OrderSchema(BaseModelWithTrim):
    merchant_order_id: str = Field(..., max_length=64, description="订单唯一标识")
    goods: Optional[list[GoodsSchema]] = Field(None, description="商品信息")
    shipping: ShippingSchema
    payment_amount: PaymentAmountSchema
    payment_method: PaymentMethodSchema
    metadata: Optional[Dict[str, str]] = Field(None, description="键值对形式的元数据")


class PaymentRequestSchema(BaseModelWithTrim):
    env: EnvSchema
    order: OrderSchema
    merchant_id: str = Field(..., description="商户唯一标识")
    redirect_url: str = Field(..., description="支付完成后的重定向链接")
    external_request_order_id: Optional[str] = Field(None, description="请求渠道时生成的订单号，唯一标识")
    system_order_id: Optional[str] = Field(None, description="系统生成的订单号，唯一标识")
    system_three_ds_redirect_url: Optional[str] = Field(None, description="系统3DS跳转地址")
    system_three_ds_return_url: Optional[str] = Field(None, description="系统3DS返回地址")


class ChannelPaymentResponseSchema(BaseModel):
    channel_order_id: Optional[str] = Field(None, description="支付网关返回的订单 ID")
    status: str = Field(..., description="支付状态，例如 'pending'、'success'、'failed'")
    redirect_url: Optional[str] = Field(None, description="支付重定向 URL，3D Secure 场景可能会返回")
    detail: Optional[Dict[str, str]] = Field(None, description="包含详细错误信息的字典（如错误码、错误消息）")


# 退款相关 Schema
class RefundRequestSchema(BaseModelWithTrim):
    channel_order_id: str = Field(..., description="PaymentIntent ID")
    refund_amount: Optional[int] = Field(None, description="退款金额（单位：分），为空则全额退款")
    system_order_id: str = Field(..., description="系统订单 ID")
    external_refund_id: str = Field(..., description="外部退款 ID，用于幂等性")
    refund_request_id: str = Field(..., description="退款请求 ID")


class RefundResponseSchema(BaseModel):
    channel_refund_id: Optional[str] = Field(None, description="退款 ID")
    status: str = Field(..., description="退款状态")
    detail: Optional[Dict[str, str]] = Field(None, description="错误详情")


# 查询支付详情的响应 Schema
class PaymentDetailsResponseSchema(BaseModel):
    channel_order_id: str = Field(..., description="PaymentIntent ID")
    status: str = Field(..., description="支付状态")
    amount: int = Field(..., description="支付金额")
    currency: str = Field(..., description="货币")
    metadata: Dict[str, Any] = Field(..., description="支付元数据")
    payment_method: Dict[str, Any] = Field(..., description="支付方法详情")
    created: int = Field(..., description="创建时间戳")
    charges: list = Field(..., description="收费记录")
    refunds: list = Field(..., description="退款记录")


# 状态和错误映射
class GatewayPaymentStatus:
    SUCCESS = "success"
    PENDING = "pending"
    FAILED = "failed"


"""
{
    "env": {
        "terminal_type": "WEB",
        "client_ip": "143.45.4.222",
        "browser_info": {
            "user_agent": "Mozilla/5.0 (compatible; MSIE 7.0; Windows NT 5.1; Trident/5.1)",
            "accept_header": "application/json",
            "java_enabled": true,
            "java_script_enabled": false,
            "language": "en_US"
        },
        "device_info": {
            "time_zone_offset": -120,
            "device_language": "en_US",
            "device_token_id": "9c4c83e6-ced7-4753-9719-6c32b5c83a66",
            "screen_width": 768,
            "screen_height": 1024,
            "color_depth": 41
        }
    },
    "order": {
        "merchant_order_id": "test_order_123",
        "goods": [
            {
                "goods_id": "d339561d-121d-4dcb-9981-10f71ada21fe",
                "goods_name": "Product 1",
                "goods_category": "food",
                "goods_quantity": 1,
                "goods_price": 5000,
                "goods_url": "https://example.com/product/food",
                "delivery_method_type": "PHYSICAL",
                "goods_img_url": "https://example.com/product/food.png"
            }
        ],
        "shipping": {
            "shipping_name": {
                "first_name": "John",
                "last_name": "Doe",
                "full_name": "John Doe"
            },
            "shipping_address": {
                "country": "US",
                "state": "CA",
                "city": "Fresno",
                "address1": "1362 Fresno St",
                "address2": "",
                "zip_code": "93706"
            },
            "email": "john.doe@example.com",
            "phone": "+15592377661",
            "carrier": "USPS"
        },
        "payment_amount": {
            "currency": "USD",
            "value": 10000
        },
        "payment_method": {
            "payment_type": "CARD",
            "payment_data": {
                "country": "US",
                "card_number": "4111111111111111",
                "expiry_year": "30",
                "expiry_month": "03",
                "cvv": "737",
                "requires_3ds": false,
                "card_holder_name": {
                    "first_name": "John",
                    "last_name": "Doe",
                    "full_name": "John Doe"
                },
                "billing_address": {
                    "country": "GB",
                    "state": "ENG",
                    "city": "London",
                    "address1": "123 Baker Street",
                    "address2": "Apartment 3B",
                    "zip_code": "NW1 6XE"
                }
            }
        },
        "metadata": {
            "shop": "happy",
            "domain": "example.com"
        }
    },
    "merchant_id": "1",
    "redirect_url": "https://example.com/return",
    "external_request_order_id": "ext_test_123_2",
    "system_order_id": "sys_test_2",
    "system_three_ds_return_url": "https://example.com/3ds-return"
}

"""


# 创建支付接口
@app.post("/create-payment", response_model=ChannelPaymentResponseSchema, summary="创建并发起 Stripe 支付")
async def create_payment(data: PaymentRequestSchema):
    try:
        # 获取用户信息
        billing_address = data.order.payment_method.payment_data.billing_address

        # 1. 创建 PaymentMethod
        payment_method_url = f"{BASE_URL}/payment_methods"
        payment_method_payload = {
            "type": "card",
            "card[number]": data.order.payment_method.payment_data.card_number,
            "card[exp_month]": data.order.payment_method.payment_data.expiry_month,
            "card[exp_year]": data.order.payment_method.payment_data.expiry_year,
            "card[cvc]": data.order.payment_method.payment_data.cvv,
            "billing_details[name]": data.order.payment_method.payment_data.card_holder_name.full_name,
            "billing_details[email]": data.order.shipping.email,
            "billing_details[address][line1]": billing_address.address1,
            "billing_details[address][line2]": billing_address.address2 or "",
            "billing_details[address][city]": billing_address.city,
            "billing_details[address][state]": billing_address.state,
            "billing_details[address][postal_code]": billing_address.zip_code,
            "billing_details[address][country]": billing_address.country,
        }

        response = requests.post(payment_method_url, data=payment_method_payload, headers=HEADERS)
        payment_method_response = response.json() if response.status_code == 200 else None
        if not payment_method_response or "id" not in payment_method_response:
            logger.error(f"Failed to create PaymentMethod: {payment_method_response}")
            return ChannelPaymentResponseSchema(
                channel_order_id=None,
                status=GatewayPaymentStatus.FAILED,
                detail={"message": "Failed to create PaymentMethod"},
                redirect_url=None,
            )

        payment_method_id = payment_method_response["id"]

        # 2. 创建 PaymentIntent
        payment_intent_url = f"{BASE_URL}/payment_intents"
        payment_intent_payload = {
            "amount": str(data.order.payment_amount.value),
            "currency": data.order.payment_amount.currency,
            "payment_method": payment_method_id,
            "confirmation_method": "automatic",
            "confirm": "true",
            "return_url": data.system_three_ds_return_url or "https://example.com/3ds-return",
            "payment_method_options[card][request_three_d_secure]": "challenge" if data.order.payment_method.payment_data.requires_3ds else "automatic",
            "metadata[system_order_id]": data.system_order_id,
            "metadata[merchant_order_id]": data.order.merchant_order_id,
            "metadata[external_request_order_id]": data.external_request_order_id,
            "metadata[source]": "DD",
            "metadata[merchant_id]": data.merchant_id,
        }

        headers_with_idempotency = HEADERS.copy()
        headers_with_idempotency["Idempotency-Key"] = data.external_request_order_id

        response = requests.post(payment_intent_url, data=payment_intent_payload, headers=headers_with_idempotency)
        payment_intent_response = response.json() if response.status_code == 200 else None
        if not payment_intent_response or "id" not in payment_intent_response:
            logger.error(f"Failed to create PaymentIntent: {payment_intent_response}")
            return ChannelPaymentResponseSchema(
                channel_order_id=None,
                status=GatewayPaymentStatus.FAILED,
                detail={"message": "Failed to create PaymentIntent"},
                redirect_url=None,
            )

        # 处理支付结果
        status_map = {"succeeded": GatewayPaymentStatus.SUCCESS, "requires_action": GatewayPaymentStatus.PENDING}
        payment_status = status_map.get(payment_intent_response["status"], GatewayPaymentStatus.FAILED)

        # 避免 NoneType 访问 get() 报错
        redirect_url = (
            payment_intent_response["next_action"]["redirect_to_url"]["url"]
            if payment_intent_response.get("next_action") and payment_intent_response["next_action"].get(
                "redirect_to_url")
            else ""
        )

        logger.info(f"Payment initiated: {payment_intent_response['id']}, status: {payment_status}")
        return ChannelPaymentResponseSchema(
            channel_order_id=payment_intent_response["id"],
            status=payment_status,
            redirect_url=redirect_url,
            detail=None
        )

    except Exception as e:
        logger.error(f"Unexpected Error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"服务器错误: {str(e)}")


# 退款接口
@app.post("/refund", response_model=RefundResponseSchema, summary="执行 Stripe 退款")
async def refund_payment(data: RefundRequestSchema):
    """
    {
      "channel_order_id": "pi_3QzZZF2KnFw7QuKu1VYfIq0O",
      "refund_amount": 1000,
      "system_order_id": "sys_test_123", # 标识系统内的订单，建议保持与创建订单一致
      "external_refund_id": "refund_ext_1234", # 退款接口所需的幂等性键，完全自行定义
      "refund_request_id": "req_refund_124" # 退款请求的自定义标识，手动指定，建议唯一
    }
    :param data:
    :return:
    """
    try:
        # 创建 Refund
        refund_url = f"{BASE_URL}/refunds"
        refund_payload = {
            "payment_intent": data.channel_order_id,
            "amount": str(data.refund_amount) if data.refund_amount else None,
            "metadata[system_order_id]": data.system_order_id,
            "metadata[external_refund_id]": data.external_refund_id,
            "metadata[refund_request_id]": data.refund_request_id
        }
        headers_with_idempotency = HEADERS.copy()
        headers_with_idempotency["Idempotency-Key"] = data.external_refund_id
        response = requests.post(refund_url, data=refund_payload, headers=headers_with_idempotency)
        refund_response = response.json()

        if response.status_code != 200:
            logger.error(f"Failed to create Refund: {refund_response}")
            return RefundResponseSchema(
                channel_refund_id=None,
                status=GatewayPaymentStatus.FAILED,
                detail={"message": refund_response.get("error", {}).get("message", "Unknown error")}
            )

        # 处理退款结果
        status_map = {"succeeded": GatewayPaymentStatus.SUCCESS, "pending": GatewayPaymentStatus.PENDING}
        refund_status = status_map.get(refund_response["status"], GatewayPaymentStatus.FAILED)

        logger.info(f"Refund processed: {refund_response['id']}, status: {refund_status}")
        return RefundResponseSchema(
            channel_refund_id=refund_response["id"],
            status=refund_status
        )

    except Exception as e:
        logger.error(f"Unexpected Refund Error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"服务器错误: {str(e)}")


@app.post("/webhook/stripe/payment")
async def stripe_webhook(request: Request):
    payload = await request.body()
    sig_header = request.headers.get("Stripe-Signature")

    try:
        event = stripe.Webhook.construct_event(payload, sig_header, STRIPE_WEBHOOK_SECRET)
    except ValueError as e:
        # 无效的 payload
        raise HTTPException(status_code=400, detail="Invalid payload")
    except stripe.error.SignatureVerificationError as e:
        # 无效的签名
        raise HTTPException(status_code=400, detail="Invalid signature")

    # 处理事件
    if event["type"] == "payment_intent.created":
        payment_intent = event["data"]["object"]
        logger.info(f"PaymentIntent created: {payment_intent['id']}")
        # 在这里处理 PaymentIntent 创建的逻辑
        # ...
    elif event["type"] == "payment_intent.succeeded":
        payment_intent = event["data"]["object"]
        logger.info(f"PaymentIntent succeeded: {payment_intent['id']}")
        # 在这里处理支付成功的逻辑
        # ...
    elif event["type"] == "refund.created":
        refund = event["data"]["object"]
        logger.info(f"refund created: {refund['id']}")
        # 在这里处理退款创建的逻辑
        # ...
    elif event["type"] == "refund.updated":
        refund = event["data"]["object"]
        logger.info(f"refund updated: {refund['id']}")
        # 在这里处理退款更新的逻辑
        # ...
    elif event["type"] == "refund.succeeded":
        refund = event["data"]["object"]
        logger.info(f"refund succeeded: {refund['id']}")
        # 在这里处理退款成功的逻辑
        # ...
    else:
        logger.warning(f"Unhandled event type: {event['type']}")

    return {"status": "success"}


# 查询支付详情接口
# @app.get("/payment/{payment_id}", response_model=PaymentDetailsResponseSchema, summary="查询支付详情")
# async def get_payment_details(payment_id: str):
#     try:
#         # 查询 PaymentIntent
#         payment_intent_url = f"{BASE_URL}/payment_intents/{payment_id}"
#         params = {
#             "expand[]": "charges.data",
#             "expand[]": "payment_method"
#         }
#         response = requests.get(payment_intent_url, params=params, headers=HEADERS)
#         payment_intent_response = response.json()
#
#         if response.status_code != 200:
#             logger.error(f"Failed to retrieve PaymentIntent: {payment_intent_response}")
#             raise HTTPException(status_code=400,
#                                 detail=f"Stripe 错误: {payment_intent_response.get('error', {}).get('message', 'Unknown error')}")
#
#         # 处理 charges 和 refunds
#         charges = payment_intent_response.get("charges", {}).get("data", [])
#         refunds = []
#         for charge in charges:
#             refund_list_url = f"{BASE_URL}/refunds"
#             refund_params = {"charge": charge["id"]}
#             refund_response = requests.get(refund_list_url, params=refund_params, headers=HEADERS).json()
#             if refund_response.get("data"):
#                 refunds.extend(refund_response["data"])
#
#         payment_method_details = payment_intent_response.get("payment_method", {})
#
#         logger.info(f"Payment details retrieved: {payment_intent_response['id']}")
#         return PaymentDetailsResponseSchema(
#             channel_order_id=payment_intent_response["id"],
#             status=payment_intent_response["status"],
#             amount=payment_intent_response["amount"],
#             currency=payment_intent_response["currency"],
#             metadata=payment_intent_response["metadata"],
#             payment_method=payment_method_details,
#             created=payment_intent_response["created"],
#             charges=charges,
#             refunds=refunds
#         )
#
#     except Exception as e:
#         logger.error(f"Unexpected Error: {str(e)}")
#         raise HTTPException(status_code=500, detail=f"服务器错误: {str(e)}")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8001)
