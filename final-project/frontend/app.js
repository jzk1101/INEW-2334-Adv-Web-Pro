]633;E;printf '// Shared API configuration\\n\\n';7d4184a6-d32f-4165-a88e-32e5108ae425]633;C// Shared API configuration

const API_BASE = 'http://127.0.0.1:5000/api';

// Helper for authenticated requests
async function authFetch(endpoint, options = {}) {
    const token = localStorage.getItem('jwt_token');

    const headers = {
        'Content-Type': 'application/json',
        ...(token ? { 'Authorization': `Bearer ${token}` } : {})
    };

    const response = await fetch(`${API_BASE}${endpoint}`, {
        ...options,
        headers: { ...headers, ...options.headers }
    });

    if (response.status === 401) {
        alert('Session expired. Please log in again.');
        localStorage.removeItem('jwt_token');
        window.location.href = 'index.html';
        return null;
    }

    return response;
}

// Authentication page
(() => {
    if (!document.getElementById('login-form')) return;

const loginForm = document.getElementById('login-form');
const registerForm = document.getElementById('register-form');
const message = document.getElementById('message');

// Display feedback messages
function showMessage(text, type) {
    message.textContent = text;
    message.className = type;
}

// Handle user registration
registerForm.addEventListener('submit', async (event) => {
    event.preventDefault();

    const username = document.getElementById('register-username').value.trim();
    const password = document.getElementById('register-password').value;

    try {
        const response = await fetch(`${API_BASE}/register`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ username, password })
        });

        const data = await response.json();

        if (!response.ok) {
            showMessage(data.error, 'error');
            return;
        }

        showMessage('Registration successful. Please log in.', 'success');

        registerForm.reset();

        document.getElementById('login-username').value = username;

    } catch (error) {
        showMessage('Unable to connect to the server.', 'error');
    }
});

// Handle user login
loginForm.addEventListener('submit', async (event) => {
    event.preventDefault();

    const username = document.getElementById('login-username').value.trim();
    const password = document.getElementById('login-password').value;

    try {
        const response = await fetch(`${API_BASE}/login`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ username, password })
        });

        const data = await response.json();

        if (!response.ok) {
            showMessage(data.error, 'error');
            return;
        }

        // Store JWT
        localStorage.setItem('jwt_token', data.token);

        // Redirect to dashboard
        window.location.href = 'dashboard.html';

    } catch (error) {
        showMessage('Unable to connect to the server.', 'error');
    }
});
})();


// Dashboard page
(() => {
    if (!document.getElementById('project-form')) return;

const message = document.getElementById('message');
let projects = [];
let tasks = [];
const projectForm = document.getElementById('project-form');
const taskForm = document.getElementById('task-form');

let editingTaskId = null;
let editingProjectId = null;

// Display feedback messages
function showMessage(text, type) {
    message.textContent = text;
    message.className = type;
}

// Load authenticated user profile
async function loadProfile() {
    try {
        const response = await authFetch('/profile');

        if (!response) {
            return;
        }

        const data = await response.json();

        if (!response.ok) {
            showMessage(data.error, 'error');
            return;
        }

        document.getElementById('user-profile').textContent =
            `${data.username} (${data.role})`;

    } catch (error) {
        showMessage('Unable to load user profile.', 'error');
    }
}

// Logout
function logout() {
    localStorage.removeItem('jwt_token');
    window.location.href = 'index.html';
}

document.getElementById('logout-button')
    .addEventListener('click', logout);

// Initialize dashboard
async function initializeDashboard() {
    if (!localStorage.getItem('jwt_token')) {
        window.location.href = 'index.html';
        return;
    }

    await loadProfile();
    await loadProjects();
    await loadTasks();
}

async function loadProjects() {
    try {
        const response = await authFetch('/projects');

        if (!response) {
            return;
        }

        const data = await response.json();

        if (!response.ok) {
            showMessage(data.error, 'error');
            return;
        }

        projects = data.data;

        renderProjects();
        populateProjectDropdown();

    } catch (error) {
        showMessage('Unable to load projects.', 'error');
    }
}

function renderProjects() {
    const container = document.getElementById('project-list');

    container.replaceChildren();

    if (projects.length === 0) {
        container.textContent = 'No projects available.';
        return;
    }

    projects.forEach(project => {
        const card = document.createElement('div');
        card.className = 'record-card';
        card.id = `project-${project.id}`;

        const title = document.createElement('h3');
        title.textContent = project.title;

        const description = document.createElement('p');
        description.textContent = project.description;

        const owner = document.createElement('p');
        owner.textContent = `Owner ID: ${project.user_id}`;

        card.append(title, description, owner);
        container.appendChild(card);
    });
}
function populateProjectDropdown() {
    const dropdown = document.getElementById('task-project');
    const selectedProject = dropdown.value;

    dropdown.replaceChildren();

    const placeholder = document.createElement('option');
    placeholder.value = '';
    placeholder.textContent = 'Select a project';

    dropdown.appendChild(placeholder);

    projects.forEach(project => {
        const option = document.createElement('option');

        option.value = project.id;
        option.textContent = project.title;

        dropdown.appendChild(option);
    });

    if (projects.some(project => String(project.id) === selectedProject)) {
        dropdown.value = selectedProject;
    }
}

projectForm.addEventListener('submit', async (event) => {
    event.preventDefault();

    const title = document.getElementById('project-title').value.trim();
    const description = document.getElementById('project-description').value;

    const isEditing = editingProjectId !== null;

    const endpoint = isEditing
        ? `/projects/${editingProjectId}`
        : '/projects';

    const method = isEditing ? 'PUT' : 'POST';

    try {
        const response = await authFetch(endpoint, {
            method: method,
            body: JSON.stringify({ title, description })
        });

        if (!response) {
            return;
        }

        const data = await response.json();

        if (!response.ok) {
            showMessage(data.error, 'error');
            return;
        }

        showMessage(data.message, 'success');

        resetProjectForm();

        await loadProjects();
        renderTasks();
    } catch (error) {
        showMessage('Unable to save project.', 'error');
    }
});

function editProject(project) {
    editingProjectId = project.id;

    document.getElementById('project-title').value =
        project.title;

    document.getElementById('project-description').value =
        project.description;

    document.getElementById('project-submit').textContent =
        'Update Project';

    document.getElementById('project-cancel').hidden = false;

    document.getElementById('project-title').focus();
}

function resetProjectForm() {
    editingProjectId = null;

    projectForm.reset();

    document.getElementById('project-submit').textContent =
        'Create Project';

    document.getElementById('project-cancel').hidden = true;
}

document.getElementById('project-cancel')
    .addEventListener('click', resetProjectForm);

 async function deleteProject(projectId) {
    const confirmed = confirm(
        'Delete this project and all its associated tasks?'
    );

    if (!confirmed) {
        return;
    }

    try {
        const response = await authFetch(`/projects/${projectId}`, {
            method: 'DELETE'
        });

        if (!response) {
            return;
        }

        const data = await response.json();

        if (!response.ok) {
            showMessage(data.error, 'error');
            return;
        }

        showMessage(data.message, 'success');

        if (editingProjectId === projectId) {
            resetProjectForm();
        }

        await loadProjects();
        await loadTasks();
    } catch (error) {
        showMessage('Unable to delete project.', 'error');
    }
}   

function renderProjects() {
    const container = document.getElementById('project-list');

    container.replaceChildren();

    if (projects.length === 0) {
        container.textContent = 'No projects available.';
        return;
    }

    projects.forEach(project => {
        const card = document.createElement('div');
        card.className = 'record-card';
        card.id = `project-${project.id}`;

        const title = document.createElement('h3');
        title.textContent = project.title;

        const description = document.createElement('p');
        description.textContent = project.description;

        const owner = document.createElement('p');
        owner.textContent = `Owner ID: ${project.user_id}`;

        // Edit button
        const editButton = document.createElement('button');
        editButton.textContent = 'Edit';

        editButton.addEventListener('click', () => {
            editProject(project);
        });

        // Delete button
        const deleteButton = document.createElement('button');
        deleteButton.textContent = 'Delete';
        deleteButton.className = 'delete-button';

        deleteButton.addEventListener('click', () => {
            deleteProject(project.id);
        });

        // Group action buttons
        const actions = document.createElement('div');
        actions.className = 'record-actions';

        actions.append(editButton, deleteButton);

        card.append(title, description, owner, actions);

        container.appendChild(card);
    });
}
async function loadTasks() {
    try {
        const response = await authFetch('/tasks');

        if (!response) {
            return;
        }

        const data = await response.json();

        if (!response.ok) {
            showMessage(data.error, 'error');
            return;
        }

        tasks = data.data;

        if (
            editingTaskId !== null &&
            !tasks.some(task => task.id === editingTaskId)
        ) {
            resetTaskForm();
        }

        renderTasks();

    } catch (error) {
        showMessage('Unable to load tasks.', 'error');
    }
}
function renderTasks() {
    const container = document.getElementById('task-list');

    container.replaceChildren();

    if (tasks.length === 0) {
        container.textContent = 'No tasks available.';
        return;
    }

    tasks.forEach(task => {
        const card = document.createElement('div');
        card.className = 'record-card';
        card.id = `task-${task.id}`;

        const title = document.createElement('h3');
        title.textContent = task.title;

        const description = document.createElement('p');
        description.textContent = task.description;

        const project = projects.find(
            project => project.id === task.project_id
        );

        const projectName = document.createElement('p');
        projectName.textContent =
            `Project: ${project ? project.title : 'Unknown'}`;

        const status = document.createElement('p');
        status.textContent =
            `Status: ${task.status.replaceAll('_', ' ')}`;

        status.className = `task-status ${task.status}`;

        const owner = document.createElement('p');
        owner.textContent = `Owner ID: ${task.user_id}`;

        // Edit button
        const editButton = document.createElement('button');
        editButton.textContent = 'Edit';

        editButton.addEventListener('click', () => {
            editTask(task);
        });

        // Delete button
        const deleteButton = document.createElement('button');
        deleteButton.textContent = 'Delete';
        deleteButton.className = 'delete-button';

        deleteButton.addEventListener('click', () => {
            deleteTask(task.id);
        });

        // Group action buttons
        const actions = document.createElement('div');
        actions.className = 'record-actions';

        actions.append(editButton, deleteButton);

        card.append(
            title,
            description,
            projectName,
            status,
            owner,
            actions
        );

        container.appendChild(card);
    });
}

taskForm.addEventListener('submit', async (event) => {
    event.preventDefault();

    const title = document.getElementById('task-title').value.trim();
    const description = document.getElementById('task-description').value;
    const status = document.getElementById('task-status').value;
    const projectId = Number(document.getElementById('task-project').value);

    const isEditing = editingTaskId !== null;

    const endpoint = isEditing
        ? `/tasks/${editingTaskId}`
        : '/tasks';

    const method = isEditing ? 'PUT' : 'POST';

    const taskData = {
        title,
        description,
        status
    };

    if (!isEditing) {
        taskData.project_id = projectId;
    }

    try {
        const response = await authFetch(endpoint, {
            method: method,
            body: JSON.stringify(taskData)
        });

        if (!response) {
            return;
        }

        const data = await response.json();

        if (!response.ok) {
            showMessage(data.error, 'error');
            return;
        }

        showMessage(data.message, 'success');

        resetTaskForm();

        await loadTasks();

    } catch (error) {
        showMessage('Unable to save task.', 'error');
    }
});

function editTask(task) {
    editingTaskId = task.id;

    document.getElementById('task-title').value =
        task.title;

    document.getElementById('task-description').value =
        task.description;

    document.getElementById('task-status').value =
        task.status;

    document.getElementById('task-project').value =
        task.project_id;

    document.getElementById('task-project').disabled = true;

    document.getElementById('task-submit').textContent =
        'Update Task';

    document.getElementById('task-cancel').hidden = false;

    document.getElementById('task-title').focus();
}

function resetTaskForm() {
    editingTaskId = null;

    taskForm.reset();

    document.getElementById('task-project').disabled = false;

    document.getElementById('task-submit').textContent =
        'Create Task';

    document.getElementById('task-cancel').hidden = true;
}

document.getElementById('task-cancel')
    .addEventListener('click', resetTaskForm);

async function deleteTask(taskId) {
    const confirmed = confirm('Delete this task?');

    if (!confirmed) {
        return;
    }

    try {
        const response = await authFetch(`/tasks/${taskId}`, {
            method: 'DELETE'
        });

        if (!response) {
            return;
        }

        const data = await response.json();

        if (!response.ok) {
            showMessage(data.error, 'error');
            return;
        }

        showMessage(data.message, 'success');

        if (editingTaskId === taskId) {
            resetTaskForm();
        }

        await loadTasks();

    } catch (error) {
        showMessage('Unable to delete task.', 'error');
    }
}    
    
initializeDashboard();
})();
