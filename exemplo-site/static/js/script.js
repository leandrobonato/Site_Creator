document.addEventListener("DOMContentLoaded", () => {
    const toggle = document.getElementById("menu-toggle");
    const menu = document.getElementById("menu");

    if (toggle && menu) {
        toggle.addEventListener("click", () => {
            menu.classList.toggle("aberto");
        });
    }

    // Marca o link do menu correspondente à página atual como ativo.
    const caminhoAtual = window.location.pathname;
    document.querySelectorAll(".menu a").forEach((link) => {
        if (link.getAttribute("href") === caminhoAtual) {
            link.style.color = "var(--cor-primaria)";
        }
    });
});
