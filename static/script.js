const $ = (id) => document.getElementById(id);
const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
const wait = (ms) => new Promise((done) => setTimeout(done, ms));
const mix = (a, b, t) => a + (b - a) * t;
const ease = (t) => (t < 0.5 ? 4 * t ** 3 : 1 - (-2 * t + 2) ** 3 / 2);

const MONTHS = ["January", "February", "March", "April", "May", "June", "July",
  "August", "September", "October", "November", "December"];
MONTHS.forEach((month, i) => $("month").add(new Option(month, i + 1)));

/* ---------- Star trails ---------- */

const canvas = $("sky");
const ctx = canvas.getContext("2d");
const COLORS = ["#ffffff", "#c4d4ff", "#9fb9ff", "#ffe2b0", "#ffc0a3"];

const stars = Array.from({ length: 800 }, () => ({
  distance: Math.random() ** 0.85,
  angle: Math.random() * Math.PI * 2,
  length: 0.5 + Math.random(),
  width: 0.5 + Math.random() ** 3 * 2,
  alpha: 0.3 + Math.random() * 0.7,
  color: COLORS[Math.floor(Math.random() * COLORS.length)],
}));

// open: 0 = inside the stamp, 1 = full screen
const sky = { open: 0, speed: 0.05, trail: 0.35, turn: 0 };
let hole, width, height;

function measure() {
  const ratio = Math.min(devicePixelRatio || 1, 2);
  width = innerWidth;
  height = innerHeight;
  canvas.width = width * ratio;
  canvas.height = height * ratio;
  ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
  findStamp();
}

function findStamp() {
  if (!$("envelope").hidden) hole = $("stampWindow").getBoundingClientRect();
}

function drawSky() {
  const o = sky.open;
  canvas.style.clipPath = o >= 1 ? "none" : `inset(${hole.top * (1 - o)}px ${
    (width - hole.right) * (1 - o)}px ${(height - hole.bottom) * (1 - o)}px ${hole.left * (1 - o)}px)`;

  ctx.globalAlpha = 1;
  ctx.fillStyle = "#101b5c";
  ctx.fillRect(0, 0, width, height);

  // Every star circles the pole, like a long-exposure photo.
  const x = hole.left + hole.width / 2;
  const y = hole.top + hole.height * 0.55;
  const reach = Math.hypot(Math.max(x, width - x), Math.max(y, height - y));
  const visible = o > 0 ? reach : hole.height;

  for (const star of stars) {
    const radius = star.distance * reach;
    if (radius > visible) continue;
    const start = star.angle - sky.turn;
    ctx.globalAlpha = star.alpha;
    ctx.strokeStyle = star.color;
    ctx.lineWidth = star.width;
    ctx.beginPath();
    ctx.arc(x, y, radius, start, start + star.length * sky.trail);
    ctx.stroke();
  }
}

let last = performance.now();
function frame(now) {
  sky.turn += sky.speed * Math.min(now - last, 50) / 1000;
  last = now;
  drawSky();
  tiltCard();
  requestAnimationFrame(frame);
}

function animate(ms, step) {
  if (calm) return step(1);
  return new Promise((done) => {
    const begin = performance.now();
    requestAnimationFrame(function tick(now) {
      const t = Math.min(Math.max((now - begin) / ms, 0), 1);
      step(t);
      t < 1 ? requestAnimationFrame(tick) : done();
    });
  });
}

/* ---------- Form ---------- */

function readBirthday() {
  const [y, m, d] = ["year", "month", "day"].map((id) => Number($(id).value));
  if (!y || !m || !d) throw new Error("Fill in the month, day and year.");

  const birthday = new Date(y, m - 1, d);
  if (y < 1900) throw new Error("Enter a year from 1900 onwards.");
  if (birthday.getMonth() !== m - 1 || birthday.getDate() !== d) {
    throw new Error("That date doesn't exist. Check the day and month.");
  }
  if (birthday > new Date()) throw new Error("Enter a birthday that has already happened.");

  const pad = (n) => String(n).padStart(2, "0");
  return { year: y, iso: `${y}-${pad(m)}-${pad(d)}` };
}

async function getJson(url) {
  const response = await fetch(url);
  const data = await response.json();
  if (!response.ok) {
    throw new Error(typeof data.detail === "string" ? data.detail : "Check the date and try again.");
  }
  return data;
}

async function loadPostcard(iso) {
  const apod = await getJson(`/api/apod?birthday=${iso}`);
  const response = await fetch(`/api/image?apod_date=${apod.apod_date}`);
  if (!response.ok) throw new Error((await response.json()).detail);

  URL.revokeObjectURL($("photo").src);
  const source = URL.createObjectURL(await response.blob());
  $("photo").src = $("stampPhoto").src = source;
  await $("photo").decode();
  return apod;
}

let busy = false;

$("form").addEventListener("submit", async (event) => {
  event.preventDefault();
  if (busy) return;

  let birthday;
  try {
    birthday = readBirthday();
  } catch (error) {
    $("error").textContent = error.message;
    return;
  }

  busy = true;
  $("error").textContent = "";
  document.activeElement.blur();
  findStamp();

  try {
    // Save any error for after the rewind, so the animation can finish first.
    const loading = loadPostcard(birthday.iso).then((apod) => ({ apod }), (error) => ({ error }));
    await openSky();
    await rewind(birthday.year);
    const { apod, error } = await loading;
    $("rewind").hidden = true;
    if (error) throw error;

    fillCard(apod, birthday.year);
    await showCard();
  } catch (error) {
    await backToEnvelope();
    const offline = error instanceof TypeError;
    $("error").textContent = offline ? "Can't reach the server. Check your connection and try again." : error.message;
  } finally {
    busy = false;
  }
});

/* ---------- Scene changes ---------- */

async function openSky() {
  await animate(1100, (t) => {
    sky.open = ease(t);
    sky.speed = mix(0.05, 1.4, t);
    sky.trail = mix(0.35, 0.9, t);
  });
  $("envelope").hidden = true;
  scrollTo(0, 0);
}

async function rewind(year) {
  const now = new Date().getFullYear();
  const label = $("rewindYear");
  $("rewindText").textContent = "Finding your picture";
  label.textContent = now;
  $("rewind").hidden = false;

  await animate(1900, (t) => {
    label.textContent = Math.round(mix(now, year, ease(t)));
    label.style.fontStretch = `${mix(50, 130, ease(t))}%`;
  });
  if (!calm) await wait(350);
}

async function backToEnvelope() {
  $("rewind").hidden = true;
  $("result").hidden = true;
  $("envelope").hidden = false;
  scrollTo(0, 0);
  findStamp();
  await animate(800, (t) => {
    sky.open = 1 - ease(t);
    sky.speed = mix(0.5, 0.05, t);
    sky.trail = mix(0.9, 0.35, t);
  });
}

/* ---------- Postcard ---------- */

const card = { flipped: false, spin: 0, tiltX: 0, tiltY: 0, aimX: 0, aimY: 0 };
let current;

function fillCard(apod, birthYear) {
  const [y, m, d] = apod.apod_date.split("-").map(Number);
  const name = $("name").value.trim();
  const longDate = `${MONTHS[m - 1]} ${d}, ${y}`;
  current = { apod, longDate };

  const photo = $("photo");
  photo.alt = apod.title;
  photo.classList.toggle("whole", photo.naturalWidth < photo.naturalHeight * 1.1);

  $("title").textContent = apod.title;
  $("date").textContent = longDate;
  $("message").value = `Happy birthday${name ? `, ${name}` : ""}! This is what space had to show for your day.`;
  $("toName").textContent = name || "The birthday star";
  $("markDay").textContent = `${d} ${MONTHS[m - 1].slice(0, 3)}`;
  $("markYear").textContent = y;

  $("note").textContent = y === birthYear ? ""
    : `NASA's daily picture began in June 1995, so this one is from your birthday in ${y}.`;
  $("explanation").textContent = apod.explanation;
  $("credit").textContent = apod.copyright ? `Credit: ${apod.copyright}` : "";
  $("nasaLink").href = apod.url;
  $("nasaLink").textContent = apod.media_type === "video" ? "Watch the video on NASA's site" : "See it on NASA's site";
}

async function showCard() {
  setSide(false);
  card.spin = 0;
  $("result").hidden = false;
  $("title").focus({ preventScroll: true });
  if (calm) return;

  // The card flies in from the centre of the star trails.
  const stage = document.querySelector(".stage");
  const box = stage.getBoundingClientRect();
  const fromX = hole.left + hole.width / 2 - box.left - box.width / 2;
  const fromY = hole.top + hole.height / 2 - box.top - box.height / 2;
  const slow = animate(1500, (t) => { sky.speed = mix(1.4, 0.03, ease(t)); });
  const flight = stage.animate([
    { transform: `translate(${fromX}px, ${fromY}px) rotate(-200deg) scale(0)` },
    { transform: "translate(0, 0) rotate(2deg) scale(1.04)", offset: 0.8 },
    { transform: "none" },
  ], { duration: 1300, easing: "cubic-bezier(.25,.8,.35,1)" });
  await Promise.all([slow, flight.finished]);
}

function setSide(flipped) {
  card.flipped = flipped;
  $("front").inert = flipped;
  $("back").inert = !flipped;
}

function flipCard() {
  setSide(!card.flipped);
  if (card.flipped && !calm) {
    // Stamp the postmark once the back is facing us.
    $("postmark").animate([
      { opacity: 0, transform: "scale(2.4) rotate(-14deg)" },
      { opacity: 1, transform: "scale(.94) rotate(-7deg)", offset: 0.75 },
      { opacity: 1, transform: "rotate(-7deg)" },
    ], { duration: 380, delay: 620, fill: "backwards", easing: "ease-in" });
  }
}

function tiltCard() {
  if ($("result").hidden) return;
  const target = card.flipped ? 180 : 0;
  const pull = calm ? 1 : 0.09;
  card.spin = mix(card.spin, target, pull);
  card.tiltX = mix(card.tiltX, card.aimX, pull);
  card.tiltY = mix(card.tiltY, card.aimY, pull);
  $("card").style.transform = `rotateX(${card.tiltX}deg) rotateY(${card.spin + card.tiltY}deg)`;
}

addEventListener("pointermove", (event) => {
  if (calm || event.pointerType !== "mouse") return;
  card.aimY = (event.clientX / innerWidth - 0.5) * 14;
  card.aimX = (0.5 - event.clientY / innerHeight) * 10;
});

$("flip").addEventListener("click", flipCard);
$("photo").addEventListener("click", flipCard);
$("again").addEventListener("click", async () => {
  if (busy) return;
  busy = true;
  await backToEnvelope();
  busy = false;
  $("month").focus();
});

/* ---------- Download ---------- */

function wrapText(c, text, maxWidth, maxLines) {
  const lines = [""];
  for (const word of text.split(/\s+/)) {
    const next = `${lines.at(-1)} ${word}`.trim();
    if (c.measureText(next).width <= maxWidth || !lines.at(-1)) lines[lines.length - 1] = next;
    else lines.push(word);
  }
  if (lines.length > maxLines) {
    lines.length = maxLines;
    lines[maxLines - 1] += "…";
  }
  return lines;
}

$("download").addEventListener("click", async () => {
  const photo = $("photo");
  const c = Object.assign(document.createElement("canvas"), { width: 1800 }).getContext("2d");
  const edge = 50;
  const photoWidth = 1800 - edge * 2;
  const photoHeight = Math.round(photoWidth * photo.naturalHeight / photo.naturalWidth);
  c.canvas.height = photoHeight + edge + 330;
  await document.fonts.ready;

  c.fillStyle = "#fff";
  c.fillRect(0, 0, 1800, c.canvas.height);
  c.drawImage(photo, edge, edge, photoWidth, photoHeight);

  const top = photoHeight + edge;
  c.fillStyle = "#17256b";
  c.font = "84px Pen";
  wrapText(c, $("message").value, 960, 3).forEach((line, i) => c.fillText(line, edge, top + 100 + i * 84));

  c.textAlign = "right";
  c.font = "800 40px Anybody";
  const titleLines = wrapText(c, current.apod.title, 620, 3);
  titleLines.forEach((line, i) => c.fillText(line, 1800 - edge, top + 85 + i * 48));
  c.font = "400 32px Schibsted";
  let y = top + 90 + titleLines.length * 48;
  c.fillText(current.longDate, 1800 - edge, y);
  if (current.apod.copyright) {
    c.fillText(wrapText(c, `Credit: ${current.apod.copyright}`, 620, 1)[0], 1800 - edge, y + 44);
  }

  c.canvas.toBlob((blob) => {
    const link = document.createElement("a");
    link.href = URL.createObjectURL(blob);
    link.download = `birthday-postcard-${current.apod.apod_date}.jpg`;
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 1000);
  }, "image/jpeg", 0.92);
});

/* ---------- Start ---------- */

addEventListener("resize", measure);
addEventListener("scroll", findStamp, { passive: true });
document.fonts.ready.then(findStamp);
measure();
requestAnimationFrame(frame);
