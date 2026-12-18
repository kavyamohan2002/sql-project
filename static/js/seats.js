document.addEventListener("DOMContentLoaded", function () {
  var form = document.getElementById("booking-form");
  if (!form) return;

  var price = Number(form.dataset.ticketPrice);
  var total = document.getElementById("booking-total");
  var checkboxes = form.querySelectorAll('input[name="seats"]');

  function updateTotal() {
    var selected = form.querySelectorAll('input[name="seats"]:checked').length;
    total.textContent = new Intl.NumberFormat("en-IN", {
      style: "currency",
      currency: "INR",
      minimumFractionDigits: 2
    }).format(selected * price);
  }

  checkboxes.forEach(function (checkbox) {
    checkbox.addEventListener("change", updateTotal);
  });
  updateTotal();
});
