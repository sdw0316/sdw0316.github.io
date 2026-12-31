// Shared by every page: theme toggle and mobile menu.
const menuToggle = document.querySelector(".menu-toggle");
const primaryNav = document.querySelector("#primary-nav");
const themeToggle = document.querySelector(".theme-toggle");
const storedTheme = localStorage.getItem("theme");

function setTheme(theme) {
  document.documentElement.dataset.theme = theme;
  themeToggle.title = theme === "dark" ? "Light mode" : "Dark mode";
  themeToggle.setAttribute(
    "aria-label",
    theme === "dark" ? "Switch to light theme" : "Switch to dark theme"
  );
  localStorage.setItem("theme", theme);
}

setTheme(storedTheme === "dark" ? "dark" : "light");

themeToggle.addEventListener("click", () => {
  setTheme(document.documentElement.dataset.theme === "dark" ? "light" : "dark");
});

if (menuToggle && primaryNav) {
  menuToggle.addEventListener("click", () => {
    const isOpen = document.body.classList.toggle("nav-open");
    menuToggle.setAttribute("aria-expanded", String(isOpen));
    menuToggle.setAttribute("aria-label", isOpen ? "Close navigation menu" : "Open navigation menu");
  });

  primaryNav.addEventListener("click", (event) => {
    if (event.target.tagName !== "A") {
      return;
    }
    document.body.classList.remove("nav-open");
    menuToggle.setAttribute("aria-expanded", "false");
    menuToggle.setAttribute("aria-label", "Open navigation menu");
  });
}

// Re-enable transitions once the first frame (with the right theme) is on screen.
requestAnimationFrame(() => requestAnimationFrame(() => {
  document.documentElement.classList.remove("no-anim");
}));
