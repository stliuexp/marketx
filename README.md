# marketx — 小红书市场情报与竞品分析助手（CLI）

输入关键词，生成数字可信、可溯源的小红书市场情报报告，服务于产品设计与定价决策。

## 安装
```powershell
pip install -e .
npm install -g bb-browser   # 并在 Chrome 登录小红书
```

## 使用
```powershell
marketx "早C晚A" --limit 30
marketx runs
marketx show <run_id>
marketx "早C晚A" --rebuild <run_id>   # 用历史数据重算，省 LLM
```

## 配置
`~/.marketx/config.yaml`（LLM 端点、限速、类目表）。API key 读环境变量 `MARKETX_LLM_KEY`。

## 架构
采集(bb-browser) → 归一 → 抽取(规则+LLM) → 聚合(纯函数) → 报告(图表+叙事)。
所有数字由确定性代码计算，LLM 只写文字。详见 docs/superpowers/specs/2026-07-04-小红书市场情报助手-design.md
