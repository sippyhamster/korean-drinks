// 퀴즈: 문제는 페이지 안의 #quiz-data 에 있고, 점수는 어디에도 저장하지 않음
const quiz = JSON.parse(document.getElementById("quiz-data").textContent);
const q$ = (id) => document.getElementById("q-" + id);
const total = quiz.questions.length;
const fill = (t, a) => t.replace("{a}", a).replace("{b}", total);
let at = 0, score = 0, marks = [];

const only = (id) => ["start", "board", "end"].forEach((k) => { q$(k).hidden = k !== id; });
const toTop = () => scrollTo({ top: 0, behavior: "instant" });

// 맞히면 작은 폭죽과 신난 시피, 틀리면 우는 시피가 정답을 가리킴. 움직임 줄이기를 켠 사람에게는 멈춘 그림만
const calm = matchMedia("(prefers-reduced-motion: reduce)");
function sippy(right, button) {
  const box = document.createElement("span"), img = new Image(), say = document.createElement("b");
  box.className = `q-sippy ${right ? "yay" : "cry"}`;
  box.setAttribute("aria-hidden", "true");
  img.alt = "";
  img.src = quiz.sippy[right ? "yay" : "cry"][calm.matches ? 1 : 0];
  say.textContent = right ? quiz.ui.yes : quiz.ui.no;
  box.append(say, img);
  button.append(box);
}

function pop(spots, count) {
  if (calm.matches) return;
  const canvas = document.createElement("canvas"), pen = canvas.getContext("2d");
  const w = innerWidth, h = innerHeight, d = Math.min(devicePixelRatio || 1, 2);
  canvas.className = "q-pop";
  canvas.width = w * d; canvas.height = h * d;
  pen.scale(d, d);
  document.body.append(canvas);
  const any = (a, b) => a + Math.random() * (b - a);
  const colors = ["#ff7fae", "#ffdf3a", "#7a2cc8", "#58c9a3", "#6fb7ff", "#ff9a3d"];
  const bits = spots.flatMap(([x, y, wait]) => Array.from({ length: count }, (_, i) => {
    const turn = any(-Math.PI * .92, -Math.PI * .08), speed = any(200, 560);
    return { x, y, wait, vx: Math.cos(turn) * speed, vy: Math.sin(turn) * speed, r: any(4, 7.5), a: any(0, 6), s: any(-9, 9), c: colors[i % colors.length], k: i % 4, life: any(1.2, 1.9) };
  }));
  const shape = { 0: () => pen.fillRect(-1, -.55, 2, 1.1), 1: () => { pen.beginPath(); pen.arc(0, 0, .8, 0, 7); pen.fill(); },
    2: () => { pen.beginPath(); pen.moveTo(0, 1); pen.bezierCurveTo(-1.7, -.2, -.9, -1.4, 0, -.5); pen.bezierCurveTo(.9, -1.4, 1.7, -.2, 0, 1); pen.fill(); },
    3: () => { pen.beginPath(); for (let i = 0; i < 10; i++) { const q = i % 2 ? .5 : 1.2, t = i * Math.PI / 5; pen.lineTo(Math.sin(t) * q, -Math.cos(t) * q); } pen.fill(); } };
  let last = 0, time = 0;
  const draw = (now) => {
    const dt = last ? Math.min((now - last) / 1000, .04) : 0;
    last = now; time += dt;
    pen.clearRect(0, 0, w, h);
    let left = false;
    for (const b of bits) {
      const t = time - b.wait;
      if (t > b.life) continue;
      left = true;
      if (t < 0) continue;
      b.vx *= 1 - 1.6 * dt; b.vy = b.vy * (1 - 1.1 * dt) + 520 * dt;
      b.x += b.vx * dt; b.y += b.vy * dt; b.a += b.s * dt;
      pen.save(); pen.globalAlpha = Math.min(1, (b.life - t) * 2.5); pen.translate(b.x, b.y); pen.rotate(b.a); pen.scale(b.r, b.r);
      pen.fillStyle = b.c; shape[b.k](); pen.restore();
    }
    if (left) requestAnimationFrame(draw); else canvas.remove();
  };
  requestAnimationFrame(draw);
}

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
    // 틀리면 고른 답은 빨간색, 정답은 초록색으로 보여 줌
    if (i === item.ok) b.classList.add("good");
    else if (i === pick) b.classList.add("bad");
  });
  dots();
  const head = document.createElement("b");
  head.textContent = right ? quiz.ui.yes : quiz.ui.no;
  q$("why").replaceChildren(head);
  if (!right) q$("why").append(quiz.ui.ans.replace("{x}", item.a[item.ok]));
  q$("next").textContent = at + 1 < total ? quiz.ui.next : quiz.ui.end;
  q$("next").hidden = false;
  q$("next").focus({ preventScroll: true });
  sippy(right, q$("list").children[item.ok]);
  q$("next").scrollIntoView({ block: "nearest" });
  if (right) {
    const at = q$("list").children[item.ok].getBoundingClientRect();
    pop([[at.left + at.width * .22, at.top + at.height / 2, 0], [at.left + at.width * .78, at.top + at.height / 2, .16]], 26);
  }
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
  // 다 맞히면 크게 축하
  if (score === total) pop([[innerWidth * .2, innerHeight * .45, 0], [innerWidth * .8, innerHeight * .45, .25], [innerWidth * .5, innerHeight * .3, .55]], 46);
}

const begin = () => { Object.values(quiz.sippy).forEach((x) => { new Image().src = x[calm.matches ? 1 : 0]; }); at = 0; score = 0; marks = []; ask(); };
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
