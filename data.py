# -*- coding: utf-8 -*-
"""
小账柜 · 模拟数据
咖啡店"麦穗咖啡 · 国贸店"——20 个 SKU、本月经营、小红书爆款、财务三表
"""

from datetime import datetime, timedelta

# ============== 店铺基础信息 ==============
SHOP = {
    "name": "麦穗咖啡 · 国贸店",
    "owner": "林姐",
    "open_days": 23,
    "today": "5月11日 周一",
    "month_label": "5月（1–11日）",
    "month_day_index": 11,
    "month_total_days": 31,
}

# ============== 20 个 SKU（咖啡店常见商品）==============
SKUS = [
    # 咖啡豆类
    {"id": "C001", "name": "耶加雪菲 G1（埃塞）", "cat": "咖啡豆", "unit": "kg",
     "stock": 0.6, "cost": 280, "daily_use": 0.4, "status": "急", "trend": "↑"},
    {"id": "C002", "name": "云南日晒 · 保山小粒", "cat": "咖啡豆", "unit": "kg",
     "stock": 2.4, "cost": 180, "daily_use": 0.3, "status": "正常", "trend": "→"},
    {"id": "C003", "name": "曼特宁 G1 拼配豆", "cat": "咖啡豆", "unit": "kg",
     "stock": 8.5, "cost": 220, "daily_use": 0.1, "status": "压货", "trend": "↓"},
    {"id": "C004", "name": "瑰夏 90+（巴拿马）", "cat": "咖啡豆", "unit": "kg",
     "stock": 0.3, "cost": 980, "daily_use": 0.05, "status": "正常", "trend": "→"},

    # 鲜奶/奶制品
    {"id": "M001", "name": "明治鲜牛奶 950ml", "cat": "鲜奶", "unit": "盒",
     "stock": 12, "cost": 18, "daily_use": 6, "status": "临期", "trend": "→"},
    {"id": "M002", "name": "朝日唯品全脂", "cat": "鲜奶", "unit": "盒",
     "stock": 18, "cost": 22, "daily_use": 4, "status": "正常", "trend": "↑"},
    {"id": "M003", "name": "燕麦奶 OATLY 1L", "cat": "植物奶", "unit": "盒",
     "stock": 6, "cost": 35, "daily_use": 2, "status": "正常", "trend": "↑"},

    # 烘焙
    {"id": "B001", "name": "经典可颂", "cat": "烘焙", "unit": "个",
     "stock": 8, "cost": 4.5, "daily_use": 12, "status": "缺", "trend": "↑"},
    {"id": "B002", "name": "巴斯克芝士蛋糕（整模）", "cat": "烘焙", "unit": "模",
     "stock": 1, "cost": 85, "daily_use": 0.6, "status": "正常", "trend": "→"},
    {"id": "B003", "name": "独立包装小塔派", "cat": "烘焙", "unit": "个",
     "stock": 0, "cost": 6, "daily_use": 0, "status": "未上架", "trend": "—"},
    {"id": "B004", "name": "黄油曲奇礼盒", "cat": "烘焙", "unit": "盒",
     "stock": 15, "cost": 22, "daily_use": 0.5, "status": "压货", "trend": "↓"},

    # 糖浆/调味
    {"id": "S001", "name": "榛果糖浆 1L（莫林）", "cat": "糖浆", "unit": "瓶",
     "stock": 4, "cost": 68, "daily_use": 0.05, "status": "压货", "trend": "↓"},
    {"id": "S002", "name": "香草糖浆 1L", "cat": "糖浆", "unit": "瓶",
     "stock": 1, "cost": 55, "daily_use": 0.2, "status": "正常", "trend": "→"},
    {"id": "S003", "name": "黑糖糖浆 1L", "cat": "糖浆", "unit": "瓶",
     "stock": 0, "cost": 48, "daily_use": 0, "status": "未上架", "trend": "—"},

    # 包材
    {"id": "P001", "name": "16oz 外带杯 + 杯盖", "cat": "包材", "unit": "套",
     "stock": 380, "cost": 1.2, "daily_use": 45, "status": "正常", "trend": "→"},
    {"id": "P002", "name": "玻璃杯 60ml（Dirty 用）", "cat": "包材", "unit": "个",
     "stock": 0, "cost": 8, "daily_use": 0, "status": "未上架", "trend": "—"},

    # 其他
    {"id": "X001", "name": "鲜柠檬（NZ）", "cat": "果蔬", "unit": "kg",
     "stock": 1.2, "cost": 28, "daily_use": 0.6, "status": "正常", "trend": "→"},
    {"id": "X002", "name": "鲜橙 · 香水柠檬", "cat": "果蔬", "unit": "kg",
     "stock": 0.8, "cost": 18, "daily_use": 0.4, "status": "正常", "trend": "↑"},
    {"id": "X003", "name": "生姜", "cat": "果蔬", "unit": "kg",
     "stock": 0.3, "cost": 12, "daily_use": 0.1, "status": "正常", "trend": "→"},
    {"id": "X004", "name": "纯净水 4.5L", "cat": "其他", "unit": "桶",
     "stock": 6, "cost": 22, "daily_use": 1.5, "status": "正常", "trend": "→"},
]

# ============== 今日特调推荐 ==============
TODAY_DRINKS = [
    {"name": "云南日晒手冲", "reason": "现有豆子充足，毛利高", "margin": 78},
    {"name": "亚特拉斯 Dirty", "reason": "小红书爆款 +320%，原料齐全", "margin": 72},
    {"name": "燕麦拿铁", "reason": "OATLY 库存稳定", "margin": 65},
]

# ============== 近 7 日营收 ==============
DAILY_REVENUE = [
    {"date": "5/5", "revenue": 2840, "orders": 96},
    {"date": "5/6", "revenue": 3120, "orders": 104},
    {"date": "5/7", "revenue": 2960, "orders": 98},
    {"date": "5/8", "revenue": 3380, "orders": 112},
    {"date": "5/9", "revenue": 3220, "orders": 108},
    {"date": "5/10", "revenue": 3460, "orders": 116},
    {"date": "5/11", "revenue": 3412, "orders": 114},
]

# ============== 月度报告数据 ==============
MONTHLY = {
    "this_month": {
        "revenue": 31250,
        "cost": 9180,
        "gross_profit": 22070,
        "fixed": 16800,
        "loss": 480,
        "net_profit": 4790,
        "orders": 1058,
        "new_customers": 87,
        "avg_daily_revenue": 2841,
        "projected_revenue": 88068,
        "projected_profit": 45397,
        "repurchase_rate": 42,
    },
    "last_month": {
        "revenue": 78600,
        "cost": 23200,
        "net_profit": 37600,
        "orders": 2680,
        "avg_daily_revenue": 2620,
    },
    "growth": {
        "revenue_pct": 8.4,
        "profit_pct": 20.7,
        "new_customer_diff": 21,
    },
    "cash": {
        "balance": 18400,         # 账上现金
        "inventory": 14620,       # 库存折现金
        "overstock_tied": 1580,   # 压货占用
        "payable": 3200,          # 应付货款
        "upcoming_fixed": 9800,   # 剩余固定支出
    },
}

# ============== 小红书爆款雷达（7 个品类）==============
TRENDS = [
    {
        "name": "亚特拉斯 Dirty",
        "cat": "特调咖啡",
        "heat_score": 94,
        "growth": "+320%",
        "notes_count": 12800,
        "tags": ["#轻乳脂", "#出片好看", "#年轻人最爱"],
        "comment": "小红书上这周满屏都是「Dirty」，喝过的人都在二刷三刷。几万篇笔记。",
        "verdict": "recommend",       # 建议跟
        "verdict_label": "建议跟",
        "afford": "yes",
        "afford_label": "你能负担",
        "cost": 280,
        "price": 36,
        "margin": 72,
        "why": "与你现有 SKU 匹配度 88%。只需要再补 ¥280 的原料 → 一杯卖 ¥36，毛利 72%。",
        "fund_note": "你现在的资金完全负担得起，如果一天卖 5 杯，3 天就能回本。",
    },
    {
        "name": "独立包装小塔派",
        "cat": "烘焙",
        "heat_score": 86,
        "growth": "+180%",
        "notes_count": 7400,
        "tags": ["#伴手礼", "#独立包装", "#重乳酪"],
        "comment": "独立包装的小塔派最近爆火，单个成本 5-10 元，卖 28-38 元。适合下午茶外带。",
        "verdict": "recommend",
        "verdict_label": "建议跟",
        "afford": "yes",
        "afford_label": "你能负担",
        "cost": 850,
        "price": 32,
        "margin": 68,
        "why": "你已经有烘焙供应链（隔壁烘焙坊），下单加 30 个试卖最划算。",
        "fund_note": "首批投入 ¥850，10 天能售罄。",
    },
    {
        "name": "冰摇生姜柠檬",
        "cat": "茶饮",
        "heat_score": 78,
        "growth": "+95%",
        "notes_count": 4200,
        "tags": ["#养生", "#夏天必喝", "#办公室"],
        "comment": "白领群体在小红书集体安利，主打养生概念。原料便宜，但需要新菜单照片。",
        "verdict": "recommend",
        "verdict_label": "建议跟",
        "afford": "yes",
        "afford_label": "你能负担",
        "cost": 120,
        "price": 22,
        "margin": 65,
        "why": "生姜、柠檬都是你现有库存，几乎零成本起步。",
        "fund_note": "用现有库存，零额外投入。",
    },
    {
        "name": "手冲香橙美式",
        "cat": "特调咖啡",
        "heat_score": 74,
        "growth": "+78%",
        "notes_count": 3100,
        "tags": ["#夏季限定", "#解腻", "#早C晚A"],
        "comment": "夏季限定单品，搭配早咖的概念。需要鲜橙汁。",
        "verdict": "recommend",
        "verdict_label": "建议跟",
        "afford": "yes",
        "afford_label": "你能负担",
        "cost": 180,
        "price": 28,
        "margin": 60,
        "why": "你有鲜橙库存，加一点新鲜橙汁就行。",
        "fund_note": "用现有原料 + 少量橙汁，¥180 试做 30 杯。",
    },
    {
        "name": "Olive Oil Latte",
        "cat": "特调咖啡",
        "heat_score": 72,
        "growth": "+220%",
        "notes_count": 5800,
        "tags": ["#星巴克同款", "#网红", "#意式"],
        "comment": "星巴克带火的橄榄油拿铁，小红书争议大。喜欢的人很狂热，不喜欢的觉得油腻。",
        "verdict": "wait",
        "verdict_label": "再观察",
        "afford": "tight",
        "afford_label": "资金紧",
        "cost": 680,
        "price": 38,
        "margin": 45,
        "why": "需要进特级初榨橄榄油（¥680/瓶），毛利只有 45%，争议太大风险高。",
        "fund_note": "你现在现金稍紧，先观察 2 周再说。",
    },
    {
        "name": "桂花酒酿米酒",
        "cat": "特调",
        "heat_score": 66,
        "growth": "+45%",
        "notes_count": 2200,
        "tags": ["#传统", "#秋季", "#国风"],
        "comment": "国风咖啡店推得多，但夏天不应季。可以备着秋天用。",
        "verdict": "test",
        "verdict_label": "小批试做",
        "afford": "yes",
        "afford_label": "你能负担",
        "cost": 220,
        "price": 26,
        "margin": 58,
        "why": "小批试 10 杯，先看反响。秋天再大推。",
        "fund_note": "¥220 试水，风险低。",
    },
    {
        "name": "抹茶咖啡冻饮",
        "cat": "特调",
        "heat_score": 58,
        "growth": "+22%",
        "notes_count": 1800,
        "tags": ["#日系", "#甜品", "#夏天"],
        "comment": "需要高品质抹茶粉，竞争激烈，价格内卷。",
        "verdict": "skip",
        "verdict_label": "算了",
        "afford": "no",
        "afford_label": "暂不建议",
        "cost": 480,
        "price": 28,
        "margin": 42,
        "why": "成本高、竞争大、毛利低。不建议跟。",
        "fund_note": "投入产出比不划算。",
    },
]

# ============== 财务三表（账本）==============
FINANCIALS = {
    "as_of": "5月11日 周一",
    "month_label": "5月（1–11日）",

    # 家底表 Balance Sheet
    "balance": {
        "summary": "账面真正属于你的有 ¥41,420，比开店那天多了 ¥21,420。",
        "assets": {
            "current": [
                {"name": "账上现金（含微信、支付宝、银行卡）", "value": 18400,
                 "note": "够付完这个月固定支出"},
                {"name": "库存折现金（按成本算）", "value": 14620,
                 "note": "其中 ¥1,580 是压着卖不动的"},
                {"name": "应收平台款（美团/抖音待结）", "value": 2400,
                 "note": "7 天内到账"},
            ],
            "fixed": [
                {"name": "咖啡机 + 磨豆机（已用 2 年）", "value": 18000,
                 "note": "原值 ¥36,000，折旧一半"},
                {"name": "店内桌椅 + 装修（已用 3 年）", "value": 6000,
                 "note": "原值 ¥30,000，折旧 80%"},
                {"name": "押金（房东 + 平台）", "value": 12000,
                 "note": "退租时能拿回"},
            ],
        },
        "liabilities": {
            "current": [
                {"name": "应付货款（老周咖啡豆 + 明治牛奶）", "value": 3200,
                 "note": "本周五到期"},
                {"name": "会员卡未消费余额", "value": 6800,
                 "note": "22 位会员手里还有钱没花"},
                {"name": "信用卡未还（采购用）", "value": 2400,
                 "note": "下月 5 号还"},
            ],
            "long_term": [
                {"name": "开店时的小贷（还剩）", "value": 17600,
                 "note": "每月还 ¥1,200，还剩 14 个月"},
            ],
        },
    },

    # 赚钱表 Income Statement
    "income": {
        "summary": "过去 11 天毛利 ¥22,070，扣掉房租、工资、损耗后纯赚 ¥4,790。",
        "revenue": [
            {"name": "堂食 + 外带（现金/扫码）", "value": 22800},
            {"name": "外卖平台（美团 + 饿了么）", "value": 7160},
            {"name": "咖啡豆零售", "value": 1290},
        ],
        "cogs": [
            {"name": "咖啡豆消耗", "value": 3120},
            {"name": "鲜奶消耗", "value": 2840},
            {"name": "烘焙食品成本", "value": 1880},
            {"name": "糖浆 + 调味", "value": 540},
            {"name": "杯子 + 包材", "value": 800},
        ],
        "fixed": [
            {"name": "房租", "value": 8000},
            {"name": "两位员工工资", "value": 7800},
            {"name": "水电 + 网费", "value": 620},
            {"name": "小贷利息", "value": 380},
        ],
        "loss": 480,
    },

    # 现金流向表 Cash Flow Statement
    "cashflow": {
        "summary": "5 月 1 日兜里有 ¥10,340，今天有 ¥18,400，实际多了 ¥8,060。",
        "opening_cash": 10340,
        "closing_cash": 18400,
        "operating": {
            "inflows": [
                {"name": "卖咖啡/烘焙收的钱", "value": 28900},
                {"name": "外卖平台到账", "value": 4760},
                {"name": "会员充值收到", "value": 2400},
            ],
            "outflows": [
                {"name": "付货款（老周 + 明治 + 烘焙坊）", "value": 9180},
                {"name": "发工资", "value": 7800},
                {"name": "付房租", "value": 8000},
                {"name": "水电网", "value": 620},
                {"name": "杂七杂八（卫生纸、洗手液等）", "value": 540},
            ],
        },
        "investing": {
            "inflows": [],
            "outflows": [
                {"name": "换了一个新的奶缸 + 拉花针", "value": 280},
            ],
        },
        "financing": {
            "inflows": [],
            "outflows": [
                {"name": "还小贷（本金 + 利息）", "value": 1580},
            ],
        },
    },
}

# ============== 库存风险（13 条）==============
RISKS = [
    {"sku": "耶加雪菲 G1", "type": "急", "msg": "只剩 0.6kg，最多撑 1.5 天",
     "action": "今天就联系供应商，别等到周二断货"},
    {"sku": "明治鲜牛奶", "type": "临期", "msg": "还有 12 盒，后天就到期",
     "action": "今天主推拿铁，或者搞个'第二杯半价'"},
    {"sku": "曼特宁拼配", "type": "压货", "msg": "压了 8.5kg，按现在卖法要 85 天",
     "action": "下次别再订了，咱们想办法消化掉"},
    {"sku": "经典可颂", "type": "缺", "msg": "只剩 8 个，按日销 12 个不够",
     "action": "今天问烘焙坊能不能加发 10 个"},
    {"sku": "榛果糖浆", "type": "压货", "msg": "还有 4 瓶，按现在用量要 80 天",
     "action": "推「榛果拿铁限定」下午茶时间"},
    {"sku": "黄油曲奇礼盒", "type": "压货", "msg": "积压 15 盒",
     "action": "搭配咖啡组合销售，减库存"},
    {"sku": "香草糖浆", "type": "急", "msg": "只剩 1 瓶，按日用 0.2 瓶撑 5 天",
     "action": "下次订货加 2 瓶"},
    {"sku": "鲜柠檬", "type": "正常", "msg": "1.2kg，能用 2 天",
     "action": "周三跟单订一次"},
    {"sku": "玻璃杯（Dirty）", "type": "缺", "msg": "未上架但 Dirty 需要",
     "action": "推爆款前先订 50 个，¥400"},
    {"sku": "16oz 外带杯", "type": "正常", "msg": "380 套，足够",
     "action": "无需动作"},
    {"sku": "纯净水", "type": "正常", "msg": "6 桶，可用 4 天",
     "action": "周末前补 4 桶"},
    {"sku": "燕麦奶 OATLY", "type": "正常", "msg": "6 盒，使用稳定",
     "action": "下次订货加 4 盒"},
    {"sku": "瑰夏 90+", "type": "正常", "msg": "0.3kg，单价高慢用",
     "action": "无需动作"},
]


# ============== 计算函数 ==============
def monthly_kpi():
    t = MONTHLY["this_month"]
    l = MONTHLY["last_month"]
    return {
        "revenue_so_far": t["revenue"],
        "projected_revenue": t["projected_revenue"],
        "projected_profit": t["projected_profit"],
        "orders": t["orders"],
        "new_customers": t["new_customers"],
        "revenue_growth": round((t["avg_daily_revenue"] - l["avg_daily_revenue"]) /
                                l["avg_daily_revenue"] * 100, 1),
        "profit_growth": MONTHLY["growth"]["profit_pct"],
        "repurchase_rate": t["repurchase_rate"],
        "new_customer_diff": MONTHLY["growth"]["new_customer_diff"],
        "avg_daily_revenue": t["avg_daily_revenue"],
    }


def cash_health():
    c = MONTHLY["cash"]
    total_in = c["balance"]
    total_out = c["payable"] + c["upcoming_fixed"]
    gap = total_in - total_out
    if gap > 10000:
        level, label, color = "good", "宽裕", "good"
    elif gap > 0:
        level, label, color = "tight", "稍紧", "warn"
    else:
        level, label, color = "danger", "吃紧", "danger"
    return {
        "balance": c["balance"], "inventory": c["inventory"],
        "overstock_tied": c["overstock_tied"], "payable": c["payable"],
        "upcoming_fixed": c["upcoming_fixed"], "gap": gap,
        "level": level, "label": label, "color": color,
    }


def financial_summary():
    """三张表的合并数字"""
    F = FINANCIALS
    s = lambda arr: sum(x["value"] for x in arr)
    total_assets = s(F["balance"]["assets"]["current"]) + s(F["balance"]["assets"]["fixed"])
    total_liab = s(F["balance"]["liabilities"]["current"]) + s(F["balance"]["liabilities"]["long_term"])
    equity = total_assets - total_liab
    rev = s(F["income"]["revenue"])
    cogs = s(F["income"]["cogs"])
    fixed_exp = s(F["income"]["fixed"])
    gross = rev - cogs
    net_profit = gross - fixed_exp - F["income"]["loss"]
    op_in = s(F["cashflow"]["operating"]["inflows"])
    op_out = s(F["cashflow"]["operating"]["outflows"])
    inv_out = s(F["cashflow"]["investing"]["outflows"])
    fin_out = s(F["cashflow"]["financing"]["outflows"])
    net_cash = op_in - op_out - inv_out - fin_out
    return {
        "total_assets": total_assets, "total_liabilities": total_liab,
        "current_assets": s(F["balance"]["assets"]["current"]),
        "fixed_assets": s(F["balance"]["assets"]["fixed"]),
        "current_liabilities": s(F["balance"]["liabilities"]["current"]),
        "long_term_liabilities": s(F["balance"]["liabilities"]["long_term"]),
        "equity": equity,
        "revenue": rev, "cogs": cogs, "gross_profit": gross,
        "gross_margin": round(gross / rev * 100, 1),
        "fixed_expense": fixed_exp, "loss": F["income"]["loss"],
        "net_profit": net_profit,
        "op_net": op_in - op_out, "inv_net": -inv_out, "fin_net": -fin_out,
        "net_cash_change": net_cash,
        "opening_cash": F["cashflow"]["opening_cash"],
        "closing_cash": F["cashflow"]["closing_cash"],
    }
