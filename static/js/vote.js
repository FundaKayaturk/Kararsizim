// Oyu sayfayı yenilemeden gönderir. Bu dosya yüklenmezse form normal şekilde çalışır.
(() => {
  const ERRORS = {
    400: "Bu seçenek bulunamadı. Sayfayı yenileyip tekrar dene.",
    403: "Oturumun değişmiş. Sayfayı yenileyip tekrar dene.",
    404: "Bu anket artık yok.",
  };
  const DEFAULT_ERROR = "Oyun gönderilemedi. Bağlantını kontrol edip tekrar dene.";

  async function sendVote(form, button) {
    const data = new FormData(form);
    data.set(button.name, button.value);
    const response = await fetch(form.action, {
      method: "POST",
      body: data,
      headers: { "X-Requested-With": "fetch" },
      signal: AbortSignal.timeout(15000),
    });
    if (!response.ok) throw new Error(ERRORS[response.status] ?? DEFAULT_ERROR, { cause: "server" });
    return response.text();
  }

  function replaceBody(oldBody, html) {
    const template = document.createElement("template");
    template.innerHTML = html;
    const newBody = template.content.querySelector("[data-poll-body]");
    newBody.classList.add("poll-body--fresh");
    newBody.tabIndex = -1;
    oldBody.replaceWith(newBody);
    // Basılan buton artık yok; klavye ve ekran okuyucu kullanıcısı sonuçta kalsın.
    newBody.focus({ preventScroll: true });
  }

  document.addEventListener("submit", async (event) => {
    const form = event.target.closest("[data-vote-form]");
    if (!form || !event.submitter) return;
    event.preventDefault();
    if (form.ariaBusy === "true") return;

    const body = form.closest("[data-poll-body]");
    const error = body.querySelector("[data-vote-error]");
    error.hidden = true;
    form.ariaBusy = "true";
    try {
      replaceBody(body, await sendVote(form, event.submitter));
    } catch (reason) {
      form.ariaBusy = "false";
      error.textContent = reason.cause === "server" ? reason.message : DEFAULT_ERROR;
      error.hidden = false;
    }
  });
})();
