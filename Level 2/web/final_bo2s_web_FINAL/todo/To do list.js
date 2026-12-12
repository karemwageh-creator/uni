// Get the elements from the page
const taskInput = document.getElementById("task-input");
const addBtn = document.getElementById("add-task-btn");
const taskList = document.getElementById("task-list");
const sortSelect = document.getElementById("sort-priority");

// Add a new task
function addTask(taskData = null) {
    if (taskInput.value.trim() === "") {
        alert("Please enter a task name");
        return;
    }

    const li = document.createElement("li");
    const label = document.createElement("label");

    const checkbox = document.createElement("input");
    checkbox.type = "checkbox";
    checkbox.checked = taskData ? taskData.completed : false;
    checkbox.onchange = function () {
        updateStats();
        saveTasks();
    };

    const span = document.createElement("span");
    span.textContent = taskData ? taskData.text : taskInput.value;

    const select = document.createElement("select");
    addOption(select, "high");
    addOption(select, "medium");
    addOption(select, "low");
    select.value = taskData ? taskData.priority : "medium";
    select.onchange = function () {
        sortTasks();
        saveTasks();
    };

    const deleteBtn = document.createElement("button");
    deleteBtn.textContent = "Delete";
    deleteBtn.onclick = function () {
        li.remove();
        updateStats();
        saveTasks();
    };

    label.appendChild(checkbox);
    label.appendChild(span);
    li.appendChild(label);
    li.appendChild(select);
    li.appendChild(deleteBtn);
    taskList.appendChild(li);

    taskInput.value = "";
    updateStats();
    sortTasks();
    saveTasks();
}

// Add an option to the priority list
function addOption(select, name) {
    const option = document.createElement("option");
    option.textContent = name;
    select.appendChild(option);
}

// Save tasks in Local Storage
function saveTasks() {
    const tasks = Array.from(taskList.querySelectorAll("li")).map(function (task) {
        return {
            text: task.querySelector("span").textContent,
            completed: task.querySelector("input").checked,
            priority: task.querySelector("select").value
        };
    });

    localStorage.setItem("todoTasks", JSON.stringify(tasks));
}

// Load saved tasks from Local Storage
function loadTasks() {
    const savedTasks = JSON.parse(localStorage.getItem("todoTasks") || "[]");

    for (let task of savedTasks) {
        taskInput.value = task.text;
        addTask(task);
    }

    taskInput.value = "";
    updateStats();
    sortTasks();
}

// Update the task numbers
function updateStats() {
    const all = taskList.querySelectorAll("li").length;
    const completed = taskList.querySelectorAll("input:checked").length;

    document.getElementById("all-tasks-count").textContent = all;
    document.getElementById("completed-tasks-count").textContent = completed;
    document.getElementById("pending-tasks-count").textContent = all - completed;
}

// Sort tasks by priority
function sortTasks() {
    if (sortSelect.value === "high-low") {
        moveToEnd("high");
        moveToEnd("medium");
        moveToEnd("low");
    } else {
        moveToEnd("low");
        moveToEnd("medium");
        moveToEnd("high");
    }

    saveTasks();
}

// Move tasks with this priority to the end of the list
function moveToEnd(priority) {
    for (let task of taskList.querySelectorAll("li")) {
        if (task.querySelector("select").value === priority) {
            taskList.appendChild(task);
        }
    }
}

// Events
addBtn.onclick = addTask;
sortSelect.onchange = sortTasks;

taskInput.onkeydown = function (event) {
    if (event.key === "Enter") {
        addTask();
    }
};

// Load saved tasks when the page opens
loadTasks();

