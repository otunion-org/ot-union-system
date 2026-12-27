import {
  checkPortalConnection, getTaskDashboard, getTasks, PortalApiError,
} from "./portal-connection.js";

const status = document.getElementById("apiConnectionStatus");
const statusTitle = document.getElementById("apiConnectionTitle");
const detail = document.getElementById("apiConnectionDetail");
const number = id => document.getElementById(id);
const format = value => new Intl.NumberFormat("mn-MN").format(value ?? 0);

function show(state, title, message) {
  if (!status || !detail || !statusTitle) return;
  status.dataset.state = state;
  statusTitle.textContent = title;
  detail.textContent = message;
}

function setMetric(id, value, note) {
  const target = number(id);
  if (!target) return;
  target.textContent = format(value);
  const caption = target.parentElement?.querySelector("small");
  if (caption && note) caption.textContent = note;
}

function renderUnits(units = {}) {
  const root = number("taskUnitBreakdown");
  if (!root) return;
  const rows = Object.entries(units).sort((a, b) => b[1] - a[1]);
  root.replaceChildren();
  if (!rows.length) {
    root.textContent = "Одоогоор бүртгэлтэй ажлын мэдээлэл алга.";
    return;
  }
  for (const [unit, count] of rows) {
    const row = document.createElement("div");
    row.className = "unit-row";
    const label = document.createElement("strong");
    label.textContent = unit;
    const value = document.createElement("span");
    value.textContent = format(count) + " ажил";
    row.append(label, value);
    root.append(row);
  }
}

function renderTasks(tasks = []) {
  const root = number("taskRecentList");
  if (!root) return;
  root.replaceChildren();
  if (!tasks.length) {
    root.textContent = "Одоогоор бүртгэлтэй ажил алга.";
    return;
  }
  const labels = {
    open: "Нээлттэй", in_progress: "Хийгдэж буй",
    completed: "Дууссан", cancelled: "Цуцалсан",
  };
  for (const task of tasks) {
    const row = document.createElement("div");
    row.className = "work-row";
    const mark = document.createElement("span");
    mark.className = "work-mark";
    mark.textContent = "✓";
    const body = document.createElement("div");
    const title = document.createElement("strong");
    title.textContent = task.title;
    const meta = document.createElement("small");
    meta.textContent = [
      task.responsible_unit || "Тойрог тодорхойгүй",
      task.owner_subject,
      task.due_date ? "Дуусах: " + task.due_date : "Хугацаа заагаагүй",
    ].join(" · ");
    body.append(title, meta);
    const badge = document.createElement("span");
    badge.className = "status" + (task.status === "completed" ? " done" : task.status === "open" ? " pending" : "");
    badge.textContent = labels[task.status] || task.status;
    row.append(mark, body, badge);
    root.append(row);
  }
}

async function initialize() {
  if (!status || !detail) return;
  show("checking", "Сервертэй холбогдож байна…", "Нэвтрэлт болон ажлын мэдээллийн эрхийг шалгаж байна.");
  try {
    const connection = await checkPortalConnection();
    if (!connection.canReadTasks) {
      show("forbidden", "Эрхийн хязгаарлалт", "Нэвтэрсэн боловч tasks:read эрх олгогдоогүй. Байгууллагын эрхийн администраторт хандана уу.");
      return;
    }
    const [summary, tasks] = await Promise.all([getTaskDashboard(), getTasks()]);
    setMetric("taskTotal", summary.total_tasks, "Серверийн бодит бүртгэл");
    setMetric("taskActive", summary.active_tasks, "Нээлттэй болон хийгдэж буй");
    setMetric("taskOverdue", summary.overdue_tasks, "Хугацаа хэтэрсэн идэвхтэй ажил");
    setMetric("taskCompleted", summary.completed_tasks, "Амжилттай дууссан");
    setMetric("taskDueSoon", summary.due_soon_tasks, "Ирэх 7 хоногт дуусах");
    renderUnits(summary.tasks_by_unit);
    renderTasks(tasks);
    show("connected", "API амжилттай холбогдлоо", "Нэвтрэлт баталгаажсан. Ажлын тоон мэдээлэл серверээс шинэчлэгдэн ирлээ.");
    const demo = number("demoNotice");
    if (demo) demo.hidden = true;
    const profile = document.querySelector(".profile small");
    if (profile) profile.textContent = "Нэвтрэлт баталгаажсан";
  } catch (error) {
    if (error instanceof PortalApiError) {
      const state = error.code === "unauthenticated" ? "unauthenticated" :
        error.code === "forbidden" ? "forbidden" :
        error.code === "not_ready" ? "not_ready" : "offline";
      const title = state === "unauthenticated" ? "Нэвтрэх шаардлагатай" :
        state === "forbidden" ? "Эрхийн хязгаарлалт" :
        state === "not_ready" ? "Серверийн тохиргоо хүлээгдэж байна" : "API холболт амжилтгүй";
      show(state, title, error.message + " Одоогоор жишээ тоо харуулахгүй.");
      return;
    }
    show("offline", "API холболт амжилтгүй", "Ажлын мэдээллийг татах үед алдаа гарлаа. Дахин ачаална уу.");
  }
}

initialize();
