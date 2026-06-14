from __future__ import annotations

from html import escape
from pathlib import Path


ROOT = Path(__file__).resolve().parent
SVG_PATH = ROOT / "全球AI Token智能调度平台系统结构图_参考样式.svg"

W = 2048
H = 1060

BLUE = "#0e82e8"
DASH = "#1688ff"
CYAN = "#24b5d8"
TEXT = "#222222"
ICON = "#2f86ff"


def rect(x, y, w, h, fill="none", stroke="none", sw=1, rx=0, cls="", dash=False):
    attrs = [
        f'x="{x}"',
        f'y="{y}"',
        f'width="{w}"',
        f'height="{h}"',
        f'fill="{fill}"',
        f'stroke="{stroke}"',
        f'stroke-width="{sw}"',
    ]
    if rx:
        attrs.append(f'rx="{rx}"')
        attrs.append(f'ry="{rx}"')
    if cls:
        attrs.append(f'class="{cls}"')
    if dash:
        attrs.append('stroke-dasharray="8 6"')
    return f"<rect {' '.join(attrs)} />"


def text_block(x, y, lines, size=24, fill=TEXT, weight=400, anchor="middle", line_gap=1.2):
    if isinstance(lines, str):
        lines = [lines]
    spans = []
    for i, line in enumerate(lines):
        if i == 0:
            spans.append(f'<tspan x="{x}" y="{y}">{escape(line)}</tspan>')
        else:
            spans.append(f'<tspan x="{x}" dy="{line_gap}em">{escape(line)}</tspan>')
    return (
        f'<text text-anchor="{anchor}" font-size="{size}" fill="{fill}" '
        f'font-weight="{weight}">{"".join(spans)}</text>'
    )


def layer(label, y, h, label_y=None, label_h=None):
    if label_y is None:
        label_y = y + 10
    if label_h is None:
        label_h = h - 20
    parts = [
        rect(43, y, 171, h, stroke=DASH, sw=2, dash=True),
        rect(226, y, 1778, h, stroke=DASH, sw=2, dash=True),
        rect(53, label_y, 151, label_h, fill=BLUE),
        text_block(128, label_y + label_h / 2 + 9, label, size=26, fill="#ffffff", weight=700),
    ]
    return "\n".join(parts)


def app_card(x, y, w, h, label):
    return "\n".join(
        [
            rect(x, y, w, h, fill=CYAN, rx=6, cls="shadow-card"),
            text_block(x + w / 2, y + h / 2 + 9, label, size=24, fill="#ffffff", weight=700),
        ]
    )


def service_card(x, y, w, h, title, subtitle):
    return "\n".join(
        [
            rect(x, y, w, h, fill=CYAN, rx=6, cls="shadow-card"),
            text_block(x + w / 2, y + 31, title, size=24, fill="#ffffff", weight=700),
            text_block(x + w / 2, y + 59, subtitle, size=23, fill="#ffffff", weight=700),
        ]
    )


def module_card(x, y, w, h, title, items):
    parts = [rect(x, y, w, h, fill=CYAN, rx=6, cls="shadow-card")]
    parts.append(text_block(x + w / 2, y + 48, title, size=23, fill="#ffffff", weight=700))

    item_x = x + 21
    item_w = w - 42
    item_h = 51
    gap = 14
    start_y = y + 72
    for idx, item in enumerate(items):
        iy = start_y + idx * (item_h + gap)
        parts.append(rect(item_x, iy, item_w, item_h, fill="#ffffff", stroke="#e5e5e5", sw=2, rx=7))
        lines = item if isinstance(item, list) else [item]
        text_y = iy + 31 if len(lines) == 1 else iy + 23
        parts.append(text_block(item_x + item_w / 2, text_y, lines, size=23, fill=TEXT, weight=500))
    return "\n".join(parts)


def cloud_icon(cx, cy):
    return f"""
<g fill="none" stroke="{ICON}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round">
  <path d="M{cx-45},{cy+10} C{cx-56},{cy-15} {cx-28},{cy-40} {cx-5},{cy-25}" />
  <path d="M{cx-8},{cy-27} C{cx+2},{cy-52} {cx+43},{cy-46} {cx+49},{cy-16}" />
  <path d="M{cx+48},{cy-16} C{cx+77},{cy-14} {cx+80},{cy+25} {cx+50},{cy+28}" />
  <path d="M{cx-44},{cy+10} C{cx-58},{cy+27} {cx-36},{cy+35} {cx-20},{cy+28}" />
  <circle cx="{cx}" cy="{cy}" r="30" />
</g>"""


def server_icon(cx, cy):
    return f"""
<g fill="none" stroke="{ICON}" stroke-width="5" stroke-linejoin="round">
  <rect x="{cx-35}" y="{cy-35}" width="70" height="26" rx="4" />
  <rect x="{cx-35}" y="{cy+6}" width="70" height="26" rx="4" />
  <line x1="{cx}" y1="{cy-9}" x2="{cx}" y2="{cy+6}" />
  <line x1="{cx}" y1="{cy-52}" x2="{cx}" y2="{cy-35}" />
  <line x1="{cx}" y1="{cy+32}" x2="{cx}" y2="{cy+50}" />
  <circle cx="{cx}" cy="{cy-55}" r="5" fill="{ICON}" />
  <circle cx="{cx}" cy="{cy+53}" r="5" fill="{ICON}" />
</g>"""


def monitor_icon(cx, cy):
    return f"""
<g fill="none" stroke="{ICON}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round">
  <rect x="{cx-36}" y="{cy-35}" width="72" height="52" rx="8" />
  <path d="M{cx-18},{cy-2} L{cx-4},{cy-16} L{cx+8},{cy-4} L{cx+22},{cy-22}" />
  <line x1="{cx-12}" y1="{cy+17}" x2="{cx-20}" y2="{cy+35}" />
  <line x1="{cx+12}" y1="{cy+17}" x2="{cx+20}" y2="{cy+35}" />
  <line x1="{cx-26}" y1="{cy+35}" x2="{cx+26}" y2="{cy+35}" />
</g>"""


def shield_icon(cx, cy):
    return f"""
<g fill="none" stroke="{ICON}" stroke-width="5" stroke-linejoin="round">
  <path d="M{cx},{cy-48} L{cx+42},{cy-30} C{cx+38},{cy+18} {cx+20},{cy+42} {cx},{cy+55} C{cx-20},{cy+42} {cx-38},{cy+18} {cx-42},{cy-30} Z" />
  <path d="M{cx-18},{cy+1} L{cx-4},{cy+15} L{cx+22},{cy-16}" stroke-linecap="round" />
</g>"""


def link_icon(cx, cy):
    return f"""
<g fill="none" stroke="{ICON}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round">
  <path d="M{cx-45},{cy-5} C{cx-70},{cy-30} {cx-35},{cy-65} {cx-10},{cy-40} L{cx+2},{cy-28}" />
  <path d="M{cx+45},{cy+5} C{cx+70},{cy+30} {cx+35},{cy+65} {cx+10},{cy+40} L{cx-2},{cy+28}" />
  <path d="M{cx-12},{cy+18} L{cx+18},{cy-12}" />
  <circle cx="{cx-64}" cy="{cy-24}" r="7" />
  <circle cx="{cx+64}" cy="{cy+24}" r="7" />
</g>"""


def support_item(icon_svg, x, y, label):
    return "\n".join(
        [
            icon_svg,
            text_block(x + 86, y + 9, label, size=22, fill=TEXT, weight=500, anchor="start"),
        ]
    )


def build_svg():
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        """
<defs>
  <filter id="shadow" x="-20%" y="-20%" width="140%" height="140%">
    <feDropShadow dx="0" dy="3" stdDeviation="2.2" flood-color="#5b6f80" flood-opacity="0.24"/>
  </filter>
</defs>
<style>
  text { font-family: "Microsoft YaHei", "PingFang SC", "Noto Sans CJK SC", Arial, sans-serif; dominant-baseline: auto; }
  .shadow-card { filter: url(#shadow); }
</style>
""",
        rect(0, 0, W, H, fill="#ffffff"),
    ]

    # Layers
    parts.append(layer("应用层", 44, 96))
    parts.append(layer("网络层", 154, 68, 164, 50))
    parts.append(layer("服务层", 236, 96))
    parts.append(layer("业务层", 346, 514))
    parts.append(layer("支撑层", 876, 140))

    # Application layer
    apps = [
        "企业控制台",
        "开发者门户",
        "运营管理后台",
        "合规审核后台",
        "财务结算后台",
        "开放API",
        "新加坡门户",
        "第三方系统",
    ]
    app_w = 207
    app_gap = 13
    app_x = 238
    for idx, label in enumerate(apps):
        parts.append(app_card(app_x + idx * (app_w + app_gap), 56, app_w, 72, label))

    # Network layer
    network_text = "DNS解析、CDN分发、WAF/DDoS、负载均衡、API动态限流网关、服务熔断限流、跨境加密专线、专线状态检测"
    parts.append(text_block(1115, 194, network_text, size=24, fill="#333333", weight=500))

    # Service layer
    parts.append(service_card(505, 248, 430, 72, "服务集群", "网关集群|业务服务集群|AI适配集群|消息集群"))
    parts.append(service_card(1082, 248, 650, 72, "基础服务", "租户服务|文件服务|定时服务|认证服务|存证服务|配置服务"))

    # Business layer
    modules = [
        ("客户接入模块", ["企业注册", "API Key", "权限角色", "额度管理", "调用日志", "......"]),
        ("模型资源模块", ["模型上架", "版本管理", "端点健康", "算力池管理", "模型标签", "......"]),
        ("Token调度模块", ["场景识别", "路由策略", ["成本/时延", "权重"], "专线校验", "失败降级", "......"]),
        ("合规审核模块", ["数据分级", "出境终审", "入境校验", "结果脱敏", "审核工单", "......"]),
        ("风控AML模块", ["KYC审核", "黑白名单", "交易监测", "风险事件", "人工处置", "......"]),
        ("计量账单模块", ["Token估算", "用量明细", "价格策略", "账单生成", "对账导出", "......"]),
        ("跨境结算模块", ["FT账户", "新加坡账户", "购汇结汇", "清算批次", "银行流水", "......"]),
        ("审计运维模块", ["链路追踪", "链上存证", "监控告警", "SLA报表", "操作审计", "......"]),
    ]
    card_w = 202
    gap = 13
    start_x = 242
    for idx, (title, items) in enumerate(modules):
        parts.append(module_card(start_x + idx * (card_w + gap), 362, card_w, 474, title, items))

    # Support layer
    parts.append(support_item(cloud_icon(350, 946), 410, 945, "公有云、私有云、混合云、K8s集群"))
    parts.append(support_item(server_icon(720, 946), 790, 945, "SQL Server、Redis、MQ、对象存储"))
    parts.append(support_item(monitor_icon(1120, 946), 1190, 945, "自动化运维监控、日志追踪"))
    parts.append(support_item(shield_icon(1490, 946), 1560, 945, "KMS/Vault、数据加密、MFA"))
    parts.append(support_item(link_icon(1810, 946), 1872, 945, "东数西算、FT账户、新加坡节点"))

    parts.append("</svg>")
    return "\n".join(parts)


if __name__ == "__main__":
    SVG_PATH.write_text(build_svg(), encoding="utf-8")
    print(SVG_PATH)
