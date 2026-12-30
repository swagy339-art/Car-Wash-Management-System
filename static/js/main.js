/* Small UI helpers for the Car Wash Management dashboard. */
document.addEventListener('DOMContentLoaded', function () {
  // Close the mobile sidebar after choosing a menu item.
  document.querySelectorAll('#sidebarMenu .nav-link').forEach(function (link) {
    link.addEventListener('click', function () {
      var menu = document.getElementById('sidebarMenu');
      if (menu && window.bootstrap && window.innerWidth < 992) {
        var offcanvas = bootstrap.Offcanvas.getInstance(menu);
        if (offcanvas) offcanvas.hide();
      }
    });
  });

  // On booking forms, show only vehicles belonging to the chosen customer
  // and display the selected service price.
  var customerSelect = document.getElementById('id_customer');
  var vehicleSelect = document.getElementById('id_vehicle');
  var serviceSelect = document.getElementById('id_service');
  var pricePreview = document.getElementById('price-preview');

  if (vehicleSelect) {
    var allOptions = Array.from(vehicleSelect.options).map(function (option) {
      return {
        value: option.value,
        text: option.text,
        customer: option.dataset.customer || ''
      };
    });
    var selectedVehicle = vehicleSelect.value;

    function filterVehicles() {
      var customerId = customerSelect ? customerSelect.value : '';
      vehicleSelect.innerHTML = '';
      var foundSelected = false;
      allOptions.forEach(function (opt) {
        if (!customerId || opt.customer === customerId || !opt.value) {
          var option = document.createElement('option');
          option.value = opt.value;
          option.textContent = opt.text;
          if (opt.customer) option.dataset.customer = opt.customer;
          if (opt.value === selectedVehicle) {
            option.selected = true;
            foundSelected = true;
          }
          vehicleSelect.appendChild(option);
        }
      });
      if (!foundSelected && vehicleSelect.options.length > 0) {
        vehicleSelect.selectedIndex = 0;
      }
    }

    if (customerSelect) {
      customerSelect.addEventListener('change', filterVehicles);
      vehicleSelect.addEventListener('change', function () {
        selectedVehicle = vehicleSelect.value;
      });
      filterVehicles();
    }
  }

  if (serviceSelect && pricePreview) {
    function updatePrice() {
      var option = serviceSelect.options[serviceSelect.selectedIndex];
      var price = option && option.dataset.price;
      pricePreview.textContent = price !== undefined && price !== ''
        ? 'Total price: $' + Number(price).toFixed(2)
        : 'Total price: —';
    }
    serviceSelect.addEventListener('change', updatePrice);
    updatePrice();
  }
});
