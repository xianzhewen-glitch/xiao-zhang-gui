# -*- coding: utf-8 -*-
"""
小账柜 · Streamlit 版
AI 原生的小微店店长助手 —— 聊天为主，主动提醒，给行动建议。

运行方式：
    streamlit run app.py

可选：在 .streamlit/secrets.toml 里配 OPENAI_API_KEY 启用真实 LLM 对话。
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

import data
from data import (SHOP, SKUS, MONTHLY, TRENDS, FINANCIALS, RISKS,
                  TODAY_DRINKS, DAILY_REVENUE,
                  monthly_kpi, cash_health, financial_summary)
import mock_ocr
import ai_agent


# ============== 页面配置 ==============
st.set_page_config(
    page_title="小账柜 · AI 店长助手",
    page_icon="☕",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ============== 全局样式 ==============
st.markdown("""
<style>
:root {
    --accent: #B8865A;
    --accent-soft: #F5EDE0;
    --warn: #C8743B;
    --warn-soft: #FFE5DD;
    --danger: #B84A3C;
    --danger-soft: #FCE4E0;
    --good: #6B8E5A;
    --good-soft: #E5EFD9;
    --ink: #2C2520;
    --ink-soft: #5C5048;
    --ink-mute: #8A7C70;
    --line: #E8DFD3;
}

/* 全局字体（中文友好） */
html, body, [class*="css"] {
    font-family: -apple-system, "PingFang SC", "Noto Sans SC", "Microsoft YaHei", sans-serif;
}

/* 头像 */
.avatar-agent {
    width: 40px; height: 40px; border-radius: 50%;
    background: linear-gradient(135deg, #B8865A 0%, #8C5E3B 100%);
    color: white; display: inline-flex; align-items: center; justify-content: center;
    font-weight: 600; font-size: 14px;
}

/* 信息卡片 */
.info-card {
    background: white; border: 1px solid var(--line); border-radius: 12px;
    padding: 16px 18px; margin-bottom: 12px;
}
.info-card.accent {
    background: linear-gradient(135deg, #FFF9F0 0%, #FFFFFF 100%);
}

/* 标签 */
.tag { display: inline-block; padding: 2px 8px; border-radius: 4px;
       font-size: 11px; margin-right: 4px; }
.tag-good { background: var(--good-soft); color: #3d5a2d; }
.tag-warn { background: var(--warn-soft); color: #6B4824; }
.tag-danger { background: var(--danger-soft); color: #7a2a1f; }
.tag-accent { background: var(--accent-soft); color: #6B4824; }

/* 隐藏 Streamlit 默认元素 */
#MainMenu { visibility: hidden; }
footer { visibility: hidden; }
.stDeployButton { display: none !important; }

/* 让 metric 更紧凑 */
[data-testid="stMetricValue"] { font-size: 22px !important; }
[data-testid="stMetricLabel"] { font-size: 12px !important; color: var(--ink-mute); }

/* 聊天气泡微调 */
[data-testid="stChatMessage"] {
    background-color: #FAF7F2 !important;
}
</style>
""", unsafe_allow_html=True)


# ============== Session State 初始化 ==============
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "welcomed" not in st.session_state:
    st.session_state.welcomed = False
if "use_llm" not in st.session_state:
    st.session_state.use_llm = False


# ============== 侧边栏 ==============
with st.sidebar:
    st.markdown(f"""
    <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 6px;">
        <div class="avatar-agent">账</div>
        <div>
            <div style="font-weight: 600; font-size: 16px;">小账柜</div>
            <div style="font-size: 11px; color: var(--ink-mute);">你的 AI 店长助手</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()
    st.markdown(f"**当前店铺**")
    st.markdown(f"☕ {SHOP['name']}")
    st.caption(f"{SHOP['owner']} · {SHOP['today']} · 开店 {SHOP['open_days']} 天")

    st.divider()

    page = st.radio(
        "导航",
        ["💬 和小账聊聊",
         "📊 今日复盘",
         "⚠️ 库存风险",
         "🔄 补货建议",
         "📦 商品分析",
         "📅 本月报告",
         "🔥 爆款雷达",
         "📒 账本三表",
         "📷 快速上传识别"],
        label_visibility="collapsed",
    )

    st.divider()
    with st.expander("⚙️ AI 设置"):
        use_llm = st.toggle("启用真实 LLM 对话", value=st.session_state.use_llm,
                            help="需在 secrets 或环境变量配置 OPENAI_API_KEY")
        st.session_state.use_llm = use_llm
        if use_llm:
            client, model = ai_agent.get_openai_client()
            if client:
                st.success(f"✅ 已接入：`{model}`")
            else:
                st.warning("未检测到 OPENAI_API_KEY，将退回规则模式")
        st.caption("配置方法见 README")


# ============== 顶部 Banner ==============
st.markdown(f"""
<div style="display: flex; align-items: baseline; gap: 12px; margin-bottom: 4px;">
    <h2 style="margin: 0;">小账柜</h2>
    <span style="color: var(--ink-mute); font-size: 13px;">AI 店长助手 · {SHOP['name']} · {SHOP['today']}</span>
</div>
""", unsafe_allow_html=True)


# ============== 页面：聊天 ==============
def page_chat():
    # 欢迎语
    if not st.session_state.welcomed:
        kpi = monthly_kpi()
        ch = cash_health()
        urgent = [r for r in RISKS if r["type"] in ("急", "临期", "压货")][:3]
        welcome = f"""林姐早 ☕

今天周一，我替你盯了一晚上店。
昨天卖了 **¥{DAILY_REVENUE[-2]['revenue']:,}**，毛利大概 ¥{int(DAILY_REVENUE[-2]['revenue']*0.72):,}，还行。

但有 **{len(urgent)} 件事**得你今天处理一下：

"""
        for r in urgent:
            tag_class = "tag-danger" if r["type"] == "急" else ("tag-warn" if r["type"] == "临期" else "tag-accent")
            welcome += f"- <span class='tag {tag_class}'>{r['type']}</span> **{r['sku']}** · {r['msg']}\n  → {r['action']}\n\n"

        welcome += f"""
---

✨ 这阵子我多学了几项本事：

- 📊 **本月报告**——帮你抠本月账、判断资金压不压手
- 🔥 **爆款雷达**——扫了 5 万条小红书烘焙笔记，挑了 4 个你能负担得起的
- 📒 **账本三表**——店里值多少、本月纯赚多少、钱都流到哪了

想了解哪件，左边点一下就行；也可以直接问我别的。
"""
        st.session_state.chat_history.append({"role": "assistant", "content": welcome})
        st.session_state.welcomed = True

    # 历史消息
    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"], avatar="☕" if msg["role"] == "assistant" else None):
            st.markdown(msg["content"], unsafe_allow_html=True)

    # 快捷问题
    if len(st.session_state.chat_history) <= 1:
        st.markdown("**常问的几句话**")
        cols = st.columns(4)
        quick_qs = [
            ("📊 今天赚了多少", "今天赚了多少？"),
            ("🔥 小红书什么最火", "小红书这周什么最火？"),
            ("💰 资金紧不紧", "本月资金压力大吗？"),
            ("📒 店里值多少钱", "店里现在值多少钱？"),
        ]
        for col, (label, q) in zip(cols, quick_qs):
            if col.button(label, use_container_width=True):
                st.session_state.chat_history.append({"role": "user", "content": q})
                reply = ai_agent.ask(q, st.session_state.chat_history, st.session_state.use_llm)
                st.session_state.chat_history.append({"role": "assistant", "content": reply})
                st.rerun()

    # 输入框
    user_input = st.chat_input("问问小账，比如'今天哪些豆子快没了？'")
    if user_input:
        st.session_state.chat_history.append({"role": "user", "content": user_input})
        with st.spinner("小账正在想..."):
            reply = ai_agent.ask(user_input, st.session_state.chat_history, st.session_state.use_llm)
        st.session_state.chat_history.append({"role": "assistant", "content": reply})
        st.rerun()


# ============== 页面：今日复盘 ==============
def page_today():
    today = DAILY_REVENUE[-1]
    yesterday = DAILY_REVENUE[-2]
    growth = round((today["revenue"] - yesterday["revenue"]) / yesterday["revenue"] * 100, 1)

    st.markdown(f"### 📊 今日复盘 · {SHOP['today']}")

    # AI 一句话
    st.markdown(f"""
    <div class="info-card accent">
        <div style="display: flex; gap: 12px;">
            <div class="avatar-agent">账</div>
            <div style="font-size: 14px; line-height: 1.7;">
                <b>林姐，今天到现在 ¥{today['revenue']:,}，比昨天 +{growth}%。</b><br>
                主要是下午茶时段的拿铁拉得多。<b>耶加雪菲只剩 0.6kg 了</b>，今天得跟老周联系一下。
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # 4 个 KPI
    cols = st.columns(4)
    cols[0].metric("今日营收", f"¥{today['revenue']:,}", f"+{growth}%")
    cols[1].metric("订单数", today["orders"], f"+{today['orders']-yesterday['orders']}")
    cols[2].metric("客单价", f"¥{round(today['revenue']/today['orders'], 1)}", "")
    cols[3].metric("毛利预估", f"¥{int(today['revenue']*0.72):,}", "毛利率 72%")

    st.markdown("#### 近 7 天营收")
    df = pd.DataFrame(DAILY_REVENUE)
    fig = px.bar(df, x="date", y="revenue", text="revenue",
                 color_discrete_sequence=["#B8865A"])
    fig.update_traces(texttemplate="¥%{text:,}", textposition="outside")
    fig.update_layout(height=280, margin=dict(t=10, b=10), xaxis_title=None, yaxis_title=None,
                      plot_bgcolor="white", paper_bgcolor="white")
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("#### 🥤 今日特调推荐（AI 根据库存 + 毛利推的）")
    for d in TODAY_DRINKS:
        st.markdown(f"""
        <div class="info-card">
            <b>{d['name']}</b> <span class="tag tag-good">毛利 {d['margin']}%</span><br>
            <span style="color: var(--ink-soft); font-size: 13px;">{d['reason']}</span>
        </div>
        """, unsafe_allow_html=True)


# ============== 页面：库存风险 ==============
def page_risks():
    st.markdown("### ⚠️ 库存风险")

    urgent = [r for r in RISKS if r["type"] == "急"]
    expiring = [r for r in RISKS if r["type"] == "临期"]
    overstock = [r for r in RISKS if r["type"] == "压货"]
    out_of_stock = [r for r in RISKS if r["type"] == "缺"]

    st.markdown(f"""
    <div class="info-card accent">
        <div style="display: flex; gap: 12px;">
            <div class="avatar-agent">账</div>
            <div style="font-size: 14px; line-height: 1.7;">
                <b>共 {len(RISKS)} 件风险</b>：
                <span class="tag tag-danger">急 {len(urgent)}</span>
                <span class="tag tag-warn">临期 {len(expiring)}</span>
                <span class="tag tag-warn">压货 {len(overstock)}</span>
                <span class="tag tag-warn">缺货 {len(out_of_stock)}</span><br>
                建议先处理「急」和「临期」，压货的我们慢慢用消化方案。
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    tab1, tab2, tab3, tab4 = st.tabs([f"🚨 急 ({len(urgent)})", f"⏰ 临期 ({len(expiring)})",
                                        f"📦 压货 ({len(overstock)})", f"🔍 全部"])

    def render_risks(items):
        for r in items:
            type_class = {"急": "danger", "临期": "warn", "压货": "warn",
                          "缺": "warn", "正常": "good"}.get(r["type"], "good")
            st.markdown(f"""
            <div class="info-card">
                <div style="display: flex; justify-content: space-between; align-items: baseline;">
                    <b>{r['sku']}</b>
                    <span class="tag tag-{type_class}">{r['type']}</span>
                </div>
                <div style="color: var(--ink-soft); margin-top: 4px;">{r['msg']}</div>
                <div style="margin-top: 6px; padding: 8px 10px; background: var(--accent-soft);
                            border-radius: 6px; font-size: 13px;">
                    💡 {r['action']}
                </div>
            </div>
            """, unsafe_allow_html=True)

    with tab1: render_risks(urgent)
    with tab2: render_risks(expiring)
    with tab3: render_risks(overstock)
    with tab4: render_risks(RISKS)


# ============== 页面：补货建议 ==============
def page_restock():
    st.markdown("### 🔄 补货建议")

    need_restock = [s for s in SKUS if s["status"] in ("急", "缺")
                    or (s["daily_use"] > 0 and s["stock"] / s["daily_use"] < 5)]

    total_cost = sum(s["cost"] * max(s["daily_use"] * 7 - s["stock"], 0) for s in need_restock)

    st.markdown(f"""
    <div class="info-card accent">
        <div style="display: flex; gap: 12px;">
            <div class="avatar-agent">账</div>
            <div style="font-size: 14px; line-height: 1.7;">
                <b>{len(need_restock)} 项需要补货，总成本约 ¥{total_cost:,.0f}。</b><br>
                按一周用量算。账上现金 ¥18,400，完全够付。<br>
                建议今天下单，老周一般 2 天到货。
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    rows = []
    for s in need_restock:
        suggested_qty = max(round(s["daily_use"] * 7 - s["stock"], 1), 0.1)
        rows.append({
            "商品": s["name"],
            "现库存": f"{s['stock']} {s['unit']}",
            "日均用量": f"{s['daily_use']} {s['unit']}",
            "可撑天数": round(s["stock"] / s["daily_use"], 1) if s["daily_use"] > 0 else "—",
            "建议订货": f"{suggested_qty} {s['unit']}",
            "预计金额": f"¥{int(suggested_qty * s['cost']):,}",
            "状态": s["status"],
        })
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

    if st.button("✅ 一键生成订货单（发给老周）", type="primary"):
        st.success("订货单已生成。模拟环境，实际未发送。")


# ============== 页面：商品分析 ==============
def page_goods():
    st.markdown("### 📦 商品分析")

    df = pd.DataFrame(SKUS)
    df["库存金额"] = df["stock"] * df["cost"]
    df["日产值"] = df["daily_use"] * df["cost"] * 3  # 假设售价是成本的 3 倍

    cols = st.columns(3)
    cols[0].metric("SKU 总数", len(df))
    cols[1].metric("库存总值（成本）", f"¥{df['库存金额'].sum():,.0f}")
    cols[2].metric("压货 SKU 数", len(df[df["status"] == "压货"]))

    st.markdown("#### 各品类库存分布")
    by_cat = df.groupby("cat")["库存金额"].sum().reset_index()
    fig = px.pie(by_cat, names="cat", values="库存金额", hole=0.5,
                 color_discrete_sequence=px.colors.sequential.Oranges_r)
    fig.update_layout(height=340, margin=dict(t=10, b=10))
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("#### 全部 SKU")
    display = df[["id", "name", "cat", "stock", "unit", "cost",
                  "daily_use", "status", "trend"]].rename(columns={
        "id": "编号", "name": "商品名", "cat": "品类", "stock": "库存",
        "unit": "单位", "cost": "成本(¥)", "daily_use": "日均用量",
        "status": "状态", "trend": "趋势"
    })
    st.dataframe(display, use_container_width=True, hide_index=True)


# ============== 页面：本月报告 ==============
def page_monthly():
    kpi = monthly_kpi()
    ch = cash_health()

    st.markdown(f"### 📅 本月报告 · {SHOP['month_label']} · 进度 {round(SHOP['month_day_index']/SHOP['month_total_days']*100)}%")

    st.markdown(f"""
    <div class="info-card accent">
        <div style="display: flex; gap: 12px;">
            <div class="avatar-agent">账</div>
            <div style="font-size: 14px; line-height: 1.7;">
                <b>林姐，本月才过 {round(SHOP['month_day_index']/SHOP['month_total_days']*100)}%，整体不错。</b><br>
                日均营收 <b>¥{kpi['avg_daily_revenue']:,}</b>，比上月日均高 <b>{kpi['revenue_growth']}%</b>。<br>
                按这个节奏，本月预计能做到 <b>¥{kpi['projected_revenue']:,}</b>，<br>
                扣掉成本和房租，<b>大概能赚 ¥{kpi['projected_profit']:,}</b>，比 4 月好。<br><br>
                但要注意：资金面 · <span class="tag tag-{ch['color']}">{ch['label']}</span> ——这两周得管紧采购。
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    cols = st.columns(4)
    cols[0].metric("本月营收（至今）", f"¥{kpi['revenue_so_far']:,}", f"预计满月 ¥{kpi['projected_revenue']:,}")
    cols[1].metric("预计本月毛利", f"¥{kpi['projected_profit']:,}", f"+{kpi['profit_growth']}% vs 4月")
    cols[2].metric("订单数", f"{kpi['orders']:,}", f"复购率 {kpi['repurchase_rate']}%")
    cols[3].metric("新客", f"{kpi['new_customers']}", f"比上月同期多 {kpi['new_customer_diff']}")

    st.markdown("#### 每日营收（本月）")
    daily_data = [
        {"day": i+1, "revenue": int(2841 * (0.85 + 0.3 * (i % 4) / 4))}
        for i in range(SHOP["month_day_index"])
    ]
    df = pd.DataFrame(daily_data)
    fig = px.bar(df, x="day", y="revenue", color="revenue",
                 color_continuous_scale=[[0, "#E8DFD3"], [1, "#B8865A"]])
    fig.update_layout(height=240, margin=dict(t=10, b=10),
                      xaxis_title=None, yaxis_title=None, showlegend=False,
                      coloraxis_showscale=False, plot_bgcolor="white", paper_bgcolor="white")
    st.plotly_chart(fig, use_container_width=True)

    st.markdown(f"#### 💰 兜里的钱够不够用  <span class='tag tag-{ch['color']}'>{ch['label']}</span>",
                unsafe_allow_html=True)
    st.markdown(f"账上 **¥{ch['balance']:,}**，本月还要付 **¥{ch['payable']+ch['upcoming_fixed']:,}**，"
                f"付完只剩 **¥{ch['gap']:,}**。这两周别压货，新品先放一放。")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**✓ 手头有的（流入）**")
        st.markdown(f"""
        | 项 | 金额 |
        |---|---:|
        | 账上现金 | ¥{ch['balance']:,} |
        | 库存折现金 | ¥{ch['inventory']:,} |
        | _其中压货占用_ | _¥{ch['overstock_tied']:,}_ |
        """)
    with col2:
        st.markdown("**× 这个月还要付（流出）**")
        st.markdown(f"""
        | 项 | 金额 |
        |---|---:|
        | 欠老周的货款 | ¥{ch['payable']:,} |
        | 剩下的房租水电工资 | ¥{ch['upcoming_fixed']:,} |
        | **合计要付** | **¥{ch['payable']+ch['upcoming_fixed']:,}** |
        """)

    st.info(f"💡 付完还能剩 **¥{ch['gap']:,}**。"
            f"{'可以考虑从小红书雷达里挑个低成本爆款试试。' if ch['level']=='good' else '别再压新货，把曼特宁先消化掉。'}")


# ============== 页面：爆款雷达 ==============
def page_trends():
    st.markdown("### 🔥 爆款雷达 · 小红书数据 · 5月8日–5月11日")

    recommend_count = len([t for t in TRENDS if t["verdict"] == "recommend"])
    afford_count = len([t for t in TRENDS if t["afford"] == "yes" and t["verdict"] == "recommend"])

    cheapest = min([t for t in TRENDS if t["verdict"] == "recommend"], key=lambda x: x["cost"])

    st.markdown(f"""
    <div class="info-card accent">
        <div style="display: flex; gap: 12px;">
            <div class="avatar-agent">账</div>
            <div style="font-size: 14px; line-height: 1.7;">
                <b>这周小红书最火的 7 个，4 个我建议上、1 个先等等、1 个小批试、1 个算了。</b><br>
                按你现在的<b>稍紧（付完固定支出还剩 ¥5,400）</b>，<br>
                你完全负担得起的爆款有 <b>{afford_count} 个</b>。最划算的一个是
                <b>{cheapest['name']}</b>，只要 ¥{cheapest['cost']} 就能上，毛利 {cheapest['margin']}%。
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # 筛选器
    col1, col2 = st.columns([1, 3])
    with col1:
        verdict_filter = st.selectbox("筛选", ["全部", "建议跟", "再观察", "小批试做", "算了"])

    filtered = TRENDS
    if verdict_filter == "建议跟":
        filtered = [t for t in TRENDS if t["verdict"] == "recommend"]
    elif verdict_filter == "再观察":
        filtered = [t for t in TRENDS if t["verdict"] == "wait"]
    elif verdict_filter == "小批试做":
        filtered = [t for t in TRENDS if t["verdict"] == "test"]
    elif verdict_filter == "算了":
        filtered = [t for t in TRENDS if t["verdict"] == "skip"]

    for t in filtered:
        verdict_class = {"recommend": "good", "wait": "warn",
                         "test": "accent", "skip": "danger"}[t["verdict"]]
        afford_class = {"yes": "good", "tight": "warn", "no": "danger"}[t["afford"]]

        with st.container():
            st.markdown(f"""
            <div class="info-card">
                <div style="display: flex; justify-content: space-between; align-items: baseline;">
                    <div>
                        <b style="font-size: 16px;">{t['name']}</b>
                        <span class="tag tag-{verdict_class}">✓ {t['verdict_label']}</span>
                        <span class="tag tag-{afford_class}">💰 {t['afford_label']}</span>
                    </div>
                    <div style="text-align: right;">
                        <div style="font-size: 11px; color: var(--ink-mute);">热度分</div>
                        <div style="font-size: 22px; font-weight: 700; color: var(--accent);">{t['heat_score']}</div>
                    </div>
                </div>
                <div style="color: var(--ink-mute); font-size: 12px; margin-top: 4px;">
                    {t['cat']} · 本周热度 <b style="color: var(--warn);">{t['growth']}</b> · {t['notes_count']:,} 篇相关笔记
                </div>
                <div style="margin-top: 6px;">{' '.join([f'<span class="tag tag-accent">{tag}</span>' for tag in t['tags']])}</div>
                <div style="margin-top: 10px; padding: 10px; background: #FAF7F2; border-radius: 6px;
                            font-size: 13px; color: var(--ink-soft);">
                    💬 {t['comment']}
                </div>
            </div>
            """, unsafe_allow_html=True)

            cols = st.columns(3)
            cols[0].metric("要花多少", f"¥{t['cost']}")
            cols[1].metric("卖一杯多少", f"¥{t['price']}")
            cols[2].metric("毛利率", f"{t['margin']}%")

            st.markdown(f"**✓ 为什么建议：** {t['why']}")
            st.markdown(f"💰 {t['fund_note']}")

            cc = st.columns([1, 1, 5])
            if cc[0].button("加入下次采购", key=f"add_{t['name']}"):
                st.success(f"已记下：下次给老周下单加 {t['name']} 的原料")
            if cc[1].button("问小账怎么做", key=f"how_{t['name']}"):
                st.info(f"切到「💬 和小账聊聊」问「{t['name']} 怎么做」")
            st.markdown("---")


# ============== 页面：账本三表 ==============
def page_financials():
    F = FINANCIALS
    s = financial_summary()

    st.markdown(f"### 📒 账本三张表 · 截至 {F['as_of']}")

    st.markdown(f"""
    <div class="info-card accent">
        <div style="display: flex; gap: 12px;">
            <div class="avatar-agent">账</div>
            <div style="font-size: 14px; line-height: 1.8;">
                <b>林姐，三张表告诉你三件不同的事，别混在一起看：</b><br>
                📦 <b>家底表</b>：店现在<b>值多少钱</b> · 净资产 <b style="color: var(--good);">¥{s['equity']:,}</b><br>
                💰 <b>赚钱表</b>：本月经营<b>赚不赚</b> · 11 天纯赚 <b style="color: var(--good);">¥{s['net_profit']:,}</b><br>
                💵 <b>现金流向表</b>：兜里<b>实际多了还是少了</b> · 这个月多了 <b style="color: var(--good);">¥{s['net_cash_change']:,}</b><br><br>
                <span style="color: var(--ink-soft);">注意：「赚的钱」≠「兜里多的钱」，因为有应收、库存、还贷的差别。看现金流是最实在的。</span>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs(["📦 家底表 · 资产负债表",
                                 "💰 赚钱表 · 利润表",
                                 "💵 现金流向表 · 现金流量表"])

    # ===== 家底表 =====
    with tab1:
        st.caption("这家店现在 **值多少钱、欠多少钱、真正属于你的有多少**（拍一张照，今天这个时间点的样子）")
        st.info(F["balance"]["summary"])

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("#### ✓ 我有什么（资产）")
            st.markdown("**能马上变现的**")
            for item in F["balance"]["assets"]["current"]:
                c1, c2 = st.columns([4, 1])
                c1.markdown(f"{item['name']}  \n_{item['note']}_")
                c2.markdown(f"**¥{item['value']:,}**")
            st.markdown("**长期资产（家伙什、押金）**")
            for item in F["balance"]["assets"]["fixed"]:
                c1, c2 = st.columns([4, 1])
                c1.markdown(f"{item['name']}  \n_{item['note']}_")
                c2.markdown(f"**¥{item['value']:,}**")
            st.markdown(f"---\n#### 总资产：**¥{s['total_assets']:,}**")

        with col2:
            st.markdown("#### ✕ 我欠什么（负债）")
            st.markdown("**短期内要还**")
            for item in F["balance"]["liabilities"]["current"]:
                c1, c2 = st.columns([4, 1])
                c1.markdown(f"{item['name']}  \n_{item['note']}_")
                c2.markdown(f"**¥{item['value']:,}**")
            st.markdown("**长期欠款**")
            for item in F["balance"]["liabilities"]["long_term"]:
                c1, c2 = st.columns([4, 1])
                c1.markdown(f"{item['name']}  \n_{item['note']}_")
                c2.markdown(f"**¥{item['value']:,}**")
            st.markdown(f"---\n#### 总负债：**¥{s['total_liabilities']:,}**")

        st.success(f"""
        ### 真正属于林姐的（净资产） · **¥{s['equity']:,}**
        = 总资产 ¥{s['total_assets']:,} − 总负债 ¥{s['total_liabilities']:,}

        📌 **看懂这张表**：如果今天把店关了、东西全卖掉、债全还清，林姐手里能剩 ¥{s['equity']:,}。
        """)

    # ===== 赚钱表 =====
    with tab2:
        st.caption(f"{F['month_label']} **卖了多少、花了多少、最后纯赚多少**（一段时间的电影，不是一张照片）")
        st.info(F["income"]["summary"])

        st.markdown("#### ① 卖出去的（收入）")
        for item in F["income"]["revenue"]:
            c1, c2 = st.columns([4, 1])
            c1.markdown(item["name"])
            c2.markdown(f"**¥{item['value']:,}**")
        st.markdown(f"**小计 · 营业收入：¥{s['revenue']:,}**")

        st.markdown("#### ② 卖东西花的本钱（直接成本）")
        for item in F["income"]["cogs"]:
            c1, c2 = st.columns([4, 1])
            c1.markdown(item["name"])
            c2.markdown(f"**¥{item['value']:,}**")
        st.markdown(f"**小计 · 直接成本：¥{s['cogs']:,}**")

        st.info(f"💡 **毛利**（= 收入 − 成本）= **¥{s['gross_profit']:,}**（毛利率 {s['gross_margin']}%）")

        st.markdown("#### ③ 不管卖不卖都要花（固定支出）")
        for item in F["income"]["fixed"]:
            c1, c2 = st.columns([4, 1])
            c1.markdown(item["name"])
            c2.markdown(f"**¥{item['value']:,}**")
        c1, c2 = st.columns([4, 1])
        c1.markdown("损耗（扔掉的临期烘焙等）")
        c2.markdown(f"**¥{F['income']['loss']:,}**")
        st.markdown(f"**小计 · 固定支出 + 损耗：¥{s['fixed_expense']+s['loss']:,}**")

        st.success(f"""
        ### 这 11 天纯赚（净利润）· **¥{s['net_profit']:,}**
        = 毛利 ¥{s['gross_profit']:,} − 固定支出 ¥{s['fixed_expense']:,} − 损耗 ¥{s['loss']}

        📌 报表上的"赚"是会计意义的赚，不等于**兜里多的钱**。看下一张 →
        """)

    # ===== 现金流向表 =====
    with tab3:
        st.caption(f"{F['month_label']} **真金白银** 从哪进来、往哪走，兜里实际**多了还是少了**多少")
        st.info(F["cashflow"]["summary"])

        st.markdown(f"##### 📅 5 月 1 日 · 开月那天兜里有 **¥{F['cashflow']['opening_cash']:,}**")

        st.markdown("#### ① 开店进出的钱（经营活动）")
        st.markdown("**▲ 进账**")
        for item in F["cashflow"]["operating"]["inflows"]:
            c1, c2 = st.columns([4, 1])
            c1.markdown(item["name"])
            c2.markdown(f"**+¥{item['value']:,}**")
        st.markdown("**▼ 出账**")
        for item in F["cashflow"]["operating"]["outflows"]:
            c1, c2 = st.columns([4, 1])
            c1.markdown(item["name"])
            c2.markdown(f"**−¥{item['value']:,}**")
        st.markdown(f"**经营活动净流入：+¥{s['op_net']:,}**")

        st.markdown("#### ② 添置 / 卖东西（投资活动）")
        for item in F["cashflow"]["investing"]["outflows"]:
            c1, c2 = st.columns([4, 1])
            c1.markdown(item["name"])
            c2.markdown(f"**−¥{item['value']:,}**")
        st.markdown(f"**投资活动净流入：¥{s['inv_net']:,}**")

        st.markdown("#### ③ 借钱 / 还钱（筹资活动）")
        for item in F["cashflow"]["financing"]["outflows"]:
            c1, c2 = st.columns([4, 1])
            c1.markdown(item["name"])
            c2.markdown(f"**−¥{item['value']:,}**")
        st.markdown(f"**筹资活动净流入：¥{s['fin_net']:,}**")

        st.success(f"""
        ### 今天兜里实际有 **¥{F['cashflow']['closing_cash']:,}**
        - 5 月 1 日开月时：¥{F['cashflow']['opening_cash']:,}
        - 本月净流入：**+¥{s['net_cash_change']:,}**
        - 今天兜里：**¥{F['cashflow']['closing_cash']:,}**

        📌 这才是**真金白银**。"赚了钱但兜里还是没钱"，多半是钱压在了库存和应收账款里。
        """)

    # 三表合一结论
    st.markdown("### 🎯 三张表合起来，小账给你 3 条结论")
    st.markdown(f"""
    1. **家底还在变厚**——净资产 ¥{s['equity']:,}，比开店那天多 ¥{s['equity']-20000:,}。三年没白干。
    2. **11 天赚 ¥{s['net_profit']:,} 但兜里多 ¥{s['net_cash_change']:,}**——差额是因为会员卡充值收了现金但没全算利润，再加上库存里还压着钱。这是好事，说明现金状况比利润看着更宽裕。
    3. **压在库存里的 ¥1,580 是潜在死钱**——把它消化掉，下个月的现金流入会再多 ¥1,580。
    """)


# ============== 页面：快速上传识别 ==============
def page_upload():
    st.markdown("### 📷 快速上传识别")
    st.markdown("拍张照、丢张图——小账帮你识别小票、货架、订货单、微信对话，然后告诉你下一步该怎么办。")

    col1, col2 = st.columns([1, 2])

    with col1:
        st.markdown("#### 上传方式")
        upload_method = st.radio("方式", ["演示：手动选择类型", "上传文件"], label_visibility="collapsed")

        if upload_method == "演示：手动选择类型":
            demo_choice = st.selectbox("选一个演示类型", list(mock_ocr.DEMO_TYPES.keys()))
            doc_type = mock_ocr.DEMO_TYPES[demo_choice]
            if st.button("🤖 让小账识别", type="primary", use_container_width=True):
                st.session_state["ocr_result"] = mock_ocr.recognize(doc_type, doc_type)
        else:
            f = st.file_uploader("上传图片 / PDF", type=["jpg", "jpeg", "png", "pdf"])
            if f and st.button("🤖 让小账识别", type="primary", use_container_width=True):
                st.session_state["ocr_result"] = mock_ocr.recognize(f.name)

    with col2:
        st.markdown("#### 识别结果")
        result = st.session_state.get("ocr_result")
        if not result:
            st.info("左边选个演示类型或上传图片，点「让小账识别」就行。")
        else:
            type_label = {"receipt": "📄 供应商小票", "shelf": "🥛 货架照片",
                          "order": "📦 订货单", "wechat": "💬 微信对话"}[result["type"]]
            st.markdown(f"**{type_label}** · 识别置信度 {int(result['confidence']*100)}%")

            if result["type"] == "wechat":
                st.markdown(f"**来自：** {result['from']}")
                st.markdown(f"**时间：** {result['date']}")
                st.markdown("**内容：**")
                st.markdown(f"> {result['content']}")
                st.markdown("---")
                st.markdown("**小账帮你拟的回复：**")
                st.code(result["draft_reply"], language=None)
            else:
                if "vendor" in result:
                    st.markdown(f"**供应商：** {result['vendor']}")
                if "scene" in result:
                    st.markdown(f"**场景：** {result['scene']}")
                st.markdown(f"**时间：** {result['date']}")
                rows = result["items"]
                if result["type"] == "shelf":
                    df = pd.DataFrame([{"商品": r["name"], "数量": r["count"],
                                        "保质期": r["expire"], "提醒": r["alert"]} for r in rows])
                else:
                    df = pd.DataFrame([{"商品": r["name"],
                                        "数量": r.get("qty"),
                                        "金额": f"¥{r['price']:,}"} for r in rows])
                st.dataframe(df, use_container_width=True, hide_index=True)
                if "total" in result:
                    st.markdown(f"**合计：¥{result['total']:,}**")

            st.markdown("---")
            st.markdown(f"""
            <div class="info-card accent">
                <div style="display: flex; gap: 12px;">
                    <div class="avatar-agent">账</div>
                    <div style="font-size: 14px;">{result['ai_summary']}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("**建议动作：**")
            for i, a in enumerate(result["actions"]):
                btn_type = "primary" if a["type"] == "primary" else "secondary"
                if st.button(a["label"], key=f"act_{i}", type=btn_type):
                    st.success(f"已执行：{a['label']}（模拟）")


# ============== 路由 ==============
PAGES = {
    "💬 和小账聊聊": page_chat,
    "📊 今日复盘": page_today,
    "⚠️ 库存风险": page_risks,
    "🔄 补货建议": page_restock,
    "📦 商品分析": page_goods,
    "📅 本月报告": page_monthly,
    "🔥 爆款雷达": page_trends,
    "📒 账本三表": page_financials,
    "📷 快速上传识别": page_upload,
}

PAGES[page]()


# ============== Footer ==============
st.markdown("---")
st.caption("小账柜 · AI 店长助手 demo · 数据模拟 · "
           "需接入真实 OCR 时替换 mock_ocr.py · "
           "需接入 LLM 时在 secrets 设置 OPENAI_API_KEY")
