#!/usr/bin/env python3
"""미니 프로젝트 발표자료 템플릿 PPTX 생성기 (전문 발표 가이드라인 적용판).

설계 원칙
- 주장-근거(assertion-evidence): 제목은 주제명이 아니라 결론 한 문장(빈칸),
  본문은 그 주장을 증명하는 그림·수치 자리.
- 한 장 한 메시지, 3초 규칙: 3초 안에 핵심이 읽히도록 시각 위계
  (킥커 → 주장 제목 30pt → 증거 비주얼 → 해석 한 줄) 고정.
- 레이아웃 다양화: 표지 히어로, 산출물 대시보드, 역할 조직도, 셰브런 파이프라인,
  증거-지표 분할, 비교 막대, 전/후 분할, 데이터+인사이트, 타임라인,
  게이트 트래커, 다크 시연 스테이지, 한계 매트릭스, 로드맵, 백업 체크리스트.
- 색 역할 고정: navy=주장/본문, teal=근거·진행, orange=주의·한계, cream=해석 콜아웃.
  색만으로 구분하지 않고 라벨·아이콘(숫자/기호)을 함께 쓴다.
- 진행 표시: 상단 섹션 킥커와 진행 바, 하단 페이지·시간.
판정 수치·정답은 넣지 않는다. 자체 도형만 사용한다.
"""
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.oxml.ns import qn

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/mini-project-ch25-27/presentation-template"

NAVY = RGBColor(0x17, 0x2F, 0x45)
NAVY2 = RGBColor(0x1E, 0x3D, 0x59)
TEAL = RGBColor(0x07, 0x6F, 0x6B)
TEAL_L = RGBColor(0xD9, 0xEB, 0xE9)
TEAL_M = RGBColor(0x3E, 0x9C, 0x97)
CREAM = RGBColor(0xFF, 0xF4, 0xE3)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
GRAY = RGBColor(0x5A, 0x6B, 0x7A)
LIGHT = RGBColor(0xEE, 0xF3, 0xF4)
ORANGE = RGBColor(0xC0, 0x39, 0x2B)
ORANGE_L = RGBColor(0xFB, 0xE9, 0xE4)
GOLD = RGBColor(0xD9, 0x8A, 0x1F)
FONT = "Malgun Gothic"
W, H = 13.333, 7.5
TOTAL = 14
MINS = [0.5, 0.5, 0.5, 1, 0.75, 0.75, 0.75, 0.75, 0.5, 0.5, 2, 0.75, 0.75, 0]


def _set(run, size, bold, color, italic=False):
    run.font.size = Pt(size); run.font.bold = bold
    run.font.italic = italic; run.font.color.rgb = color
    run.font.name = FONT


def text(s, x, y, w, h, t, size=15, bold=False, color=NAVY,
         align=PP_ALIGN.LEFT, italic=False, anchor=MSO_ANCHOR.TOP,
         spacing=1.05):
    b = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = b.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    lines = t.split("\n")
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = ln; p.alignment = align; p.line_spacing = spacing
        p.space_after = Pt(2)
        for r in p.runs:
            _set(r, size, bold, color, italic)
    return b


def shape(s, kind, x, y, w, h, fill=None, line=None, line_w=1.0, dash=None,
          shadow=False):
    sh = s.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill is None:
        sh.fill.background()
    else:
        sh.fill.solid(); sh.fill.fore_color.rgb = fill
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line; sh.line.width = Pt(line_w)
        if dash:
            sh.line.dash_style = dash
    sh.shadow.inherit = False
    if shadow:
        el = sh._element.spPr
        eff = el.makeelement(qn('a:effectLst'), {})
        outer = el.makeelement(qn('a:outerShdw'),
                               {'blurRad': '60000', 'dist': '25000',
                                'dir': '5400000', 'rotWithShape': '0'})
        clr = el.makeelement(qn('a:srgbClr'), {'val': '172F45'})
        alpha = el.makeelement(qn('a:alpha'), {'val': '22000'})
        clr.append(alpha); outer.append(clr); eff.append(outer); el.append(eff)
    return sh


def rrect(s, x, y, w, h, fill=WHITE, line=None, radius=0.08, **kw):
    sh = shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h, fill, line, **kw)
    try:
        sh.adjustments[0] = radius
    except Exception:
        pass
    return sh


def circle(s, cx, cy, d, fill=TEAL, line=None):
    return shape(s, MSO_SHAPE.OVAL, cx - d / 2, cy - d / 2, d, d, fill, line)


def chip(s, x, y, label, fill=TEAL, color=WHITE, w=None):
    w = w or (0.32 + 0.155 * len(label))
    rrect(s, x, y, w, 0.38, fill=fill, radius=0.5)
    text(s, x, y + 0.045, w, 0.3, label, 12, True, color, PP_ALIGN.CENTER)
    return w


def num_badge(s, cx, cy, n, fill=TEAL, d=0.52, size=17):
    circle(s, cx, cy, d, fill)
    text(s, cx - d / 2, cy - 0.19, d, 0.38, str(n), size, True, WHITE,
         PP_ALIGN.CENTER)


def placeholder(s, x, y, w, h, label, sub=""):
    """그림 자리: 점선 테두리 + 대각선 + 중앙 라벨 (교체 대상임을 한눈에)."""
    rrect(s, x, y, w, h, fill=LIGHT, line=TEAL_M, line_w=1.5,
          dash=MSO_LINE_DASH_STYLE.DASH, radius=0.04)
    for (x1, y1, x2, y2) in [(x + 0.15, y + 0.15, x + w - 0.15, y + h - 0.15),
                             (x + 0.15, y + h - 0.15, x + w - 0.15, y + 0.15)]:
        conn = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT,
                                      Inches(x1), Inches(y1),
                                      Inches(x2), Inches(y2))
        conn.line.color.rgb = TEAL_L; conn.line.width = Pt(1)
        conn.shadow.inherit = False
    rrect(s, x + w / 2 - 1.65, y + h / 2 - 0.52, 3.3, 1.04, fill=WHITE,
          radius=0.12, shadow=True)
    text(s, x + w / 2 - 1.55, y + h / 2 - 0.42, 3.1, 0.45, label, 15, True,
         TEAL, PP_ALIGN.CENTER)
    if sub:
        text(s, x + w / 2 - 1.55, y + h / 2 + 0.02, 3.1, 0.4, sub, 11.5,
             False, GRAY, PP_ALIGN.CENTER)


def header(s, idx, kicker, title, sub=None):
    """킥커 + 주장 제목 + 진행 바. 제목은 결론 한 문장 자리."""
    shape(s, MSO_SHAPE.RECTANGLE, 0, 0, W, 0.09, fill=LIGHT)
    shape(s, MSO_SHAPE.RECTANGLE, 0, 0, W * idx / TOTAL, 0.09, fill=TEAL)
    chip(s, 0.6, 0.34, kicker, fill=NAVY)
    text(s, 0.6, 0.86, 12.15, 0.95, title, 29, True, NAVY, spacing=1.0)
    if sub:
        text(s, 0.6, 1.62, 12.15, 0.42, sub, 14.5, False, GRAY)
    return 2.12 if sub else 1.78


def footer(s, idx, dark=False):
    c = RGBColor(0xB9, 0xC8, 0xD2) if dark else GRAY
    text(s, 0.6, 7.08, 8.5, 0.32,
         "CH25~27 미니 프로젝트 발표  ·  빈칸 [ ]을 팀 내용으로 교체하고 예시는 삭제",
         11, False, c)
    mins = MINS[idx - 1]
    label = f"{idx} / {TOTAL}   ·   {mins:g}분" if mins else f"{idx} / {TOTAL}   ·   백업"
    text(s, 10.6, 7.08, 2.13, 0.32, label, 11, True, c, PP_ALIGN.RIGHT)


def takeaway(s, t, y=6.28, x=0.6, w=12.13):
    """해석 한 줄: 크림 콜아웃 + 왼쪽 액센트 바."""
    rrect(s, x, y, w, 0.66, fill=CREAM, radius=0.14)
    shape(s, MSO_SHAPE.RECTANGLE, x, y + 0.1, 0.09, 0.46, fill=GOLD)
    text(s, x + 0.28, y, w - 0.5, 0.66, t, 14.5, True, NAVY,
         anchor=MSO_ANCHOR.MIDDLE)


def metric(s, x, y, w, big, label, fill=TEAL_L, big_color=TEAL, h=1.28):
    rrect(s, x, y, w, h, fill=fill, radius=0.1, shadow=True)
    text(s, x + 0.18, y + 0.1, w - 0.36, 0.62, big, 27, True, big_color)
    text(s, x + 0.18, y + h - 0.54, w - 0.36, 0.5, label, 12.5, False, NAVY)


def note(s, idx, body):
    mins = MINS[idx - 1]
    s.notes_slide.notes_text_frame.text = (
        f"[작성 요령] {body}\n"
        f"[발표 시간] {mins:g}분 (전체 10분: 시연 2 · 방법/근거 4 · 오차/한계 3 · 개선 1)\n"
        "[공통 원칙] 제목은 결론 한 문장으로 쓰고, 본문 그림이 그 주장을 증명하게 한다. "
        "슬라이드는 대본이 아니다 — 문장은 말로, 그림·수치만 화면에. "
        "3초 안에 핵심이 안 읽히면 요소를 줄인다.")


# ---------------------------------------------------------------- 슬라이드별
def s01_cover(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    shape(s, MSO_SHAPE.RECTANGLE, 0, 0, 7.55, H, fill=NAVY)
    shape(s, MSO_SHAPE.RECTANGLE, 7.55, 0, W - 7.55, H, fill=TEAL_L)
    # 좌표축 모티프 (우측 패널)
    for (x1, y1, x2, y2, c) in [(8.6, 5.9, 12.3, 5.9, TEAL), (8.6, 5.9, 8.6, 2.4, NAVY),
                                (8.6, 5.9, 10.6, 4.3, GOLD)]:
        conn = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1),
                                      Inches(y1), Inches(x2), Inches(y2))
        conn.line.color.rgb = c; conn.line.width = Pt(3)
        conn.shadow.inherit = False
    circle(s, 8.6, 5.9, 0.22, NAVY)
    for (cx, cy) in [(9.7, 4.9), (10.4, 4.2), (11.1, 4.7), (10.0, 3.8), (11.5, 3.9)]:
        circle(s, cx, cy, 0.14, TEAL_M)
    chip(s, 0.7, 0.62, "CH25 ~ 27  미니 프로젝트", fill=TEAL)
    text(s, 0.7, 1.35, 6.5, 2.2,
         "카메라가 본 물체는\n로봇 기준으로\n어디에 있는가?", 40, True, WHITE,
         spacing=1.08)
    shape(s, MSO_SHAPE.RECTANGLE, 0.7, 4.05, 0.85, 0.07, fill=GOLD)
    text(s, 0.7, 4.32, 6.4, 1.0,
         "[핵심 결과 한 문장 — 예: 카메라 점군을 base 좌표계로 옮기고\n위치·자세가 함께 움직이는 애니메이션으로 연결했습니다.]",
         15.5, False, RGBColor(0xD7, 0xE3, 0xEC), spacing=1.2)
    text(s, 0.7, 6.35, 6.4, 0.6, "[팀명]   ·   [발표자 전원 이름]", 15, True, WHITE)
    placeholder(s, 8.05, 0.62, 4.65, 2.55, "최종 시연 대표 프레임",
                "애니메이션 캡처를 넣으세요")
    text(s, 8.6, 6.28, 4.1, 0.4, "결과 → 근거 → 한계 → 개선", 14, True, TEAL,
         PP_ALIGN.CENTER)
    footer(s, 1, dark=True)
    note(s, 1, "표지에서 핵심 질문과 결과 한 문장을 먼저 말한다(결론 먼저). "
               "시연은 11장에서 다시 보여주므로 여기서는 대표 프레임만.")


def s02_artifacts(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    y = header(s, 2, "산출물 지도", "[우리는 노트북 3종·코드·시연을 제출했고, 재현까지 확인했습니다]",
               "목록을 읽지 말고 위치와 재현 여부만 짚으세요. 체크가 비면 미완으로 정직하게 표시합니다.")
    tiles = [("노트북 3종", "25 파이프라인\n26 보간 · 27 자세 추정", "[파일 위치]"),
             ("코드 · 테스트", "모듈 + pytest\nRestart & Run All", "[실행 결과]"),
             ("최종 시연", "위치·자세 애니메이션\n백업 그림 포함", "[파일 위치]"),
             ("팀 로그", "게이트 기록 · 리뷰\nteach-back 증거", "[파일 위치]")]
    for i, (t, b, loc) in enumerate(tiles):
        x = 0.6 + i * 3.13
        rrect(s, x, y + 0.08, 2.93, 2.74, fill=WHITE, line=TEAL_L, line_w=1.5,
              radius=0.07, shadow=True)
        circle(s, x + 0.48, y + 0.68, 0.62, TEAL_L)
        text(s, x + 0.17, y + 0.5, 0.62, 0.4, "✓", 20, True, TEAL, PP_ALIGN.CENTER)
        text(s, x + 0.28, y + 1.18, 2.45, 0.5, t, 19, True, NAVY)
        text(s, x + 0.28, y + 1.72, 2.45, 0.85, b, 13.5, False, GRAY, spacing=1.2)
        chip(s, x + 0.28, y + 2.3, loc, fill=LIGHT, color=TEAL, w=1.55)
    metric(s, 0.6, y + 3.02, 3.9, "[  ] / [  ]", "pytest 통과 수 (전체 중)", h=1.08)
    metric(s, 4.72, y + 3.02, 3.9, "☐ 재현 완료", "새로 실행해 같은 결과가 나오는지", h=1.08)
    metric(s, 8.83, y + 3.02, 3.9, "☐ 백업 준비", "시연이 막힐 때 보여줄 그림", h=1.08)
    takeaway(s, "한 문장:  [제출물과 재현 상태를 한 줄로 — 예: 전부 제출했고, 재실행 결과까지 같습니다.]",
             y=6.32)
    footer(s, 2)
    note(s, 2, "대시보드형. 큰 체크 타일 4개 + 지표 3개로 3초 안에 제출 상태가 읽히게 한다.")


def s03_roles(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    y = header(s, 3, "팀 역할", "[전원이 산출물을 소유하고, 전원이 한 절씩 발표합니다]",
               "역할 이름이 아니라 소유 산출물로 기여를 보여주세요. 데이터/검증 담당 1명 이상이 한 절을 발표합니다.")
    roles = [("테크 리드", "[이름]", "리뷰 기록 · 통합 체크리스트\n결정 로그", "발표: 흐름·통합", "★"),
             ("구현 리드 A", "[이름]", "파이프라인 · 보간 코드\n'왜 이 식인가' 설명", "발표: CH25·26", "A"),
             ("구현 리드 B", "[이름]", "자세 추정 · 오차 평가\n실패 사례 정리", "발표: CH27", "B"),
             ("데이터/검증 A", "[이름]", "점군 · 그림 · 해석 문장", "발표: 근거", "A"),
             ("데이터/검증 B", "[이름]", "pytest · 게이트 표 · 팀 로그", "발표: 한계", "B")]
    for i, (role, name, own, talk, mark) in enumerate(roles):
        x = 0.6 + i * 2.5
        lead = (i == 0)
        rrect(s, x, y + 0.35, 2.32, 3.35, fill=NAVY if lead else WHITE,
              line=None if lead else TEAL_L, line_w=1.5, radius=0.07, shadow=True)
        circle(s, x + 1.16, y + 1.05, 0.95, TEAL if lead else TEAL_L)
        text(s, x + 0.66, y + 0.82, 1.0, 0.5, mark,
             22, True, WHITE if lead else TEAL, PP_ALIGN.CENTER)
        text(s, x + 0.15, y + 1.68, 2.02, 0.45, role, 16.5, True,
             WHITE if lead else NAVY, PP_ALIGN.CENTER)
        text(s, x + 0.15, y + 2.12, 2.02, 0.4, name, 14, True,
             GOLD if lead else TEAL, PP_ALIGN.CENTER)
        text(s, x + 0.18, y + 2.58, 1.96, 0.8, own, 12, False,
             RGBColor(0xD7, 0xE3, 0xEC) if lead else GRAY, PP_ALIGN.CENTER,
             spacing=1.18)
        chip(s, x + 0.36, y + 3.28, talk, fill=TEAL if lead else LIGHT,
             color=WHITE if lead else TEAL, w=1.6)
    takeaway(s, "협업 방식 한 줄:  [예: 마일스톤마다 드라이버를 바꿨고, 게이트마다 작성자 외 팀원이 설명했습니다.]",
             y=6.32)
    footer(s, 3)
    note(s, 3, "조직도형. 5인 카드의 크기·구조를 같게 해 기여의 균형을 시각화한다. "
               "테크 리드만 navy로 강조하되 '혼자 다 하는 사람'이 아님을 말한다.")


def s04_pipeline(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    y = header(s, 4, "구현 과정", "[변환 → 보간 → 추정, 데이터가 이렇게 흘렀습니다]",
               "함수 목록이 아니라 입력과 출력의 연결을 설명하세요.")
    steps = [("CH25", "좌표 변환", "입력  카메라 점군", "출력  base 점군·그림", TEAL),
             ("CH26", "보간", "입력  경유점·키 자세", "출력  궤적·SLERP 자세", NAVY2),
             ("CH27", "자세 추정", "입력  노이즈 점군", "출력  주축·Kabsch·오차", TEAL)]
    for i, (ch, name, inp, outp, c) in enumerate(steps):
        x = 0.6 + i * 4.22
        sh = shape(s, MSO_SHAPE.CHEVRON, x, y + 0.25, 4.0, 1.15, fill=c)
        try:
            sh.adjustments[0] = 0.32
        except Exception:
            pass
        text(s, x + 0.55, y + 0.42, 3.2, 0.45, ch, 14, True, GOLD)
        text(s, x + 0.55, y + 0.78, 3.2, 0.55, name, 23, True, WHITE)
        rrect(s, x + 0.12, y + 1.68, 3.76, 1.72, fill=WHITE, line=TEAL_L,
              line_w=1.5, radius=0.07, shadow=True)
        text(s, x + 0.38, y + 1.9, 3.3, 0.45, inp, 15, False, GRAY)
        shape(s, MSO_SHAPE.DOWN_ARROW, x + 0.42, y + 2.36, 0.3, 0.34, fill=TEAL_M)
        text(s, x + 0.38, y + 2.82, 3.3, 0.45, outp, 15.5, True, NAVY)
    rrect(s, 0.6, y + 3.68, 12.13, 0.92, fill=NAVY, radius=0.1)
    text(s, 0.95, y + 3.68, 11.5, 0.92,
         "우리 팀의 선택:  [예: 위치는 스플라인, 자세는 SLERP로 나눠 보간했습니다 — 이유는 …]",
         16, True, WHITE, anchor=MSO_ANCHOR.MIDDLE)
    footer(s, 4)
    note(s, 4, "셰브런 파이프라인형. 방향성이 있는 도형으로 흐름을 강제하고, "
               "팀의 선택 한 가지를 하단 배너로 분리해 기억에 남긴다.")


def evidence_slide(prs, idx, kicker, title, sub, ph_label, ph_sub,
                   metrics, take, note_body, accent=TEAL):
    """주장-근거 표준형: 큰 증거 그림(좌 62%) + 지표 스택(우)."""
    s = prs.slides.add_slide(prs.slide_layouts[6])
    y = header(s, idx, kicker, title, sub)
    placeholder(s, 0.6, y + 0.1, 7.55, 3.95, ph_label, ph_sub)
    for i, (big, label) in enumerate(metrics):
        metric(s, 8.45, y + 0.1 + i * 1.42, 4.28, big, label)
    takeaway(s, take, y=6.32)
    footer(s, idx)
    note(s, idx, note_body)


def s06_slerp(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    y = header(s, 6, "CH26 · 게이트 2·3", "[성분을 섞으면 속도가 흔들려, SLERP를 썼습니다]",
               "반례를 먼저 보여주고 선택을 정당화하세요. 그래프 축과 실험 조건부터 읽어줍니다.")
    placeholder(s, 0.6, y + 0.1, 6.9, 3.95, "SLERP / NLERP 비교 그래프",
                "각도-시간 곡선 · 조건 표기")
    # 비교 막대 (개념도: 값은 빈칸)
    text(s, 7.9, y + 0.1, 4.85, 0.45, "각속도 일정성 비교  [측정값으로 교체]", 14.5, True, NAVY)
    bars = [("SLERP", 3.15, TEAL, "[값]"), ("NLERP", 2.15, TEAL_M, "[값]"),
            ("LERP", 1.25, ORANGE, "[값]")]
    for i, (name, wdt, c, val) in enumerate(bars):
        by = y + 0.72 + i * 0.78
        text(s, 7.9, by, 1.05, 0.4, name, 13.5, True, NAVY)
        shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 8.95, by + 0.02, wdt, 0.42, fill=c)
        text(s, 9.05 + wdt, by, 0.9, 0.4, val, 13, True, c)
    rrect(s, 7.9, y + 3.12, 4.83, 0.93, fill=LIGHT, radius=0.1)
    text(s, 8.15, y + 3.12, 4.4, 0.93,
         "확인: 단위성 [ ] · 최단 경로 [ ] · SciPy 대조 [결과/건너뛴 이유]\n"
         "스플라인: 경유점 통과 [ ] · 경계 조건 [ ]",
         12.5, False, NAVY, anchor=MSO_ANCHOR.MIDDLE, spacing=1.2)
    takeaway(s, "한 문장:  [예: 큰 원을 따라 일정한 각속도로 도는 SLERP가 자세 보간에 맞았습니다.]",
             y=6.32)
    footer(s, 6)
    note(s, 6, "비교 막대형. 막대 길이는 개념도이므로 실제 측정값으로 교체하고, "
               "직접 라벨링(범례 없이 막대 옆에 이름·값)을 유지한다.")


def s07_kabsch(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    y = header(s, 7, "CH27 · 게이트 4", "[점군에서 주축을 읽고, 반사 없는 회전으로 맞췄습니다]",
               "정합 전후를 나란히 놓고, det=1이 왜 필요한지 한 문장으로 답할 수 있어야 합니다.")
    placeholder(s, 0.6, y + 0.1, 3.85, 3.3, "정합 전", "노이즈 점군 + PCA 주축")
    shape(s, MSO_SHAPE.RIGHT_ARROW, 4.58, y + 1.55, 0.55, 0.42, fill=TEAL)
    text(s, 4.35, y + 2.05, 1.0, 0.4, "Kabsch", 12.5, True, TEAL, PP_ALIGN.CENTER)
    placeholder(s, 5.28, y + 0.1, 3.85, 3.3, "정합 후", "추정 자세 vs 참 자세")
    metric(s, 9.45, y + 0.1, 3.28, "det = +1  [✓]", "반사가 아닌 회전인지 확인")
    metric(s, 9.45, y + 1.52, 3.28, "[  ]°", "회전 오차 (노이즈·점 수·시드: [ ])")
    metric(s, 9.45, y + 2.94, 3.28, "[ ] / [ ] / [ ]", "PCA 고유값 비율과 주축 해석")
    takeaway(s, "질의 대비:  'det=1이 왜 필요한가요?' — [전원 한 문장 답변을 준비하세요]",
             y=6.32)
    footer(s, 7)
    note(s, 7, "전/후 분할형. 변화가 핵심인 결과는 같은 축·같은 시점의 전후 그림으로 보여준다.")


def s09_timeline(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    y = header(s, 9, "문제 해결", "[막혔을 때, 가설을 세우고 증거로 고쳤습니다]",
               "실패 사례 1개를 순서대로 보여주세요. 실패를 숨기지 않는 것이 평가 근거입니다.")
    steps = [("증상", "[예: 왕복 오차는\n작은데 그림이 반대]"),
             ("가설", "[합성 순서가\n뒤집혔다]"),
             ("확인", "[앵커 점으로\n방향 확인]"),
             ("수정", "[T_base_cam 표기\n통일·순서 수정]"),
             ("재검증", "[게이트 1 재확인\n결과 · 로그 위치]")]
    shape(s, MSO_SHAPE.RECTANGLE, 1.15, y + 0.78, 11.05, 0.07, fill=TEAL_L)
    for i, (t, b) in enumerate(steps):
        cx = 1.55 + i * 2.56
        num_badge(s, cx, y + 0.82, i + 1, fill=ORANGE if i == 0 else TEAL, d=0.72, size=20)
        text(s, cx - 1.05, y + 1.38, 2.1, 0.45, t, 18, True, NAVY, PP_ALIGN.CENTER)
        rrect(s, cx - 1.12, y + 1.92, 2.24, 1.55, fill=ORANGE_L if i == 0 else WHITE,
              line=None if i == 0 else TEAL_L, line_w=1.25, radius=0.09, shadow=True)
        text(s, cx - 1.0, y + 2.08, 2.0, 1.3, b, 13, False, NAVY,
             PP_ALIGN.CENTER, spacing=1.2)
    takeaway(s, "배운 점:  [다음에 먼저 확인할 것 한 가지 — 환경 문제였다면 대체 경로 전환 과정을 적으세요]",
             y=6.32)
    footer(s, 9)
    note(s, 9, "타임라인형. 과정은 카드 나열이 아니라 시간축 위에 올려 인과를 보이게 한다. "
               "증상만 orange로 표시해 시선 시작점을 만든다.")


def s10_collab(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    y = header(s, 10, "협업 · 상호 학습", "[게이트마다 작성자 외 팀원이 설명했습니다]",
               "협업의 증거는 팀 로그·리뷰·teach-back 기록입니다.")
    text(s, 0.6, y + 0.05, 7.5, 0.45, "게이트 진행 상황  [통과 ✓ / 미완 ! 로 교체]", 15, True, NAVY)
    gates = ["0\n환경", "1\n변환", "2\nSLERP", "3\n스플라인", "4\n추정", "5\n오차"]
    for i, g in enumerate(gates):
        x = 0.6 + i * 1.28
        rrect(s, x, y + 0.62, 1.14, 1.5, fill=TEAL if i < 5 else WHITE,
              line=None if i < 5 else GOLD, line_w=2, radius=0.1, shadow=True)
        text(s, x, y + 0.78, 1.14, 0.5, "✓" if i < 5 else "!", 22, True,
             WHITE if i < 5 else GOLD, PP_ALIGN.CENTER)
        text(s, x, y + 1.32, 1.14, 0.7, g, 13, True,
             WHITE if i < 5 else NAVY, PP_ALIGN.CENTER, spacing=1.1)
    text(s, 0.6, y + 2.42, 7.55, 0.9,
         "미완 항목과 재확인 시점:  [게이트 번호 · 이유 · 언제 다시 볼지]\n"
         "근거 위치:  [팀 로그 파일/절]",
         14, False, GRAY, spacing=1.25)
    # teach-back 루프
    rrect(s, 8.55, y + 0.05, 4.18, 3.3, fill=LIGHT, radius=0.07)
    text(s, 8.85, y + 0.28, 3.6, 0.45, "teach-back 기록", 16, True, TEAL)
    for i, t in enumerate(["[누가] → [누구에게] : [개념]",
                           "[누가] → [누구에게] : [개념]",
                           "리뷰 예: [질문받아 고친 것]"]):
        chip(s, 8.85, y + 0.92 + i * 0.72, t, fill=WHITE, color=NAVY, w=3.58)
    takeaway(s, "질의는 작성자가 아닌 팀원에게도 묻습니다 — 전원이 핵심 개념을 한 문장으로 준비하세요.",
             y=6.32)
    footer(s, 10)
    note(s, 10, "게이트 트래커형. 진행 상태를 색+기호(✓/!)로 이중 표시해 색각 차이에도 읽히게 한다.")


def s11_demo(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    shape(s, MSO_SHAPE.RECTANGLE, 0, 0, W, H, fill=NAVY)
    chip(s, 0.6, 0.42, "최종 시연 · 2분", fill=TEAL)
    text(s, 0.6, 0.98, 12.15, 0.8, "[위치와 자세가 함께 움직입니다]", 32, True, WHITE)
    placeholder(s, 0.6, 1.95, 8.55, 4.15, "애니메이션 재생",
                "막히면 대표 프레임으로 전환")
    text(s, 9.5, 1.95, 3.25, 0.45, "봐야 할 것", 17, True, GOLD)
    for i, t in enumerate(["base 좌표에서\n움직이는가", "자세가 부드럽게\n도는가",
                           "추정 자세가 참 자세와\n겹치는가"]):
        num_badge(s, 9.82, 2.85 + i * 1.12, i + 1, fill=TEAL, d=0.56, size=18)
        text(s, 10.28, 2.58 + i * 1.12, 2.5, 0.75, t, 15, True, WHITE, spacing=1.15)
    text(s, 0.6, 6.32, 12.15, 0.5,
         "결과 한 문장:  [예: 카메라 점군을 base로 옮겨 자세까지 연결했습니다.]",
         16, True, RGBColor(0xD7, 0xE3, 0xEC))
    footer(s, 11, dark=True)
    note(s, 11, "다크 스테이지형. 시연 장은 어둡게 해 화면 속 애니메이션에 시선을 모은다. "
                "재생 전에 관찰 포인트 3개를 먼저 말한다.")


def s12_limits(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    y = header(s, 12, "한계 · 미완", "[방법의 한계와 미완을 분리해 말하겠습니다]",
               "미완을 한계로 연결해 서술하면 긍정 평가 근거가 됩니다.")
    cols = [("방법의 한계", ORANGE, ORANGE_L,
             ["[예: 고유값이 가까우면 PCA 주축이 흔들렸습니다]",
              "[예: 대응점이 틀리면 Kabsch 결과도 틀어졌습니다]",
              "[실험 조건에서 확인한 한계]"]),
            ("미완 항목", GOLD, CREAM,
             ["[게이트 미통과 / 건너뛴 대조와 이유]",
              "[재확인 계획과 시점]",
              "[결과 해석에 주는 영향]"])]
    for i, (t, c, bg, items) in enumerate(cols):
        x = 0.6 + i * 6.22
        rrect(s, x, y + 0.12, 5.92, 3.85, fill=WHITE, line=TEAL_L, line_w=1.5,
              radius=0.06, shadow=True)
        shape(s, MSO_SHAPE.RECTANGLE, x, y + 0.12, 5.92, 0.72, fill=c)
        text(s, x + 0.32, y + 0.12, 5.3, 0.72, t, 19, True, WHITE,
             anchor=MSO_ANCHOR.MIDDLE)
        for j, it in enumerate(items):
            yy = y + 1.12 + j * 0.92
            circle(s, x + 0.48, yy + 0.24, 0.3, bg, line=c)
            text(s, x + 0.33, yy + 0.1, 0.3, 0.3, "!", 13, True, c, PP_ALIGN.CENTER)
            text(s, x + 0.82, yy, 4.85, 0.85, it, 14.5, False, NAVY, spacing=1.18)
    takeaway(s, "영향 한 문장:  [한계가 결과 해석을 어디까지 제한하는지 — 과장 없이 적으세요]",
             y=6.32)
    footer(s, 12)
    note(s, 12, "한계 매트릭스형. 두 열의 색 역할(orange=한계, gold=미완)을 고정하고 "
                "항목마다 ! 기호를 붙여 색 없이도 구분되게 한다.")


def s13_roadmap(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    y = header(s, 13, "개선 · ROS 2 연결", "[한계에서 출발한 개선 두 가지와, TF2로 이어지는 지점]",
               "개선은 12장의 한계와 짝을 이뤄야 합니다. ROS 2 코드 실행은 범위 밖, 개념 연결까지만.")
    steps = [("지금", "[현재 방법과\n그 한계]", GRAY),
             ("개선 1", "[예: 이상치 기준을\n잔차 분포 기준으로]", TEAL),
             ("개선 2", "[실험·시각화·재현성\n중 하나와 기대 효과]", TEAL),
             ("ROS 2", "camera→base 체인\n= TF2 구조", NAVY)]
    shape(s, MSO_SHAPE.RECTANGLE, 1.0, y + 1.02, 11.35, 0.07, fill=TEAL_L)
    for i, (t, b, c) in enumerate(steps):
        cx = 1.85 + i * 3.22
        circle(s, cx, y + 1.06, 0.86, c)
        text(s, cx - 0.43, y + 0.82, 0.86, 0.5, str(i + 1), 21, True, WHITE,
             PP_ALIGN.CENTER)
        text(s, cx - 1.3, y + 1.68, 2.6, 0.5, t, 19, True, NAVY, PP_ALIGN.CENTER)
        text(s, cx - 1.42, y + 2.22, 2.84, 0.95, b, 13.5, False, GRAY,
             PP_ALIGN.CENTER, spacing=1.2)
        if i < 3:
            shape(s, MSO_SHAPE.RIGHT_ARROW, cx + 1.28, y + 0.88, 0.62, 0.36, fill=TEAL_M)
    rrect(s, 0.6, y + 3.5, 12.13, 0.95, fill=LIGHT, radius=0.1)
    text(s, 0.95, y + 3.5, 11.5, 0.95,
         "성분 순서 대응:  우리 코드 (w, x, y, z)  <->  ROS 2 (x, y, z, w)    ·    코드 위치: [ ]",
         16, True, NAVY, anchor=MSO_ANCHOR.MIDDLE)
    footer(s, 13)
    note(s, 13, "로드맵형. 지금→개선→확장을 한 축에 올려 개선의 방향성을 보이게 한다.")


def s14_backup(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    y = header(s, 14, "백업 · 질의 대비", "제출 전 마지막 점검",
               "발표에서는 건너뛰고, 질의 때만 꺼내세요. 종료 1분 전 신호, 초과분은 질의 시간에서 차감됩니다.")
    # 체크리스트 표
    rows = [("Restart & Run All 재현", "[결과]"), ("pytest 통과", "[  ] / [  ]"),
            ("시드 · 실험 조건 기록", "[위치]"), ("팀 로그 · 게이트 기록", "[위치]"),
            ("애니메이션 백업 그림", "[위치]"), ("빈칸 [ ] · 예시 문장 삭제", "☐")]
    rrect(s, 0.6, y + 0.1, 6.6, 3.95, fill=WHITE, line=TEAL_L, line_w=1.5,
          radius=0.05, shadow=True)
    for i, (a, b) in enumerate(rows):
        yy = y + 0.32 + i * 0.62
        if i:
            shape(s, MSO_SHAPE.RECTANGLE, 0.92, yy - 0.1, 5.96, 0.022, fill=LIGHT)
        text(s, 0.95, yy, 0.45, 0.42, "☐", 17, True, TEAL)
        text(s, 1.42, yy + 0.03, 3.9, 0.42, a, 14.5, False, NAVY)
        text(s, 5.35, yy + 0.03, 1.55, 0.42, b, 13.5, True, GRAY, PP_ALIGN.RIGHT)
    text(s, 7.6, y + 0.1, 5.15, 0.45, "질의 대비 3문 — 각 한 문장", 16, True, NAVY)
    qs = [("합성 순서의 근거는?", "[한 문장 답변]"),
          ("det=1이 왜 필요한가요?", "[한 문장 답변]"),
          ("오차 그래프를 어떻게 읽나요?", "[한 문장 답변]")]
    for i, (q, a) in enumerate(qs):
        yy = y + 0.68 + i * 1.12
        num_badge(s, 7.92, yy + 0.42, i + 1, fill=NAVY, d=0.56, size=17)
        text(s, 8.38, yy, 4.35, 0.45, q, 15.5, True, NAVY)
        text(s, 8.38, yy + 0.46, 4.35, 0.45, a, 13.5, False, GRAY)
    takeaway(s, "피드백 기록:  받은 지적을 '확인할 것 / 바꿀 것'으로 나눠 팀 로그 [위치]에 남기세요.",
             y=6.32)
    footer(s, 14)
    note(s, 14, "체크리스트+질의형. 백업 장은 정보 밀도를 높여도 되지만, "
                "발표 본편 장과 같은 밀도로 만들지 않는다.")


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    prs = Presentation()
    prs.slide_width = Inches(W); prs.slide_height = Inches(H)
    s01_cover(prs)
    s02_artifacts(prs)
    s03_roles(prs)
    s04_pipeline(prs)
    evidence_slide(
        prs, 5, "CH25 · 게이트 1",
        "[왕복만으로는 부족해, 앵커 점으로 방향까지 확인했습니다]",
        "변환 전후 그림에 base/camera 축과 범례를 표시하세요.",
        "변환 전후 3D 그림", "축 · 범례 · 시점 고정",
        [("[값]", "왕복 오차"), ("[기대 → 실제]", "앵커 점 방향 확인"),
         ("T_base_cam", "합성 순서 표기와 근거: [ ]")],
        "해석:  [예: 왕복이 맞아도 방향이 뒤집힐 수 있어, 앵커 점이 기대 방향으로 가는지 따로 봤습니다.]",
        "주장-근거형. 큰 그림이 주장을 증명하고, 지표 3개가 보조한다. "
        "질의 대비: '어느 좌표계에서 어느 좌표계로 옮겼나요?' 전원 한 문장.")
    s06_slerp(prs)
    s07_kabsch(prs)
    evidence_slide(
        prs, 8, "게이트 5 · 오차 평가",
        "[노이즈가 커질수록 오차가 커졌고, 점을 늘리면 줄었습니다]",
        "숫자만 읽지 말고 조건 변화와 오차 변화의 인과를 말하세요.",
        "오차 그래프", "노이즈 · 점 개수 · 시드 표기",
        [("[조건 → 오차]", "노이즈별 오차 경향"),
         ("[전 → 후]", "이상치 제거 전후 비교와 기준"),
         ("한계 2개", "[주축 흔들림 / 대응점 민감도 등]")],
        "한 문장:  [조건을 바꿨을 때 오차가 어떻게 달라졌고, 그래서 무엇을 조심해야 하는지]",
        "데이터+인사이트형. 그래프 제목이 아니라 슬라이드 제목이 결론이다. "
        "이상치 기준과 이유를 지표로 분리한다.")
    s09_timeline(prs)
    s10_collab(prs)
    s11_demo(prs)
    s12_limits(prs)
    s13_roadmap(prs)
    s14_backup(prs)
    path = OUT / "미니프로젝트_발표자료_템플릿_KO.pptx"
    prs.save(path)
    print(f"slides={len(prs.slides.__iter__.__self__._sldIdLst)} minutes=10+backup path={path}")


if __name__ == "__main__":
    build()
