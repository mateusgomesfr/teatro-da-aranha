const main = document.querySelector("main");

[...main.children].forEach((bloco, i) => { bloco.style.animationDelay = `${i * 90}ms`; });

function seguir(elemento, continuar) {
  elemento.closest("li")?.classList.add("escolhida");
  main.classList.add("saindo");
  const espera = matchMedia("(prefers-reduced-motion: reduce)").matches ? 0 : 250;
  setTimeout(continuar, espera);
}

document.querySelectorAll("a.escolha").forEach((link) => {
  link.addEventListener("click", (evento) => {
    evento.preventDefault();
    seguir(link, () => { location.href = link.href; });
  });
});

document.querySelectorAll("form").forEach((formulario) => {
  formulario.addEventListener("submit", (evento) => {
    evento.preventDefault();
    if (main.classList.contains("saindo")) return;
    seguir(evento.submitter || formulario, () => formulario.submit());
  });
});

document.addEventListener("keydown", (evento) => {
  if (evento.target.matches("input") || evento.ctrlKey || evento.altKey || evento.metaKey) return;
  const opcao = document.querySelectorAll(".escolhas .escolha")[Number(evento.key) - 1];
  if (opcao) opcao.click();
});

addEventListener("pageshow", () => main.classList.remove("saindo"));
