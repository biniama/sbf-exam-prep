// The sample questions and the school code form of the landing page. No tracking, nothing is stored or sent.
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
    if (item.img) {
      const image = add(add(box, "figure"), "img");
      image.alt = ui.image_alt;
      image.src = item.img;
    }
    const buttons = item.a.map((answer, choice) => {
      const button = add(box, "button", answer.t, "answer");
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
      const why = add(box, "p", "", "why");
      add(why, "strong", correct ? ui.right : ui.wrong + item.a[item.ok].t);
      why.append(` ${item.why}`);
      const last = index === questions.length - 1;
      const next = add(box, "button", last ? ui.finish : ui.next, "btn navy");
      next.type = "button";
      next.addEventListener("click", () => (last ? result() : show(index + 1, true)));
      next.focus({ preventScroll: true });
    }
  }

  function result() {
    box.replaceChildren();
    add(box, "p", fill(ui.score, { right, total: questions.length }), "total");
    add(box, "p", right >= questions.length - 1 ? ui.score_good : ui.score_more);
    const again = add(box, "button", ui.again, "btn navy");
    again.type = "button";
    again.addEventListener("click", () => { right = 0; show(0, true); });
    again.focus({ preventScroll: true });
  }

  show(0, false);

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
