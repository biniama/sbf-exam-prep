// The buoys, the sample questions, the sound signals and the school code form of the landing page. No tracking, nothing is stored or sent.
(() => {
  const box = document.getElementById("quiz");
  const { ui, questions } = JSON.parse(document.getElementById("quiz-data").textContent);
  const fill = (text, values) => text.replace(/\{(\w+)\}/g, (_, key) => values[key]);
  const add = (parent, tag, text = "", className = "") => {
    const node = document.createElement(tag);
    node.textContent = text;
    if (className) node.className = className;
    parent.append(node);
    return node;
  };
  let right = 0;

  function show(index, focus) {
    const item = questions[index];
    box.replaceChildren();
    const where = add(box, "p", "", "where");
    add(where, "span", fill(ui.of, { n: index + 1, total: questions.length }));
    add(where, "span", `${item.part}, Nr. ${item.nr}`);
    const title = add(box, "h3", item.q);
    title.lang = "de";
    title.tabIndex = -1;
    if (item.en) add(title, "span", item.en, "en").lang = "en";
    box.classList.toggle("pictured", Boolean(item.img));
    if (item.img) {
      const image = add(add(box, "figure"), "img");
      image.alt = ui.image_alt;
      image.src = item.img;
    }
    const sheet = add(box, "div", "", "sheet");
    const buttons = item.a.map((answer, choice) => {
      const button = add(sheet, "button", answer.t, "answer");
      button.type = "button";
      button.lang = "de";
      if (answer.en) add(button, "span", answer.en, "en").lang = "en";
      button.addEventListener("click", () => judge(choice));
      return button;
    });
    if (focus) title.focus({ preventScroll: true });

    function judge(choice) {
      const correct = choice === item.ok;
      if (correct) right += 1;
      buttons.forEach((button) => { button.disabled = true; });
      buttons[item.ok].classList.add("ok");
      if (!correct) buttons[choice].classList.add("no");
      const why = add(sheet, "p", "", "why");
      add(why, "strong", correct ? ui.right : ui.wrong + item.a[item.ok].t);
      why.append(` ${item.why}`);
      const last = index === questions.length - 1;
      const next = add(sheet, "button", last ? ui.finish : ui.next, "btn");
      next.type = "button";
      next.addEventListener("click", () => (last ? result() : show(index + 1, true)));
      next.focus({ preventScroll: true });
    }
  }

  function result() {
    box.replaceChildren();
    box.classList.remove("pictured");
    add(box, "p", fill(ui.score, { right, total: questions.length }), "total");
    add(box, "p", right >= questions.length - 1 ? ui.score_good : ui.score_more);
    const again = add(box, "button", ui.again, "btn");
    again.type = "button";
    again.addEventListener("click", () => { right = 0; show(0, true); });
    again.focus({ preventScroll: true });
  }

  show(0, false);

  const name = document.getElementById("mark-name");
  const text = document.getElementById("mark-text");
  const marks = document.querySelectorAll(".mark");
  marks.forEach((mark) => mark.addEventListener("click", () => {
    marks.forEach((other) => other.setAttribute("aria-pressed", String(other === mark)));
    name.textContent = mark.dataset.name;
    text.textContent = mark.dataset.text;
  }));

  // A ship's horn: two low, slightly detuned tones. Blasts are half as long as real ones.
  const SHORT = 0.5, LONG = 2, GAP = 0.45;
  let audio, playing;
  function stop() {
    if (!playing) return;
    playing.tones.forEach((tone) => tone.stop());
    playing.button.classList.remove("on");
    clearTimeout(playing.timer);
    playing = null;
  }
  document.querySelectorAll("[data-signal]").forEach((button) => button.addEventListener("click", () => {
    const same = playing && playing.button === button;
    stop();
    if (same) return;
    audio = audio || new (window.AudioContext || window.webkitAudioContext)();
    audio.resume();
    const volume = audio.createGain();
    const filter = audio.createBiquadFilter();
    filter.frequency.value = 900;
    volume.gain.value = 0;
    filter.connect(volume).connect(audio.destination);
    const tones = [185, 233, 186.5].map((pitch) => {
      const tone = audio.createOscillator();
      tone.type = "sawtooth";
      tone.frequency.value = pitch;
      tone.connect(filter);
      tone.start();
      return tone;
    });
    let at = audio.currentTime + 0.05;
    const bars = button.querySelectorAll("rect");
    [...button.dataset.signal].forEach((mark, index) => {
      const length = mark === "-" ? LONG : SHORT;
      volume.gain.setTargetAtTime(0.16, at, 0.03);
      volume.gain.setTargetAtTime(0, at + length, 0.05);
      bars[index].style.animationDelay = `${at - audio.currentTime}s`;
      bars[index].style.animationDuration = `${length}s`;
      at += length + GAP;
    });
    button.classList.add("on");
    playing = { button, tones, timer: setTimeout(stop, (at - audio.currentTime) * 1000) };
  }));

  const form = document.getElementById("redeem");
  if (!form) return;
  const field = document.getElementById("school-code");
  const error = document.getElementById("code-error");
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const code = field.value.trim().toUpperCase();
    error.hidden = code !== "";
    if (code) window.location.href = event.submitter.dataset.url + encodeURIComponent(code);
    else field.focus();
  });
})();
