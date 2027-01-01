#!/usr/bin/env python3
"""유튜브 채널의 새 영상을 data/videos.json 에 반영합니다. GitHub가 30분마다 실행합니다.

- 음료 분류: 제목을 먼저 보고, 없으면 설명에서 가장 먼저 나온 음료 이름을 씁니다.
- 언어별 제목: 영상 설명에  KR: 한글 제목 / JP: 일본어 제목 / CN: 중국어 간체 제목 / TW: 번체 제목  줄이 있으면 그 언어 페이지에 씁니다.
- 유튜브에서 삭제하거나 비공개로 돌린 최근 영상은 목록에서도 뺍니다.
- 채널에 접속하지 못하면 아무것도 바꾸지 않습니다.
"""
import glob, json, os, re, sys, time, urllib.request
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.abspath(__file__))
VIDEOS = os.path.join(ROOT, "data/videos.json")
NS = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015", "m": "http://search.yahoo.com/mrss/"}
# 설명란의 "KR: 제목", "JP: 제목", "CN: 제목", "TW: 제목" 줄
TITLE_LINE = {lang: re.compile(rf"^\s*{tag}\s*[:：]\s*(.+?)\s*$", re.M | re.I) for lang, tag in (("ko", "KR"), ("ja", "JP"), ("zh", "CN"), ("zht", "TW"))}


def fetch(channel):
    url = f"https://www.youtube.com/feeds/videos.xml?channel_id={channel}"
    for wait in (0, 5, 15):
        time.sleep(wait)
        try:
            with urllib.request.urlopen(url, timeout=20) as r:
                return r.read()
        except Exception as ex:
            err = ex
    raise err


def parse(xml):
    out = []
    for it in ET.fromstring(xml).findall("a:entry", NS):
        out.append({"id": it.findtext("yt:videoId", "", NS), "title": it.findtext("a:title", "", NS).strip(),
                    "published": it.findtext("a:published", "", NS).replace("+00:00", "Z"),
                    "desc": it.findtext("m:group/m:description", "", NS) or ""})
    return [x for x in out if x["id"]]


def classify(title, desc, drinks):
    for text in (title.lower(), desc.lower()):
        hits = [(text.find(k.lower()), -len(k), d["id"]) for d in drinks for k in d["keywords"] if k.lower() in text]
        if hits:
            return min(hits)[2]  # 같은 자리면 긴 이름이 먼저 (복분자주 > 복분자)
    return ""


def merge(videos, feed, drinks):
    known = {v["id"]: v for v in videos}
    for x in feed:
        v = known.get(x["id"])
        if v is None:
            v = {"id": x["id"], "published": x["published"], "drink": classify(x["title"], x["desc"], drinks), "title": {"en": x["title"]}}
            known[x["id"]] = v
        for lang, line in TITLE_LINE.items():
            found = line.search(x["desc"])
            if found:
                v["title"][lang] = found.group(1)
    if feed:
        live, oldest = {x["id"] for x in feed}, min(x["published"] for x in feed)
        # 유튜브 피드는 늦게 갱신되므로, 막 올린 영상은 피드에 아직 없어도 2시간 동안 빼지 않습니다.
        fresh = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - 2 * 3600))
        known = {k: v for k, v in known.items() if k in live or v["published"] < oldest or v["published"] > fresh}
    return sorted(known.values(), key=lambda v: v["published"], reverse=True)


def main():
    with open(os.path.join(ROOT, "data/site.json"), encoding="utf-8") as f:
        channel = json.load(f)["youtube_channel_id"]
    drinks = []
    for p in sorted(glob.glob(os.path.join(ROOT, "data/drinks/*.json")) + glob.glob(os.path.join(ROOT, "data/sul/*.json"))):
        with open(p, encoding="utf-8") as f:
            drinks.append(json.load(f))
    with open(VIDEOS, encoding="utf-8") as f:
        old = json.load(f)
    try:
        feed = parse(fetch(channel))
    except Exception as ex:
        print(f"::warning::유튜브 채널을 읽지 못해 기존 목록을 유지합니다: {ex}")
        return 0
    new = merge(old, feed, drinks)
    if new != old:
        with open(VIDEOS, "w", encoding="utf-8") as f:
            json.dump(new, f, ensure_ascii=False, indent=2)
    for v in new:
        if not v.get("drink"):
            print(f"::notice::아직 음료 페이지가 없는 영상: {v['title']['en']}")
    print(f"영상 {len(old)}개 → {len(new)}개")
    return 0


if __name__ == "__main__":
    sys.exit(main())
