const loginTab = document.getElementById("loginTab");
const signupTab = document.getElementById("signupTab");
const loginForm = document.getElementById("loginForm");
const signupForm = document.getElementById("signupForm");
const message = document.getElementById("message");

const showSignupButton = document.getElementById("showSignup");
const showLoginButton = document.getElementById("showLogin");

const ACCOUNT_KEY = "pomodoro:user_account";
const SESSION_USER_KEY = "pomodoro:logged_in_user";
const REDIRECT_PAGE = "../pomo-page/pomodoro.html";

let redirectTimer = null;

function showMessage(text, type) {
  message.textContent = text;
  message.className = type ? "message " + type : "message";
}

function clearRedirectTimer() {
  if (redirectTimer !== null) {
    clearTimeout(redirectTimer);
    redirectTimer = null;
  }
}

function showLogin() {
  clearRedirectTimer();
  loginForm.classList.remove("hidden");
  signupForm.classList.add("hidden");
  loginTab.classList.add("active");
  signupTab.classList.remove("active");
  loginTab.setAttribute("aria-selected", "true");
  signupTab.setAttribute("aria-selected", "false");
  showMessage("", "");
}

function showSignup() {
  clearRedirectTimer();
  signupForm.classList.remove("hidden");
  loginForm.classList.add("hidden");
  signupTab.classList.add("active");
  loginTab.classList.remove("active");
  signupTab.setAttribute("aria-selected", "true");
  loginTab.setAttribute("aria-selected", "false");
  showMessage("", "");
}

function readSavedAccount() {
  try {
    const raw = localStorage.getItem(ACCOUNT_KEY);
    if (!raw) return null;
    const parsed = JSON.parse(raw);
    return parsed && typeof parsed === "object" ? parsed : null;
  } catch {
    return null;
  }
}

function redirectToTimer(user) {
  clearRedirectTimer();
  try {
    localStorage.setItem(
      SESSION_USER_KEY,
      JSON.stringify({ name: user.name, email: user.email, loggedInAt: new Date().toISOString() })
    );
  } catch {
    // Continue redirecting even if storage write fails
  }

  redirectTimer = setTimeout(() => {
    window.location.href = REDIRECT_PAGE;
  }, 600);
}

loginTab.addEventListener("click", showLogin);
signupTab.addEventListener("click", showSignup);
showSignupButton.addEventListener("click", showSignup);
showLoginButton.addEventListener("click", showLogin);

// Create Account -> Validate, Save & Redirect
signupForm.addEventListener("submit", function (event) {
  event.preventDefault();

  const name = document.getElementById("fullName").value.trim();
  const email = document.getElementById("signupEmail").value.trim().toLowerCase();
  const password = document.getElementById("signupPassword").value;
  const confirmPassword = document.getElementById("confirmPassword").value;

  if (name.length < 2) {
    showMessage("Please enter your full name (at least 2 characters).", "error");
    return;
  }

  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
    showMessage("Please enter a valid email address.", "error");
    return;
  }

  if (password.length < 6) {
    showMessage("Password must be at least 6 characters.", "error");
    return;
  }

  if (password !== confirmPassword) {
    showMessage("The passwords do not match.", "error");
    return;
  }

  const account = { name, email, password };

  try {
    localStorage.setItem(ACCOUNT_KEY, JSON.stringify(account));
  } catch {
    showMessage("Could not save account in browser storage.", "error");
    return;
  }

  signupForm.reset();
  showMessage("Account created! Redirecting to Pomodoro timer...", "success");
  redirectToTimer(account);
});

// Log In -> Validate, Check Saved Account & Redirect
loginForm.addEventListener("submit", function (event) {
  event.preventDefault();

  const email = document.getElementById("loginEmail").value.trim().toLowerCase();
  const password = document.getElementById("loginPassword").value;

  if (!email || !password) {
    showMessage("Please enter both your email and password.", "error");
    return;
  }

  const savedAccount = readSavedAccount();
  if (!savedAccount) {
    showMessage("No account found. Please create an account first.", "error");
    return;
  }

  if (email === savedAccount.email && password === savedAccount.password) {
    loginForm.reset();
    showMessage("Welcome back, " + savedAccount.name + "! Redirecting...", "success");
    redirectToTimer(savedAccount);
  } else {
    showMessage("Email or password is incorrect.", "error");
  }
});