# -*- coding: utf-8 -*-
"""
模拟 OCR 识别逻辑
真实场景下，这里会接入 PaddleOCR / 阿里云 OCR / 火山引擎 OCR 等服务。
本 demo 用关键词匹配 + 文件名提示来模拟不同类型上传的识别结果。
"""

import random
import re
from typing import Dict, List


def detect_doc_type(filename: str, hint: str = "") -> str:
    """根据文件名/用户提示判断单据类型"""
    text = (filename + " " + hint).lower()
    if any(k in text for k in ["receipt", "小票", "收据"]):
        return "receipt"
    if any(k in text for k in ["shelf", "货架", "库存"]):
        return "shelf"
    if any(k in text for k in ["order", "订货", "采购"]):
        return "order"
    if any(k in text for k in ["wechat", "微信", "聊天"]):
        return "wechat"
    return "receipt"  # 默认当作小票


def mock_receipt() -> Dict:
    """模拟识别小票"""
    return {
        "type": "receipt",
        "vendor": "老周咖啡豆 · 供应商",
        "date": "5月10日 14:32",
        "items": [
            {"name": "耶加雪菲 G1 5kg", "qty": 1, "price": 1400},
            {"name": "云南日晒小粒 3kg", "qty": 1, "price": 540},
            {"name": "曼特宁拼配 2kg", "qty": 1, "price": 440},
        ],
        "total": 2380,
        "confidence": 0.96,
        "ai_summary": "识别到老周的咖啡豆采购单，3 项共 ¥2,380。我注意到「曼特宁」上次还压着 8.5kg，"
                      "建议这次取消订单或减半。",
        "actions": [
            {"label": "取消曼特宁，金额减 ¥440", "type": "primary"},
            {"label": "全部接受", "type": "ghost"},
            {"label": "联系老周协商", "type": "ghost"},
        ],
    }


def mock_shelf() -> Dict:
    """模拟识别货架照片"""
    return {
        "type": "shelf",
        "scene": "鲜奶冷藏柜",
        "date": "5月11日 08:45",
        "items": [
            {"name": "明治鲜牛奶 950ml", "count": 12, "expire": "5月13日（还剩 2 天）", "alert": "临期"},
            {"name": "朝日唯品全脂", "count": 18, "expire": "5月20日", "alert": ""},
            {"name": "燕麦奶 OATLY", "count": 6, "expire": "8月15日", "alert": ""},
        ],
        "confidence": 0.92,
        "ai_summary": "明治鲜奶还剩 12 盒、后天到期。按你日用量 6 盒，撑得过去但浪费 1-2 盒的风险大。"
                      "建议：今天主推拿铁，或者搞个'第二杯半价'消化。",
        "actions": [
            {"label": "今天主推拿铁", "type": "primary"},
            {"label": "做'第二杯半价'活动", "type": "ghost"},
            {"label": "通知员工优先用明治", "type": "ghost"},
        ],
    }


def mock_order() -> Dict:
    """模拟识别订货单"""
    return {
        "type": "order",
        "vendor": "明治牛奶 · 经销商",
        "date": "5月11日 10:20",
        "items": [
            {"name": "明治鲜牛奶 950ml", "qty": 24, "price": 432},
            {"name": "明治酸奶 200ml", "qty": 12, "price": 168},
        ],
        "total": 600,
        "confidence": 0.94,
        "ai_summary": "经销商建议你订 24 盒明治鲜奶。但你现在还有 12 盒后天到期的，"
                      "如果今天没消化掉，下周可能积压更多。我建议先订 12 盒。",
        "actions": [
            {"label": "改成 12 盒（省 ¥216）", "type": "primary"},
            {"label": "按 24 盒下单", "type": "ghost"},
            {"label": "推迟到周三再说", "type": "ghost"},
        ],
    }


def mock_wechat() -> Dict:
    """模拟识别微信聊天截图"""
    return {
        "type": "wechat",
        "from": "老周（咖啡豆供应商）",
        "date": "5月11日 09:15",
        "content": "林姐早，这周耶加雪菲只剩半箱了，要不要先订上？另外曼特宁还有压货吗？"
                   "我这边新到一批埃塞水洗，¥260/kg，你要不要试试？",
        "confidence": 0.98,
        "ai_summary": "老周问三件事：① 耶加雪菲补货 ② 曼特宁压货状况 ③ 新豆推荐。"
                      "你现在耶加只剩 0.6kg 必须补；曼特宁压着 8.5kg 别再进；新豆可以小批试。"
                      "已经帮你拟好回复。",
        "draft_reply": "老周早！\n1. 耶加给我来 5kg，按上次价格；\n2. 曼特宁先不要，"
                       "我这边消化一下；\n3. 新豆给我寄 0.5kg 样品试试，喜欢再大批量。",
        "actions": [
            {"label": "直接发送这条回复", "type": "primary"},
            {"label": "修改后再发", "type": "ghost"},
        ],
    }


def recognize(filename: str = "", user_hint: str = "") -> Dict:
    """对外的统一识别入口"""
    doc_type = detect_doc_type(filename, user_hint)
    handlers = {
        "receipt": mock_receipt,
        "shelf": mock_shelf,
        "order": mock_order,
        "wechat": mock_wechat,
    }
    return handlers[doc_type]()


# ============== 演示用：手动选择类型 ==============
DEMO_TYPES = {
    "📄 供应商小票（老周咖啡豆）": "receipt",
    "🥛 鲜奶冷藏柜照片": "shelf",
    "📦 经销商订货单": "order",
    "💬 微信对话截图（老周询问）": "wechat",
}
