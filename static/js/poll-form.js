// Seçenek satırlarını açar ve kapatır. Sayfada her zaman 5 satır vardır;
// boş kalan satırları sunucu yok sayar.
(() => {
  const form = document.querySelector("[data-poll-form]");
  const rows = [...form.querySelectorAll(".option-field")];
  const inputs = rows.map((row) => row.querySelector("input"));
  const addButton = form.querySelector("[data-add-option]");
  const MIN_OPTIONS = 2;

  const visibleCount = () => rows.filter((row) => !row.hidden).length;

  function show(count) {
    rows.forEach((row, index) => {
      row.hidden = index >= count;
      row.querySelector("button").hidden = count <= MIN_OPTIONS;
    });
    addButton.hidden = count >= rows.length;
  }

  addButton.addEventListener("click", () => {
    const count = visibleCount();
    show(count + 1);
    inputs[count].focus();
  });

  rows.forEach((row, index) => {
    row.querySelector("button").addEventListener("click", () => {
      // Alttaki seçenekler yukarı kayar, böylece renkler hep sırayla gider.
      for (let i = index; i < inputs.length - 1; i += 1) inputs[i].value = inputs[i + 1].value;
      inputs.at(-1).value = "";
      const count = visibleCount() - 1;
      show(count);
      inputs[Math.min(index, count - 1)].focus();
    });
  });

  show(visibleCount());
})();
