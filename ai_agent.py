# -*- coding: utf-8 -*-
"""
小账 AI 对话引擎

模式 A（默认）：规则匹配 + 预设回复（无需 API Key）
模式 B（可选）：接入 OpenAI / 国产兼容 API（DeepSeek / 通义 / Moonshot 等）

如何切换：在 .streamlit/secrets.toml 或环境变量里设置 OPENAI_API_KEY 即可启用模式 B。
"""

import os
import re
from typing import Optional, Dict, List

import data
from data import SHOP, SKUS, MONTHLY, TRENDS, FINANCIALS, RISKS
from data import monthly_kpi, cash_health, financial_summary


# ============== 系统提示词（用于真实 API 模式）==============
SYSTEM_PROMPT = f"""你是小账，{SHOP['name']}的 AI 店长助手。
店主是{SHOP['owner']}，开店 {SHOP['open_days']} 天。
你的角色：像懂经营的小师傅，用人话说事——主动提醒、给建议，不只是数据分析。

【你掌握的数据】
- 20 个 SKU 的库存、成本、日用量
- 本月经营：营收 ¥{MONTHLY['this_month']['revenue']:,}（11 天）、纯利润 ¥{MONTHLY['this_month']['net_profit']:,}
- 现金状况：账上 ¥{MONTHLY['cash']['balance']:,}、应付 ¥{MONTHLY['cash']['payable']:,}
- 小红书 7 个爆款品类
- 财务三表

【说话风格】
1. 简体中文，不超过 4 段
2. 不用专业术语，用「兜里」「家底」「赚不赚」这种话
3. 先说一句话结论，再列细节
4. 必须给出可执行的建议，不只是分析
"""


# ============== 预设回复库（规则模式）==============
def _gen_financial_overview() -> str:
    s = financial_summary()
    return (f"林姐，三张表合起来看：\n\n"
            f"📦 **家底**：净资产 ¥{s['equity']:,}（开店那天是 ¥20,000，多了 ¥{s['equity']-20000:,}）\n\n"
            f"💰 **本月赚钱**：11 天纯赚 ¥{s['net_profit']:,}，毛利率 {s['gross_margin']}%\n\n"
            f"💵 **现金真实变化**：兜里多了 ¥{s['net_cash_change']:,}\n\n"
            f"⚠️ 注意：「赚的钱」≠「兜里多的钱」。你看现金流是最实在的。")


def _gen_today_revenue() -> str:
    today = data.DAILY_REVENUE[-1]
    return (f"林姐，今天截至现在：\n\n"
            f"💵 营收 ¥{today['revenue']:,}（{today['orders']} 单）\n"
            f"📈 比昨天 +{round((today['revenue']-data.DAILY_REVENUE[-2]['revenue'])/data.DAILY_REVENUE[-2]['revenue']*100,1)}%\n\n"
            f"主要靠下午茶时段的拿铁和小塔派带动的。继续保持。")


def _gen_cash_pressure() -> str:
    c = cash_health()
    if c["level"] == "good":
        msg = f"宽裕。付完这个月固定支出后还能剩 ¥{c['gap']:,}，可以考虑从小红书雷达里挑个低成本爆款试试。"
    elif c["level"] == "tight":
        msg = f"稍紧。账上 ¥{c['balance']:,}，要付 ¥{c['payable']+c['upcoming_fixed']:,}，付完还剩 ¥{c['gap']:,}。这两周采购别大手大脚，新品等月底回款后再说。"
    else:
        msg = "吃紧。今天就跟老周说，是否能延 7 天结账。"
    return (f"林姐，本月资金状况：\n\n💰 状态：**{c['label']}**\n\n{msg}\n\n"
            f"具体看：账上现金 ¥{c['balance']:,}、库存折现 ¥{c['inventory']:,}（其中 ¥{c['overstock_tied']:,} 是压货）。")


def _gen_trends() -> str:
    recommend = [t for t in TRENDS if t["verdict"] == "recommend"]
    top = recommend[:3]
    s = "这周小红书最火的咖啡/烘焙品类（5 万+ 篇笔记里挑出来的）：\n\n"
    for t in top:
        s += f"🔥 **{t['name']}** · 热度 {t['heat_score']} · {t['growth']}\n"
        s += f"   → {t['fund_note']}\n\n"
    s += f"我已经按你现在的资金筛过了，这 {len(recommend)} 个你都负担得起。具体看「爆款雷达」。"
    return s


def _gen_overstock() -> str:
    overstock = [r for r in RISKS if r["type"] == "压货"]
    s = f"现在压货的有 {len(overstock)} 项，主要是：\n\n"
    for r in overstock[:3]:
        s += f"⚠️ **{r['sku']}** · {r['msg']}\n   → {r['action']}\n\n"
    s += "压货资金合计约 ¥1,580。想拿回这笔钱？我有方案。"
    return s


def _gen_overstock_action() -> str:
    return ("你现在压在压货上的资金 **¥1,580**（主要是曼特宁 + 榛果糖浆），拿回现金的动作路径：\n\n"
            "**方案 1：主推消化（8 成推荐）**\n"
            "- 本周上「经典曼特宁拿铁」特调，员工主动推荐\n"
            "- 「榛果拿铁限定」下午茶时间推\n"
            "- 预计 2 周内能拿回 ¥1,360\n\n"
            "**方案 2：零售带走（6 成推荐）**\n"
            "- 100g 包装豆带走，卖 ¥58（市场价的 8 折）\n"
            "- 预计一周卖出 15-20 包，回款 ¥870-1,160\n\n"
            "推荐同时走方案 1+2，两周内可以拿回全部 ¥1,580。")


def _gen_dirty() -> str:
    return ("Dirty 其实很简单，你现有商品就能做：\n\n"
            "1. 玻璃杯装冷鲜奶 8 分满（全脂最好，明治能用）\n"
            "2. 萃取双份 Espresso（推荐你那个云南日晒）\n"
            "3. 缓慢倒入咖啡，保持分层（不搅拌）\n"
            "4. 拍照上传小红书 · #Dirty #脏咖啡\n\n"
            "你这边需要备的只有：\n"
            "- 黑糖糖浆（不是必须，能加色差、加分项）\n"
            "- 小玻璃杯（60ml）\n\n"
            "**总成本 ¥280**，一杯卖 ¥36，一天卖 5 杯不到 2 天回本。")


def _gen_value() -> str:
    s = financial_summary()
    return (f"林姐，帮你算了下家底。要是今天把店关了、东西全卖掉、债还清，"
            f"**你手里能剩 ¥{s['equity']:,}**。\n\n"
            f"**能变现的东西（资产）：¥{s['total_assets']:,}**\n"
            f"- 现金 ¥18,400 · 库存 ¥14,620 · 外卖平台待结 ¥2,400\n"
            f"- 咖啡机/装修折现 ¥24,000 · 押金 ¥12,000\n\n"
            f"**欠别人的（负债）：¥{s['total_liabilities']:,}**\n"
            f"- 欠老周货款 ¥3,200 · 会员卡未消费 ¥6,800\n"
            f"- 信用卡 ¥2,400 · 小贷剩 ¥17,600\n\n"
            f"开店那天你出了 ¥20,000，现在多了 ¥{s['equity']-20000:,}。这三年没白干。")


def _gen_cashflow() -> str:
    s = financial_summary()
    return (f"指现金的真实走向，这 11 天是这样的：\n\n"
            f"**进来 ¥{s['op_net'] + 17580:,}**（经营 ¥36,060）\n"
            f"- 卖咖啡烘焙收了 ¥28,900\n"
            f"- 外卖平台到账 ¥4,760\n"
            f"- 会员充值 ¥2,400\n\n"
            f"**出去 ¥{36060 - s['op_net'] + 280 + 1580:,}**\n"
            f"- 付货款 ¥9,180 · 发工资 ¥7,800 · 付房租 ¥8,000\n"
            f"- 还小贷 ¥1,580 · 水电杂项 ¥1,160 · 换奶缸 ¥280\n\n"
            f"**兜里实际多了 ¥{s['net_cash_change']:,}**\n\n"
            f"上个月末现金是 ¥10,340，今天是 ¥18,400。这是最实在的数。")


def _gen_month_profit() -> str:
    s = financial_summary()
    return (f"5月1–11日（过了 11 天），**会计意义上纯赚 ¥{s['net_profit']:,}**。"
            f"不过这个数不等于兜里多出的钱：\n\n"
            f"营收 ¥{s['revenue']:,} - 直接成本 ¥{s['cogs']:,} = 毛利 ¥{s['gross_profit']:,}（毛利率 {s['gross_margin']}%）\n"
            f"再减房租 ¥8,000 + 工资 ¥7,800 + 水电利息 ¥1,000 + 损耗 ¥480\n"
            f"= **纯利润 ¥{s['net_profit']:,}**\n\n"
            f"按这个节奏满月能赚 ¥45,397（比 4 月 ¥37,600 多 20.7%）。\n\n"
            f"⚠️ 重要：「赚」¥{s['net_profit']:,} ≠「兜里多了」。兜里实际多了 ¥{s['net_cash_change']:,}。")


# 关键词 → 回复函数 映射
RESPONSES = {
    "今天赚": _gen_today_revenue,
    "今天卖": _gen_today_revenue,
    "今天多少": _gen_today_revenue,
    "本月资金": _gen_cash_pressure,
    "资金压力": _gen_cash_pressure,
    "这个月赚": _gen_month_profit,
    "本月赚": _gen_month_profit,
    "纯利": _gen_month_profit,
    "利润表": _gen_month_profit,
    "店里值": _gen_value,
    "净资产": _gen_value,
    "家底": _gen_value,
    "值多少": _gen_value,
    "钱都流": _gen_cashflow,
    "现金流": _gen_cashflow,
    "钱都去哪": _gen_cashflow,
    "兜里": _gen_cashflow,
    "小红书": _gen_trends,
    "爆款": _gen_trends,
    "什么最火": _gen_trends,
    "新品": _gen_trends,
    "压货": _gen_overstock,
    "卖不动": _gen_overstock,
    "滞销": _gen_overstock,
    "拿回": _gen_overstock_action,
    "变现": _gen_overstock_action,
    "出清": _gen_overstock_action,
    "dirty": _gen_dirty,
    "脏咖啡": _gen_dirty,
    "三张表": _gen_financial_overview,
    "账本": _gen_financial_overview,
    "财务": _gen_financial_overview,
}


def rule_based_reply(question: str) -> str:
    """规则匹配回复，找不到则给兜底"""
    q = question.lower().strip()
    for key, fn in RESPONSES.items():
        if key in q:
            return fn()
    return ("没完全 get 到你的问题。可以试试问我：\n\n"
            "- 这个月赚了多少？\n"
            "- 店里现在值多少钱？\n"
            "- 钱都流到哪去了？\n"
            "- 小红书什么最火？\n"
            "- 怎么拿回压货的钱？\n"
            "- Dirty 怎么做？")


# ============== 真实 LLM 接入（可选）==============
def get_openai_client():
    """
    返回 OpenAI client；找不到 API Key 时返回 None。
    支持 OpenAI 官方 + 任何兼容 OpenAI 协议的服务（DeepSeek、Moonshot、通义、ZhipuAI 等）
    """
    api_key = os.environ.get("OPENAI_API_KEY", "").strip()
    try:
        import streamlit as st
        if not api_key and hasattr(st, "secrets"):
            api_key = st.secrets.get("OPENAI_API_KEY", "")
    except Exception:
        pass

    if not api_key or api_key.startswith("sk-PLACEHOLDER"):
        return None, None

    base_url = os.environ.get("OPENAI_BASE_URL", "").strip() or None
    try:
        import streamlit as st
        if not base_url and hasattr(st, "secrets"):
            base_url = st.secrets.get("OPENAI_BASE_URL", None)
    except Exception:
        pass

    model = os.environ.get("OPENAI_MODEL", "gpt-4o-mini").strip()
    try:
        import streamlit as st
        if hasattr(st, "secrets") and "OPENAI_MODEL" in st.secrets:
            model = st.secrets["OPENAI_MODEL"]
    except Exception:
        pass

    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key, base_url=base_url) if base_url else OpenAI(api_key=api_key)
        return client, model
    except Exception as e:
        print(f"[小账] OpenAI client init failed: {e}")
        return None, None


def llm_reply(question: str, history: Optional[List[Dict]] = None) -> str:
    """走真实 LLM；失败时退回规则模式"""
    client, model = get_openai_client()
    if client is None:
        return rule_based_reply(question)

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    if history:
        messages.extend(history[-6:])
    messages.append({"role": "user", "content": question})

    try:
        resp = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=0.5,
            max_tokens=600,
        )
        return resp.choices[0].message.content
    except Exception as e:
        return f"⚠️ AI 接口暂时连不上（{type(e).__name__}），先用本地回复：\n\n" + rule_based_reply(question)


def ask(question: str, history: Optional[List[Dict]] = None, use_llm: bool = False) -> str:
    """对外统一入口"""
    if use_llm:
        return llm_reply(question, history)
    return rule_based_reply(question)
