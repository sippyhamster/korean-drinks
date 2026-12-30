// 퀴즈: 문제는 페이지 안의 #quiz-data 에 있고, 점수는 어디에도 저장하지 않음
const quiz = JSON.parse(document.getElementById("quiz-data").textContent);
const q$ = (id) => document.getElementById("q-" + id);
const total = quiz.questions.length;
const fill = (t, a) => t.replace("{a}", a).replace("{b}", total);
let at = 0, score = 0, marks = [];

const only = (id) => ["start", "board", "end"].forEach((k) => { q$(k).hidden = k !== id; });
const toTop = () => scrollTo({ top: 0, behavior: "instant" });

function dots() {
  q$("dots").replaceChildren(...quiz.questions.map((_, i) => {
    const li = document.createElement("li");
    li.className = i < marks.length ? (marks[i] ? "good" : "bad") : i === at ? "now" : "";
    return li;
  }));
}

function ask() {
  const item = quiz.questions[at];
  only("board");
  dots();
  q$("step").textContent = fill(quiz.ui.of, at + 1);
  q$("pic").src = item.photo;
  q$("text").textContent = item.q;
  q$("why").replaceChildren();
  q$("next").hidden = true;
  q$("list").replaceChildren(...item.a.map((text, i) => {
    const b = document.createElement("button");
    b.type = "button";
    b.textContent = text;
    b.addEventListener("click", () => answer(i));
    return b;
  }));
  // 다음 사진을 미리 받아 둠
  const after = quiz.questions[at + 1];
  if (after) new Image().src = after.photo;
  toTop();
  q$("text").focus({ preventScroll: true });
}

function answer(pick) {
  const item = quiz.questions[at], right = pick === item.ok;
  if (marks.length > at) return;
  marks.push(right);
  if (right) score += 1;
  [...q$("list").children].forEach((b, i) => {
    b.disabled = true;
    if (i === item.ok) b.classList.add("good");
    else if (i === pick) b.classList.add("bad");
  });
  dots();
  const head = document.createElement("b");
  head.textContent = right ? quiz.ui.yes : quiz.ui.no;
  const lines = [head];
  if (!right) lines.push(quiz.ui.answer.replace("{x}", item.a[item.ok]), document.createElement("br"));
  q$("why").replaceChildren(...lines, item.why);
  q$("next").textContent = at + 1 < total ? quiz.ui.next : quiz.ui.end;
  q$("next").hidden = false;
  q$("next").focus({ preventScroll: true });
  q$("next").scrollIntoView({ block: "nearest" });
}

function finish() {
  only("end");
  q$("big").textContent = `${score} / ${total}`;
  q$("score").textContent = fill(quiz.ui.score, score);
  const rate = score / total;
  q$("rank").textContent = quiz.ui.ranks[rate === 1 ? 3 : rate >= 0.75 ? 2 : rate >= 0.5 ? 1 : 0];
  q$("said").textContent = "";
  toTop();
  q$("score").focus({ preventScroll: true });
}

const begin = () => { at = 0; score = 0; marks = []; ask(); };
q$("go").hidden = false;
q$("go").addEventListener("click", begin);
q$("again").addEventListener("click", begin);
q$("next").addEventListener("click", () => { at += 1; if (at < total) ask(); else finish(); });
q$("share").addEventListener("click", async () => {
  const text = fill(quiz.ui.share_text, score), url = quiz.url || location.href;
  if (navigator.share) {
    try { await navigator.share({ text, url }); return; } catch (err) { if (err.name === "AbortError") return; }
  }
  try { await navigator.clipboard.writeText(`${text} ${url}`); q$("said").textContent = quiz.ui.shared; }
  catch { q$("said").textContent = `${text} ${url}`; }
});
