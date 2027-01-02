#!/usr/bin/env python3
"""설문지에 온 댓글을 data/comments.json 에 넣습니다.

  python3 tools/comment.py new  responses.json   설문지 응답 중 아직 처리하지 않은 것만 보여 줌
  python3 tools/comment.py add  entry.json       {"id","page","name","text","date","reply"} 를 홈페이지에 올림
  python3 tools/comment.py skip id [id ...]      올리지 않고 처리한 것으로 표시 (내용은 저장하지 않음)
"""
import datetime, glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, "data/comments.json")
data = json.load(open(PATH, encoding="utf-8"))
pages = {"home", "sul"} | {json.load(open(p, encoding="utf-8"))["id"] for d in ("drinks", "sul") for p in glob.glob(os.path.join(ROOT, f"data/{d}/*.json"))}
done = {c.get("id") for c in data["list"]} | set(data.get("skip", []))
BAD = re.compile(r"https?://|www\.|[\w.+-]+@[\w-]+\.\w+|(?:\+?\d[\s().-]?){9,}", re.I)  # 링크, 메일, 전화번호


def save():
    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


cmd = sys.argv[1]
if cmd == "new":
    raw = json.load(open(sys.argv[2], encoding="utf-8"))
    q = {k: format(int(v.split(".")[1]), "08x") for k, v in data["form"].items() if k != "url"}
    found = []

    def walk(o):
        if isinstance(o, dict):
            if "responseId" in o:
                found.append(o)
            else:
                [walk(v) for v in o.values()]
        elif isinstance(o, list):
            [walk(v) for v in o]
    walk(raw)
    for r in found:
        if r["responseId"] in done:
            continue
        get = lambda k: "".join(a["value"] for a in r["answers"].get(q[k], {}).get("textAnswers", {}).get("answers", []))
        lang, _, page = get("page").partition(" ")
        day = datetime.datetime.fromisoformat(r["createTime"].replace("Z", "+00:00")) + datetime.timedelta(hours=9)
        print(json.dumps({"id": r["responseId"], "page": page if page in pages else "home", "page_lang": lang[:3], "name": get("name")[:30], "text": get("text")[:500],
                          "date": day.strftime("%Y-%m-%d"), "link_or_contact": bool(BAD.search(get("text") + " " + get("name")))}, ensure_ascii=False))
elif cmd == "add":
    c = json.load(open(sys.argv[2], encoding="utf-8"))
    c = {k: str(c.get(k, "")).strip() for k in ("id", "page", "name", "text", "date", "reply")}
    assert c["id"] and c["id"] not in done, "이미 처리한 댓글"
    assert c["page"] in pages and re.fullmatch(r"\d{4}-\d\d-\d\d", c["date"]), "page 나 date 가 잘못됨"
    assert c["text"] and len(c["text"]) <= 500 and len(c["name"]) <= 30 and len(c["reply"]) <= 500, "길이"
    assert not BAD.search(c["text"] + " " + c["name"]), "링크, 메일, 전화번호가 든 글은 올리지 않음"
    data["list"].append({k: v for k, v in c.items() if v})
    save()
    print("올림", c["page"], c["date"])
elif cmd == "skip":
    data["skip"] = sorted(set(data.get("skip", [])) | set(sys.argv[2:]))
    save()
    print("넘김", len(sys.argv[2:]))
