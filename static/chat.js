// Chat page logic. Nothing typed here is stored in the browser either.
(function () {
  const CSRF = document.querySelector('meta[name="csrf-token"]').content;
  const log = document.getElementById("log");
  const menu = document.getElementById("menu");
  const composer = document.getElementById("composer");
  const input = document.getElementById("msg");
  const booking = document.getElementById("booking");
  const crisis = document.getElementById("crisis");
  const bookingErr = document.getElementById("booking-error");
  let lang = window.UI_LANG || "ar";

  const T = {
    ar: { typing: "المساعد بيكتب…", helpful: "الرد ده مفيد؟", yes: "نعم", no: "لا", thanks: "شكرًا على رأيك 🙏",
          bookNow: "📅 احجز جلسة", err: { day: "اختار اليوم", time: "اختار الوقت", method: "اختار طريقة التواصل",
          contact: "اكتب رقم موبايل مصري صحيح (01xxxxxxxxx) أو إيميل صحيح", limit: "وصلت للحد الأقصى للحجوزات من الجلسة دي – كلّم الوحدة مباشرة",
          busy: "ملف الحجوزات مشغول حاليًا، جرّب كمان دقيقة أو كلّم الوحدة", net: "حصلت مشكلة في الاتصال، جرّب تاني" },
          closed: "تمام، أنا هنا لو احتجت حاجة. ولو رجعت حسيت بخطر، الأرقام في الشريط الأحمر فوق." },
    en: { typing: "Assistant is typing…", helpful: "Was this helpful?", yes: "Yes", no: "No", thanks: "Thanks for your feedback 🙏",
          bookNow: "📅 Book a session", err: { day: "Choose a day", time: "Choose a time", method: "Choose a contact method",
          contact: "Enter a valid Egyptian mobile (01xxxxxxxxx) or email", limit: "Booking limit reached for this session – please call the unit",
          busy: "The bookings file is busy, try again in a minute", net: "Connection problem, please try again" },
          closed: "Okay, I'm here if you need anything. If you feel unsafe again, the numbers are in the red banner." },
  };

  function add(who, html, opts = {}) {
    const row = document.createElement("div");
    row.className = "msg " + who;
    const b = document.createElement("div");
    b.className = "bubble";
    if (who === "user") b.textContent = html; else b.innerHTML = html;
    row.appendChild(b);
    log.appendChild(row);
    if (opts.feedback) addFeedback(b);
    if (opts.bookButton) {
      const btn = document.createElement("button");
      btn.className = "btn ghost small"; btn.type = "button"; btn.textContent = T[lang].bookNow;
      btn.style.marginTop = ".5rem";
      btn.onclick = () => send({ action: "booking" }, T[lang].bookNow);
      b.appendChild(document.createElement("br")); b.appendChild(btn);
    }
    log.scrollTop = log.scrollHeight;
    return b;
  }

  function addFeedback(bubble) {
    const fb = document.createElement("div");
    fb.className = "fb";
    fb.innerHTML = `<span>${T[lang].helpful}</span>`;
    ["yes", "no"].forEach((v) => {
      const btn = document.createElement("button");
      btn.type = "button"; btn.textContent = T[lang][v];
      btn.onclick = async () => {
        fb.textContent = T[lang].thanks;
        await post("/api/feedback", { helpful: v }).catch(() => {});
      };
      fb.appendChild(btn);
    });
    bubble.appendChild(fb);
  }

  async function post(url, body) {
    const r = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-CSRF-Token": CSRF },
      body: JSON.stringify(body),
    });
    const data = await r.json().catch(() => ({}));
    return { ok: r.ok, data };
  }

  function showCrisis(data) {
    crisis.hidden = false;
    booking.hidden = true;
    menu.classList.add("disabled");
    document.getElementById("crisis-text").innerHTML = data.html;
    const ul = document.getElementById("crisis-contacts");
    ul.innerHTML = "";
    (data.contacts || []).forEach((c) => {
      const li = document.createElement("li");
      const a = document.createElement("a");
      a.href = c.href;
      a.innerHTML = `<span></span><b dir="ltr"></b>`;
      a.querySelector("span").textContent = c.label;
      a.querySelector("b").textContent = c.value;
      li.appendChild(a); ul.appendChild(li);
    });
    crisis.scrollIntoView({ behavior: "smooth", block: "center" });
    crisis.querySelector("a.btn").focus({ preventScroll: true });
  }

  async function send(payload, shownText) {
    if (shownText) add("user", shownText);
    const typing = add("bot", `<span class="typing">${T[lang].typing}</span>`);
    let res;
    try { res = await post("/api/chat", payload); }
    catch (e) { typing.parentElement.remove(); add("bot", T[lang].err.net); return; }
    typing.parentElement.remove();
    const d = res.data;
    lang = d.lang || lang;
    if (d.type === "crisis") {
      showCrisis(d);
      return;
    }
    add("bot", d.html, { feedback: d.type === "answer", bookButton: d.offer_booking });
    if (d.type === "booking") openBooking();
  }

  function openBooking() {
    booking.hidden = false;
    bookingErr.hidden = true;
    booking.scrollIntoView({ behavior: "smooth", block: "nearest" });
    booking.querySelector("input").focus({ preventScroll: true });
  }

  // contact field: shows ONLY the field that matches the chosen method, with matching validation
  const CF = {
    ar: { phone: ["رقم التليفون", "01xxxxxxxxx", "tel"], whatsapp: ["رقم الواتساب", "01xxxxxxxxx", "tel"], email: ["البريد الإلكتروني", "name@example.com", "email"] },
    en: { phone: ["Phone number", "01xxxxxxxxx", "tel"], whatsapp: ["WhatsApp number", "01xxxxxxxxx", "tel"], email: ["Email address", "name@example.com", "email"] },
  };
  const PHONE_RE = /^01[0125]\d{8}$/, MAIL_RE = /^[^\s@]+@[^\s@]+\.[A-Za-z]{2,}$/;
  booking.addEventListener("change", (e) => {
    if (e.target.name !== "method") return;
    const c = document.getElementById("contact"), [label, ph, type] = CF[lang][e.target.value];
    document.getElementById("contact-wrap").hidden = false;
    document.getElementById("contact-label").textContent = label;
    c.type = type; c.placeholder = ph; c.inputMode = type; c.value = "";
    c.dataset.method = e.target.value;
  });

  // calendar (month grid); only working days inside the booking window are selectable
  (function () {
    const cal = document.getElementById("cal"); if (!cal) return;
    const avail = new Set(JSON.parse(cal.dataset.days)), input = document.getElementById("day-input"), picked = document.getElementById("cal-picked");
    const MN = { ar: ["يناير","فبراير","مارس","أبريل","مايو","يونيو","يوليو","أغسطس","سبتمبر","أكتوبر","نوفمبر","ديسمبر"], en: ["January","February","March","April","May","June","July","August","September","October","November","December"] };
    const WD = { ar: ["أحد","اثنين","ثلاثاء","أربعاء","خميس","جمعة","سبت"], en: ["Sun","Mon","Tue","Wed","Thu","Fri","Sat"] };
    const first = [...avail].sort()[0]; if (!first) return;
    const iso = (y, m, d) => `${y}-${String(m + 1).padStart(2, "0")}-${String(d).padStart(2, "0")}`;
    const start = new Date(first + "T00:00:00"), last = new Date([...avail].sort().pop() + "T00:00:00");
    let y = start.getFullYear(), m = start.getMonth();
    function draw() {
      const days = new Date(y, m + 1, 0).getDate(), lead = new Date(y, m, 1).getDay();
      let h = `<div class="cal-head"><button type="button" data-n="-1" aria-label="prev">‹</button><b>${MN[lang][m]} ${y}</b><button type="button" data-n="1" aria-label="next">›</button></div><div class="cal-grid">`;
      WD[lang].forEach((w) => (h += `<span class="cal-wd">${w}</span>`));
      for (let i = 0; i < lead; i++) h += "<span></span>";
      for (let d = 1; d <= days; d++) { const v = iso(y, m, d), ok = avail.has(v);
        h += `<button type="button" class="cal-d${ok ? "" : " off"}${input.value === v ? " sel" : ""}" data-v="${v}" ${ok ? "" : "disabled"}>${d}</button>`; }
      cal.innerHTML = h + "</div>";
      cal.querySelector('[data-n="-1"]').disabled = (y === start.getFullYear() && m === start.getMonth());
      cal.querySelector('[data-n="1"]').disabled = (y === last.getFullYear() && m === last.getMonth());
    }
    cal.addEventListener("click", (e) => {
      const n = e.target.closest("[data-n]"), d = e.target.closest("[data-v]");
      if (n) { m += +n.dataset.n; if (m < 0) { m = 11; y--; } if (m > 11) { m = 0; y++; } draw(); }
      if (d && !d.disabled) { input.value = d.dataset.v; picked.textContent = "✔ " + d.dataset.v; draw(); }
    });
    booking.addEventListener("reset", () => setTimeout(() => { input.value = ""; picked.textContent = ""; document.getElementById("contact-wrap").hidden = true; draw(); }));
    draw();
  })();

  booking.addEventListener("submit", async (e) => {
    e.preventDefault();
    const f = new FormData(booking);
    const body = Object.fromEntries(f.entries());
    const cv = (body.contact || "").trim().replace(/[\s-]/g, ""), mt = body.method;
    if (!body.day) { bookingErr.textContent = T[lang].err.day; bookingErr.hidden = false; return; }
    if (mt && ((mt === "email" && !MAIL_RE.test(cv)) || (mt !== "email" && !PHONE_RE.test(cv.replace(/[٠-٩]/g, (x) => x.charCodeAt(0) - 1632))))) {
      bookingErr.textContent = mt === "email" ? (lang === "ar" ? "اكتب بريد إلكتروني صحيح (مثال: name@example.com)" : "Enter a valid email (e.g. name@example.com)")
        : (lang === "ar" ? "اكتب رقم موبايل مصري صحيح من 11 رقم (01xxxxxxxxx)" : "Enter a valid Egyptian mobile number (01xxxxxxxxx)");
      bookingErr.hidden = false; return;
    }
    let res;
    try { res = await post("/api/book", body); }
    catch (err) { bookingErr.textContent = T[lang].err.net; bookingErr.hidden = false; return; }
    if (!res.ok || !res.data.ok) {
      const errs = (res.data.errors || ["net"]).map((k) => T[lang].err[k] || k);
      bookingErr.textContent = errs.join(" · ");
      bookingErr.hidden = false;
      return;
    }
    booking.reset();
    booking.hidden = true;
    add("bot", res.data.html);
  });

  document.getElementById("booking-cancel").onclick = () => (booking.hidden = true);
  document.getElementById("crisis-book").onclick = () => { openBooking(); };
  document.getElementById("crisis-close").onclick = async () => {
    await post("/api/crisis/close", {}).catch(() => {});
    crisis.hidden = true;
    menu.classList.remove("disabled");
    add("bot", T[lang].closed);
  };

  menu.addEventListener("click", (e) => {
    const b = e.target.closest("button[data-action]");
    if (!b) return;
    send({ action: b.dataset.action }, b.textContent.trim());
  });

  composer.addEventListener("submit", (e) => {
    e.preventDefault();
    const text = input.value.trim();
    if (!text) return;
    input.value = "";
    send({ message: text }, text);
  });

  if (window.START_IN_CRISIS) send({ action: "crisis" });
})();
