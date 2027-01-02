#!/usr/bin/env python3
"""data/ 의 내용으로 완성된 홈페이지를 site/ 폴더에 만듭니다.

사용법:  python3 build.py
음료를 추가하려면 data/drinks/ 에 json, assets/photos/ 에 같은 id 의 사진을 넣고 다시 실행하세요.
"""
import glob, hashlib, html, json, os, re, shutil
from urllib.parse import quote

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "site")
SITE_URL = (os.environ.get("SITE_URL") or "").rstrip("/")


def load(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        return json.load(f)


SITE = load("data/site.json")
# 방문자 통계(goatcounter.com). site.json 의 goatcounter 를 비우면 꺼짐
COUNTER = (f'\n<script data-goatcounter="https://{SITE["goatcounter"]}.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>'
           if SITE.get("goatcounter") else "")
VIDEOS = sorted(load("data/videos.json"), key=lambda v: v["published"], reverse=True)
INTRO = load("data/intro.json")
COMMENTS = load("data/comments.json")  # 댓글 칸 문구와, 읽어 보고 올린 댓글
SUL_INTRO = load("data/sul_intro.json")  # 술 첫 화면 소개 영상
QUIZZES = [load("data/quiz-sujeonggwa.json"), load("data/quiz-omija.json"), load("data/quiz.json")]  # 맨 앞이 홈 화면 띠에 나오는 최신 퀴즈
SIGNUP = load("data/signup.json")
TRAD = load("data/tradition.json")  # 전통 배경과 전통 사진 칸
# 첫 화면 경회루: 방문자 시계로 계절과 낮(6:00~17:59)·밤(18:00~5:59) 사진을 고름. 화면이 깜빡이지 않게 맨 처음에 정하고,
# 보고 있는 동안 바뀌는 일은 assets/site.js 10) 이 맡음
DAY = """<script>function skyKey(t){var d=new Date(t),h=d.getHours();return["winter","spring","summer","autumn"][Math.floor((d.getMonth()+1)%12/3)]+(h>5&&h<18?"-day":"-night")}
(function(r,k){r.dataset.sky=k;r.classList.toggle("day",k.slice(-3)=="day")})(document.documentElement,skyKey(Date.now()))</script>\n"""
MOVED = {"subak-hwachae": "hwachae", "nokcha": "index"}  # 없어진 페이지 주소로 오면 새 페이지로 보냄
KIT = re.sub(r"\D", "", str(os.environ.get("KIT_FORM") or SITE.get("kit_form", "")))  # Kit 폼 번호. 비어 있으면 메일 신청 칸이 안 나옴
DRINKS = [load(p) for p in sorted(glob.glob(os.path.join(ROOT, "data/drinks/*.json")))]
SUL = [load(p) for p in sorted(glob.glob(os.path.join(ROOT, "data/sul/*.json")))]  # 알코올이 들어간 음료. 첫 화면에는 안 나오고 술 코너(sul.html)에만 나옴
SUL_UI = load("data/sul_ui.json")
PLACES = load("data/places.json")  # 직접 가서 마시거나 볼 수 있는 곳
CRAFT = load("data/craft.json")  # 실제로 만드는 과정이 담긴 다른 채널의 영상
YT = f'https://www.youtube.com/@{SITE["youtube_handle"]}'
SUBSCRIBE = YT + "?sub_confirmation=1"
IG = f'https://www.instagram.com/{SITE["instagram"]}/'
e = lambda s: html.escape(str(s), quote=True)

UI = {
    "en": {
        "home_title": "What do people drink in Korea? | Sippy Hamster",
        "home_meta": "Meet {n} Korean drinks, from sikhye and omija to ssanghwa-cha and sungnyung. What they taste like, the story behind them and how to order them in Korean.",
        "h1a": "What do people", "h1b": "drink in Korea?",
        "lead": "Meet Korean drinks one at a time, in videos of about 30 seconds. Then come and taste them here.",
        "watch": "Watch on YouTube", "follow": "Follow on Instagram", "subscribe": "Subscribe",
        "pick": "Pick a drink", "later": "Coming soon", "latest": "Fresh from the channel", "all": "See every video on YouTube",
        "order_h": "Order it in Korean", "order_p": "Choose a drink and how many. Add “juseyo” and you have a polite order.",
        "drink": "Drink", "many": "How many cups?", "nums": ["One cup", "Two cups", "Three cups"], "many_bowl": "How many bowls?", "bowls": ["One bowl", "Two bowls", "Three bowls"], "listen": "Hear it", "copy": "Copy it", "copied": "Copied",
        "please": "{n} of {d}, please", "voice": "Computer-generated voice", "voice_by": "Order voice", "side": "Which one would you try first?",
        "side_p": "The quick version, before you travel or shop.",
        "cols": {"taste": "Taste", "served": "Served", "alcohol": "Alcohol", "allergens": "Contains", "where": "Try it at"},
        "bye_h": "New drinks are on the way", "bye_p": "Subscribe and you will meet the next one first.",
        "videos_of": "{} in short videos", "playlist": "Play the whole {} series",
        "soon_h": "The {} videos are coming soon", "soon_p": "Subscribe and you will see them first.",
        "next": "Next drink", "sources": "Where we checked", "credits": "Photo credits", "home": "All drinks",
        "guide": "{} ({}): what it is and how to order it | Sippy Hamster", "say": "Say it like this",
        "adult": "Contains alcohol. For adults only.", "skip": "Skip to content",
        "credits_p": "The photos below were cropped, and the sikhye and makgeolli photos were also colour-adjusted. Edited versions of the Creative Commons photos are shared under the same licences. Video thumbnails are from our own channel; photo credits for each video are in its YouTube description.",
        "contact": "Work with us",
        "later_p": "Their videos are on the way. Tap a drink to read its story first.",
        "intro": "Drinks of Korea, a one-minute tour", "sound": "Turn sound on", "more": "Show all {n} drinks",
        "intro_h": "Intro video on the home page", "intro_p": "The video uses the same photos as above. They were cropped and colour-adjusted.",
        "music": "Music", "intro_lic": "The video is shared under {}.",
    },
    "ko": {
        "home_title": "한국에는 어떤 음료가 있을까? | Sippy Hamster",
        "home_meta": "식혜, 오미자, 쌍화차, 숭늉까지 한국 음료 {n}가지를 만나 보세요. 맛과 이야기, 주문하는 말까지 알려 드려요.",
        "h1a": "한국에는 어떤", "h1b": "음료가 있을까?",
        "lead": "한국 음료를 30초 안팎의 영상으로 하나씩 만나 보세요. 그리고 직접 맛보러 오세요.",
        "watch": "유튜브에서 보기", "follow": "인스타그램 팔로우", "subscribe": "구독하기",
        "pick": "음료를 골라 보세요", "later": "곧 만나요", "latest": "새로 올라온 영상", "all": "유튜브에서 전체 영상 보기",
        "order_h": "한국어로 주문해 봐요", "order_p": "음료와 수량을 고르고 “주세요”만 붙이면 공손한 주문이 돼요.",
        "drink": "음료", "many": "몇 잔?", "nums": ["한 잔", "두 잔", "세 잔"], "many_bowl": "몇 그릇?", "bowls": ["한 그릇", "두 그릇", "세 그릇"], "listen": "들어 보기", "copy": "복사하기", "copied": "복사했어요",
        "please": "", "voice": "컴퓨터로 만든 음성이에요", "voice_by": "주문 음성", "side": "무엇부터 마셔 볼까요?",
        "side_p": "여행이나 장보기 전에 한눈에 비교해 보세요.",
        "cols": {"taste": "맛", "served": "온도", "alcohol": "알코올", "allergens": "알레르기", "where": "마실 곳"},
        "bye_h": "다음 음료도 준비하고 있어요", "bye_p": "구독하면 가장 먼저 만날 수 있어요.",
        "videos_of": "짧은 영상으로 만나는 {}", "playlist": "{} 시리즈 이어 보기",
        "soon_h": "{} 영상, 곧 만나요", "soon_p": "구독하면 가장 먼저 볼 수 있어요.",
        "next": "다음 음료", "sources": "참고한 자료", "credits": "사진 출처", "home": "음료 전체",
        "guide": "{0}{2} 어떤 음료일까? 맛과 이야기, 주문법 | Sippy Hamster", "say": "이렇게 말해요",
        "adult": "알코올이 들어 있어요. 성인만 마실 수 있어요.", "skip": "본문으로 건너뛰기",
        "credits_p": "아래 사진은 알맞게 잘라 썼고, 식혜와 막걸리 사진은 색도 보정했어요. 크리에이티브 커먼즈 사진의 편집본에는 원본과 같은 라이선스가 적용돼요. 영상 썸네일은 저희 채널의 것이고, 영상에 쓴 사진의 출처는 각 유튜브 설명란에 있어요.",
        "contact": "협업 문의",
        "later_p": "영상은 준비하고 있어요. 음료를 누르면 이야기를 먼저 읽을 수 있어요.",
        "intro": "1분 만에 보는 한국 음료", "sound": "소리 켜기", "more": "{n}가지 모두 보기",
        "intro_h": "첫 화면 소개 영상", "intro_p": "위와 같은 사진을 잘라 내고 색을 보정해 썼어요.",
        "music": "음악", "intro_lic": "이 영상에는 {} 라이선스가 적용돼요.",
    },
}
UI.update(load("data/ui_more.json"))  # 일본어, 중국어 간체(zh)와 번체(zht)
# 인도네시아어(id)와 힌디어(hi)는 data/tr/ 에 "영어 문장 → 번역"으로 따로 둠. 번역이 없는 문장은 영어로 나오므로 새 음료를 넣어도 멈추지 않음
TR = {c_: load(f"data/tr/{c_}.json") for c_ in ("id", "hi", "es", "tl", "ms", "vi", "ar", "bn")}
NO_SUL = {"es", "tl", "ms", "vi", "ar", "bn"}  # 술 코너를 아직 번역하지 않은 언어. 술 메뉴를 누르면 영어 술 코너로 감
LOOK = {"id": "21+", "hi": "25+"}  # 술 규정이 엄격한 나라의 언어와 메뉴에 붙는 나이. 술 코너가 "구경만" 모드로 나옴: 안내 창이 먼저 뜨고, 주문하는 말·파는 곳·양조장이 직접 만든 영상은 빠지고, 검색에도 안 나옴
# 다른 언어로 보더라도 기기의 시간대가 아래 나라면 "구경만" 모드로 바뀜 (html 에 look 이 붙고 no-look 칸이 숨음)
STRICT = ("Asia/Kolkata Asia/Calcutta Asia/Jakarta Asia/Pontianak Asia/Makassar Asia/Ujung_Pandang Asia/Jayapura Asia/Kuala_Lumpur Asia/Kuching Asia/Brunei Asia/Bangkok "
          "Asia/Dhaka Asia/Dacca Asia/Karachi Asia/Colombo Indian/Maldives Asia/Kabul Asia/Tehran Asia/Baghdad Asia/Riyadh Asia/Kuwait Asia/Bahrain Asia/Qatar Asia/Dubai Asia/Muscat Asia/Aden Asia/Amman "
          "Europe/Istanbul Asia/Istanbul Africa/Cairo Africa/Tripoli Africa/Algiers Africa/Tunis Africa/Casablanca Africa/Khartoum Africa/Mogadishu Africa/Nouakchott Africa/Djibouti")
MISSING = set()


def tr(x, lang, note):
    """note 가 "all" 이면 모든 언어, "sul" 이면 술 코너가 있는 언어에서만 빠진 번역을 기록"""
    if isinstance(x, str):
        if x not in TR[lang]["text"] and (note == "all" or note == "sul" and lang not in NO_SUL) and re.search(r"[A-Za-z]{2}", x):
            MISSING.add(f"[{lang}] {x}")
        return TR[lang]["text"].get(x, x)
    if isinstance(x, list):
        return [tr(v, lang, note) for v in x]
    return {k: tr(v, lang, note) for k, v in x.items()} if isinstance(x, dict) else x


def fill(o, note="all"):
    """en 과 ko 가 함께 있는 곳마다 id, hi 를 채움"""
    if isinstance(o, dict):
        if "en" in o and "ko" in o:
            for c in TR:
                o.setdefault(c, tr(o["en"], c, note))
        else:
            for v in o.values():
                fill(v, note)
    elif isinstance(o, list):
        for v in o:
            fill(v, note)


COUNT = {"h": {"en": "Visitor count", "ko": "방문자 수 세기", "ja": "訪問数の集計", "zh": "访问统计", "zht": "造訪統計"},
         "blur": {"en": "In some countries the brand names on liquor photos are blurred.", "ko": "어떤 나라에서는 술 사진의 상표를 흐리게 보여 줘요.", "ja": "一部の国では、お酒の写真の商品名をぼかして表示します。", "zh": "在部分国家，酒类照片上的品牌名会做模糊处理。", "zht": "在部分國家，酒類照片上的品牌名會做模糊處理。"},
         "p": {"en": "Visits are counted with GoatCounter. It uses no cookies and does not store who you are.", "ko": "방문자 수는 GoatCounter로 세요. 쿠키를 쓰지 않고, 누구인지 저장하지 않아요.",
               "ja": "訪問数はGoatCounterで数えています。Cookieは使わず、だれが見たかは保存しません。", "zh": "访问次数由 GoatCounter 统计。它不使用 Cookie，也不保存你的身份。", "zht": "造訪次數由 GoatCounter 統計。它不使用 Cookie，也不儲存你的身分。"}}
for k_, o_ in COMMENTS["ui"].items():
    fill(o_, "sul" if k_ in ("ask_sul", "more_sul") else "all")
for o_ in (UI, TRAD, QUIZZES, DRINKS, VIDEOS):
    fill(o_)
for o_ in (SUL, SUL_UI, SUL_INTRO, CRAFT, COUNT):
    fill(o_, "sul")
for o_ in (SIGNUP, PLACES):  # 안 보이는 칸이 섞여 있어 빠진 번역을 세지 않음
    fill(o_, "")
for c_ in TR:
    UI[c_].update(TR[c_]["ui"])
for d_ in DRINKS:
    if d_["id"] in TR["hi"]["say"]:
        d_["say_hi"] = TR["hi"]["say"][d_["id"]]
for u_ in UI.values():
    for k_ in ("home_meta", "more"):
        u_[k_] = u_[k_].replace("{n}", str(len(DRINKS)))
eun = lambda w: "은" if (ord(w[-1]) - 0xAC00) % 28 else "는"  # 숭늉은, 식혜는
# (코드, 메뉴에 보이는 이름, html 언어 태그, 폴더)
LANGS = [("en", "English", "en", ""), ("ko", "한국어", "ko", "ko/"), ("ja", "日本語", "ja", "ja/"), ("zh", "简体中文", "zh-Hans", "zh/"),
         ("zht", "繁體中文", "zh-Hant", "zh-hant/"), ("es", "Español", "es", "es/"), ("tl", "Filipino", "fil", "fil/"), ("id", "Indonesia", "id", "id/"), ("ms", "Melayu", "ms", "ms/"),
         ("vi", "Tiếng Việt", "vi", "vi/"), ("hi", "हिन्दी", "hi", "hi/"), ("bn", "বাংলা", "bn", "bn/"), ("ar", "العربية", "ar", "ar/")]
TAG = {c: t for c, _, t, _ in LANGS}
KO_NUM = ["한 잔", "두 잔", "세 잔"]
RO_NUM = {"en": ["han jan", "du jan", "se jan"], "ja": ["ハン ジャン", "トゥ ジャン", "セ ジャン"], "hi": ["हान जान", "दू जान", "से जान"]}
KO_BOWL = ["한 그릇", "두 그릇", "세 그릇"]  # 음료 파일에 "bowl": true 가 있으면 잔 대신 그릇으로 셈
RO_BOWL = {"en": ["han geureut", "du geureut", "se geureut"], "ja": ["ハン グルッ", "トゥ グルッ", "セ グルッ"], "hi": ["हान गरुत", "दू गरुत", "से गरुत"]}
JUSEYO = {"en": "juseyo", "ja": "ジュセヨ", "hi": "जुसेयो"}
ro_num = lambda lang: RO_NUM.get(lang, RO_NUM["en"])
juseyo = lambda lang: JUSEYO.get(lang, JUSEYO["en"])
short = lambda d, lang: re.sub(r"（.*?）| \(.*?\)", "", d["name"][lang])  # 괄호 속 읽는 법을 뺀 이름
say = lambda d, lang: d.get("say_" + lang, d["say"])


def clean(title):
    """제목 끝의 이모지를 정리"""
    t = re.sub(r"[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u200D]+", "", title)
    return re.sub(r"\s+", " ", t).strip()


def video_card(v, lang, up):
    t = clean(v["title"].get(lang) or (v["title"].get("zh") if lang == "zht" else "") or v["title"]["en"])
    vid = e(v["id"])
    local = f"assets/thumbs/{v['id']}.jpg"
    fb = f' data-local="{up}{local}"' if os.path.exists(os.path.join(ROOT, local)) else ""
    return (f'<li><a class="short" href="https://www.youtube.com/shorts/{vid}" target="_blank" rel="noopener">'
            f'<span class="frame"><img src="https://i.ytimg.com/vi/{vid}/sardefault.jpg" data-id="{vid}"{fb} alt="" width="270" height="480" loading="lazy"></span>'
            f'<span class="short-title">{e(t)}</span></a></li>')


def photo(d, up, eager=False, small=True, lang=""):
    """small: 작은 동그라미에는 assets/photos/s/ 의 240px 사진을 써서 빨리 뜨게 함"""
    load_ = "" if eager else ' loading="lazy"'
    small = small and os.path.exists(os.path.join(ROOT, f"assets/photos/s/{d['id']}.jpg"))
    size = 240 if small else 720
    path, alt = f'{"s/" if small else ""}{d["id"]}.jpg', ""
    if os.path.exists(os.path.join(ROOT, "assets/photos/look", path)):  # 술 상표를 흐리게 한 사진. 구경만 모드에서 씀
        if lang in LOOK:
            path = "look/" + path
        else:
            alt = f' data-look-src="{up}assets/photos/look/{path}"'
    return f'<img src="{up}assets/photos/{path}"{alt} alt="" width="{size}" height="{size}"{load_}>'


sul_page = lambda lang: ("../" if lang in NO_SUL else "") + "sul.html"


def layout(lang, slug, title, meta, body, image="assets/share.jpg", ld=None, sul=False):
    u = UI[lang]
    up = "" if lang == "en" else "../"
    page = "" if slug == "index.html" else slug
    look = sul and lang in LOOK
    langs = [x for x in LANGS if not (sul and (x[0] in LOOK or x[0] in NO_SUL))]  # 구경만 모드인 페이지는 검색에 알리지 않음
    path = {c: folder + page for c, _, _, folder in LANGS}
    menu = "".join(
        f'<li><a href="{up}{folder}{"index.html" if sul and c in NO_SUL else slug}" hreflang="{t}" lang="{t}"{" aria-current=page" if c == lang else ""}>{n}</a></li>'
        for c, n, t, folder in LANGS)
    seo = ""
    if look:
        seo = '<meta name="robots" content="noindex">\n'
    elif SITE_URL:
        seo = (f'<link rel="canonical" href="{SITE_URL}/{path[lang]}">\n'
               + "".join(f'<link rel="alternate" hreflang="{t}" href="{SITE_URL}/{path[c]}">\n' for c, _, t, _ in langs) +
               f'<link rel="alternate" hreflang="x-default" href="{SITE_URL}/{path["en"]}">\n'
               f'<meta property="og:url" content="{SITE_URL}/{path[lang]}">\n')
    if slug == "index.html" and SITE.get("google_verify"):  # 구글 서치 콘솔 소유권 확인. 지우면 등록이 풀림
        seo += f'<meta name="google-site-verification" content="{e(SITE["google_verify"])}">\n'
    img = f"{SITE_URL}/{image}" if SITE_URL else up + image
    ldtag = ""
    if ld:
        ldtag = '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace("<", "\\u003c") + "</script>\n"
    mail = f'<p class="contact">{u["contact"]} <a href="mailto:{e(SITE["email"])}">{e(SITE["email"])}</a></p>' if SITE.get("email") else ""
    if mail and u.get("fix"):  # 원어민이 어색한 번역을 알려 줄 수 있게
        mail += f'<p class="contact"><a href="mailto:{e(SITE["email"])}?subject=Sippy%20Hamster%20translation%20({lang})">{u["fix"]}</a></p>'
    privacy_link = f'<li><a href="privacy.html">{e(SIGNUP[lang]["more"])}</a></li>' if KIT else ""
    more_css = f'\n<link rel="stylesheet" href="{up}assets/fonts-{lang}.css">' if lang in ("ja", "zh", "zht", "hi", "es", "vi", "bn", "ar") else ""
    s = SUL_UI
    cats = "".join(f'<li><a href="{h}"{" class=on" if sul == x else ""}{" aria-current=page" if slug == h else ""}>{s["cats"][lang][i]}{f"<small>{LOOK.get(lang, '19+')}</small>" if x else ""}</a></li>'
                   for i, (h, x) in enumerate((("index.html", False), (sul_page(lang), True))))
    cats = f'<ul class="cats">{cats}</ul>\n'
    if sul:
        cats += f'<p class="look-bar">{e(s["look_bar"][lang])}</p>\n'
    sul_link = f'<li><a href="{sul_page(lang)}">{e(s["home"][lang])}</a></li>'
    gate = zone = ""
    if sul:  # 나이 확인 창. 스스로 답하는 방식이고, 한 번 답하면 그 브라우저에서는 다시 묻지 않음. data-look 은 구경만 모드일 때 바뀔 문구
        say_ = lambda k, l: e(s[l][lang]) if look else e(s[k][lang])
        alt = lambda l: "" if look else f' data-look="{e(s[l][lang])}"'
        gate = (f'<dialog id="age" aria-labelledby="age-h"><img src="{up}assets/sippy.jpg" alt="" width="96" height="96"><h2 id="age-h"{alt("look_h")}>{say_("gate_h", "look_h")}</h2><p{alt("look_p")}>{say_("gate_p", "look_p")}</p>'
                f'<p class="actions"><button class="btn dark" type="button" id="age-yes"{alt("look_yes")}>{say_("yes", "look_yes")}</button><a class="btn ghost" href="index.html">{e(s["no"][lang])}</a></p></dialog>\n')
        if not look:
            zone = f'''<script>try{{if("{STRICT}".split(" ").includes(Intl.DateTimeFormat().resolvedOptions().timeZone))document.documentElement.classList.add("look")}}catch(e){{}}</script>\n'''
    return f'''<!DOCTYPE html>
<html lang="{TAG[lang]}"{" dir=rtl" if lang == "ar" else ""}{" class=look" if look else ""}>
<head>
<meta charset="utf-8">
{DAY}{zone}<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(meta)}">
<meta name="theme-color" content="#2a1560">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Sippy Hamster">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(meta)}">
<meta property="og:image" content="{img}">
<meta name="twitter:card" content="summary_large_image">
{seo}<link rel="icon" href="{up}assets/icon.png">
<link rel="apple-touch-icon" href="{up}assets/icon.png">
<link rel="stylesheet" href="{up}assets/style.css">{more_css}
{ldtag}</head>
<body>
<a class="skip" href="#main">{u["skip"]}</a>
<header class="top">
  <a class="brand" href="index.html"><img src="{up}assets/sippy.jpg" alt="" width="40" height="40">Sippy Hamster</a>
  <nav>
    <details class="langs"><summary>{dict((c, n) for c, n, _, _ in LANGS)[lang]}</summary><ul>{menu}</ul></details>
    <a class="btn small" href="{SUBSCRIBE}" target="_blank" rel="noopener">{u.get("subscribe_short", u["subscribe"])}</a>
  </nav>
</header>
{cats}<main id="main">
{body}
</main>
<footer class="foot">
  <img src="{up}assets/sippy.jpg" alt="" width="120" height="120" loading="lazy">
  <div>
    <h2>{u["bye_h"]}</h2>
    <p>{u["bye_p"]}</p>
    <p class="actions"><a class="btn" href="{SUBSCRIBE}" target="_blank" rel="noopener">{u["subscribe"]}</a>
    <a class="btn line" href="{IG}" target="_blank" rel="noopener">{u["follow"]}</a></p>
    {mail}<p class="about-art">{e(TRAD["ui"][lang]["foot"])}</p><ul class="links"><li><a href="index.html">{u["home"]}</a></li>{sul_link}<li><a href="credits.html">{u["credits"]}</a></li>{privacy_link}</ul>
  </div>
</footer>
{gate}<script src="{up}assets/site.js" defer></script>{COUNTER}
</body>
</html>
'''


def order_widget(lang):
    u = UI[lang]
    d0 = DRINKS[0]
    label = lambda d: d["name"][lang] if lang == "ko" else f'{d["name"][lang]} ({d["name"]["ko"]})'
    drinks = "".join(
        f'<option value="{e(d["hangul"])}" data-id="{d["id"]}"{" data-bowl" if d.get("bowl") else ""} data-say="{e(say(d, lang))}" data-name="{e(d["name"][lang].lower())}">{e(label(d))}</option>'
        for d in DRINKS)
    nums = "".join(
        f'<label><input type="radio" name="num" value="{KO_NUM[i]}" data-say="{ro_num(lang)[i]}" data-name="{n}" data-bowl="{KO_BOWL[i]}|{RO_BOWL.get(lang, RO_BOWL["en"])[i]}|{u["bowls"][i]}"{" checked" if i == 0 else ""}><span>{n}</span></label>'
        for i, n in enumerate(u["nums"]))
    meaning = u["please"].format(n=u["nums"][0], d=d0["name"][lang].lower())
    return f'''<section class="order" aria-labelledby="order-h">
  <div class="wrap">
    <div class="order-pick">
      <h2 id="order-h">{u["order_h"]}</h2>
      <p>{u["order_p"]}</p>
      <form id="order" data-please="{e(u["please"])}" data-juseyo="{juseyo(lang)}" data-voice="{"" if lang == "en" else "../"}assets/voice/">
        <label class="pick"><b>{u["drink"]}</b><select name="drink" autocomplete="off">{drinks}</select></label>
        <fieldset><legend data-bowl="{u["many_bowl"]}">{u["many"]}</legend><div class="chips">{nums}</div></fieldset>
      </form>
    </div>
    <div class="bubble">
      <p aria-live="polite"><span class="ko" lang="ko" id="o-ko">{d0["hangul"]} {KO_NUM[0]} 주세요!</span>
      <span class="ro" id="o-ro">{say(d0, lang)} {ro_num(lang)[0]} {juseyo(lang)}</span>
      <span class="mean" id="o-mean">{e(meaning)}</span></p>
      <p class="actions"><button class="btn small dark hear" type="button" id="o-play" hidden><svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path d="M4 9v6h4l5 4V5L8 9H4z" fill="currentColor"/><path d="M16 8.5a5 5 0 0 1 0 7M18.6 6a8.5 8.5 0 0 1 0 12" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>{u["listen"]}</button>
      <button class="btn small ghost" type="button" id="o-copy" data-done="{u["copied"]}" hidden>{u["copy"]}</button></p>
      <p class="voice-note">{u["voice"]}</p>
    </div>
  </div>
</section>'''


def signup(lang):
    """새 음료 메일 알림 신청 칸. data/site.json 의 kit_form 에 번호가 있을 때만 나옴"""
    if not KIT:
        return ""
    s = SIGNUP[lang]
    up = "" if lang == "en" else "../"
    return f'''
<section class="signup wrap" aria-labelledby="mail-h">
  <img src="{up}assets/sippy.jpg" alt="" width="150" height="150" loading="lazy">
  <div>
    <h2 id="mail-h">{e(s["h"])}</h2>
    <p>{e(s["p"])}</p>
    <form action="https://app.kit.com/forms/{KIT}/subscriptions" method="post" target="_blank">
      <label class="mail"><b>{e(s["label"])}</b><input type="email" name="email_address" autocomplete="email" required></label>
      <label class="agree"><input type="checkbox" required><span>{e(s["agree"])}</span></label>
      <button class="btn dark" type="submit">{e(s["btn"])}</button>
    </form>
    <p class="fine">{e(s["after"])} <a href="privacy.html">{e(s["more"])}</a></p>
  </div>
</section>'''


def tradition(lang):
    """전통 문화 사진 칸. 내용은 data/tradition.json"""
    t = TRAD["ui"][lang]
    up = "" if lang == "en" else "../"
    sub = lambda c: "" if lang == "ko" else f' <span lang="ko">{e(c["name"]["ko"])}</span>'
    cards = "".join(
        f'<li><img src="{up}assets/tradition/{c["id"]}.jpg" alt="" width="640" height="800" loading="lazy">'
        f'<div><h3>{e(c["name"][lang])}{sub(c)}</h3><p>{e(c["text"][lang])}</p></div></li>' for c in TRAD["cards"])
    return f'''<section class="trad" aria-labelledby="trad-h">
  <div class="wrap">
    <h2 id="trad-h">{e(t["h"])}</h2>
    <p class="under">{e(t["p"])}</p>
    <ul>{cards}</ul>
  </div>
</section>
'''


def privacy(lang):
    s = SIGNUP[lang]
    mail = f' <a href="mailto:{e(SITE["email"])}">{e(SITE["email"])}</a>'
    rows = "".join(f"<div><dt>{e(k)}</dt><dd>{e(v)}{mail if i == len(s['rows']) - 1 else ''}</dd></div>" for i, (k, v) in enumerate(s["rows"]))
    return layout(lang, "privacy.html", f'{s["title"]} | Sippy Hamster', s["p"], f'<section class="privacy wrap"><h1>{e(s["title"])}</h1><dl>{rows}</dl></section>')


def compare(drinks, lang):
    """비교표"""
    cols, up = UI[lang]["cols"], "" if lang == "en" else "../"
    rows = ""
    for d in drinks:
        cells = "".join(f'<td{" class=no-look" if k == "where" else ""} data-label="{e(cols[k])}">{e(d["facts"][k][lang])}</td>' for k in cols)
        rows += f'<tr data-region="{d.get("region", "")}"><th scope="row"><a href="{d["id"]}.html">{photo(d, up, lang=lang)}<span>{e(short(d, lang))}</span></a></th>{cells}</tr>'
    heads = "".join(f'<th scope="col"{" class=no-look" if k == "where" else ""}>{e(c)}</th>' for k, c in cols.items())
    return (f'<table class="compare" id="compare"><thead><tr><td></td>{heads}</tr></thead>'
            f'<tbody>{rows}</tbody></table>')


def intro_video(lang, v, label):
    """첫 화면 소개 영상. 움직임은 assets/site.js 4)"""
    up = "" if lang == "en" else "../"
    return f'''<div class="intro">
      <video id="intro" src="{up}{v["file"]}" poster="{up}{v["poster"]}" width="1280" height="720" muted loop playsinline controls preload="metadata" aria-label="{e(label)}"></video>
      <button class="btn small" type="button" id="intro-sound" hidden>{UI[lang]["sound"]}</button>
    </div>'''


def video_note(lang, key):
    """소개 영상 아래의 안내 한 줄"""
    u = COMMENTS["ui"]
    return f'<p class="intro-note wrap"><span>{e(u[key][lang])}</span>{f"""<a href="#comments">{e(u["go"][lang])}</a>""" if COMMENTS["form"]["url"] else ""}</p>'


def comments(lang, page, ask, pages=None):
    """댓글 칸. 보내는 움직임은 assets/site.js 8)"""
    f, u = COMMENTS["form"], {k: v[lang] for k, v in COMMENTS["ui"].items()}
    if not f["url"]:
        return ""
    names = {d["id"]: short(d, lang) for d in DRINKS + SUL}
    items = ""
    for c in sorted((c for c in COMMENTS["list"] if c["page"] in (pages or {page})), key=lambda c: c["date"], reverse=True)[:40]:
        about = f' <small>{e(names[c["page"]])}</small>' if c["page"] != page and c["page"] in names else ""
        reply = f'<div class="c-reply"><b>Sippy Hamster</b><p dir="auto">{e(c["reply"])}</p></div>' if c.get("reply") else ""
        items += f'<li><p class="c-who"><b dir="auto">{e(c.get("name") or u["anon"])}</b>{about} <time datetime="{e(c["date"])}">{e(c["date"])}</time></p><p dir="auto">{e(c["text"])}</p>{reply}</li>'
    return f'''<section class="comments wrap" id="comments" aria-labelledby="c-h">
  <div class="c-form"><h2 id="c-h">{e(u["h"])}</h2><p>{e(ask)}</p>
    <form action="{e(f["url"])}" method="post" target="_blank" data-sending="{e(u["sending"])}" data-sent="{e(u["sent"])}" data-fail="{e(u["fail"])}">
      <label><b>{e(u["text"])}</b><textarea name="{f["text"]}" rows="4" maxlength="500" required></textarea></label>
      <label><b>{e(u["name"])}</b><input name="{f["name"]}" maxlength="30" autocomplete="off"></label>
      <label class="c-trap" aria-hidden="true">Website<input name="website" tabindex="-1" autocomplete="off"></label>
      <input type="hidden" name="{f["page"]}" value="{e(lang)} {e(page)}">
      <button class="btn dark" type="submit">{e(u["send"])}</button>
      <p class="c-said" role="status"></p>
    </form>
    <p class="fine">{e(u["note"])}</p></div>
  <div class="c-list">{f"<ul>{items}</ul>" if items else f"""<p class="c-empty">{e(u["empty"])}</p>"""}</div>
</section>
'''


def sul_home(lang):
    """술 코너. 술은 data/sul/, 문구는 data/sul_ui.json"""
    s = {k: v[lang] for k, v in SUL_UI.items() if lang in v}
    up = "" if lang == "en" else "../"
    groups = ""
    for g in ("brew", "distil", "fruit"):
        cards = "".join(f'<li data-region="{d["region"]}"><a href="{d["id"]}.html">{photo(d, up, lang=lang)}<b>{e(short(d, lang))}</b><span>{e(d["kind"][lang])}</span>'
                        f'{"<small>" + e(SUL_UI["kinds"][d["photo_kind"]][lang]) + "</small>" if d.get("photo_kind") else ""}</a></li>' for d in SUL if d["group"] == g)
        groups += f'<section class="wrap sul-group"><h2>{e(s[g + "_h"])}</h2><p>{e(s[g + "_p"])}</p><ul class="later">{cards}</ul></section>'
    count = lambda k: sum(1 for d in SUL if not k or d["region"] == k)
    chips = "".join(f'<button type="button" data-region="{k}" aria-pressed="{"false" if k else "true"}">{e(v[lang])} <small>{count(k)}</small></button>' for k, v in SUL_UI["regions"].items() if count(k))
    pick = f'<div class="wrap regions" id="regions" hidden><p id="reg-h">{e(s["pick"])}</p><div role="group" aria-labelledby="reg-h">{chips}</div></div>'
    ids = {d["id"] for d in SUL}
    vids = "".join(video_card(v, lang, up) for v in VIDEOS if v.get("drink") in ids)
    clips = f'<section class="block wrap"><div class="head"><h2>{UI[lang]["latest"]}</h2></div><ul class="shorts">{vids}</ul></section>' if vids else ""
    tips = "".join(f"<section><h3>{e(h)}</h3><p>{e(p)}</p></section>" for h, p in s["man"])
    body = f'''<section class="hero sul">
  <div class="wrap top-row">
    {intro_video(lang, SUL_INTRO, SUL_INTRO["label"][lang])}
    <div class="hero-copy sul-top"><h1><span class="stick">{e(s["h1a"])}</span> <span class="stick sun">{e(s["h1b"])}</span></h1>
    <p class="lead">{e(s["lead"])}</p><p class="adult">{UI[lang]["adult"]}</p></div>
  </div>
  {video_note(lang, "more_sul")}
  <p class="place wrap">{e(TRAD["ui"][lang]["hero"])}</p>{pick}{groups}
</section>
{clips}<section class="block wrap"><div class="head"><h2>{e(s["side"])}</h2></div>{compare(SUL, lang)}<p class="more"><button class="btn dark" type="button" id="more" hidden>{e(s["more"].replace("{n}", str(len(SUL))))}</button></p></section>
<section class="block wrap"><div class="head"><h2>{e(s["man_h"])}</h2></div><div class="tips">{tips}</div></section>
{comments(lang, "sul", COMMENTS["ui"]["ask_sul"][lang], {"sul"} | ids)}'''
    return layout(lang, "sul.html", s["title"], s["meta"].replace("{n}", str(len(SUL))), body, sul=True)


def home(lang):
    u = UI[lang]
    up = "" if lang == "en" else "../"
    # 영상이 있는 음료는 크게, 아직 없는 음료는 "곧 만나요"로. 영상이 올라오면 저절로 옮겨 감
    ready = {v.get("drink") for v in VIDEOS}
    circle = lambda d, big=False: (f'<li><a href="{d["id"]}.html">{photo(d, up, eager=big, small=not big)}<b>{e(d["name"][lang])}</b>'
                        f'<span>{e(d["kind"][lang])}</span></a></li>')
    now = [d for d in DRINKS if d["id"] in ready]
    later = [d for d in DRINKS if d["id"] not in ready]
    circles = ""
    if now:
        circles += f'<ul class="circles n{min(len(now), 3)}" aria-label="{u["pick"]}">{"".join(circle(d, True) for d in now)}</ul>'
    if later:
        circles += f'<div class="soon-box"><h2 class="later-h">{u["later"]}</h2><p>{u["later_p"]}</p><ul class="later">{"".join(map(circle, later))}</ul></div>'
    sul_ids = {d["id"] for d in SUL}  # 술 영상은 술 코너에만
    vids = "".join(video_card(v, lang, up) for v in [v for v in VIDEOS if v.get("drink") not in sul_ids][: SITE["home_video_count"]])
    body = f'''{quiz_band(lang, QUIZZES[0])}
<section class="hero">
  <div class="wrap top-row">
    {intro_video(lang, INTRO, u["intro"])}
    <div class="hero-copy">
      <h1><span class="stick">{u["h1a"]}</span> <span class="stick sun">{u["h1b"]}</span></h1>
      <p class="lead">{u["lead"]}</p>
      <p class="actions"><a class="btn" href="{YT}/shorts" target="_blank" rel="noopener">{u["watch"]}</a>
      <a class="btn line" href="{IG}" target="_blank" rel="noopener">{u["follow"]}</a></p>
    </div>
  </div>
  {video_note(lang, "more")}
  <p class="place wrap">{e(TRAD["ui"][lang]["hero"])}</p>
  <div class="wrap menu{" few" if len(now) < 3 else ""}">{circles}</div>
</section>
<section class="block wrap" aria-labelledby="new-h">
  <div class="head"><h2 id="new-h">{u["latest"]}</h2><a href="{YT}/shorts" target="_blank" rel="noopener">{u["all"]}</a></div>
  <ul class="shorts">{vids}</ul>
</section>
{tradition(lang)}{order_widget(lang)}
<section class="block wrap" aria-labelledby="side-h">
  <div class="head"><h2 id="side-h">{u["side"]}</h2></div>
  <p class="under">{u["side_p"]}</p>
  {compare(DRINKS, lang)}
  <p class="more"><button class="btn dark" type="button" id="more" hidden>{u["more"]}</button></p>
</section>
{comments(lang, "home", COMMENTS["ui"]["ask"][lang], {"home"} | {d["id"] for d in DRINKS})}{f"""<section class="sul-band wrap"><div><h2>{e(SUL_UI["band_h"][lang])}</h2><p>{e(SUL_UI["band_p"][lang])}</p></div><a class="btn" href="{sul_page(lang)}">{e(SUL_UI["band_b"][lang])}</a></section>"""}{signup(lang)}'''
    ld = {"@context": "https://schema.org", "@type": "Organization", "name": "Sippy Hamster",
          "description": u["home_meta"], "sameAs": [YT, IG]}
    if SITE_URL:
        ld["url"] = SITE_URL + "/"
        ld["logo"] = SITE_URL + "/assets/icon.png"
    return layout(lang, "index.html", u["home_title"], u["home_meta"], body, ld=ld)


def quiz_band(lang, quiz):
    """홈과 음료 페이지, 다른 퀴즈 페이지에 보이는 퀴즈 안내 띠"""
    q = quiz["ui"][lang]
    return f'<a class="quiz-band" href="{quiz["page"]}"><span>{e(q["band"])}</span><b>{e(q["play"])}</b></a>'


def quiz_page(lang, quiz):
    """data/quiz*.json 의 문제로 만드는 퀴즈 페이지. 움직임은 assets/quiz.js"""
    q = quiz["ui"][lang]
    up = "" if lang == "en" else "../"
    d = next(x for x in DRINKS if x["id"] == quiz["drink"])
    folder = {c: f for c, _, _, f in LANGS}[lang]
    pic = lambda n: f'{up}assets/{n if n.startswith("quiz/") else "photos/" + n}.jpg'
    data = {"ui": {k: q[k] for k in ("of", "yes", "no", "ans", "next", "end", "score", "ranks", "shared", "share_text")},
            "url": f"{SITE_URL}/{folder}{quiz["page"]}" if SITE_URL else "",
            "sippy": {k: [f"{up}assets/quiz/sippy-{k}{s}.webp" for s in ("", "-still")] for k in ("cry", "yay")},  # 틀렸을 때, 맞혔을 때
            "questions": [{"photo": pic(x["photo"]), "ok": x["ok"], "q": x["q"][lang], "a": [a[lang] for a in x["a"]]} for x in quiz["questions"]]}
    blob = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    link = lambda href, text: f'<a href="{e(href)}" target="_blank" rel="noopener">{e(text)}</a>' if href else e(text)
    pics = ", ".join(f"{e(n)}: {link(page, who)} ({link(url, lic)})" for n, who, page, lic, url in quiz["photos"])
    watch = f'https://www.youtube.com/playlist?list={e(d["playlist"])}' if d.get("playlist") else YT + "/shorts"
    other = next(x for x in QUIZZES if x is not quiz)
    body = f'''{quiz_band(lang, other)}
<section class="hero quiz">
  <div class="wrap">
    <div class="quiz-start" id="q-start">
      <img src="{up}assets/sippy.jpg" alt="" width="180" height="180">
      <h1><span class="stick">{e(q["h1a"])}</span> <span class="stick sun">{e(q["h1b"])}</span></h1>
      <p class="lead">{e(q["lead"])}</p>
      <button class="btn" type="button" id="q-go" hidden>{e(q["start"])}</button>
      <noscript><p>{e(q["nojs"])}</p></noscript>
    </div>
    <div class="board" id="q-board" hidden>
      <p class="q-step" id="q-step"></p>
      <ol class="q-dots" id="q-dots" aria-hidden="true"></ol>
      <img id="q-pic" alt="" width="900" height="600">
      <h2 id="q-text" tabindex="-1"></h2>
      <div class="q-list" id="q-list"></div>
      <div class="q-why" id="q-why" role="status"></div>
      <button class="btn dark" type="button" id="q-next" hidden></button>
    </div>
    <div class="board q-end" id="q-end" hidden>
      <img src="{up}assets/sippy.jpg" alt="" width="150" height="150">
      <p class="q-big" id="q-big" aria-hidden="true"></p>
      <h2 id="q-score" tabindex="-1"></h2>
      <p id="q-rank"></p>
      <p class="actions"><button class="btn" type="button" id="q-share">{e(q["share"])}</button>
      <button class="btn ghost" type="button" id="q-again">{e(q["again"])}</button></p>
      <p class="q-said" id="q-said" role="status"></p>
      <p class="actions"><a class="btn dark" href="{watch}" target="_blank" rel="noopener">{e(q["watch"])}</a>
      <a class="btn ghost" href="{d["id"]}.html">{e(q["read"])}</a></p>
    </div>
  </div>
</section>
{f"""<p class="q-photos wrap">{e(q["photos"])}: {pics}</p>""" if pics else ""}
<script type="application/json" id="quiz-data">{blob}</script>
<script src="{up}assets/quiz.js" defer></script>'''
    return layout(lang, quiz["page"], q["title"], q["meta"], body, image=quiz["share"])


def craft(d, lang):
    """소개글 바로 아래, 실제로 만드는 모습. 누르기 전에는 유튜브 플레이어를 불러오지 않음"""
    v, u = CRAFT["videos"].get(d["id"]), CRAFT["ui"]
    if not v:
        return ""
    brand = v["kind"] in ("maker", "factory") and d.get("adult")  # 술을 파는 곳이 만든 영상은 구경만 모드에서 뺌
    if brand and lang in LOOK:
        return ""
    url = f'https://www.youtube.com/watch?v={e(v["yt"])}'
    info = " · ".join(x for x in (v["length"], u["lang"][lang] if v["channel"] != "Arirang TV" else "") if x)
    return f'''<section class="craft{" no-look" if brand else ""}" aria-labelledby="craft-h">
  <div class="wrap">
    <div class="craft-say"><h2 id="craft-h">{e(u["h"][lang])}</h2><p class="craft-line">{e(v["line"][lang])}</p><p class="craft-kind">{e(u["kinds"][v["kind"]][lang])}</p></div>
    <div class="craft-box"><a class="craft-play" href="{url}" target="_blank" rel="noopener" data-yt="{e(v["yt"])}" aria-label="{e(u["play"][lang])}"><img src="https://i.ytimg.com/vi/{e(v["yt"])}/hqdefault.jpg" alt="" width="480" height="360"><span aria-hidden="true"></span></a>
    <p>{e(u["by"][lang])}: <a href="{url}" target="_blank" rel="noopener" lang="ko">{e(v["channel"])}</a>{" · " + e(info) if info else ""}<br>{e(u["note"][lang])}</p></div>
  </div>
</section>
'''


def recipe(d, lang):
    """음료 파일에 recipe 가 있으면 집에서 만드는 법을 보여 줌"""
    r, u = d.get("recipe"), PLACES["ui"]
    if not r:
        return ""
    ing = "".join(f"<li>{e(x[lang])}</li>" for x in r["ing"])
    steps = "".join(f"<li>{e(x[lang])}</li>" for x in r["steps"])
    src = ", ".join(f'<a href="{e(h)}" target="_blank" rel="noopener">{e(t)}</a>' for t, h in r["src"])
    return f'''<section class="recipe" aria-labelledby="r-h">
  <div class="wrap">
    <h2 id="r-h">{e(u["recipe_h"][lang].format(n=short(d, lang)))}</h2><p class="under">{e(r["serves"][lang])} · {e(r["time"][lang])}</p>
    <div class="r-cols"><div class="r-need"><h3>{e(u["need"][lang])}</h3><ul>{ing}</ul></div>
    <div><h3>{e(u["how"][lang])}</h3><ol>{steps}</ol></div></div>
    <p class="r-tip"><b>{e(u["tip"][lang])}</b> {e(r["tip"][lang])}</p>
    <p class="r-src">{e(u["rsrc"][lang])}: {src}</p>
  </div>
</section>
'''


def places(d, lang):
    """직접 가 볼 수 있는 찻집과 양조장. data/places.json"""
    u = PLACES["ui"]
    if d.get("adult") and lang in LOOK:
        return ""
    found = [p for p in PLACES["places"] if d["id"] in p["drinks"] or (d.get("adult") and "*sul" in p["drinks"])]
    if not found:
        return ""
    where = lambda p: "https://www.google.com/maps/search/?api=1&query=" + quote(f'{p["ko"]} {p["city"]["ko"]}')
    items = "".join(
        f'<li><h3>{e(p["name"][lang])}{f"""<small lang="ko">{e(p["ko"])}</small>""" if lang != "ko" and p["ko"] not in p["name"][lang] else ""}</h3><p class="p-city">{e(p["city"][lang])}</p><p>{e(p["note"][lang])}</p>'
        f'<p class="p-links"><a href="{where(p)}" target="_blank" rel="noopener">{e(u["map"][lang])}</a> <a class="p-src" href="{e(p["src"][1])}" target="_blank" rel="noopener" title="{e(p["src"][0])}">{e(u["src"][lang])}</a></p></li>' for p in found)
    return (f'<section class="places wrap{" no-look" if d.get("adult") else ""}" aria-labelledby="p-h"><h2 id="p-h">{e(u["sul_h" if d.get("adult") else "h"][lang])}</h2><ul class="p{min(len(found), 3)}">{items}</ul>'
            f'<p class="p-note">{e(u["note"][lang])}</p></section>\n')


def drink_page(d, i, lang):
    u = UI[lang]
    look = bool(d.get("adult")) and lang in LOOK
    up = "" if lang == "en" else "../"
    name = short(d, lang)
    vids = [v for v in VIDEOS if v.get("drink") == d["id"]]
    if vids:
        more = ""
        if d.get("playlist"):
            more = f'<a href="https://www.youtube.com/playlist?list={e(d["playlist"])}" target="_blank" rel="noopener">{e(u["playlist"].format(name))}</a>'
        clips = (f'<section class="block wrap" aria-labelledby="v-h"><div class="head"><h2 id="v-h">{e(u["videos_of"].format(name))}</h2>{more}</div>'
                 f'<ul class="shorts">{"".join(video_card(v, lang, up) for v in vids)}</ul></section>')
    elif d.get("adult"):
        clips = ""
    else:
        clips = (f'<section class="soon wrap"><img src="{up}assets/sippy.jpg" alt="" width="96" height="96" loading="lazy"><div><h2>{e(u["soon_h"].format(name.lower()))}</h2><p>{u["soon_p"]}</p></div>'
                 f'<a class="btn dark" href="{SUBSCRIBE}" target="_blank" rel="noopener">{u["subscribe"]}</a></section>')
    facts = "".join(f'<div{" class=no-look" if k == "where" and d.get("adult") else ""}><dt>{e(u["cols"][k])}</dt><dd>{e(d["facts"][k][lang])}</dd></div>' for k in u["cols"] if not (look and k == "where"))
    secs = "".join(f'<section><h2>{e(s["h"][lang])}</h2>{"".join(f"<p>{e(p[lang])}</p>" for p in s["p"])}</section>' for s in d["sections"])
    src = "".join(f'<li><a href="{e(h)}" target="_blank" rel="noopener">{e(t)}</a></li>' for t, h in d["sources"])
    pool = SUL if d.get("adult") else DRINKS
    nxt = pool[(i + 1) % len(pool)]
    band = "".join(quiz_band(lang, x) + "\n" for x in QUIZZES if x["drink"] == d["id"])
    adult = f'<p class="adult">{u["adult"]}</p>' if d.get("adult") else ""
    second = f'<span class="stick sun" lang="ko">{d["name"]["ko"]}</span>' if lang != "ko" else ""
    first = f'<span class="stick{" sun" if lang == "ko" else ""}">{e(name)}</span>'
    ro = f'<span class="ro">{e(say(d, lang))} {juseyo(lang)}</span>'
    bubble = "" if look else f'<div class="bubble mini{" no-look" if d.get("adult") else ""}"><p><span class="tag">{u["say"]}</span><span class="ko" lang="ko">{d["hangul"]} 주세요!</span>{ro}</p></div>'
    note = f'<p class="photo-note">{e(d["photo_note"][lang])}</p>' if d.get("photo_note") else ""
    body = f'''{band}<section class="hero drink">
  <div class="wrap">
    <div class="hero-copy">
      <h1{" class=long" if len(name) > 9 else ""}>{first} {second}</h1>
      <p class="lead">{e(d["lead"][lang])}</p>{adult}
      {bubble}
    </div>
    <div class="portrait">{photo(d, up, eager=True, small=False, lang=lang)}{note}</div>
  </div>
</section>
{craft(d, lang)}<dl class="facts wrap">{facts}</dl>
{clips}
<div class="story wrap n{len(d["sections"])}">{secs}</div>
{recipe(d, lang)}{places(d, lang)}{comments(lang, d["id"], COMMENTS["ui"]["ask_one"][lang].format(n=name))}<div class="after wrap">
  <section class="sources"><h2>{u["sources"]}</h2><ul>{src}</ul></section>
  <a class="next" href="{nxt["id"]}.html">{photo(nxt, up, lang=lang)}<span>{SUL_UI["next"][lang] if d.get("adult") else u["next"]}<b>{e(short(nxt, lang))}</b></span></a>
</div>{signup(lang)}'''
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": f'{name} ({d["name"]["ko"]})' if lang != "ko" else name,
          "description": d["meta"][lang], "inLanguage": TAG[lang], "author": {"@type": "Organization", "name": "Sippy Hamster", "url": YT}}
    if SITE_URL:
        ld["image"] = f'{SITE_URL}/assets/photos/{d["id"]}.jpg'
    if d.get("recipe"):  # 검색 결과에 만드는 법으로 나올 수 있게
        r = d["recipe"]
        ld = [ld, {"@context": "https://schema.org", "@type": "Recipe", "name": PLACES["ui"]["recipe_h"][lang].format(n=name), "description": d["meta"][lang], "inLanguage": TAG[lang],
                   "author": {"@type": "Organization", "name": "Sippy Hamster"}, "recipeCategory": "Drink", "recipeCuisine": "Korean", "recipeYield": str(r["yield"]), "totalTime": r["iso"],
                   "recipeIngredient": [x[lang] for x in r["ing"]], "recipeInstructions": [{"@type": "HowToStep", "text": x[lang]} for x in r["steps"]],
                   **({"image": ld["image"]} if "image" in ld else {})}]
    share = f'assets/share/{d["id"]}.jpg'
    title = f'{name} ({d["name"]["ko"]}) | Sippy Hamster' if look else u["guide"].format(name, d["name"]["ko"], eun(d["name"]["ko"]))
    return layout(lang, d["id"] + ".html", title, d["meta"][lang], body, image=share if not look and os.path.exists(os.path.join(ROOT, share)) else "assets/share.jpg", ld=ld, sul=bool(d.get("adult")))


def credits(lang):
    u = UI[lang]
    up = "" if lang == "en" else "../"
    items = "".join(
        f'<li>{photo(d, up)}<p><b>{e(d["name"][lang])}</b><br><a href="{e(d["photo"]["page"])}" target="_blank" rel="noopener">{e(d["photo"]["author"])}</a>, '
        f'<a href="{e(d["photo"]["license_url"])}" target="_blank" rel="noopener">{e(d["photo"]["license"])}</a></p></li>' for d in DRINKS + ([] if lang in LOOK or lang in NO_SUL else SUL))
    names = {d["id"]: d["name"][lang] for d in DRINKS}
    link = lambda href, text: f'<a href="{e(href)}" target="_blank" rel="noopener">{e(text)}</a>'
    others = "".join(f'<li><b>{e(p["name"][lang] if "name" in p else names[k])}</b>: {link(p["page"], p["author"])}, {link(p["license_url"], p["license"])}</li>' for k, p in INTRO["other_photos"].items())
    intro = (f'<h2>{u["intro_h"]}</h2><p>{u["intro_p"]}</p><ul class="plain">{others}<li><b>{u["music"]}</b>: {e(INTRO["music"])}</li></ul>'
             f'<p>{u["intro_lic"].format(link(INTRO["license_url"], INTRO["license"]))}</p>')
    sul_names = {d["id"]: d["name"][lang] for d in SUL}
    sul_part = lang not in NO_SUL
    intro += "" if not sul_part else f'<h2>{e(SUL_INTRO["credits_h"][lang])}</h2><p>{e(SUL_INTRO["credits_p"][lang])}</p><ul class="plain">' + "".join(
        f'<li><b>{e(p["name"][lang] if "name" in p else sul_names[p["id"]])}</b>: {link(p["page"], p["author"])}, {link(p["license_url"], p["license"])}</li>' for p in SUL_INTRO["photos"]) + (
        f'<li><b>{u["music"]}</b>: {e(SUL_INTRO["music"])}</li></ul><p>{u["intro_lic"].format(link(SUL_INTRO["license_url"], SUL_INTRO["license"]))}</p>')
    trad = f'<h2>{e(TRAD["ui"][lang]["credits"])}</h2><ul class="plain">' + "".join(
        f'<li><b>{e(c["name"][lang])}</b>: {link(c["photo"]["page"], c["photo"]["author"])}, {link(c["photo"]["license_url"], c["photo"]["license"])}</li>'
        for c in TRAD["cards"] + TRAD["backgrounds"]) + "</ul>"
    if lang in LOOK:  # 술 사진은 안내 창 뒤에만 나오게 하고, 여기에는 출처만 글로 적음
        trad += f'<h2>{e(SUL_UI["title"][lang].split(" | ")[0])}</h2><ul class="plain">' + "".join(
            f'<li><b>{e(d["name"][lang])}</b>: {link(d["photo"]["page"], d["photo"]["author"])}, {link(d["photo"]["license_url"], d["photo"]["license"])}</li>' for d in SUL) + "</ul>"
    visits = f'<h2>{e(COUNT["h"][lang])}</h2><p>{e(COUNT["p"][lang])}</p>' if COUNTER else ""
    body = f'<section class="credits wrap"><h1>{u["credits"]}</h1><p>{u["credits_p"]} {e(COUNT["blur"][lang]) if sul_part else ""}</p><ul>{items}</ul>{trad}{intro}<h2>{u["voice_by"]}</h2><p>{u["voice"]}: {link("https://github.com/supertone-inc/supertonic", "Supertonic 2, Supertone Inc.")}</p>{visits}</section>'
    return layout(lang, "credits.html", f'{u["credits"]} | Sippy Hamster', u["credits_p"], body)


def fresh(text):
    """파일 내용이 바뀌면 주소도 바뀌게 해서, 방문자가 예전 사진을 보지 않게 함"""
    def tag(m):
        with open(os.path.join(ROOT, m.group(1)), "rb") as f:
            return f"{m.group(1)}?v={hashlib.md5(f.read()).hexdigest()[:8]}"
    return re.sub(r"(assets/[\w./-]+\.(?:jpg|png|webp|css|js|mp4))", tag, text)


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    for _, _, _, folder in LANGS:
        os.makedirs(os.path.join(OUT, folder), exist_ok=True)
    shutil.copytree(os.path.join(ROOT, "assets"), os.path.join(OUT, "assets"))
    pages = []
    for lang, _, _, folder in LANGS:
        made = {"index.html": home(lang), "credits.html": credits(lang), **({} if lang in NO_SUL else {"sul.html": sul_home(lang)}), **{x["page"]: quiz_page(lang, x) for x in QUIZZES}}
        if KIT:
            made["privacy.html"] = privacy(lang)
        for i, d in [*enumerate(DRINKS), *([] if lang in NO_SUL else enumerate(SUL))]:
            made[d["id"] + ".html"] = drink_page(d, i, lang)
        for name, text in made.items():
            with open(os.path.join(OUT, folder, name), "w", encoding="utf-8") as f:
                f.write(fresh(text))
            if '<meta name="robots" content="noindex">' not in text:
                pages.append(folder + ("" if name == "index.html" else name))
        for old, new in MOVED.items():
            with open(os.path.join(OUT, folder, old + ".html"), "w", encoding="utf-8") as f:
                f.write(f'<!DOCTYPE html><html lang="{TAG[lang]}"><meta charset="utf-8"><meta name="robots" content="noindex">'
                        f'<title>Sippy Hamster</title><meta http-equiv="refresh" content="0; url={new}.html"><a href="{new}.html">Sippy Hamster</a></html>')
    if SITE_URL:
        with open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8") as f:
            f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
            f.writelines(f"<url><loc>{SITE_URL}/{p}</loc></url>\n" for p in pages)
            f.write("</urlset>\n")
        with open(os.path.join(OUT, "robots.txt"), "w") as f:
            f.write(f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n")
    print(f"완성: 검색에 알리는 페이지 {len(pages)}개, 영상 {len(VIDEOS)}개, 음료 {len(DRINKS)}개, 술 {len(SUL)}개")
    if MISSING:
        print(f"번역이 없어 영어로 나오는 문장 {len(MISSING)}개 (data/tr/ 에 추가):", *sorted(MISSING)[:20], sep="\n  ")


if __name__ == "__main__":
    main()
