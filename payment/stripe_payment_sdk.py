from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, model_validator, EmailStr
from typing import Optional, Literal, Dict, Any
import stripe
from dotenv import load_dotenv
import os
import logging
from datetime import datetime

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 加载环境变量
load_dotenv()
logger.info(f"STRIPE_SECRET_KEY: {os.getenv('STRIPE_SECRET_KEY')}")
logger.info(f"STRIPE_ACCOUNT_ID: {os.getenv('STRIPE_ACCOUNT_ID')}")

app = FastAPI(
    title="Stripe Payment API",
    description="使用 FastAPI 和 Stripe 实现的支付与退款服务",
    version="1.0.0",
)

# 设置 Stripe 配置
stripe.api_key = os.getenv("STRIPE_SECRET_KEY")
account_id = os.getenv("STRIPE_ACCOUNT_ID")


# 模型定义（直接使用你的代码）
class BaseModelWithTrim(BaseModel):
    @model_validator(mode="before")
    def trim_strings(cls, values):
        for key, value in values.items():
            if isinstance(value, str):
                values[key] = value.strip()
        return values


class DeviceInfoSchema(BaseModelWithTrim):
    color_depth: Optional[int] = Field(None, description="用户浏览器的色彩深度")
    screen_height: Optional[int] = Field(None, description="用户设备的屏幕高度")
    screen_width: Optional[int] = Field(None, description="用户设备的屏幕宽度")
    time_zone_offset: Optional[int] = Field(None, description="UTC 时间与用户浏览器本地时间的时差")
    device_token_id: Optional[str] = Field(None, max_length=256, description="设备的令牌标识")
    device_language: Optional[str] = Field(None, max_length=32, description="用户下单设备的语言")


class BrowserInfoSchema(BaseModelWithTrim):
    user_agent: str = Field(..., max_length=2048, description="用户的浏览器用户代理")
    accept_header: Optional[str] = Field(None, max_length=2048, description="用户浏览器的请求头信息")
    java_enabled: Optional[bool] = Field(False, description="用户浏览器是否支持运行 Java")
    java_script_enabled: Optional[bool] = Field(False, description="用户浏览器是否支持运行 JavaScript")
    language: Optional[str] = Field(None, max_length=32, description="用户浏览器的语言")

    @model_validator(mode="before")
    def validate_required_fields(cls, values):
        required_fields = ["user_agent"]
        for field in required_fields:
            if not values.get(field) or not str(values[field]).strip():
                raise ValueError(f"{field} 不能为空或空字符串")
        return values


class EnvSchema(BaseModelWithTrim):
    terminal_type: Literal["WEB", "MOBILE", "APP", "MINI_APP"] = Field(..., description="商户服务适用的终端类型")
    client_ip: str = Field(..., max_length=45, description="客户 IP 地址（支持 IPv4 和 IPv6）")
    browser_info: BrowserInfoSchema = Field(..., description="浏览器环境信息")
    device_info: Optional[DeviceInfoSchema] = Field(None, description="设备信息，包括屏幕分辨率、语言等")

    @model_validator(mode="before")
    def validate_required_fields(cls, values):
        if not values.get("terminal_type") or not values.get("client_ip"):
            raise ValueError("terminal_type 和 client_ip 为必填字段")
        return values


class GoodsSchema(BaseModelWithTrim):
    goods_id: str = Field(..., max_length=64, description="商品唯一标识")
    goods_name: str = Field(..., max_length=256, description="商品名称")
    goods_category: str = Field(..., max_length=64, description="商品分类")
    goods_quantity: int = Field(..., description="商品数量")
    goods_url: str = Field(..., max_length=2048, description="商品链接")
    goods_img_url: Optional[str] = Field(None, max_length=2048, description="商品图片链接")
    goods_price: int = Field(..., description="商品单价，最小货币单位")
    delivery_method_type: Literal['PHYSICAL', 'DIGITAL'] = Field(..., description="商品的配送方式")

    @model_validator(mode="before")
    def validate_required_fields(cls, values):
        required_fields = ["goods_id", "goods_name", "goods_category", "goods_url", "delivery_method_type",
                           "goods_price", "goods_quantity"]
        for field in required_fields:
            if not values.get(field) or not str(values[field]).strip():
                raise ValueError(f"{field} 不能为空或空字符串")
        return values


class ShippingAddressSchema(BaseModelWithTrim):
    country: str = Field(..., max_length=2, description="国家代码")
    state: str = Field(..., max_length=32, description="州/省")
    city: str = Field(..., max_length=32, description="城市")
    address1: str = Field(..., max_length=256, description="地址1")
    address2: Optional[str] = Field(None, max_length=256, description="地址2")
    zip_code: str = Field(..., max_length=32, description="邮政编码")


class ShippingNameSchema(BaseModelWithTrim):
    first_name: str = Field(..., max_length=32, description="名字")
    last_name: str = Field(..., max_length=32, description="姓")
    full_name: str = Field(..., max_length=128, description="全名")


class ShippingSchema(BaseModelWithTrim):
    shipping_name: ShippingNameSchema
    shipping_address: ShippingAddressSchema
    email: EmailStr = Field(..., max_length=64, description="客户电子邮件")
    phone: str = Field(..., max_length=25, description="客户手机号")
    carrier: Optional[str] = Field(None, max_length=50, description="物流服务提供商")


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


# 创建支付接口
@app.post("/create-payment", response_model=ChannelPaymentResponseSchema, summary="创建并发起 Stripe 支付")
async def create_payment(data: PaymentRequestSchema):
    try:
        billing_address = data.order.payment_method.payment_data.billing_address
        stripe_address = {
            "line1": billing_address.address1,
            "line2": billing_address.address2,
            "city": billing_address.city,
            "state": billing_address.state,
            "postal_code": billing_address.zip_code,
            "country": billing_address.country,
        }

        payment_method = stripe.PaymentMethod.create(
            type="card",
            card={
                "number": data.order.payment_method.payment_data.card_number,
                "exp_month": int(data.order.payment_method.payment_data.expiry_month),
                "exp_year": int("20" + data.order.payment_method.payment_data.expiry_year),
                "cvc": data.order.payment_method.payment_data.cvv,
            },
            billing_details={
                "name": data.order.payment_method.payment_data.card_holder_name.full_name,
                "email": data.order.shipping.email,
                "address": stripe_address,
            },
            stripe_account=account_id,
        )

        payment_intent = stripe.PaymentIntent.create(
            amount=data.order.payment_amount.value,
            currency=data.order.payment_amount.currency,
            payment_method=payment_method.id,
            confirmation_method="automatic",
            confirm=True,
            stripe_account=account_id,
            return_url=data.system_three_ds_return_url,
            payment_method_options={
                "card": {
                    "request_three_d_secure": "challenge"
                    if data.order.payment_method.payment_data.requires_3ds else "automatic"
                }
            },
            metadata={
                "system_order_id": data.system_order_id,
                "merchant_order_id": data.order.merchant_order_id,
                "external_request_order_id": data.external_request_order_id,
                "source": "DD",
                "merchant_id": data.merchant_id,
            },
            idempotency_key=data.external_request_order_id,
        )

        status_map = {
            "succeeded": GatewayPaymentStatus.SUCCESS,
            "requires_action": GatewayPaymentStatus.PENDING,
        }
        payment_status = status_map.get(payment_intent.status, GatewayPaymentStatus.FAILED)

        logger.info(f"Payment initiated: {payment_intent.id}, status: {payment_status}")
        return ChannelPaymentResponseSchema(
            channel_order_id=payment_intent.id,
            status=payment_status,
            redirect_url=getattr(payment_intent.next_action, "redirect_to_url", {}).get("url", ""),
            detail=None,
        )

    except stripe.error.StripeError as e:
        logger.error(f"Stripe Error: {str(e)}")
        return ChannelPaymentResponseSchema(
            channel_order_id=None,
            status=GatewayPaymentStatus.FAILED,
            detail={"message": str(e)}
        )
    except Exception as e:
        logger.error(f"Unexpected Error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"服务器错误: {str(e)}")


# 退款接口
@app.post("/refund", response_model=RefundResponseSchema, summary="执行 Stripe 退款")
async def refund_payment(data: RefundRequestSchema):
    try:
        refund = stripe.Refund.create(
            payment_intent=data.channel_order_id,
            amount=data.refund_amount,
            stripe_account=account_id,
            metadata={
                "system_order_id": data.system_order_id,
                "external_refund_id": data.external_refund_id,
                "refund_request_id": data.refund_request_id
            },
            idempotency_key=data.external_refund_id
        )

        status_map = {
            "succeeded": GatewayPaymentStatus.SUCCESS,
            "pending": GatewayPaymentStatus.PENDING,
        }
        refund_status = status_map.get(refund.status, GatewayPaymentStatus.FAILED)

        logger.info(f"Refund processed: {refund.id}, status: {refund_status}")
        return RefundResponseSchema(
            channel_refund_id=refund.id,
            status=refund_status
        )

    except stripe.error.IdempotencyError as e:
        logger.warning(f"Idempotency Error: {str(e)}. Checking existing refund...")
        try:
            refunds = stripe.Refund.list(
                payment_intent=data.channel_order_id,
                limit=10,
                stripe_account=account_id
            )
            for refund in refunds.data:
                if refund.metadata.get("external_refund_id") == data.external_refund_id:
                    status_map = {
                        "succeeded": GatewayPaymentStatus.SUCCESS,
                        "pending": GatewayPaymentStatus.PENDING,
                    }
                    refund_status = status_map.get(refund.status, GatewayPaymentStatus.FAILED)
                    logger.info(f"Found existing refund: {refund.id}, status: {refund_status}")
                    return RefundResponseSchema(
                        channel_refund_id=refund.id,
                        status=refund_status
                    )
            return RefundResponseSchema(
                channel_refund_id=None,
                status=GatewayPaymentStatus.FAILED,
                detail={"message": "Idempotency key used with different parameters. Use a new key."}
            )
        except stripe.error.StripeError as inner_e:
            logger.error(f"Error retrieving refund: {str(inner_e)}")
            return RefundResponseSchema(
                channel_refund_id=None,
                status=GatewayPaymentStatus.FAILED,
                detail={"message": f"Failed to check existing refund: {str(inner_e)}"}
            )

    except stripe.error.StripeError as e:
        logger.error(f"Stripe Refund Error: {str(e)}")
        return RefundResponseSchema(
            channel_refund_id=None,
            status=GatewayPaymentStatus.FAILED,
            detail={"message": str(e)}
        )
    except Exception as e:
        logger.error(f"Unexpected Refund Error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"服务器错误: {str(e)}")


# 查询支付详情接口
@app.get("/payment/{payment_id}", response_model=PaymentDetailsResponseSchema, summary="查询支付详情")
async def get_payment_details(payment_id: str):
    try:
        payment_intent = stripe.PaymentIntent.retrieve(
            payment_id,
            stripe_account=account_id,
            expand=['charges.data', 'payment_method']
        )

        charges = []
        refunds = []
        if hasattr(payment_intent, 'charges') and payment_intent.charges and payment_intent.charges.data:
            charges = [charge.to_dict() for charge in payment_intent.charges.data]
            for charge in payment_intent.charges.data:
                if hasattr(charge, 'refunds') and charge.refunds and charge.refunds.data:
                    refunds.extend([refund.to_dict() for refund in charge.refunds.data])
        else:
            logger.warning(f"No charges data found for PaymentIntent: {payment_id}")

        payment_method_details = {}
        if hasattr(payment_intent, 'payment_method') and payment_intent.payment_method:
            payment_method = payment_intent.payment_method if isinstance(payment_intent.payment_method,
                                                                         dict) else payment_intent.payment_method.to_dict()
            payment_method_details = payment_method
        else:
            logger.warning(f"No payment_method available for PaymentIntent: {payment_id}")

        logger.info(f"Payment details retrieved: {payment_intent.id}")
        return PaymentDetailsResponseSchema(
            channel_order_id=payment_intent.id,
            status=payment_intent.status,
            amount=payment_intent.amount,
            currency=payment_intent.currency,
            metadata=payment_intent.metadata,
            payment_method=payment_method_details,
            created=payment_intent.created,
            charges=charges,
            refunds=refunds
        )

    except stripe.error.StripeError as e:
        logger.error(f"Stripe Error retrieving payment: {str(e)}")
        raise HTTPException(status_code=400, detail=f"Stripe 错误: {str(e)}")
    except Exception as e:
        logger.error(f"Unexpected Error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"服务器错误: {str(e)}")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8001)
