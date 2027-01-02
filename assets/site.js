// 1) 영상 썸네일: 세로형이 없으면 다른 크기로 자동 교체
document.querySelectorAll(".frame img").forEach((img) => {
  const base = `https://i.ytimg.com/vi/${img.dataset.id}/`;
  const rest = [base + "maxresdefault.jpg", base + "hqdefault.jpg", img.dataset.local].filter(Boolean);
  const next = () => {
    if (rest.length) { img.src = rest.shift(); img.loading = "eager"; }
    else img.style.visibility = "hidden";
  };
  // 유튜브는 없는 썸네일 자리에 120px짜리 회색 그림을 보내므로 크기로 판별
  const check = () => { if (img.naturalWidth <= 120) next(); };
  img.addEventListener("error", next);
  img.addEventListener("load", check);
  if (img.complete && img.src) check();
});

// 2) 한국어 주문 문장
const form = document.getElementById("order");
if (form) {
  const $ = (id) => document.getElementById(id);
  const ko = $("o-ko"), ro = $("o-ro"), mean = $("o-mean"), play = $("o-play"), copy = $("o-copy");
  const many = form.querySelector("legend"), cups = many.textContent;
  const update = () => {
    const d = form.drink.selectedOptions[0], n = form.querySelector("[name=num]:checked");
    // 화채와 숭늉은 잔 대신 그릇으로 셈
    const bowl = "bowl" in d.dataset;
    const unit = (x) => bowl ? x.dataset.bowl.split("|") : [x.value, x.dataset.say, x.dataset.name];
    form.querySelectorAll("[name=num]").forEach((x) => { x.nextElementSibling.textContent = unit(x)[2]; });
    many.textContent = bowl ? many.dataset.bowl : cups;
    const [count, sound, name] = unit(n);
    ko.textContent = `${d.value} ${count} 주세요!`;
    ro.textContent = `${d.dataset.say} ${sound} ${form.dataset.juseyo}`;
    mean.textContent = form.dataset.please.replace("{n}", name).replace("{d}", d.dataset.name);
  };
  form.addEventListener("change", update);
  form.addEventListener("submit", (ev) => ev.preventDefault());
  update();

  // 주문 문장 듣기: assets/voice/음료-잔수.mp3
  const voice = new Audio();
  voice.preload = "none";
  play.hidden = false;
  const stop = () => { voice.pause(); play.classList.remove("on"); };
  ["ended", "error"].forEach((n) => voice.addEventListener(n, () => play.classList.remove("on")));
  form.addEventListener("change", stop);
  play.addEventListener("click", () => {
    const n = [...form.querySelectorAll("[name=num]")].findIndex((x) => x.checked) + 1;
    const src = `${form.dataset.voice}${form.drink.selectedOptions[0].dataset.id}-${n}.mp3?v=2`;
    if (voice.getAttribute("src") !== src) voice.src = src;
    voice.currentTime = 0;
    play.classList.add("on");
    voice.play().catch(() => play.classList.remove("on"));
  });
  if (navigator.clipboard) {
    const label = copy.textContent;
    copy.hidden = false;
    copy.addEventListener("click", async () => {
      try { await navigator.clipboard.writeText(ko.textContent); } catch { return; }
      copy.textContent = copy.dataset.done;
      setTimeout(() => { copy.textContent = label; }, 1600);
    });
  }
}

// 3) 언어 메뉴: 바깥을 누르거나 Esc 를 누르면 닫힘
const langs = document.querySelector(".langs");
if (langs) {
  document.addEventListener("click", (ev) => { if (!langs.contains(ev.target)) langs.open = false; });
  document.addEventListener("keydown", (ev) => {
    if (ev.key === "Escape" && langs.open) { langs.open = false; langs.querySelector("summary").focus(); }
  });
}

// 4) 소개 영상: 소리 없이 저절로 재생. 움직임 줄이기나 데이터 절약을 켠 사람에게는 자동 재생하지 않음
const intro = document.getElementById("intro");
if (intro) {
  const sound = document.getElementById("intro-sound");
  const calm = matchMedia("(prefers-reduced-motion: reduce)").matches || navigator.connection?.saveData;
  const show = () => { sound.hidden = !intro.muted; };
  intro.muted = true;
  show();
  intro.addEventListener("volumechange", show);
  sound.addEventListener("click", () => {
    intro.muted = false;
    intro.currentTime = 0;
    intro.play().catch(() => {});
    intro.focus();
  });
  if (!calm) intro.play().catch(() => {});
}

// 5) 비교표: 처음에는 여섯 줄만 보이고, 버튼을 누르면 모두 보임
const more = document.getElementById("more");
if (more) {
  const rest = [...document.querySelectorAll("#compare tbody tr")].slice(6);
  if (rest.length) {
    rest.forEach((tr) => { tr.hidden = true; });
    more.hidden = false;
    more.addEventListener("click", () => {
      rest.forEach((tr) => { tr.hidden = false; });
      more.hidden = true;
      rest[0].querySelector("a").focus({ preventScroll: true });
    });
  }
}

// 6) 술 코너 나이 확인: "네"라고 답하면 이 브라우저에서는 다시 묻지 않음
const age = document.getElementById("age");
if (age) {
  // 술 규정이 엄격한 나라에서는 "구경만" 안내로 바뀌고, 답도 따로 기억함
  const look = document.documentElement.classList.contains("look"), key = look ? "adult-look" : "adult";
  if (look) age.querySelectorAll("[data-look]").forEach((x) => { x.textContent = x.dataset.look; });
  if (look) document.querySelectorAll("[data-look-src]").forEach((x) => { x.src = x.dataset.lookSrc; });
  let ok = false;
  try { ok = localStorage.getItem(key) === "yes"; } catch {}
  if (!ok && age.showModal) {
    age.addEventListener("cancel", (ev) => ev.preventDefault());
    // Esc 를 거듭 눌러 창이 닫혀도 답하기 전이면 다시 엶
    age.addEventListener("close", () => { if (!ok) age.showModal(); });
    document.getElementById("age-yes").addEventListener("click", () => {
      ok = true;
      try { localStorage.setItem(key, "yes"); } catch {}
      age.close();
      if (intro) intro.currentTime = 0; // 안내 창 뒤에서 먼저 지나간 부분이 없게 처음부터
    });
    age.showModal();
  }
}

// 7) 술 코너: 지역별로 골라 보기
const regions = document.getElementById("regions");
if (regions) {
  regions.hidden = false;
  const items = document.querySelectorAll("li[data-region], tr[data-region]");
  const choose = (key) => {
    regions.querySelectorAll("button").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.region === key)));
    items.forEach((x) => x.classList.toggle("off", Boolean(key) && x.dataset.region !== key));
    document.querySelectorAll(".sul-group").forEach((g) => g.classList.toggle("off", !g.querySelector("li:not(.off)")));
    if (key) { // 고른 지역의 술은 비교표에도 모두 보이게
      document.querySelectorAll("#compare tr[hidden]").forEach((tr) => { tr.hidden = false; });
      if (more) more.hidden = true;
    }
  };
  regions.addEventListener("click", (ev) => { const b = ev.target.closest("button"); if (b) choose(b.dataset.region); });
}

// 8) 실제로 만드는 영상: 누르면 그 자리에서 유튜브 플레이어가 열림
document.querySelectorAll(".craft-play").forEach((a) => {
  const img = a.querySelector("img"), id = a.dataset.yt;
  const big = new Image(); // 큰 미리보기가 있으면 바꿈 (없으면 유튜브가 120px 그림을 보냄)
  big.onload = () => { if (big.naturalWidth > 320) img.src = big.src; };
  big.src = `https://i.ytimg.com/vi/${id}/maxresdefault.jpg`;
  a.addEventListener("click", (ev) => {
    if (ev.ctrlKey || ev.metaKey || ev.shiftKey) return;
    ev.preventDefault();
    const f = document.createElement("iframe");
    f.src = `https://www.youtube-nocookie.com/embed/${id}?autoplay=1&rel=0&playsinline=1`;
    f.title = a.getAttribute("aria-label");
    f.allow = "autoplay; encrypted-media; picture-in-picture; fullscreen";
    f.allowFullscreen = true;
    f.referrerPolicy = "strict-origin-when-cross-origin";
    a.replaceWith(f);
    f.focus();
  });
});

// 8) 댓글 보내기. 구글 설문지로 보내고, 이 화면에 그대로 머묾
document.querySelectorAll(".comments form").forEach((f) => {
  const said = f.querySelector(".c-said"), btn = f.querySelector("button"), opened = Date.now();
  f.addEventListener("submit", async (ev) => {
    ev.preventDefault();
    const box = f.querySelector("textarea");
    box.value = box.value.trim();
    if (!f.reportValidity()) return;
    const data = new FormData(f), bot = data.get("website") || Date.now() - opened < 2500;
    data.delete("website");
    btn.disabled = true;
    said.textContent = f.dataset.sending;
    try {
      if (!bot) await fetch(f.action, { method: "POST", mode: "no-cors", body: new URLSearchParams(data) });
      said.textContent = f.dataset.sent;
      box.value = "";
      setTimeout(() => { btn.disabled = false; }, 15000); // 같은 글이 거듭 오지 않게
    } catch {
      said.textContent = f.dataset.fail;
      btn.disabled = false;
    }
  });
});

// 10) 첫 화면 경회루: 계절과 낮밤에 맞는 사진. 보고 있는 동안 시간이 되면 새로고침 없이 천천히 넘어감
(() => {
  const root = document.documentElement, hero = document.querySelector(".hero:not(.quiz):not(.sul)");
  if (typeof skyKey !== "function") return;
  const tint = () => document.querySelector('meta[name="theme-color"]')?.setAttribute("content", root.classList.contains("day") ? "#ffe6ee" : "#1e3168");
  tint();
  const calm = matchMedia("(prefers-reduced-motion: reduce)");
  const ready = {};
  const load = (key) => ready[key] ||= new Promise((ok) => {
    const img = new Image();
    img.onload = () => (img.decode ? img.decode() : Promise.resolve()).then(ok, ok);
    img.onerror = () => { delete ready[key]; };  // 사진을 못 받으면 옛 사진을 두고 다음에 다시 시도
    img.src = new URL(`tradition/palace-${key}.jpg`, document.querySelector('script[src*="assets/site.js"]').src);
  });
  let busy = false;
  const change = async (key) => {
    busy = true;
    const late = setTimeout(() => { busy = false; }, 15000);
    if (hero) await load(key);
    clearTimeout(late);
    if (root.dataset.sky !== key) {
      let old;
      if (hero) {
        const now = getComputedStyle(hero);
        old = document.createElement("div");
        old.className = "sky";
        for (const p of ["Image", "Position", "Size", "Repeat", "Color"]) old.style["background" + p] = now["background" + p];
        hero.prepend(old);
      }
      root.dataset.sky = key;
      root.classList.toggle("day", key.endsWith("day"));
      tint();
      if (!hero) { busy = false; return; }
      if (calm.matches || !old.animate) old.remove();
      else old.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 4000, easing: "ease-in-out", fill: "forwards" }).onfinish = () => old.remove();
      drift();
    }
    busy = false;
  };
  const check = () => {
    const key = skyKey(Date.now()), next = skyKey(Date.now() + 90000);
    if (hero && next !== key) load(next);  // 1분 30초 전에 미리 받아 둠
    if (key !== root.dataset.sky && !busy) change(key);
  };
  setInterval(check, 1000);
  document.addEventListener("visibilitychange", check);

  // 계절 디테일: 봄 꽃잎, 여름 버들잎(낮)과 반딧불(밤), 가을 낙엽, 겨울 눈. 첫 화면과 음료 페이지에서
  const KIND = {
    spring: { n: 20, size: [5, 9], fall: 26, colors: ["#ffd9e6", "#ffc2d6", "#fff0f5"] },
    "summer-day": { n: 9, size: [6, 10], fall: 24, colors: ["#8fc95a", "#6fae47", "#b4dc7c"] },
    "summer-night": { n: 20, size: [1.6, 2.8], fall: -5, colors: ["#e9ff8a"] },
    autumn: { n: 16, size: [7, 12], fall: 32, colors: ["#ffb52e", "#f08a24", "#d9542b", "#ffd04f"] },
    winter: { n: 85, size: [1.6, 4.6], fall: 42, colors: ["#fff"] },
  };
  const canvas = document.createElement("canvas"), pen = canvas.getContext("2d");
  let kind, name, bits = [], w = 0, h = 0, seen = true, last = 0, frame = 0;
  const any = (a, b) => a + Math.random() * (b - a);
  const born = (top) => ({ x: any(0, w), y: top ? -14 : any(0, h), r: any(...kind.size), c: kind.colors[Math.floor(any(0, kind.colors.length))], v: any(.7, 1.3), t: any(0, 9), a: any(0, 6.3), s: any(-1, 1) });
  const size = () => {
    w = hero.clientWidth; h = hero.clientHeight;
    const d = Math.min(devicePixelRatio || 1, 2, Math.sqrt(4e6 / (w * h)));  // 긴 휴대폰 화면에서도 가볍게
    canvas.width = w * d; canvas.height = h * d; canvas.style.height = h + "px";
    pen.setTransform(d, 0, 0, d, 0, 0);
  };
  function drift() {
    if (!canvas.isConnected) return;
    const key = root.dataset.sky, season = key.split("-")[0];
    name = KIND[key] ? key : season; kind = KIND[name];
    size();
    bits = Array.from({ length: Math.round(Math.min(kind.n * 3, kind.n * Math.min(1, .45 + w / 2400) * Math.max(1, h / 700))) }, () => born(false));
  }
  const draw = (now) => {
    frame = 0;
    if (!seen || document.hidden || calm.matches) { pen.clearRect(0, 0, w, h); last = 0; return; }
    const dt = last ? Math.min((now - last) / 1000, .05) : 0;
    last = now;
    pen.clearRect(0, 0, w, h);
    bits.forEach((b, i) => {
      b.t += dt; b.a += b.s * dt; b.y += kind.fall * b.v * dt * (name === "winter" ? b.r / 2.4 : 1); b.x += Math.sin(b.t * .8 + i) * 14 * dt + (name === "summer-night" ? 0 : 7 * dt);
      if (b.y > h + 14 || b.y < -16 || b.x > w + 16) { bits[i] = kind.fall < 0 ? born(false) : born(true); return; }
      const edge = Math.min(1, (h - b.y) / 140);  // 맨 아래에서 옅어짐
      pen.save(); pen.translate(b.x, b.y); pen.fillStyle = b.c;
      if (name === "summer-night") {
        pen.globalAlpha = Math.max(0, Math.sin(b.t * 1.3 + i)) * Math.max(0, edge); pen.shadowColor = "#d8ff5a"; pen.shadowBlur = 14;
        pen.beginPath(); pen.arc(0, 0, b.r, 0, 7); pen.fill();
      } else if (name === "winter") {
        pen.globalAlpha = .92 * Math.max(0, edge);
        if (root.classList.contains("day")) { pen.fillStyle = "rgb(120 155 200 / .45)"; pen.beginPath(); pen.arc(.5, .9, b.r + .5, 0, 7); pen.fill(); pen.fillStyle = b.c; }  // 밝은 바탕에서도 눈이 보이게
        pen.beginPath(); pen.arc(0, 0, b.r, 0, 7); pen.fill();
      } else {
        pen.globalAlpha = .92 * Math.max(0, edge); pen.rotate(b.a); pen.scale(1, .35 + .65 * Math.abs(Math.cos(b.t * 1.4)));
        const long = name === "spring" ? .62 : name === "autumn" ? .5 : .24;
        pen.beginPath(); pen.moveTo(-b.r, 0); pen.quadraticCurveTo(0, -b.r * long * 2, b.r, 0); pen.quadraticCurveTo(0, b.r * long * 2, -b.r, 0); pen.fill();
      }
      pen.restore();
    });
    frame = requestAnimationFrame(draw);
  };
  const go = () => { if (!frame) frame = requestAnimationFrame(draw); };
  if (hero) {
    canvas.className = "drift"; canvas.setAttribute("aria-hidden", "true");
    hero.prepend(canvas);
    drift(); go();
    new IntersectionObserver(([x]) => { seen = x.isIntersecting; if (seen) go(); }).observe(hero);
    document.addEventListener("visibilitychange", go);
    calm.addEventListener("change", go);
    let wide = innerWidth;
    addEventListener("resize", () => { if (innerWidth !== wide) { wide = innerWidth; drift(); } });
    if ("ResizeObserver" in window) new ResizeObserver(() => { if (Math.abs(hero.clientHeight - h) > 40) drift(); }).observe(hero);
  }
})();
