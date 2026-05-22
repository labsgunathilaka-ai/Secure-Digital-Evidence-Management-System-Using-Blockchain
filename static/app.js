const API_BASE_URL = "http://127.0.0.1:5000";

function saveToken(token) {
  localStorage.setItem("token", token);
}

function getToken() {
  return localStorage.getItem("token");
}

function removeToken() {
  localStorage.removeItem("token");
  localStorage.removeItem("user");
}

function saveUser(user) {
  localStorage.setItem("user", JSON.stringify(user));
}

function getUser() {
  const user = localStorage.getItem("user");
  return user ? JSON.parse(user) : null;
}

function isLoggedIn() {
  return !!getToken();
}

function logoutUser() {
  removeToken();
  window.location.href = "login.html";
}

function authHeaders(isJson = true) {
  const headers = {};
  const token = getToken();

  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }

  if (isJson) {
    headers["Content-Type"] = "application/json";
  }

  return headers;
}

async function apiGet(endpoint) {
  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    method: "GET",
    headers: authHeaders(false)
  });

  const data = await response.json();
  return { response, data };
}

async function apiPost(endpoint, body, isFormData = false) {
  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    method: "POST",
    headers: isFormData ? authHeaders(false) : authHeaders(true),
    body: isFormData ? body : JSON.stringify(body)
  });

  const data = await response.json();
  return { response, data };
}

function requireAuth() {
  if (!isLoggedIn()) {
    alert("Please login first.");
    window.location.href = "login.html";
  }
}

function setNavbarUserInfo() {
  const user = getUser();
  const userBox = document.getElementById("currentUserInfo");

  if (userBox && user) {
    userBox.innerText = `${user.full_name} (${user.role})`;
  }
}