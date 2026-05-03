const statsGrid = document.getElementById("stats-grid");
const taskSummaryBody = document.getElementById("task-summary-body");
const entriesBody = document.getElementById("entries-body");
const form = document.getElementById("entry-form");
const formMessage = document.getElementById("form-message");
const taskFilter = document.getElementById("task-filter");
const dateInput = form.querySelector('input[name="date"]');
const dateWeekday = document.getElementById("date-weekday");
const flightTypeInput = form.querySelector('input[name="flightType"]');
const registrationInput = form.querySelector('input[name="registration"]');

let allEntries = [];
let activeTaskFilter = "ALL";
let typeToRegistration = {};
let registrationToType = {};

const TASK_LABELS = {
  "1": "Seznamovací let",
  "2": "Přímočarý let a zatáčky",
  "3": "Mezní letové režimy",
  "4": "Okruhy",
  "5": "Opravy vadných přistání",
  "6": "Vymezený prostor, mimořádné případy za letu",
  "7": "Pokročilá pilotáž",
  "8": "Přezkoušení před samostatným letem",
  "9": "Samostatný let pro zdokonalení pilotáže",
  "10": "Termika, vlna, navigační let",
  PZK: "Pilotní zkouška",
};

const TASK_RECOMMENDED_FLIGHTS = {
  "1": "1A",
  "2": "3A",
  "3": "3A",
  "4": "20N",
  "5": "6N",
  "6": "15N",
  "7": "4",
};

function formatMinutes(minutes) {
  const safeMinutes = Number.isFinite(minutes) ? Math.max(0, Math.floor(minutes)) : 0;
  const hours = Math.floor(safeMinutes / 60);
  const mins = safeMinutes % 60;
  return `${hours}:${String(mins).padStart(2, "0")}`;
}

function getTaskLabel(taskNumber) {
  const normalized = String(taskNumber || "").trim().toUpperCase();
  return TASK_LABELS[normalized] || "";
}

function normalizeTaskNumber(taskNumber) {
  return String(taskNumber || "").trim().toUpperCase();
}

function normalizeAircraftValue(value) {
  return String(value || "").trim().toUpperCase();
}

function pickMostFrequent(countsByValue) {
  const entries = Object.entries(countsByValue || {});
  if (!entries.length) {
    return "";
  }

  return entries
    .sort((a, b) => {
      if (b[1] !== a[1]) {
        return b[1] - a[1];
      }
      return a[0].localeCompare(b[0]);
    })[0][0];
}

function buildAircraftMappings(entries) {
  const countsByType = {};
  const countsByRegistration = {};

  entries.forEach((entry) => {
    const type = normalizeAircraftValue(entry.flightType);
    const registration = normalizeAircraftValue(entry.registration);

    if (!type || !registration) {
      return;
    }

    countsByType[type] = countsByType[type] || {};
    countsByType[type][registration] = (countsByType[type][registration] || 0) + 1;

    countsByRegistration[registration] = countsByRegistration[registration] || {};
    countsByRegistration[registration][type] = (countsByRegistration[registration][type] || 0) + 1;
  });

  typeToRegistration = Object.fromEntries(
    Object.entries(countsByType).map(([type, registrations]) => [type, pickMostFrequent(registrations)]),
  );

  registrationToType = Object.fromEntries(
    Object.entries(countsByRegistration).map(([registration, types]) => [registration, pickMostFrequent(types)]),
  );
}

function syncRegistrationFromType() {
  if (!flightTypeInput || !registrationInput) {
    return;
  }

  const normalizedType = normalizeAircraftValue(flightTypeInput.value);
  flightTypeInput.value = normalizedType;

  if (!normalizedType || !typeToRegistration[normalizedType]) {
    return;
  }

  registrationInput.value = typeToRegistration[normalizedType];
}

function syncTypeFromRegistration() {
  if (!flightTypeInput || !registrationInput) {
    return;
  }

  const normalizedRegistration = normalizeAircraftValue(registrationInput.value);
  registrationInput.value = normalizedRegistration;

  if (!normalizedRegistration || !registrationToType[normalizedRegistration]) {
    return;
  }

  flightTypeInput.value = registrationToType[normalizedRegistration];
}

function getRecommendedFlights(taskNumber) {
  const normalized = normalizeTaskNumber(taskNumber);
  return TASK_RECOMMENDED_FLIGHTS[normalized] || "-";
}

function parseDateInputValue(value) {
  const dateText = String(value || "").trim();
  if (!dateText) {
    return null;
  }

  const isoMatch = dateText.match(/^(\d{4})-(\d{2})-(\d{2})$/);
  if (isoMatch) {
    const year = Number(isoMatch[1]);
    const month = Number(isoMatch[2]);
    const day = Number(isoMatch[3]);
    return new Date(year, month - 1, day);
  }

  const czMatch = dateText.match(/^(\d{2})\.(\d{2})\.(\d{4})$/);
  if (czMatch) {
    const day = Number(czMatch[1]);
    const month = Number(czMatch[2]);
    const year = Number(czMatch[3]);
    return new Date(year, month - 1, day);
  }

  return null;
}

function formatDateForApi(value) {
  const dateText = String(value || "").trim();
  const isoMatch = dateText.match(/^(\d{4})-(\d{2})-(\d{2})$/);
  if (!isoMatch) {
    return dateText;
  }
  return `${isoMatch[3]}.${isoMatch[2]}.${isoMatch[1]}`;
}

function formatWeekdayText(dateValue) {
  const parsedDate = parseDateInputValue(dateValue);
  if (!parsedDate || Number.isNaN(parsedDate.getTime())) {
    return "Den: -";
  }

  const weekday = new Intl.DateTimeFormat("cs-CZ", { weekday: "long" }).format(parsedDate);
  const capitalized = weekday.charAt(0).toUpperCase() + weekday.slice(1);
  return `Den: ${capitalized}`;
}

function updateDateWeekday() {
  if (!dateWeekday || !dateInput) {
    return;
  }
  dateWeekday.textContent = formatWeekdayText(dateInput.value);
}

function setDateInputToToday() {
  if (!dateInput) {
    return;
  }

  const now = new Date();
  const year = now.getFullYear();
  const month = String(now.getMonth() + 1).padStart(2, "0");
  const day = String(now.getDate()).padStart(2, "0");
  dateInput.value = `${year}-${month}-${day}`;
  updateDateWeekday();
}

function formatTaskDisplay(taskNumber) {
  const normalized = normalizeTaskNumber(taskNumber);
  const label = getTaskLabel(normalized);
  if (!normalized) {
    return "-";
  }
  return label ? `${normalized} - ${label}` : normalized;
}

function renderTaskFilter(tasks) {
  if (!taskFilter) {
    return;
  }

  const options = [
    '<option value="ALL">Všechny úlohy</option>',
    ...tasks.map((task) => {
      const taskNumber = normalizeTaskNumber(task.taskNumber);
      return `<option value="${taskNumber}">${formatTaskDisplay(taskNumber)}</option>`;
    }),
  ];

  taskFilter.innerHTML = options.join("");
  const hasActiveFilter = tasks.some((task) => normalizeTaskNumber(task.taskNumber) === activeTaskFilter);
  taskFilter.value = hasActiveFilter ? activeTaskFilter : "ALL";
  activeTaskFilter = taskFilter.value;
}

function renderStats(totals) {
  const cards = [
    { label: "Počet Všech Letů", value: totals.flightCount },
    { label: "Počet Různých Úkolů", value: totals.taskCount },
    { label: "Celkový Nálet", value: totals.totalTime },
  ];

  statsGrid.innerHTML = cards
    .map(
      (card) => `
        <article class="stat-card">
          <span>${card.label}</span>
          <strong>${card.value}</strong>
        </article>
      `,
    )
    .join("");
}

function renderTaskSummary(tasks, totals) {
  if (!tasks.length) {
    taskSummaryBody.innerHTML = '<tr><td colspan="5" class="empty">Zatím nejsou zadané žádné lety.</td></tr>';
    return;
  }

  taskSummaryBody.innerHTML = tasks
    .map(
      (task) => `
        <tr>
          <td>${formatTaskDisplay(task.taskNumber)}</td>
          <td>${task.flightCount}</td>
          <td>${getRecommendedFlights(task.taskNumber)}</td>
          <td>${task.totalTime}</td>
          <td>${totals.totalTime}</td>
        </tr>
      `,
    )
    .join("");
}

function renderEntries(entries, taskFilterValue = "ALL") {
  if (!entries.length) {
    entriesBody.innerHTML = '<tr><td colspan="7" class="empty">Zatím nejsou zadané žádné lety.</td></tr>';
    return;
  }

  const taskTotals = {};
  let totalMinutesToDate = 0;
  const filteredRows = [];

  entries.forEach((entry) => {
      const durationMinutes = Number(entry.durationMinutes) || 0;
      const taskNumber = normalizeTaskNumber(entry.taskNumber) || "-";

      totalMinutesToDate += durationMinutes;
      taskTotals[taskNumber] = (taskTotals[taskNumber] || 0) + durationMinutes;

      const isVisible = taskFilterValue === "ALL" || taskNumber === taskFilterValue;
      if (!isVisible) {
        return;
      }

      filteredRows.push(`
        <tr>
          <td>${entry.date}</td>
          <td>${entry.flightType || "-"}</td>
          <td>${entry.registration || "-"}</td>
          <td>${formatTaskDisplay(taskNumber)}</td>
          <td>${entry.duration}</td>
          <td>${formatMinutes(taskTotals[taskNumber])}</td>
          <td>${formatMinutes(totalMinutesToDate)}</td>
        </tr>
      `);
    });

  if (!filteredRows.length) {
    entriesBody.innerHTML = '<tr><td colspan="7" class="empty">Pro vybranou úlohu nejsou žádné lety.</td></tr>';
    return;
  }

  entriesBody.innerHTML = filteredRows.join("");
}

async function loadFlights() {
  const response = await fetch("/api/flights");
  const data = await response.json();
  allEntries = data.entries;
  buildAircraftMappings(allEntries);
  renderStats(data.totals);
  renderTaskSummary(data.tasks, data.totals);
  renderTaskFilter(data.tasks);
  renderEntries(allEntries, activeTaskFilter);
}

if (taskFilter) {
  taskFilter.addEventListener("change", (event) => {
    activeTaskFilter = event.target.value;
    renderEntries(allEntries, activeTaskFilter);
  });
}

if (flightTypeInput) {
  flightTypeInput.addEventListener("change", syncRegistrationFromType);
  flightTypeInput.addEventListener("blur", syncRegistrationFromType);
}

if (registrationInput) {
  registrationInput.addEventListener("change", syncTypeFromRegistration);
  registrationInput.addEventListener("blur", syncTypeFromRegistration);
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  formMessage.textContent = "";

  const formData = new FormData(form);
  const payload = {
    date: formatDateForApi(formData.get("date")),
    flightType: formData.get("flightType"),
    registration: formData.get("registration"),
    taskNumber: formData.get("taskNumber"),
    durationMinutes: formData.get("duration"),
  };

  const response = await fetch("/api/flights", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(payload),
  });

  const data = await response.json();
  if (!response.ok) {
    formMessage.textContent = data.error || "Zápis se nepodařilo uložit.";
    return;
  }

  form.reset();
  setDateInputToToday();
  formMessage.textContent = "Let byl uložen.";
  await loadFlights();
});

if (dateInput) {
  dateInput.addEventListener("change", updateDateWeekday);
  dateInput.addEventListener("input", updateDateWeekday);
}

loadFlights();
setDateInputToToday();