# 小账柜 · Streamlit 版

AI 原生的小微店店长助手 Demo —— 聊天为主、零录入、主动提醒、给行动建议。
场景：精品咖啡店「麦穗咖啡 · 国贸店」。

## 功能一览

| 页面 | 说明 |
|---|---|
| 💬 和小账聊聊 | 聊天界面，支持自然语言提问。规则匹配 + 可选 LLM |
| 📊 今日复盘 | 今天营收、订单、毛利 + 推荐特调 |
| ⚠️ 库存风险 | 13 条风险（急/临期/压货/缺货）+ 一键行动建议 |
| 🔄 补货建议 | AI 算出来的下次订货清单 |
| 📦 商品分析 | 20 个 SKU 的库存、品类分布 |
| 📅 本月报告 | 本月营收预测 + 资金压力分析 |
| 🔥 爆款雷达 | 小红书 7 个咖啡/烘焙爆款 + 是否能负担 |
| 📒 账本三表 | 家底表、赚钱表、现金流向表（全中文翻译） |
| 📷 快速上传识别 | 模拟 OCR：小票/货架/订货单/微信对话 |

## 文件结构

```
xiaozhanggui_streamlit/
├── app.py                # 主应用 · 侧边栏路由 + 9 个页面
├── data.py               # 全部 mock 数据（20 个 SKU、财务、爆款）
├── ai_agent.py           # AI 对话引擎（规则模式 + 可选 LLM）
├── mock_ocr.py           # 模拟 OCR 识别逻辑
├── requirements.txt      # 依赖
├── .streamlit/
│   └── secrets.toml.example   # API Key 模板
└── README.md
```

## 快速运行

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 启动
streamlit run app.py
```

默认会打开 [http://localhost:8501](http://localhost:8501)。不配 API Key 也能完整体验所有页面——聊天会走规则匹配。

## 启用真实 LLM 对话（可选）

复制 secrets 模板，填入你的 Key：

```bash
cp .streamlit/secrets.toml.example .streamlit/secrets.toml
# 然后编辑 .streamlit/secrets.toml，填入 OPENAI_API_KEY
```

或者用环境变量：

```bash
export OPENAI_API_KEY="sk-你的-Key"
streamlit run app.py
```

启用后，去左侧「⚙️ AI 设置」勾上「启用真实 LLM 对话」即可。

### 支持的 LLM 服务

`ai_agent.py` 用的是 OpenAI 兼容协议，下面这些都能直接接：

| 服务 | base_url | 推荐模型 |
|---|---|---|
| OpenAI | （默认） | `gpt-4o-mini` |
| DeepSeek | `https://api.deepseek.com/v1` | `deepseek-chat` |
| Moonshot | `https://api.moonshot.cn/v1` | `moonshot-v1-8k` |
| 通义千问 | `https://dashscope.aliyuncs.com/compatible-mode/v1` | `qwen-plus` |
| 智谱 GLM | `https://open.bigmodel.cn/api/paas/v4/` | `glm-4-flash` |

详细配置见 `.streamlit/secrets.toml.example`。

## 接真实 OCR

`mock_ocr.py` 是关键词匹配的假识别。如需接真实 OCR，把 `recognize()` 函数里的逻辑换成：

```python
# 阿里云 OCR 示例
from alibabacloud_ocr_api20210707.client import Client
# 或：PaddleOCR / 火山引擎 / 百度 OCR / 腾讯 OCR
```

输出字段保持兼容（`type`/`items`/`ai_summary`/`actions`），UI 不用改。

## 把 AI 对话能力深度集成

当前规则模式预设了 15+ 个常见问题。要扩展：

1. **加新意图**：在 `ai_agent.py` 的 `RESPONSES` 字典里加一对「关键词 → 函数」
2. **接入工具调用（Function Calling）**：让 LLM 可以读 `data.py` 的实时数据
3. **加 RAG 检索**：把店主的历史经营数据切片向量化

## 演示要点

- 数据完全模拟，可改 `data.py` 替换成你自己的
- 三张财务报表的数字内部对得上：净资产 ¥41,420 = 资产 ¥71,420 − 负债 ¥30,000；现金净流入 ¥8,060 = 期末 ¥18,400 − 期初 ¥10,340
- 主打区别：传统财务报表叫 资产负债表 / 利润表 / 现金流量表；这里翻译成 **家底表 / 赚钱表 / 现金流向表**，每张表上面都有一句话告诉店主"这张表说明什么"
