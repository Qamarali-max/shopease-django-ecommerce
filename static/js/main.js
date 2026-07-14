// ShopEase front-end interactivity

document.addEventListener("DOMContentLoaded", function () {
  // Auto-dismiss alerts after 4s
  document.querySelectorAll(".alert").forEach(function (alert) {
    setTimeout(function () {
      const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
      if (bsAlert) bsAlert.close();
    }, 4000);
  });

  // Quantity stepper on product detail / cart pages
  document.querySelectorAll(".qty-stepper").forEach(function (stepper) {
    const input = stepper.querySelector("input[type=number]");
    stepper.querySelectorAll("[data-step]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        let value = parseInt(input.value || "1", 10);
        const step = parseInt(btn.dataset.step, 10);
        const max = parseInt(input.max || "999", 10);
        value = Math.min(Math.max(value + step, 1), max);
        input.value = value;
      });
    });
  });

  // Star rating widget preview
  document.querySelectorAll(".star-rating-input").forEach(function (wrap) {
    const stars = wrap.querySelectorAll(".star-choice");
    const select = wrap.parentElement.querySelector("select");
    stars.forEach(function (star) {
      star.addEventListener("click", function () {
        const val = star.dataset.value;
        if (select) select.value = val;
        stars.forEach(function (s) {
          s.classList.toggle("bi-star-fill", parseInt(s.dataset.value) <= val);
          s.classList.toggle("bi-star", parseInt(s.dataset.value) > val);
        });
      });
    });
  });

  // Product image gallery thumbnail switcher
  document.querySelectorAll(".thumb-img").forEach(function (thumb) {
    thumb.addEventListener("click", function () {
      const mainImg = document.getElementById("mainProductImage");
      if (mainImg) mainImg.src = thumb.dataset.full;
      document.querySelectorAll(".thumb-img").forEach((t) => t.classList.remove("border-brand"));
      thumb.classList.add("border-brand");
    });
  });
});
