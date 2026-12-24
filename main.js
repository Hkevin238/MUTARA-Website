const themeBtn = document.getElementById("themeBtn");
if (themeBtn) {
  if (localStorage.getItem("news-theme") === "dark") document.body.classList.add("dark");
  themeBtn.addEventListener("click", () => {
    document.body.classList.toggle("dark");
    localStorage.setItem("news-theme", document.body.classList.contains("dark") ? "dark" : "light");
  });
}
