"use strict";

const telemetryTypes = JSON.parse(document.getElementById("telemetry-data").textContent);
const eventOptions = JSON.parse(document.getElementById("event-options").textContent);
let parameterOptions = null;
let measurementUnitOptions = null;
let boundaryTypeOptions = null;
const operatingStatusFields = ["siObrStaNapTehEnoteSimbol", "siObraStaNapTehEnoteSimbol"];
const measurementStatusOptions = [
  { value: "V", label: "Vrednost je veljavna: merilnik je deloval brez posebnosti in napak, izmerjena vrednost pa je znotraj merilnega območja in veljavnega območja kalibracije." },
  { value: "M", label: "Vzdrževanje merilne opreme: v času meritev je potekalo samodejno ali ročno vzdrževanje merilne opreme." },
  { value: "S", label: "Nadomestna vrednost: pri parametrih obratovalnega stanja naprave ali stanja odpadnih plinov merilnik ne obratuje, nadomestna vrednost pa se uporablja za izračun izmerjenih koncentracij ali volumskega pretoka na normne ali referenčne pogoje." },
  { value: "E", label: "Napaka ali motnja v merilniku: kateri od bistvenih parametrov delovanja merilne opreme ne dosega zahtevanih vrednosti." },
  { value: "O", label: "Prekoračitev zgornje meje merilnega območja: signal merilnika presega njegovo delovno merilno območje, npr. 20 mA pri izhodnem signalu 4–20 mA ali 10 V pri izhodnem signalu 0–10 V." },
  { value: "U", label: "Prekoračitev zgornje meje certifikacijskega območja merilne metode (iz testa QAL-2 po postopku SIST EN 14181)." },
  { value: "Q", label: "Vrednost pod mejo določanja (angl. LOQ – limit of quantification) merilne metode." },
  { value: "Y", label: "SSTA vrednost emisijske koncentracije je manjša od CL." },
  { value: "X", label: "VSTA ali DPV vrednost ni veljavna zaradi nezadostnega deleža veljavnih FLD ali VSTA glede na predpis ali okoljevarstveno dovoljenje. VSTA je veljavna, če je veljavnih več kot polovica FLD vrednosti do 5. 7. 2028 oziroma več kot dve tretjini od 5. 7. 2028 naprej." },
  { value: "H", label: "Vrednost emisijske koncentracije je izražena v mokrem stanju odpadnih plinov." },
  { value: "N", label: "Ni podatka." },
];
const exceedanceOptions = [
  { value: "L", label: "Uporabi se, če STA, SSTA, VSTA ali LTA presega MV ali ne dosega spodnje mejne vrednosti (npr. zahtevane najnižje temperature v komori za sežig odpadkov) in ne gre za preseganje A, B, C ali G." },
  { value: "A", label: "Preseganje MV, predpisane za sežigalnice ali naprave za sosežig odpadkov, v evidenci kompleksa vpisane s tipom meje »Emisije snovi v zrak – mejna koncentracija MVA«." },
  { value: "B", label: "Preseganje MV, predpisane za sežigalnice ali naprave za sosežig odpadkov, v evidenci kompleksa vpisane s tipom meje »Emisije snovi v zrak – mejna koncentracija MVB«." },
  { value: "C", label: "Preseganje MV za sežigalnice odpadkov v izrednih stanjih obratovanja naprave, v evidenci kompleksa vpisane s tipom meje »Emisije snovi v zrak – mejna koncentracija MVC«." },
  { value: "G", label: "Preseganje MV za drsečo 24-urno povprečno vrednost, v evidenci kompleksa vpisane s tipom meje »Emisije snovi v zrak – mejna koncentracija MV24h«." },
];
const operatingStatusOptions = [
  { value: "SO", label: "Stacionarno obratovanje: obratovanje znotraj MV procesnih parametrov, ki zagotavljajo stabilno obratovanje in izpolnjevanje zahtev glede MV. Pri sosežigu odpadkov se uporabi MX, sicer SO; za obstoječo cementarno se SO uporabi pri običajnem obratovanju z odpadki kot gorivom. Prazno polje v novem sistemu ni primerno." },
  { value: "ST", label: "Stanje zagona: od vklopa naprave do doseženih obratovalnih parametrov za stacionarno obratovanje." },
  { value: "SP", label: "Stanje zaustavitve: od namernega izklopa ali začetka zaustavitve do popolne zaustavitve. Za obstoječo cementarno to pomeni ustavitev dovajanja goriv in surovin zaradi popolne zaustavitve peči ali vzdrževalnih del na proizvodni liniji." },
  { value: "LC", label: "Sprememba obremenitve: nadzorovana sprememba, večja od normalnega nihanja, od namerne spremembe do doseženih obratovalnih parametrov za stacionarno obratovanje." },
  { value: "FC", label: "Sprememba deleža goriv: sprememba razmerja oziroma deležev goriv, večja od normalnega nihanja, od nadzorovane spremembe do doseženih obratovalnih parametrov za stacionarno obratovanje." },
  { value: "MC", label: "Sprememba surovine: nadzorovana sprememba količine, razmerja oziroma deležev surovin, ki ni povezana s spremembo obremenitve LC." },
  { value: "NS", label: "Nestacionarno obratovanje: nenamerna ali nenadzorovana sprememba in odstopanje procesnih parametrov, večje od običajnega nihanja v okviru MV stacionarnega obratovanja, ki ni posledica ST, SP ali LC." },
  { value: "MX", label: "Mešano obratovanje: stacionarno obratovanje in mešana kurjava dveh ali več goriv ali sosežig odpadkov. Za obstoječo cementarno se uporabi pri izrednem obratovanju brez odpadkov kot goriva." },
  { value: "DI", label: "Večja motnja v procesu: nenaden izpad ali motnja v enem ali več procesnih sklopih, na primer izpad gorilnika, zamašitev dovoda goriva ali kanalov, samodejni izklop elektrofiltra ali okvara filtrnega elementa." },
  { value: "BY", label: "Pomožno obratovanje oziroma by pass: obvod odpadnih plinov mimo čistilnih naprav, ki ni povezan z večjo motnjo v procesu DI." },
  { value: "NO", label: "Naprava ne obratuje: ves čas, ko naprava v koledarskem letu ne obratuje in mora DAHS zagotavljati najmanj 99 % razpoložljivost podatkov." },
  { value: "NP", label: "Ni podatka: DAHS nima na razpolago zadostnih podatkov o procesnih parametrih za določitev obratovalnega stanja naprave." },
];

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
  const options = label === "siDogodekPosegSpremembaOznaka"
    ? eventOptions
    : label === "siStatusMeritevSimbol" ? measurementStatusOptions
    : label === "siPreseganjeSimbol" ? exceedanceOptions
    : operatingStatusFields.includes(label) ? operatingStatusOptions : null;
  if (label === "siParameterSifra") {
    input = document.createElement("select");
    input.className = "parameter-select";
    populateParameters(input, value);
  } else if (label === "siMerskaEnotaSifra") {
    input = document.createElement("select");
    input.className = "measurement-unit-select";
    populateMeasurementUnits(input, value);
  } else if (label === "siTipMejeSifra") {
    input = document.createElement("select");
    input.className = "boundary-type-select";
    populateBoundaryTypes(input, value);
  } else if (options) {
    input = document.createElement("select");
    if ((operatingStatusFields.includes(label) || label === "siPreseganjeSimbol")
        && !options.some((option) => option.value === value)) {
      const current = document.createElement("option");
      current.value = value;
      current.textContent = `${value} — ni v šifrantu`;
      input.appendChild(current);
    }
    options.forEach((option) => {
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

function populateParameters(select, value) {
  select.replaceChildren();
  if (!parameterOptions || !parameterOptions.some((option) => option.value === value)) {
    const current = document.createElement("option");
    current.value = value;
    current.textContent = parameterOptions ? `${value} — ni v šifrantu` : value;
    select.appendChild(current);
  }
  if (parameterOptions) {
    parameterOptions.forEach((option) => {
      const item = document.createElement("option");
      item.value = option.value;
      item.textContent = `${option.value} — ${option.label}`;
      select.appendChild(item);
    });
  }
  select.value = value;
}

function populateMeasurementUnits(select, value) {
  select.replaceChildren();
  if (!measurementUnitOptions || !measurementUnitOptions.some((option) => option.value === value)) {
    const current = document.createElement("option");
    current.value = value;
    current.textContent = measurementUnitOptions ? `${value} — ni v šifrantu` : value;
    select.appendChild(current);
  }
  if (measurementUnitOptions) {
    measurementUnitOptions.forEach((option) => {
      const item = document.createElement("option");
      item.value = option.value;
      item.textContent = `${option.value} — ${option.label}`;
      select.appendChild(item);
    });
  }
  select.value = value;
}

function populateBoundaryTypes(select, value) {
  select.replaceChildren();
  if (!boundaryTypeOptions || !boundaryTypeOptions.some((option) => option.value === value)) {
    const current = document.createElement("option");
    current.value = value;
    current.textContent = boundaryTypeOptions ? `${value} — ni v šifrantu` : value;
    select.appendChild(current);
  }
  if (boundaryTypeOptions) {
    boundaryTypeOptions.forEach((option) => {
      const item = document.createElement("option");
      item.value = option.value;
      item.textContent = `${option.value} — ${option.label}`;
      select.appendChild(item);
    });
  }
  select.value = value;
}

async function loadParameters() {
  const status = document.getElementById("parameter-status");
  const retry = document.getElementById("retry-parameters");
  retry.hidden = true;
  status.className = "";
  status.textContent = "Nalaganje šifranta parametrov …";
  try {
    const response = await fetch("/parameters");
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || `HTTP ${response.status}`);
    parameterOptions = data;
    document.querySelectorAll(".parameter-select").forEach((select) => {
      populateParameters(select, select.value);
    });
    status.textContent = "";
  } catch (error) {
    status.className = "error";
    status.textContent = `Šifranta parametrov ni bilo mogoče naložiti: ${error.message}`;
    retry.hidden = false;
  }
}

async function loadMeasurementUnits() {
  const status = document.getElementById("measurement-unit-status");
  const retry = document.getElementById("retry-measurement-units");
  retry.hidden = true;
  status.className = "";
  status.textContent = "Nalaganje šifranta merskih enot …";
  try {
    const response = await fetch("/measurement-units");
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || `HTTP ${response.status}`);
    measurementUnitOptions = data;
    document.querySelectorAll(".measurement-unit-select").forEach((select) => {
      populateMeasurementUnits(select, select.value);
    });
    status.textContent = "";
  } catch (error) {
    status.className = "error";
    status.textContent = `Šifranta merskih enot ni bilo mogoče naložiti: ${error.message}`;
    retry.hidden = false;
  }
}

async function loadBoundaryTypes() {
  const status = document.getElementById("boundary-type-status");
  const retry = document.getElementById("retry-boundary-types");
  retry.hidden = true;
  status.className = "";
  status.textContent = "Nalaganje šifranta tipov mej …";
  try {
    const response = await fetch("/boundary-types");
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || `HTTP ${response.status}`);
    boundaryTypeOptions = data;
    document.querySelectorAll(".boundary-type-select").forEach((select) => {
      populateBoundaryTypes(select, select.value);
    });
    status.textContent = "";
  } catch (error) {
    status.className = "error";
    status.textContent = `Šifranta tipov mej ni bilo mogoče naložiti: ${error.message}`;
    retry.hidden = false;
  }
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

document.getElementById("retry-parameters").addEventListener("click", loadParameters);
document.getElementById("retry-measurement-units").addEventListener("click", loadMeasurementUnits);
document.getElementById("retry-boundary-types").addEventListener("click", loadBoundaryTypes);
loadParameters();
loadMeasurementUnits();
loadBoundaryTypes();
