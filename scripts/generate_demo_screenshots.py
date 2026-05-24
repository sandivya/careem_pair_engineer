"""Generate lightweight demo screenshots for the README."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "screenshots"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    _draw_input_screen(OUT / "01_input.png")
    _draw_review_screen(OUT / "02_review.png")


def _font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/Library/Fonts/Arial Bold.ttf" if bold else "/Library/Fonts/Arial.ttf",
    ]
    for candidate in candidates:
        try:
            return ImageFont.truetype(candidate, size=size)
        except OSError:
            continue
    return ImageFont.load_default()


def _draw_input_screen(path: Path) -> None:
    image = Image.new("RGB", (1440, 900), "#f7f8fb")
    draw = ImageDraw.Draw(image)
    _header(draw, "WorkOS Pair Engineer", "Agentic code review prototype")
    _sidebar(draw)

    _panel(draw, (330, 120, 860, 790), "Code + Intent")
    _field(draw, (360, 215, 830, 295), "Intended behavior", "Calculate a delivery order total using subtotal, city, customer tier, and surge conditions.")
    _code_box(
        draw,
        (360, 335, 830, 720),
        [
            'def calc(order):',
            '    try:',
            '        total = order["subtotal"]',
            '        if order["city"] == "dubai":',
            '            total = total + 7',
            '        if order["tier"] == "gold":',
            '            total = total - total * .1',
            '        order["total"] = total',
            '        return order',
            '    except:',
            '        return {"total": 0}',
        ],
    )
    _button(draw, (360, 740, 830, 780), "Run Pair Engineer")

    _panel(draw, (900, 120, 1320, 790), "Agent Workflow")
    steps = ["Understand", "Design Risks", "Test Plan", "Refactor", "PR Summary"]
    y = 195
    for index, step in enumerate(steps, start=1):
        draw.rounded_rectangle((930, y, 1290, y + 58), radius=8, fill="#ffffff", outline="#d7dbe7")
        draw.text((955, y + 17), f"{index}. {step}", fill="#202636", font=_font(22, bold=True))
        y += 76
    draw.rounded_rectangle((930, 600, 1290, 742), radius=8, fill="#eaf4ff", outline="#b8d9ff")
    _multiline(draw, (955, 625), "Mock mode is deterministic, so reviewers can run the demo without API credentials.", 23, "#19456b", width=36)

    image.save(path)


def _draw_review_screen(path: Path) -> None:
    image = Image.new("RGB", (1440, 900), "#f7f8fb")
    draw = ImageDraw.Draw(image)
    _header(draw, "Review Output", "Static signals + sequential agents + exportable PR summary")

    metrics = [
        ("Maintainability", "20/100"),
        ("Correctness Risk", "High"),
        ("Testability", "Needs attention"),
        ("Mode", "Mock"),
    ]
    x = 90
    for label, value in metrics:
        draw.rounded_rectangle((x, 120, x + 290, 220), radius=8, fill="#ffffff", outline="#d7dbe7")
        draw.text((x + 24, 145), label, fill="#667085", font=_font(20))
        draw.text((x + 24, 172), value, fill="#202636", font=_font(30, bold=True))
        x += 320

    tabs = ["Understand", "Design Risks", "Test Plan", "Refactor", "PR Summary"]
    x = 90
    for tab in tabs:
        fill = "#1f7a5a" if tab == "Design Risks" else "#ffffff"
        color = "#ffffff" if tab == "Design Risks" else "#202636"
        draw.rounded_rectangle((x, 260, x + 230, 315), radius=8, fill=fill, outline="#d7dbe7")
        draw.text((x + 24, 276), tab, fill=color, font=_font(22, bold=True))
        x += 245

    _panel(draw, (90, 345, 1350, 810), "Design Risks")
    bullets = [
        "High risk: the function mutates the input order by assigning total.",
        "High risk: bare except hides data problems and returns a valid-looking zero.",
        "Medium risk: fees, discounts, and surge rules are hardcoded in one function.",
        "Recommendation: separate validation, fee calculation, discount calculation, and response construction.",
    ]
    y = 425
    for bullet in bullets:
        _multiline(draw, (130, y), f"- {bullet}", 28, "#202636", width=95)
        y += 70

    _button(draw, (790, 735, 1045, 785), "Export Markdown")
    _button(draw, (1060, 735, 1310, 785), "Export JSON")
    image.save(path)


def _header(draw: ImageDraw.ImageDraw, title: str, subtitle: str) -> None:
    draw.rectangle((0, 0, 1440, 88), fill="#102a43")
    draw.text((80, 22), title, fill="#ffffff", font=_font(34, bold=True))
    draw.text((520, 31), subtitle, fill="#c9d8e8", font=_font(21))


def _sidebar(draw: ImageDraw.ImageDraw) -> None:
    draw.rectangle((0, 88, 280, 900), fill="#ffffff")
    draw.text((36, 130), "Demo Setup", fill="#202636", font=_font(26, bold=True))
    draw.rounded_rectangle((36, 185, 244, 235), radius=8, fill="#f2f4f7", outline="#d7dbe7")
    draw.text((52, 199), "Python pricing demo", fill="#202636", font=_font(18))
    _button(draw, (36, 255, 244, 300), "Use Demo Snippet")
    draw.line((36, 340, 244, 340), fill="#d7dbe7", width=2)
    _multiline(draw, (36, 380), "Runs in mock mode unless OPENAI_API_KEY is set.", 20, "#475467", width=22)


def _panel(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], title: str) -> None:
    draw.rounded_rectangle(box, radius=10, fill="#ffffff", outline="#d7dbe7")
    draw.text((box[0] + 30, box[1] + 25), title, fill="#202636", font=_font(28, bold=True))


def _field(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], label: str, value: str) -> None:
    draw.text((box[0], box[1] - 30), label, fill="#475467", font=_font(18, bold=True))
    draw.rounded_rectangle(box, radius=8, fill="#fbfcfe", outline="#d7dbe7")
    _multiline(draw, (box[0] + 18, box[1] + 18), value, 18, "#202636", width=54)


def _code_box(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], lines: list[str]) -> None:
    draw.text((box[0], box[1] - 30), "Code snippet", fill="#475467", font=_font(18, bold=True))
    draw.rounded_rectangle(box, radius=8, fill="#111827", outline="#d7dbe7")
    y = box[1] + 22
    for line in lines:
        draw.text((box[0] + 22, y), line, fill="#d1e7dd", font=_font(18))
        y += 32


def _button(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], label: str) -> None:
    draw.rounded_rectangle(box, radius=8, fill="#1f7a5a")
    text_box = draw.textbbox((0, 0), label, font=_font(18, bold=True))
    width = text_box[2] - text_box[0]
    height = text_box[3] - text_box[1]
    x = box[0] + ((box[2] - box[0]) - width) / 2
    y = box[1] + ((box[3] - box[1]) - height) / 2 - 2
    draw.text((x, y), label, fill="#ffffff", font=_font(18, bold=True))


def _multiline(draw: ImageDraw.ImageDraw, xy: tuple[int, int], text: str, size: int, fill: str, width: int) -> None:
    words = text.split()
    lines: list[str] = []
    current: list[str] = []
    for word in words:
        candidate = " ".join([*current, word])
        if len(candidate) > width and current:
            lines.append(" ".join(current))
            current = [word]
        else:
            current.append(word)
    if current:
        lines.append(" ".join(current))

    y = xy[1]
    for line in lines:
        draw.text((xy[0], y), line, fill=fill, font=_font(size))
        y += int(size * 1.45)


if __name__ == "__main__":
    main()
