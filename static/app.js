"use strict";

const telemetryTypes = JSON.parse(document.getElementById("telemetry-data").textContent);
const eventOptions = JSON.parse(document.getElementById("event-options").textContent);

function field(label, value) {
  const wrapper = document.createElement("div");
  wrapper.className = "field";
  const caption = document.createElement("label");
  caption.textContent = label;

  if (Array.isArray(value) && value.length === 0) {
    const input = document.createElement("textarea");
    input.value = JSON.stringify(value, null, 2);
    input.rows = 3;
    caption.appendChild(input);
    wrapper.appendChild(caption);
    const hint = document.createElement("small");
    hint.textContent = "Seznam uredite kot JSON.";
    wrapper.appendChild(hint);
    return {
      element: wrapper,
      read() {
        let parsed;
        try {
          parsed = JSON.parse(input.value);
        } catch (error) {
          throw new Error(`${label}: neveljaven JSON (${error.message}).`);
        }
        if (!Array.isArray(parsed)) {
          throw new Error(`${label}: vrednost mora biti seznam JSON.`);
        }
        return parsed;
      },
    };
  }

  if (Array.isArray(value)) {
    const group = document.createElement("fieldset");
    const legend = document.createElement("legend");
    legend.textContent = label;
    group.appendChild(legend);
    const entries = [];
    function addEntry(example) {
      const entry = field("Element", example);
      const container = document.createElement("div");
      container.className = "array-entry";
      container.appendChild(entry.element);
      const remove = document.createElement("button");
      remove.type = "button";
      remove.className = "secondary";
      remove.textContent = "Odstrani element";
      remove.addEventListener("click", () => {
        entries.splice(entries.indexOf(entry), 1);
        container.remove();
      });
      container.appendChild(remove);
      group.insertBefore(container, add);
      entries.push(entry);
    }
    const add = document.createElement("button");
    add.type = "button";
    add.className = "secondary";
    add.textContent = "Dodaj element";
    add.addEventListener("click", () => addEntry(value[0]));
    group.appendChild(add);
    value.forEach(addEntry);
    return { element: group, read: () => entries.map((entry) => entry.read()) };
  }

  if (value !== null && typeof value === "object") {
    const group = document.createElement("fieldset");
    const legend = document.createElement("legend");
    legend.textContent = label;
    group.appendChild(legend);
    const fields = Object.entries(value).map(([key, item]) => {
      const child = field(key, item);
      group.appendChild(child.element);
      return [key, child];
    });
    return {
      element: group,
      read: () => Object.fromEntries(fields.map(([key, child]) => [key, child.read()])),
    };
  }

  let input;
  if (label === "siDogodekPosegSpremembaOznaka") {
    input = document.createElement("select");
    eventOptions.forEach((option) => {
      const item = document.createElement("option");
      item.value = option.value;
      item.textContent = `${option.value} — ${option.label}`;
      input.appendChild(item);
    });
    input.value = value;
  } else {
    input = document.createElement("input");
    input.type = typeof value === "number" ? "number" : "text";
    if (typeof value === "number") input.step = "any";
    input.value = value;
  }
  if (typeof value === "number") input.required = true;
  caption.appendChild(input);
  wrapper.appendChild(caption);
  return {
    element: wrapper,
    read() {
      if (typeof value === "number") {
        if (input.value.trim() === "" || !Number.isFinite(input.valueAsNumber)) {
          throw new Error(`${label}: vnesite veljavno število.`);
        }
        return input.valueAsNumber;
      }
      return input.value;
    },
  };
}

document.querySelectorAll("form[data-endpoint]").forEach((form) => {
  const endpoint = form.dataset.endpoint;
  const editor = field("Sporočila", telemetryTypes[endpoint].example);
  form.querySelector(".fields").appendChild(editor.element);
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const output = form.querySelector("output");
    const button = form.querySelector('button[type="submit"]');
    let payload;
    try {
      payload = editor.read();
      if (payload.length === 0) throw new Error("Dodajte vsaj eno sporočilo.");
    } catch (error) {
      output.className = "error";
      output.textContent = error.message;
      return;
    }
    button.disabled = true;
    output.className = "";
    output.textContent = "Pošiljanje …";
    try {
      const response = await fetch(`/send/${endpoint}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || `HTTP ${response.status}`);
      output.className = "success";
      output.textContent = `Poslano. Odgovor ARSO: ${JSON.stringify(data.result, null, 2)}`;
    } catch (error) {
      output.className = "error";
      output.textContent = `Napaka: ${error.message}`;
    } finally {
      button.disabled = false;
    }
  });
});
