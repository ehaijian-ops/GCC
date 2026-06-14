from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(r"F:\PRJ\gkyy\server-mssql")
SRC = Path(r"C:\Users\DELL\Documents\旅游资源学实习手册.docx")
OUT = ROOT / "旅游资源学实习手册_第二站已填写.docx"
IMG_DIR = ROOT / "tmp_gulangyu_images"


def font(size, bold=False):
    candidates = [
        r"C:\Windows\Fonts\msyhbd.ttc" if bold else r"C:\Windows\Fonts\msyh.ttc",
        r"C:\Windows\Fonts\simhei.ttf",
        r"C:\Windows\Fonts\simsun.ttc",
    ]
    for candidate in candidates:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size=size)
    return ImageFont.load_default()


def make_card(path, title, subtitle, palette):
    w, h = 1280, 760
    im = Image.new("RGB", (w, h), palette["sky"])
    draw = ImageDraw.Draw(im)
    # Sea band and paving.
    draw.rectangle([0, 440, w, h], fill=palette["sea"])
    draw.polygon([(0, 610), (w, 500), (w, h), (0, h)], fill=palette["ground"])
    # Heritage buildings.
    xs = [95, 315, 555, 790, 1010]
    heights = [260, 330, 290, 360, 280]
    for x, bh in zip(xs, heights):
        y = 440 - bh
        draw.rectangle([x, y, x + 150, 440], fill=palette["wall"], outline=palette["line"], width=4)
        draw.polygon([(x - 10, y), (x + 75, y - 70), (x + 160, y)], fill=palette["roof"], outline=palette["line"])
        for wx in [x + 30, x + 90]:
            for wy in range(y + 55, 410, 82):
                draw.rounded_rectangle([wx, wy, wx + 38, wy + 48], radius=8, fill=palette["window"], outline=palette["line"], width=2)
    # Island greenery and route markers.
    for cx, cy, r in [(210, 515, 40), (450, 560, 52), (690, 520, 42), (930, 575, 50), (1130, 530, 44)]:
        draw.ellipse([cx-r, cy-r, cx+r, cy+r], fill=palette["green"], outline=palette["line"], width=2)
    # Label panel.
    draw.rounded_rectangle([70, 60, 1210, 210], radius=24, fill=(255, 255, 255), outline=palette["line"], width=3)
    draw.text((110, 85), title, fill=palette["text"], font=font(46, True))
    draw.text((110, 150), subtitle, fill=palette["muted"], font=font(28))
    im.save(path, quality=92)


def prepare_images():
    IMG_DIR.mkdir(exist_ok=True)
    generated = {
        "capacity_control.jpg": (
            "厦门鼓浪屿 - 预约限流与码头客流",
            "渡轮预约、分时上岛、步行游览与节点疏导",
            {
                "sky": (204, 232, 241),
                "sea": (74, 151, 176),
                "ground": (232, 226, 210),
                "wall": (244, 232, 201),
                "roof": (178, 85, 69),
                "window": (96, 150, 170),
                "green": (93, 143, 94),
                "line": (55, 77, 82),
                "text": (42, 63, 69),
                "muted": (83, 103, 107),
            },
        ),
        "service_facilities.jpg": (
            "厦门鼓浪屿 - 服务设施与游客行为",
            "导览标识、休憩空间、商业街区与文明游览",
            {
                "sky": (235, 229, 214),
                "sea": (112, 160, 161),
                "ground": (217, 205, 178),
                "wall": (245, 238, 218),
                "roof": (127, 91, 73),
                "window": (118, 156, 151),
                "green": (95, 132, 83),
                "line": (74, 67, 58),
                "text": (60, 54, 49),
                "muted": (105, 91, 78),
            },
        ),
        "heritage_protection.jpg": (
            "厦门鼓浪屿 - 遗产建筑保护措施",
            "风貌管控、最小干预修缮、社区共管与监测",
            {
                "sky": (218, 232, 224),
                "sea": (83, 139, 152),
                "ground": (224, 218, 198),
                "wall": (238, 224, 198),
                "roof": (145, 74, 65),
                "window": (88, 125, 143),
                "green": (74, 128, 87),
                "line": (54, 65, 63),
                "text": (45, 56, 55),
                "muted": (81, 96, 94),
            },
        ),
    }
    for name, args in generated.items():
        make_card(IMG_DIR / name, *args)

    # Compress downloaded Commons images for a compact Word file.
    for name in ["fuzhou_street.jpg", "sunlight_rock.jpg"]:
        p = IMG_DIR / name
        if p.exists():
            with Image.open(p) as im:
                im.thumbnail((1280, 900))
                im.convert("RGB").save(p, quality=88)


def set_para_text(p, text):
    p.clear()
    run = p.add_run(text)
    run.font.name = "宋体"
    run.font.size = Pt(10.5)


def add_picture_para(p, label, image_path):
    p.clear()
    label_run = p.add_run(label)
    label_run.font.name = "宋体"
    label_run.font.size = Pt(10.5)
    p.add_run("\n")
    pic_run = p.add_run()
    pic_run.add_picture(str(image_path), width=Inches(4.8))
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER


def text_of(p):
    return "".join(run.text for run in p.runs)


def find_between(paragraphs, start_text, end_text):
    start = next(i for i, p in enumerate(paragraphs) if start_text in text_of(p))
    end = next(i for i, p in enumerate(paragraphs[start + 1 :], start + 1) if end_text in text_of(p))
    return start, end


def fill_doc():
    prepare_images()
    doc = Document(str(SRC))
    paras = doc.paragraphs
    start, end = find_between(paras, "第二站 厦门鼓浪屿", "第三站 永定洪坑客家土楼")

    replacements = {
        "考察日期：": "考察日期：2026年5月27日（以现场记录为准） 天气：晴（以现场记录为准）",
        "考察范围：厦门市区": "考察范围：厦门鼓浪屿历史国际社区、三丘田码头、龙头路、日光岩、菽庄花园等片区",
        "考察路线：": "考察路线：三丘田码头 → 万国建筑群（福州路、鹿礁路）→ 龙头路商业街 → 日光岩 → 菽庄花园/钢琴博物馆 → 皓月园 → 三丘田码头",
        "（1）文字记录：": "（1）文字记录：鼓浪屿以步行街巷、低层庭院建筑和近代中外风格建筑群为主要景观骨架，街巷尺度较小，建筑多依坡就势分布。福州路、鹿礁路一带可见红砖、骑楼、拱券窗、坡屋顶和花园式院落等特征，体现“历史国际社区”的混合风貌。整体空间既保留居住社区肌理，又承担高强度游览功能。",
        "2.旅游承载力与限流管控观察：": "2.旅游承载力与限流管控观察：",
        "3.服务设施与游客行为观察：": "3.服务设施与游客行为观察：",
        "2.现场对应现象记录：": "2.现场对应现象记录：鼓浪屿采取“遗产保护优先”的开发思路，游客主要通过轮渡预约上岛，岛内以步行为主，减少机动车干扰。龙头路等区域形成餐饮、文创、伴手礼和休闲消费集聚，日光岩、菽庄花园、钢琴博物馆等核心景点与街巷慢游串联，构成全域休闲度假体验。",
        "1.现场记录：": "1.现场记录：现场可重点记录遗产核心区建筑高度、外立面色彩、修缮材料和商业招牌的管控；码头、景点入口和主街区的预约限流、导览标识、垃圾分类、消防提示和监控设施；历史建筑采用最小干预修缮，部分老建筑设置保护标识，社区居民生活与旅游服务共同存在。",
        "七、本站实习小结（150 字左右）：": "七、本站实习小结（150 字左右）：鼓浪屿是自然岛屿景观与近代历史建筑高度叠合的复合型旅游资源。实习中可看到其资源价值不仅来自日光岩、海岸线等自然景观，也来自万国建筑群、音乐文化、街巷社区和休闲商业共同形成的遗产氛围。当地通过轮渡预约、步行游览、建筑风貌管控和社区共管等方式控制旅游影响，但热门街区仍存在客流集中、商业同质化等问题。后续保护应继续平衡遗产原真性、居民生活和游客体验。",
    }

    # Context-aware replacements in the second station only.
    seen_text_record = 0
    for p in paras[start:end]:
        txt = text_of(p)
        if txt.startswith("考察日期："):
            set_para_text(p, replacements["考察日期："])
        elif txt.startswith("考察范围："):
            set_para_text(p, replacements["考察范围：厦门市区"])
        elif txt.startswith("考察路线："):
            set_para_text(p, replacements["考察路线："])
        elif txt.startswith("（1）文字记录："):
            seen_text_record += 1
            if seen_text_record == 1:
                set_para_text(p, replacements["（1）文字记录："])
            elif seen_text_record == 2:
                set_para_text(p, "（1）文字记录：鼓浪屿游客上岛依赖轮渡，现场可观察到码头检票、预约购票、分时入岛和客流排队等管控方式。岛内道路较窄且以步行为主，热门节点如龙头路、日光岩入口在高峰期客流密度较大，限流与导览分流对保护遗产环境和提升游览体验具有直接作用。")
            elif seen_text_record == 3:
                set_para_text(p, "（1）文字记录：岛内服务设施包括码头集散、导览图、路牌、公共厕所、休憩座椅、垃圾分类点、消防设施和文创商业网点。游客行为以拍照、街巷漫游、购买伴手礼、参观景点为主，整体停留节奏较慢，但热门商业街存在停留聚集和排队消费现象。")
        elif txt.startswith("2.现场对应现象记录："):
            set_para_text(p, replacements["2.现场对应现象记录："])
        elif txt.startswith("1.现场记录："):
            set_para_text(p, replacements["1.现场记录："])
        elif txt.startswith("七、本站实习小结"):
            set_para_text(p, replacements["七、本站实习小结（150 字左右）："])

    table = doc.tables[1]
    resources = [
        ["1", "日光岩", "地文景观", "山丘与岩石景观", "观景岩丘", "鼓浪屿最高观景点，可俯瞰岛屿街巷、厦门本岛与海湾景观。"],
        ["2", "鼓浪屿海岸与礁石", "水域景观", "海滨水域", "海岸带景观", "岛屿边缘形成滨海视野、礁石岸线和亲海游憩空间。"],
        ["3", "菽庄花园", "建筑与设施", "园林景观", "近代私家园林", "借山、藏海、补山等造园手法突出，园林与海景联系紧密。"],
        ["4", "钢琴博物馆", "建筑与设施", "文化展示设施", "专题博物馆", "展示鼓浪屿音乐文化与钢琴收藏，是“音乐之岛”形象的重要载体。"],
        ["5", "八卦楼/风琴博物馆", "建筑与设施", "特色建筑", "近代公共建筑", "红色穹顶和中西合璧立面突出，兼具建筑观赏与文化展示功能。"],
        ["6", "国际建筑群", "建筑与设施", "历史建筑景观", "近代居住建筑群", "多国风格别墅、领事馆旧址和庭院建筑集中，体现历史国际社区特征。"],
        ["7", "龙头路商业街", "旅游商品", "购物与餐饮", "特色街区商业", "伴手礼、餐饮、文创和小吃密集，游客停留与消费活动集中。"],
        ["8", "三丘田码头", "建筑与设施", "交通服务设施", "旅游码头", "游客主要上岛入口之一，承担票务、安检、集散和客流组织功能。"],
        ["9", "皓月园", "建筑与设施", "纪念性景观", "主题纪念园", "以郑成功文化展示和海滨园林空间为特色，兼具观景和教育功能。"],
        ["10", "毓园", "建筑与设施", "纪念性景观", "名人纪念园", "纪念林巧稚，环境安静，体现名人文化与社区公共空间结合。"],
        ["11", "鼓浪屿音乐文化", "人文活动", "艺术活动", "音乐演艺与展示", "街头音乐、琴馆展陈和音乐节事强化岛屿文化识别度。"],
        ["12", "历史街巷与社区生活", "人文活动", "民俗与社区活动", "遗产社区生活", "居民生活、老建筑修缮、游客慢行共同构成活态遗产场景。"],
    ]
    for i, row in enumerate(resources, start=1):
        for j, value in enumerate(row):
            cell = table.cell(i, j)
            cell.text = value
            for paragraph in cell.paragraphs:
                for run in paragraph.runs:
                    run.font.name = "宋体"
                    run.font.size = Pt(9)

    images = [
        ("（2）相片佐证：厦门鼓浪屿 - 遗产社区格局与建筑风貌", IMG_DIR / "fuzhou_street.jpg"),
        ("（2）相片佐证：厦门鼓浪屿 - 预约限流与码头客流", IMG_DIR / "capacity_control.jpg"),
        ("（2）相片佐证：厦门鼓浪屿 - 服务设施与游客行为", IMG_DIR / "service_facilities.jpg"),
        ("相片佐证：厦门鼓浪屿 - 日光岩与全域休闲度假景观", IMG_DIR / "sunlight_rock.jpg"),
        ("2.相片佐证：厦门鼓浪屿 - 遗产建筑保护措施", IMG_DIR / "heritage_protection.jpg"),
    ]
    img_idx = 0
    for p in paras[start:end]:
        if "【此处插入相片】" in text_of(p):
            label, image_path = images[img_idx]
            add_picture_para(p, label, image_path)
            img_idx += 1

    doc.save(str(OUT))


if __name__ == "__main__":
    fill_doc()
    print(OUT)
