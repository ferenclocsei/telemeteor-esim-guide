// Renders the eSIM-compatibility verdict for a specific model the customer
// picked from search. Status comes from content/models/catalog.json (esim +
// optional noteKey), which is compiled from official + major-provider sources.
const Compat = (() => {
  let cardEl = null;
  let handlers = {};
  let lastVerifiedDate = "";
  const SUPPORT_EMAIL = "support@telemeteor.com";

  const ICON = { yes: "check", region: "warn", no: "error" };

  function setCard(el) {
    cardEl = el;
  }

  function setMeta(date) {
    lastVerifiedDate = date || "";
  }

  function supportMailto(model) {
    const subject = `eSIM compatibility - ${model.brand} ${model.model}`;
    const body = [
      "Hello Telemeteor Support,",
      "",
      `I'd like to check eSIM compatibility for my phone: ${model.brand} ${model.model}.`,
      "",
      "Country where I bought it: [please fill in]",
      "",
      "Thank you!",
    ].join("\n");
    return `mailto:${SUPPORT_EMAIL}?subject=${encodeURIComponent(
      subject
    )}&body=${encodeURIComponent(body)}`;
  }

  function button(label, cls, onClick, isLink, href, iconName) {
    const el = document.createElement(isLink ? "a" : "button");
    if (isLink) el.href = href;
    else {
      el.type = "button";
      el.addEventListener("click", onClick);
    }
    el.className = `ts-btn ${cls}`;
    if (iconName) {
      el.classList.add("ts-btn--icon");
      const span = document.createElement("span");
      span.textContent = label;
      el.innerHTML = `<span class="ts-btn__icon">${Icons.get(iconName)}</span>`;
      el.appendChild(span);
    } else {
      el.textContent = label;
    }
    return el;
  }

  function show(model, h) {
    handlers = h || {};
    if (!cardEl) return;
    const status = model.esim || "region";
    cardEl.innerHTML = "";
    cardEl.className = `compat-card compat-card--${status}`;

    const icon = document.createElement("div");
    icon.className = "compat-card__icon";
    icon.innerHTML = Icons.get(ICON[status] || "warn");
    cardEl.appendChild(icon);

    const name = document.createElement("p");
    name.className = "compat-card__model";
    name.textContent = `${model.brand} ${model.model}`;
    cardEl.appendChild(name);

    // The internal model code confirms the exact variant (4G/5G/Pro differ).
    if (model.code) {
      const code = document.createElement("p");
      code.className = "compat-card__code";
      code.textContent = I18n.t("ui.compat.model-code", { code: model.code });
      cardEl.appendChild(code);
    }

    const title = document.createElement("h2");
    title.className = "compat-card__title";
    title.textContent = I18n.t(`ui.compat.title.${status}`);
    cardEl.appendChild(title);

    const sub = document.createElement("p");
    sub.className = "compat-card__sub";
    sub.textContent = I18n.t(`ui.compat.sub.${status}`);
    cardEl.appendChild(sub);

    // A model can carry one note (noteKey) or several (noteKeys).
    const noteKeys = model.noteKeys || (model.noteKey ? [model.noteKey] : []);
    noteKeys.forEach((key) => {
      const note = document.createElement("p");
      note.className = "compat-card__note";
      note.textContent = I18n.t(`ui.compat.note.${key}`);
      cardEl.appendChild(note);
    });

    // Carrier lock is independent of eSIM capability: an eSIM-capable but
    // carrier-locked phone can still refuse our eSIM. Airalo's check ignores
    // this; we surface it on any positive verdict.
    if (status !== "no") {
      const lock = document.createElement("p");
      lock.className = "compat-card__note compat-card__note--lock";
      lock.textContent = I18n.t("ui.compat.carrier-lock");
      cardEl.appendChild(lock);
    }

    const actions = document.createElement("div");
    actions.className = "ts-card__actions";

    if (status !== "no") {
      actions.appendChild(
        button(I18n.t("ui.compat.cta.guide"), "ts-btn--primary", () =>
          handlers.onGuide && handlers.onGuide(model)
        )
      );
    }
    actions.appendChild(
      button(I18n.t("ui.compat.cta.support"), status === "no" ? "ts-btn--primary" : "ts-btn--muted", null, true, supportMailto(model), "email")
    );
    actions.appendChild(
      button(I18n.t("ui.compat.cta.change"), "ts-btn--muted", () =>
        handlers.onChange && handlers.onChange()
      )
    );
    cardEl.appendChild(actions);

    if (lastVerifiedDate) {
      const disc = document.createElement("p");
      disc.className = "compat-card__disclaimer";
      disc.textContent = I18n.t("ui.compat.disclaimer", { date: lastVerifiedDate });
      cardEl.appendChild(disc);
    }
  }

  // No exact model in the database (after typo-tolerant search). We can't claim
  // it's unsupported, but many rarer/older phones aren't — so we say "probably
  // not, verify it yourself" and give the reliable on-device check.
  function showUnknown(query, h) {
    handlers = h || {};
    if (!cardEl) return;
    const model = { brand: "", model: (query || "").trim() };
    cardEl.innerHTML = "";
    cardEl.className = "compat-card compat-card--region";

    const icon = document.createElement("div");
    icon.className = "compat-card__icon";
    icon.innerHTML = Icons.get("warn");
    cardEl.appendChild(icon);

    if (model.model) {
      const name = document.createElement("p");
      name.className = "compat-card__model";
      name.textContent = `„${model.model}"`;
      cardEl.appendChild(name);
    }

    const title = document.createElement("h2");
    title.className = "compat-card__title";
    title.textContent = I18n.t("ui.compat.unknown.title");
    cardEl.appendChild(title);

    const sub = document.createElement("p");
    sub.className = "compat-card__sub";
    sub.textContent = I18n.t("ui.compat.unknown.sub");
    cardEl.appendChild(sub);

    const how = document.createElement("p");
    how.className = "compat-card__note";
    how.textContent = I18n.t("ui.compat.unknown.howto");
    cardEl.appendChild(how);

    const actions = document.createElement("div");
    actions.className = "compat-card__actions";
    actions.appendChild(
      button(I18n.t("ui.compat.cta.support"), "ts-btn--primary", null, true, supportMailto(model), "email")
    );
    actions.appendChild(
      button(I18n.t("ui.compat.cta.change"), "ts-btn--muted", () => handlers.onChange && handlers.onChange())
    );
    cardEl.appendChild(actions);
  }

  return { setCard, setMeta, show, showUnknown };
})();
