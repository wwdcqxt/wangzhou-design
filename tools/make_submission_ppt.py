"""生成期末提交用的两份简要 PPT：基础版（仅主 App）与增强版（主 App + 数据看板）。
用法：python make_submission_ppt.py
输出：交付物/.../03_演示PPT/演示PPT_基础版.pptx 与 演示PPT_增强版.pptx
"""
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

ROOT = Path(r"D:\mobile app")
SHOTS = ROOT / "docs" / "screenshots"
OUT_BASE = ROOT / "交付物" / "基础版_Android移动终端应用开发技术" / "03_演示PPT" / "演示PPT_基础版.pptx"
OUT_ENH = ROOT / "交付物" / "增强版_移动互联网应用开发实战" / "03_演示PPT" / "演示PPT_增强版.pptx"

W, H = Inches(13.333), Inches(7.5)
INDIGO = RGBColor(0x4F, 0x46, 0xE5)
INDIGO_DARK = RGBColor(0x31, 0x2E, 0x81)
TEAL = RGBColor(0x14, 0xB8, 0xA6)
DARK = RGBColor(0x1F, 0x29, 0x37)
GRAY = RGBColor(0x6B, 0x72, 0x80)
LIGHT = RGBColor(0xEE, 0xF2, 0xFF)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
FONT = "Microsoft YaHei"


def add_text(slide, text, left, top, width, height, size, bold=False,
             color=DARK, align=PP_ALIGN.LEFT, anchor=None):
    box = slide.shapes.add_textbox(left, top, width, height)
    frame = box.text_frame
    frame.word_wrap = True
    if anchor is not None:
        frame.vertical_anchor = anchor
    p = frame.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = FONT
    return box


def add_bullets(slide, items, left, top, width, height, size=17, gap=10):
    box = slide.shapes.add_textbox(left, top, width, height)
    frame = box.text_frame
    frame.word_wrap = True
    first = True
    for item in items:
        p = frame.paragraphs[0] if first else frame.add_paragraph()
        first = False
        p.space_after = Pt(gap)
        p.line_spacing = 1.12
        if isinstance(item, tuple):
            text, level = item
        else:
            text, level = item, 0
        run = p.add_run()
        run.text = ("▪  " if level == 0 else "      –  ") + text
        run.font.size = Pt(size if level == 0 else size - 2)
        run.font.color.rgb = DARK if level == 0 else GRAY
        run.font.name = FONT
    return box


def base_slide(prs, title, subtitle=None):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_text(slide, title, Inches(0.65), Inches(0.42), Inches(12.1), Inches(0.8), 28, True, DARK)
    bar = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.65), Inches(1.22),
                                 Inches(1.1), Inches(0.09))
    bar.fill.solid()
    bar.fill.fore_color.rgb = TEAL
    bar.line.fill.background()
    if subtitle:
        add_text(slide, subtitle, Inches(0.65), Inches(1.36), Inches(12.0), Inches(0.4), 13, False, GRAY)
    add_text(slide, "单词记忆 WordMemory · 202405100117 王洲", Inches(0.65), Inches(6.98),
             Inches(9.0), Inches(0.35), 10, False, GRAY)
    return slide


def page_no(slide, number):
    add_text(slide, str(number), Inches(12.35), Inches(6.98), Inches(0.55), Inches(0.35),
             10, False, GRAY, align=PP_ALIGN.RIGHT)


def add_table(slide, data, left, top, width, height, col_widths=None, size=12):
    rows, cols = len(data), len(data[0])
    shape = slide.shapes.add_table(rows, cols, left, top, width, height)
    table = shape.table
    if col_widths:
        for i, w in enumerate(col_widths):
            table.columns[i].width = w
    for r, row in enumerate(data):
        for c, value in enumerate(row):
            cell = table.cell(r, c)
            cell.text = ""
            p = cell.text_frame.paragraphs[0]
            run = p.add_run()
            run.text = str(value)
            run.font.size = Pt(size)
            run.font.name = FONT
            run.font.bold = r == 0
            run.font.color.rgb = INDIGO_DARK if r == 0 else DARK
            cell.fill.solid()
            cell.fill.fore_color.rgb = LIGHT if r == 0 else WHITE
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    return table


def add_screenshot(slide, path, left, top, max_w, max_h):
    with Image.open(path) as im:
        w, h = im.size
    ratio = w / h
    width, height = max_w, max_w / ratio
    if height > max_h:
        height, width = max_h, max_h * ratio
    slide.shapes.add_picture(str(path), left, top, width, height)
    # 细边框
    frame = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
    frame.fill.background()
    frame.line.color.rgb = RGBColor(0xD1, 0xD5, 0xDB)
    frame.line.width = Pt(0.75)
    return left + width, top + height


def add_box(slide, lines, left, top, width, height, fill_color):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    shape.line.fill.background()
    frame = shape.text_frame
    frame.word_wrap = True
    frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    for index, line in enumerate(lines):
        p = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        p.alignment = PP_ALIGN.CENTER
        run = p.add_run()
        run.text = line
        run.font.size = Pt(13)
        run.font.bold = True
        run.font.color.rgb = WHITE
        run.font.name = FONT
    return shape


def add_arrow(slide, left, top):
    arrow = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, left, top, Inches(0.6), Inches(0.32))
    arrow.fill.solid()
    arrow.fill.fore_color.rgb = GRAY
    arrow.line.fill.background()


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def build_base():
    prs = Presentation()
    prs.slide_width, prs.slide_height = W, H

    # 1 封面
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, W, H)
    bg.fill.solid()
    bg.fill.fore_color.rgb = INDIGO_DARK
    bg.line.fill.background()
    add_text(slide, "单词记忆 WordMemory", Inches(0.9), Inches(2.0), Inches(11.5), Inches(1.0), 44, True, WHITE)
    add_text(slide, "B4 单词记忆 · 基础版（2 学分）", Inches(0.9), Inches(3.05), Inches(11.5), Inches(0.6), 22, False, RGBColor(0xC7, 0xD2, 0xFE))
    add_text(slide, "Kotlin + Android 原生：Room / WorkManager / Navigation / DataStore / TextToSpeech", Inches(0.9), Inches(3.9), Inches(11.8), Inches(0.5), 14, False, WHITE)
    add_text(slide, "复习队列 · 词库导入 · 错题回顾 · 拼写练习 · 单词发音", Inches(0.9), Inches(4.5), Inches(11.8), Inches(0.5), 17, True, TEAL)
    add_text(slide, "学号 202405100117    姓名 王洲    2026-12", Inches(0.9), Inches(5.7), Inches(11.5), Inches(0.5), 16, False, RGBColor(0xC7, 0xD2, 0xFE))
    notes(slide, "开场：介绍课程、选题 B4 与主 App 名称。")

    # 2 功能总览
    slide = base_slide(prs, "功能总览：10 个界面 + 完整学习闭环", "必做：复习队列、词库导入；自选：错题回顾；增强：拼写练习、TTS 发音、在线释义")
    add_table(slide, [
        ["模块", "功能"],
        ["今日（首页）", "今日复习队列、今日进度/连续打卡/已掌握、开始复习、测试、拼写练习入口"],
        ["复习", "卡片揭晓、四档评分（忘记/模糊/记得/简单）、听发音、下次复习时间预览"],
        ["拼写练习", "看中文写英文，首字母提示，错误反馈正确答案，自动进错题本"],
        ["测试模式", "四选一中文释义测验，答题高亮与反馈"],
        ["词库", "词库列表 → 单词列表（搜索）→ 单词详情（记忆状态/历史/在线释义/听发音）"],
        ["导入 / 错题", "CSV/TXT/JSON 预览导入；错题本、标记掌握、选择题/拼写题再练"],
        ["我的", "每日目标、提醒开关与时间、通知权限状态、学习概览"],
    ], Inches(0.65), Inches(1.95), Inches(12.0), Inches(4.5), col_widths=[Inches(2.2), Inches(9.8)], size=13)
    page_no(slide, 2)
    notes(slide, "强调 10 个界面与列表→详情链路。")

    # 3 首页与今日队列
    slide = base_slide(prs, "今日复习队列", "按 dueAt 排序，列表只显示单词与记忆强度，不提前暴露释义")
    add_screenshot(slide, SHOTS / "home_v1.1.png", Inches(8.65), Inches(1.5), Inches(3.9), Inches(5.3))
    add_bullets(slide, [
        "顶部三指标：今日已复习 / 连续打卡 / 已掌握，来自 Room 的 Flow",
        "联表一次取出单词 + 卡片状态，避免 N+1 查询",
        "每条显示状态（新词/学习中/复习中/重学中）与记忆强度进度条",
        "空态可一键加载内置 CET-4 词库（214 词）",
        "首页入口：开始复习 / 测试一下 / 拼写练习",
    ], Inches(0.65), Inches(2.0), Inches(7.6), Inches(4.3), size=17)
    page_no(slide, 3)
    notes(slide, "演示时先指首页指标，再说明列表字段。")

    # 4 艾宾浩斯算法
    slide = base_slide(prs, "核心算法：艾宾浩斯调度（SM-2 变体）", "EF' = EF + (0.1 - (5-q)(0.08 + (5-q)0.02))，限制在 [1.3, 3.0]")
    add_bullets(slide, [
        "四档反馈映射质量分：忘记=1、模糊=3、记得=4、简单=5",
        "成功：前两次固定 1 天、3 天，之后 interval × EF（最长 365 天）",
        "没记住：回到 10 / 30 分钟短期学习步，repetitions 归零、lapses+1",
        "记忆强度 = 间隔饱和项×0.72 + EF 项×0.16 + 连续答对×0.12",
        "纯 Kotlin 实现，8 个 JVM 单元测试覆盖各分支",
    ], Inches(0.65), Inches(1.95), Inches(6.4), Inches(3.6), size=16)
    data = CategoryChartData()
    data.categories = [f"{i}天" for i in range(1, 15)]
    ease_part = (2.5 - 1.3) / 1.7
    import math
    strengths = [round((1 - math.exp(-i / 18.0)) * 0.72 + ease_part * 0.16 + 0.5 * 0.12, 3) * 100 for i in range(1, 15)]
    data.add_series("记忆强度 %", strengths)
    chart = slide.shapes.add_chart(XL_CHART_TYPE.LINE_MARKERS, Inches(7.1), Inches(1.95), Inches(5.6), Inches(3.9), data).chart
    chart.has_title = False
    chart.has_legend = True
    chart.legend.position = XL_LEGEND_POSITION.BOTTOM
    chart.legend.include_in_layout = False
    chart.font.size = Pt(10)
    chart.font.name = FONT
    add_text(slide, "记忆强度随间隔增长（EF=2.5，repetitions=3）", Inches(7.1), Inches(5.9), Inches(5.6), Inches(0.4), 11, False, GRAY, align=PP_ALIGN.CENTER)
    page_no(slide, 4)
    notes(slide, "现场手算：interval=10, EF=2.5 选记得 → 25 天后。")

    # 5 复习 + TTS
    slide = base_slide(prs, "复习会话与单词发音", "卡片揭晓 → 听发音 → 四档评分；评分在一个事务里提交")
    add_screenshot(slide, SHOTS / "review_tts_v1.1.png", Inches(8.65), Inches(1.5), Inches(3.9), Inches(5.3))
    add_bullets(slide, [
        "进入页面先对今日队列拍快照，评分后列表不抖动",
        "评分按钮显示下次间隔预览（10分 / 1天）",
        "听发音：系统 TextToSpeech 离线朗读，Fragment 销毁时释放",
        "TTS 初始化失败/缺少语言包 → 提示「当前设备暂不支持发音」，不崩溃",
        "评分 = 更新卡片 + 写日志（质量<3 再记错题）",
    ], Inches(0.65), Inches(2.0), Inches(7.6), Inches(4.3), size=16)
    page_no(slide, 5)
    notes(slide, "演示复习一张卡并点击听发音。")

    # 6 拼写练习
    slide = base_slide(prs, "新功能：拼写练习（看中文写英文）", "错题再练可选「选择题再练 / 拼写题再练」")
    add_screenshot(slide, SHOTS / "spelling_v1.1.png", Inches(7.55), Inches(1.55), Inches(2.7), Inches(5.2))
    add_screenshot(slide, SHOTS / "spelling_wrong_v1.1.png", Inches(10.35), Inches(1.55), Inches(2.7), Inches(5.2))
    add_bullets(slide, [
        "10 题一轮，从词库随机抽词或只抽错题本",
        "输入框 + 检查；忽略大小写/首尾空格，空格压缩",
        "提示首字母：显示「d____」占位",
        "拼错显示正确答案并自动写入错题本",
        "结果对话框显示正确率，可再练一次",
        "纯 Kotlin SpellingChecker + 6 个单元测试",
    ], Inches(0.65), Inches(1.95), Inches(6.6), Inches(4.4), size=16)
    page_no(slide, 6)
    notes(slide, "演示拼写：先提示，输入错误答案，查看正确答案。")

    # 7 词库导入
    slide = base_slide(prs, "词库导入（CSV / TXT / JSON）", "先解析预览，再事务写入")
    add_bullets(slide, [
        "SAF 系统文件选择器读取文件，按扩展名识别格式",
        "CSV：支持表头列名映射、双引号转义；无表头按列数推断（≥3 列含音标）",
        "TXT：制表符或连续空格分隔；JSON：对象数组或 {words:[...]}",
        "解析器记录带行号错误，忽略大小写去重并统计 skipped",
        "确认后在一个事务里写入词库 + 单词 + 复习卡片",
        "唯一索引 (headword, bookId) 防止重复；内置 214 词 JSON 首次启动导入",
    ], Inches(0.65), Inches(1.95), Inches(12.0), Inches(4.3), size=17)
    page_no(slide, 7)
    notes(slide, "可提前在手机放一个 demo.txt 演示导入。")

    # 8 测试与错题
    slide = base_slide(prs, "测试模式与错题回顾", "答错自动沉淀，形成「错题 → 再练 → 掌握」闭环")
    add_bullets(slide, [
        "选择题：随机 60 词抽 10 题，四选一释义，选项来自其它单词",
        "答错高亮正确答案并写入 wrong_records（错误次数累加）",
        "错题本：展示错误次数，可标记掌握；支持选择题/拼写题再练",
        "复习时选忘记/模糊同样进入错题本，两条入口共用一张表",
    ], Inches(0.65), Inches(1.95), Inches(12.0), Inches(2.6), size=17)
    add_screenshot(slide, SHOTS / "wrong_practice_v1.1.png", Inches(8.0), Inches(3.6), Inches(2.4), Inches(3.0))
    add_bullets(slide, [
        "错题再练弹窗提供两种模式（见右图）",
        "截图：错题本中有 delay（拼写答错写入）",
    ], Inches(0.65), Inches(4.7), Inches(6.8), Inches(1.8), size=15)
    page_no(slide, 8)
    notes(slide, "对应自选功能错题回顾。")

    # 9 权限降级与提醒
    slide = base_slide(prs, "权限申请、降级与每日提醒", "被拒绝也要能正常用")
    add_table(slide, [
        ["场景", "处理方式"],
        ["Android 13+ 通知权限被拒", "首页显示应用内横幅、设置页状态文案；Worker 跳过通知；功能不崩"],
        ["系统通知被关闭", "areNotificationsEnabled() 为 false 时同样降级"],
        ["TTS 不可用/缺语言包", "Toast 提示「当前设备暂不支持发音」"],
        ["断网 / 词典 API 失败", "提示网络不可用，本地功能照常"],
        ["文件读取失败", "Toast 提示原因，导入页保留原状态"],
    ], Inches(0.65), Inches(1.95), Inches(12.0), Inches(3.3), col_widths=[Inches(3.6), Inches(8.4)], size=14)
    add_bullets(slide, [
        "WorkManager 每日周期任务（初始延迟到下一个提醒时刻，改时间用 UPDATE 立即生效）",
        "到期为 0 直接结束；通知不可用静默返回",
    ], Inches(0.65), Inches(5.45), Inches(12.0), Inches(1.2), size=15)
    page_no(slide, 9)
    notes(slide, "现场可演示关闭通知权限后的状态。")

    # 10 工程与总结
    slide = base_slide(prs, "工程实践与总结", "3 个月、35+ 次提交、27 个单元测试")
    add_table(slide, [
        ["指标", "内容"],
        ["架构", "单 Activity + Navigation + MVVM（UiState + StateFlow）；:app + :core 两模块"],
        ["数据", "Room 5 张表 + DataStore；事务写入；外键级联；唯一索引"],
        ["联网功能", "仅「在线补充释义」调用 free dictionary API，其余全部离线"],
        ["测试", "27 个 JVM 单元测试全过；API 36 模拟器逐项冒烟测试"],
        ["迭代", "v1.0.0 → v1.1.0：新增拼写练习、TTS；修复 6 个运行期问题"],
        ["版本", "Git 每次提交语义化说明（feat/fix/test/docs），CHANGELOG 记录"],
    ], Inches(0.65), Inches(1.95), Inches(12.0), Inches(4.0), col_widths=[Inches(2.2), Inches(9.8)], size=13)
    add_text(slide, "https://github.com/wwdcqxt/wangzhou-design", Inches(0.65), Inches(6.1), Inches(12.0), Inches(0.4), 14, False, INDIGO)
    page_no(slide, 10)
    notes(slide, "结尾：仓库地址、测试通过、演示致谢。")

    OUT_BASE.parent.mkdir(parents=True, exist_ok=True)
    prs.save(OUT_BASE)
    print("saved", OUT_BASE)


def build_enhanced():
    prs = Presentation()
    prs.slide_width, prs.slide_height = W, H

    # 1 封面
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, W, H)
    bg.fill.solid()
    bg.fill.fore_color.rgb = RGBColor(0x0F, 0x76, 0x6E)
    bg.line.fill.background()
    add_text(slide, "单词记忆 WordMemory + 单词看板", Inches(0.9), Inches(1.95), Inches(11.6), Inches(1.0), 40, True, WHITE)
    add_text(slide, "B4 单词记忆 + P2 数据看板 · 增强版（1 学分）", Inches(0.9), Inches(3.0), Inches(11.5), Inches(0.6), 22, False, RGBColor(0xCC, 0xFB, 0xF1))
    add_text(slide, "两个独立 APK · ContentProvider 数据打通 · Canvas 自绘图表 · CSV/JSON 导出", Inches(0.9), Inches(3.85), Inches(11.8), Inches(0.5), 15, False, WHITE)
    add_text(slide, "学号 202405100117    姓名 王洲    2026-12", Inches(0.9), Inches(5.7), Inches(11.5), Inches(0.5), 16, False, RGBColor(0xCC, 0xFB, 0xF1))
    notes(slide, "开场：增强版 = 基础版主 App + 独立数据看板。")

    # 2 两个应用关系
    slide = base_slide(prs, "增强版 = 主 App + 伴生模块（两个独立 APK）", "同一仓库、三个模块；课程重点：伴生模块与产品化交付")
    add_box(slide, ["主 App 单词记忆", "B4 · 2 学分"], Inches(0.8), Inches(2.25), Inches(3.4), Inches(1.3), INDIGO)
    add_text(slide, "+", Inches(4.35), Inches(2.5), Inches(0.6), Inches(0.8), 36, True, GRAY, align=PP_ALIGN.CENTER)
    add_box(slide, ["伴生模块 单词看板", "P2 · 1 学分"], Inches(5.0), Inches(2.25), Inches(3.4), Inches(1.3), TEAL)
    add_text(slide, "=", Inches(8.55), Inches(2.5), Inches(0.6), Inches(0.8), 36, True, GRAY, align=PP_ALIGN.CENTER)
    add_box(slide, ["增强版", "主 App + 看板"], Inches(9.2), Inches(2.25), Inches(3.3), Inches(1.3), INDIGO_DARK)
    add_bullets(slide, [
        ":app 与 :dashboard 是两个可独立安装、独立启动的 APK",
        ":core 是共享层：Room 实体/DAO、算法、解析、统计仓库与 Provider 契约",
        "看板不直接读主 App 数据库，而是通过 ContentProvider 读取统计视图",
        "主 App 不安装看板也能完整使用；看板未检测到主 App 时给出权限错误态",
        "两处联网：主 App 在线补充释义 + 看板在线查词（v1.2.0，免费词典 API）",
    ], Inches(0.65), Inches(4.15), Inches(12.0), Inches(2.4), size=16)
    page_no(slide, 2)
    notes(slide, "先讲清两个应用的边界与共享层。")

    # 3 主 App 功能总览
    slide = base_slide(prs, "主 App 功能总览", "复习队列、词库导入、错题回顾（个性化分配）完整实现")
    add_screenshot(slide, SHOTS / "home_v1.1.png", Inches(8.65), Inches(1.5), Inches(3.9), Inches(5.3))
    add_bullets(slide, [
        "今日复习队列 + 艾宾浩斯调度算法（SM-2 变体）",
        "四档评分与下次复习时间预览",
        "词库导入：CSV / TXT / JSON，SAF 选择、预览、事务写入",
        "选择题测试 + 拼写练习（v1.1.0）+ 错题本（支持两种再练模式）",
        "单词详情：在线补充释义、TTS 发音、记忆状态与历史",
        "每日提醒：WorkManager + 通知权限降级",
    ], Inches(0.65), Inches(1.95), Inches(7.6), Inches(4.5), size=16)
    page_no(slide, 3)
    notes(slide, "主 App 细节在基础版报告和基础版 PPT 中展开。")

    # 4 复习与算法
    slide = base_slide(prs, "核心算法与复习会话", "复习队列是课程个性化必做功能")
    add_bullets(slide, [
        "EF' = EF + (0.1 - (5-q)(0.08 + (5-q)0.02))，EF ∈ [1.3, 3.0]",
        "成功：1 天 → 3 天 → interval × EF；没记住：10/30 分钟重学",
        "进入会话对队列拍快照；评分事务更新卡片 + 日志 + 错题",
        "听发音：系统 TTS，离线、不可用时降级提示",
        "8 个单元测试覆盖算法各分支",
    ], Inches(0.65), Inches(1.95), Inches(7.4), Inches(4.2), size=16)
    add_screenshot(slide, SHOTS / "review_tts_v1.1.png", Inches(8.65), Inches(1.5), Inches(3.9), Inches(5.3))
    page_no(slide, 4)
    notes(slide, "演示一张卡片，手算 10×2.5=25 天。")

    # 5 拼写 + 错题
    slide = base_slide(prs, "拼写练习与错题闭环（v1.1.0 新增）", "看中文写英文，拼错自动沉淀")
    add_screenshot(slide, SHOTS / "spelling_wrong_v1.1.png", Inches(8.85), Inches(1.55), Inches(3.5), Inches(5.2))
    add_bullets(slide, [
        "10 题一轮，支持全库随机或只抽错题本",
        "首字母提示（d____）；忽略大小写/空格；空答案判错",
        "拼错显示正确答案并写入错题本（wrongCount+1）",
        "错题再练：选择题 / 拼写题二选一（见基础版截图）",
        "SpellingChecker 6 个单元测试",
        "TTS 在复习卡片与单词详情均可触发",
    ], Inches(0.65), Inches(1.95), Inches(7.6), Inches(4.4), size=16)
    page_no(slide, 5)
    notes(slide, "现场演示拼写答错 → 错题本出现该词。")

    # 6 数据打通架构
    slide = base_slide(prs, "数据打通：ContentProvider 架构", "两个 APK 沙箱隔离，不能共享数据库文件")
    add_box(slide, ["主 App", "Room 数据库"], Inches(0.7), Inches(2.3), Inches(3.1), Inches(1.3), INDIGO)
    add_arrow(slide, Inches(3.95), Inches(2.8))
    add_box(slide, ["StatsProvider", "signature 读权限"], Inches(4.7), Inches(2.3), Inches(3.4), Inches(1.3), INDIGO_DARK)
    add_arrow(slide, Inches(8.25), Inches(2.8))
    add_box(slide, ["看板 APK", "图表 + 导出"], Inches(9.0), Inches(2.3), Inches(3.3), Inches(1.3), TEAL)
    add_bullets(slide, [
        "Uri：/overview（单行总览）、/daily?days=30（每日统计）、/top_wrong（错词榜）",
        "看板侧 StatsReader 用 ContentResolver.query 解析 MatrixCursor",
        "只读：insert/update/delete 抛 UnsupportedOperationException",
        "Provider 查询在 IO 线程执行；异常转为错误游标，看板显示错误态",
        "daily 的 days 参数 1~90，默认 14；1.1.0 新增热力图取 30 天",
    ], Inches(0.65), Inches(4.05), Inches(12.0), Inches(2.6), size=15)
    page_no(slide, 6)
    notes(slide, "核心讲点：为什么不用共享数据库；signature 权限如何同签名互通。")

    # 7 看板总览与热力图
    slide = base_slide(prs, "伴生模块 P2：数据看板", "独立 APK 单独启动；总览 + 14 天柱状图 + 30 天热力图 + 环形图 + 错词榜")
    add_screenshot(slide, SHOTS / "dashboard_v1.1_heat.png", Inches(8.85), Inches(1.5), Inches(3.7), Inches(5.3))
    add_bullets(slide, [
        "总览六项：总词数 / 已掌握 / 待复习 / 复习次数 / 正确率 / 连续打卡",
        "在线查词（v1.2.0，联网）：输入单词实时请求 Free Dictionary API",
        "BarChartView：14 天复习量柱状图（补齐缺失日期、柱宽上限）",
        "HeatmapView（v1.1.0）：30 天热力图，周一~周日日历布局，5 档绿色",
        "DonutChartView：正确率环形图 + 答对/总数与今日说明",
        "错词 Top 5 来自 wrong_records 未掌握记录",
        "全部 Canvas 自绘，不引入第三方图表库",
    ], Inches(0.65), Inches(1.95), Inches(7.9), Inches(4.5), size=15)
    page_no(slide, 7)
    notes(slide, "展示热力图：今天有复习后格子变浅绿，标题显示近 30 天统计。")

    # 8 导出
    slide = base_slide(prs, "数据导出：CSV 与 JSON", "写入 下载/WordMemory，Android 10+ 走 MediaStore，无需存储权限")
    add_bullets(slide, [
        "CSV：UTF-8 BOM，Excel 中文不乱码；总览 + 按天 + 错词表",
        "JSON（v1.1.0）：overview / daily / wrong，带缩进，字段名清晰",
        "Android 10+：MediaStore.Downloads（IS_PENDING 写入）；9 及以下写应用专属目录",
        "导出成功 Toast 显示路径；失败提示原因；空数据给出提示",
        "看板不联网：数据全部来自同机 Provider，导出写本地存储",
    ], Inches(0.65), Inches(1.95), Inches(7.3), Inches(4.0), size=16)
    add_text(slide, "导出样例（JSON 节选）", Inches(7.9), Inches(1.95), Inches(4.8), Inches(0.4), 13, True, DARK)
    code = slide.shapes.add_textbox(Inches(7.9), Inches(2.35), Inches(4.8), Inches(3.6))
    tf = code.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    run = p.add_run()
    run.text = (
        "{\n  \"app\": \"WordMemory\",\n  \"overview\": {\n"
        "    \"totalWords\": 214,\n    \"dueCards\": 213,\n    \"totalReviews\": 1,\n"
        "    \"accuracy\": 1, \"streakDays\": 1\n  },\n  \"daily\": [\n"
        "    {\"day\": \"2026-12-16\", \"reviews\": 1}\n  ],\n  \"wrong\": [\n"
        "    {\"headword\": \"delay\", \"wrongCount\": 1}\n  ]\n}"
    )
    run.font.size = Pt(12)
    run.font.name = "Consolas"
    run.font.color.rgb = RGBColor(0x37, 0x41, 0x51)
    notes(slide, "提到 Android 10+ 不需要存储权限，以及 CSV 的 BOM。")
    page_no(slide, 8)

    # 9 联网功能（v1.2.0）
    slide = base_slide(prs, "联网功能（v1.2.0 新增）：看板在线查词",
                       "增强版有两处真实联网：主 App 在线补充释义 + 看板在线查词")
    add_screenshot(slide, SHOTS / "dashboard_lookup_v1.2.png", Inches(8.85), Inches(1.5), Inches(3.7), Inches(5.3))
    add_bullets(slide, [
        "入口：看板首页总览下方的「在线查词（联网）」卡片",
        "输入英文单词 → 查询 → 显示音标与最多 4 条英文释义",
        "接口：Free Dictionary API（dictionaryapi.dev，无需 API Key，8 秒超时）",
        "HttpURLConnection + 协程 IO + org.json 解析；请求由看板 APK 独立发起",
        "看板 Manifest 声明 INTERNET / ACCESS_NETWORK_STATE 权限",
        "空输入/未找到/网络异常都有提示；不影响统计、图表、导出",
        "新增 OnlineDictionaryTest 5 个单测，总单测 32 个",
    ], Inches(0.65), Inches(1.95), Inches(7.9), Inches(4.5), size=14)
    page_no(slide, 9)
    notes(slide, "现场演示：输入 abandon 查询，回显音标与释义；输入 zzzzzz 演示未找到提示。")

    # 10 异常与三态
    slide = base_slide(prs, "异常处理与三态 UI", "看板独立可用，出错不崩")
    add_table(slide, [
        ["场景", "表现"],
        ["加载中", "居中 ProgressBar，数据到达后隐藏"],
        ["无数据", "空态卡片「还没有学习数据」，引导回主 App 复习"],
        ["主 App 未安装 / 不同签名", "SecurityException → 权限错误文案 + 重试"],
        ["Provider 异常", "错误游标 + 日志；看板显示错误文案 + 重试"],
        ["在线查词：空输入 / 未找到 / 网络异常", "卡片内提示，不影响统计、图表与导出"],
        ["导出失败 / 空数据", "Toast 提示原因"],
        ["权限被拒（主 App 通知）", "主 App 降级为应用内横幅，不影响看板"],
    ], Inches(0.65), Inches(1.95), Inches(12.0), Inches(3.8), col_widths=[Inches(4.2), Inches(7.8)], size=15)
    add_bullets(slide, [
        "主 App 设置页可一键启动看板；看板未安装提示「未安装数据看板模块」",
    ], Inches(0.65), Inches(5.95), Inches(12.0), Inches(0.7), size=15)
    page_no(slide, 10)
    notes(slide, "可演示卸载主 App 后看板错误态（可选）。")

    # 11 工程与质量
    slide = base_slide(prs, "工程实践与质量", "40+ 次提交、32 个单元测试、v1.2.0")
    add_table(slide, [
        ["指标", "内容"],
        ["模块", ":app / :core / :dashboard（两个 APK）"],
        ["单元测试", "32 个 JVM 单测全过（算法 8 + 解析 8 + 打卡 5 + 拼写 6 + 在线查词 5）"],
        ["模拟器实测", "API 36：主 App 全流程、看板读数一致、热力图、在线查词（联网）、CSV/JSON 导出验证"],
        ["版本", "v1.0.0 → v1.1.0 → v1.2.0；CHANGELOG 记录新增/修复/计划"],
        ["问题修复", "导航默认值崩溃、edge-to-edge、释义缺失、按钮黑底、单日柱状图、删除级联"],
        ["Git", "按功能拆分提交，feat/fix/test/docs/chore 规范"],
    ], Inches(0.65), Inches(1.95), Inches(12.0), Inches(4.1), col_widths=[Inches(2.2), Inches(9.8)], size=13)
    add_text(slide, "https://github.com/wwdcqxt/wangzhou-design", Inches(0.65), Inches(6.2), Inches(12.0), Inches(0.4), 14, False, INDIGO)
    page_no(slide, 11)
    notes(slide, "结尾：提交两个 APK、报告、PPT、问答卷与演示视频。")

    OUT_ENH.parent.mkdir(parents=True, exist_ok=True)
    prs.save(OUT_ENH)
    print("saved", OUT_ENH)


if __name__ == "__main__":
    build_base()
    build_enhanced()
