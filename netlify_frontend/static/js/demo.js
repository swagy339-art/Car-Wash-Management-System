/* ============================================================
   Suds & Shine — Static Netlify demo (Vanilla JS + localStorage)

   IMPORTANT: This data lives ONLY in the visitor's browser.
   It is NOT connected to the Django SQLite database.
   The Django backend in this repository keeps using SQLite.
   ============================================================ */
(function () {
  'use strict';

  var STORAGE_KEY = 'suds_and_shine_demo_v1';
  var FLASH_KEY = 'suds_and_shine_demo_flash_v1';
  var STATUSES = ['Pending', 'Completed', 'Cancelled'];
  var page = document.body.dataset.page || 'dashboard';
  var state = null;
  var confirmCallback = null;
  var formEntity = null;
  var formId = null;
  var bookingCustomerFilter = null;

  /* ---------- Small helpers ---------- */

  function esc(value) {
    return String(value == null ? '' : value)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');
  }

  function pad(n) {
    return String(n).padStart(2, '0');
  }

  function dateOffset(days) {
    var d = new Date();
    d.setHours(12, 0, 0, 0);
    d.setDate(d.getDate() + days);
    return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate());
  }

  function todayISO() {
    return dateOffset(0);
  }

  function money(value) {
    var number = Number(value);
    return '$' + (isNaN(number) ? '0.00' : number.toFixed(2));
  }

  function formatDate(iso) {
    if (!iso) return '—';
    var parts = String(iso).split('-');
    if (parts.length !== 3) return esc(iso);
    var months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
    var month = months[Number(parts[1]) - 1] || parts[1];
    return parts[2] + ' ' + month + ' ' + parts[0];
  }

  function byId(collection, id) {
    return collection.find(function (item) { return item.id === Number(id); }) || null;
  }

  function nameOf(collection, id) {
    var item = byId(collection, id);
    return item ? (item.full_name || item.name || item.car_model || '') : '—';
  }

  function customerUrl(id) {
    return '/customers/' + encodeURIComponent(id) + '/';
  }

  function customerLink(customer) {
    if (!customer) return '<span class="text-muted">—</span>';
    return '<a href="' + customerUrl(customer.id) + '" class="customer-link">' +
      esc(customer.full_name) + '</a>';
  }

  function customerInitials(name) {
    var parts = String(name || '').trim().split(/\s+/).filter(Boolean);
    if (!parts.length) return '?';
    if (parts.length === 1) return parts[0].slice(0, 2).toUpperCase();
    return (parts[0].charAt(0) + parts[parts.length - 1].charAt(0)).toUpperCase();
  }

  function detailCustomerId() {
    var match = window.location.pathname.match(/^\/customers\/(\d+)\/?$/);
    if (match) return Number(match[1]);
    var raw = new URLSearchParams(window.location.search).get('id') || '';
    if (/^\d+$/.test(raw)) return Number(raw);
    return null;
  }

  function showFlashMessage() {
    try {
      var msg = sessionStorage.getItem(FLASH_KEY);
      if (msg) {
        sessionStorage.removeItem(FLASH_KEY);
        showToast(msg, 'success');
      }
    } catch (err) { /* sessionStorage unavailable */ }
  }

  function nextId(collection) {
    return collection.reduce(function (max, item) {
      return Math.max(max, Number(item.id) || 0);
    }, 0) + 1;
  }

  function statusClass(status) {
    return 'badge-' + String(status || 'Pending').toLowerCase();
  }

  function statusBadge(status) {
    return '<span class="badge-status ' + statusClass(status) + '">' + esc(status) + '</span>';
  }

  function isValidPhone(value) {
    var trimmed = String(value || '').trim();
    if (!/^\+?[0-9\s().-]+$/.test(trimmed)) return false;
    var digits = trimmed.replace(/\D/g, '');
    return digits.length >= 7 && digits.length <= 15;
  }

  function showToast(message, variant) {
    var container = document.getElementById('toastContainer');
    if (!container) return;
    var el = document.createElement('div');
    el.className = 'toast align-items-center text-bg-' + (variant || 'primary') + ' border-0';
    el.setAttribute('role', 'status');
    el.setAttribute('aria-live', 'polite');
    el.innerHTML = '<div class="d-flex"><div class="toast-body">' + esc(message) + '</div>' +
      '<button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast" aria-label="Close"></button></div>';
    container.appendChild(el);
    if (window.bootstrap && bootstrap.Toast) {
      new bootstrap.Toast(el, { delay: 3200 }).show();
      el.addEventListener('hidden.bs.toast', function () { el.remove(); });
    } else {
      setTimeout(function () { el.remove(); }, 3200);
    }
  }

  function showModal(id) {
    var el = document.getElementById(id);
    if (!el) return;
    if (window.bootstrap && bootstrap.Modal) {
      bootstrap.Modal.getOrCreateInstance(el).show();
    } else {
      el.classList.add('show');
      el.style.display = 'block';
      el.setAttribute('aria-modal', 'true');
    }
  }

  function hideModal(id) {
    var el = document.getElementById(id);
    if (!el) return;
    if (window.bootstrap && bootstrap.Modal) {
      var instance = bootstrap.Modal.getInstance(el);
      if (instance) instance.hide();
    } else {
      el.classList.remove('show');
      el.style.display = 'none';
      el.removeAttribute('aria-modal');
    }
  }

  function askConfirm(title, message, onConfirm) {
    document.getElementById('confirmModalLabel').textContent = title;
    document.getElementById('confirmMessage').innerHTML = message;
    confirmCallback = onConfirm;
    showModal('confirmModal');
  }

  /* ---------- Demo seed data (matches Django's sample data migration) ---------- */

  function seed() {
    var services = [
      { id: 1, name: 'Basic Wash', description: 'Exterior hand wash, wheel cleaning and dry.', price: 15.00 },
      { id: 2, name: 'Premium Wash', description: 'Exterior wash, tire shine and protective wax.', price: 30.00 },
      { id: 3, name: 'Interior Cleaning', description: 'Vacuum, dashboard wipe and window cleaning.', price: 25.00 },
      { id: 4, name: 'Full Cleaning', description: 'Complete exterior wash and deep interior cleaning.', price: 45.00 }
    ];
    var customers = [
      { id: 1, full_name: 'Aarav Sharma', phone: '+1 555-0142', address: '12 Maple Street, Springfield' },
      { id: 2, full_name: 'Priya Nair', phone: '+1 555-0198', address: '48 Oak Avenue, Springfield' },
      { id: 3, full_name: 'Daniel Brooks', phone: '+1 555-0115', address: '7 Pine Road, Greenville' },
      { id: 4, full_name: 'Mia Chen', phone: '+1 555-0163', address: '25 Lake Drive, Greenville' }
    ];
    var vehicles = [
      { id: 1, plate_number: 'ABC-1234', car_model: 'Toyota Camry', car_color: 'Silver', customer_id: 1 },
      { id: 2, plate_number: 'XYZ-7788', car_model: 'Honda CR-V', car_color: 'Blue', customer_id: 2 },
      { id: 3, plate_number: 'MST-5021', car_model: 'Ford Mustang', car_color: 'Red', customer_id: 3 },
      { id: 4, plate_number: 'EV-9042', car_model: 'Tesla Model 3', car_color: 'White', customer_id: 4 },
      { id: 5, plate_number: 'BMW-3310', car_model: 'BMW 330i', car_color: 'Black', customer_id: 1 }
    ];
    var bookings = [
      { id: 1, customer_id: 1, vehicle_id: 1, service_id: 4, booking_date: dateOffset(1), booking_time: '09:30', total_price: 45.00, status: 'Pending' },
      { id: 2, customer_id: 2, vehicle_id: 2, service_id: 2, booking_date: dateOffset(1), booking_time: '11:00', total_price: 30.00, status: 'Pending' },
      { id: 3, customer_id: 3, vehicle_id: 3, service_id: 1, booking_date: dateOffset(0), booking_time: '14:00', total_price: 15.00, status: 'Pending' },
      { id: 4, customer_id: 4, vehicle_id: 4, service_id: 3, booking_date: dateOffset(-1), booking_time: '10:00', total_price: 25.00, status: 'Completed' },
      { id: 5, customer_id: 1, vehicle_id: 5, service_id: 2, booking_date: dateOffset(-2), booking_time: '13:30', total_price: 30.00, status: 'Completed' },
      { id: 6, customer_id: 2, vehicle_id: 2, service_id: 4, booking_date: dateOffset(-3), booking_time: '08:45', total_price: 45.00, status: 'Cancelled' }
    ];
    return { customers: customers, vehicles: vehicles, services: services, bookings: bookings };
  }

  function saveData(data) {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(data));
      return true;
    } catch (err) {
      showToast('Could not save to localStorage. Changes will last only until you close this tab.', 'warning');
      return false;
    }
  }

  function loadData() {
    try {
      var raw = localStorage.getItem(STORAGE_KEY);
      if (raw) {
        var data = JSON.parse(raw);
        if (data && Array.isArray(data.customers) && Array.isArray(data.vehicles) &&
            Array.isArray(data.services) && Array.isArray(data.bookings)) {
          return data;
        }
      }
    } catch (err) {
      console.warn('Demo storage could not be read; restoring sample data.', err);
    }
    var fresh = seed();
    saveData(fresh);
    return fresh;
  }

  function persistAndRender(message) {
    saveData(state);
    render();
    if (message) showToast(message, 'success');
  }

  /* ---------- Sorting & filtering ---------- */

  function sortedBookings(bookings) {
    return bookings.slice().sort(function (a, b) {
      if (a.booking_date !== b.booking_date) return a.booking_date < b.booking_date ? 1 : -1;
      if (a.booking_time !== b.booking_time) return a.booking_time < b.booking_time ? 1 : -1;
      return b.id - a.id;
    });
  }

  function emptyRow(colspan, icon, title, subtitle, actionHtml) {
    return '<tr><td colspan="' + colspan + '" class="empty-state">' +
      '<i class="bi ' + icon + '"></i>' +
      '<h6 class="mb-1">' + esc(title) + '</h6>' +
      '<p class="small mb-3">' + esc(subtitle) + '</p>' +
      (actionHtml || '') + '</td></tr>';
  }

  function actionButtons(entity, id) {
    return '<div class="btn-group btn-group-sm" role="group">' +
      '<button type="button" class="btn btn-outline-primary" data-edit="' + entity + '" data-id="' + id + '">' +
      '<i class="bi bi-pencil me-1"></i> Edit</button>' +
      '<button type="button" class="btn btn-outline-danger" data-delete="' + entity + '" data-id="' + id + '">' +
      '<i class="bi bi-trash me-1"></i> Delete</button>' +
      '</div>';
  }

  /* ---------- Page renderers ---------- */

  function renderDashboard() {
    var data = state;
    var counts = { Pending: 0, Completed: 0, Cancelled: 0 };
    var today = todayISO();
    var todayCount = 0;
    data.bookings.forEach(function (b) {
      if (counts[b.status] != null) counts[b.status] += 1;
      if (b.booking_date === today) todayCount += 1;
    });

    setText('statCustomers', data.customers.length);
    setText('statVehicles', data.vehicles.length);
    setText('statServices', data.services.length);
    setText('statBookings', data.bookings.length);
    setText('statPending', counts.Pending);
    setText('statCompleted', counts.Completed);
    setText('statCancelled', counts.Cancelled);
    setText('statToday', todayCount);

    var tbody = document.getElementById('recentBookings');
    if (!tbody) return;
    var recent = sortedBookings(data.bookings).slice(0, 5);
    if (!recent.length) {
      tbody.innerHTML = emptyRow(8, 'bi-calendar-x', 'No bookings yet',
        'Create your first booking to see it here.',
        '<a href="/bookings/?new=1" class="btn btn-primary btn-sm">Create Booking</a>');
      return;
    }
    tbody.innerHTML = recent.map(function (b) {
      var vehicle = byId(data.vehicles, b.vehicle_id);
      var service = byId(data.services, b.service_id);
      var customer = byId(data.customers, b.customer_id);
      return '<tr>' +
        '<td class="fw-semibold">#' + b.id + '</td>' +
        '<td>' + customerLink(customer) + '</td>' +
        '<td>' + esc(vehicle ? vehicle.car_model : '—') +
          (vehicle ? ' <span class="text-muted small">(' + esc(vehicle.plate_number) + ')</span>' : '') + '</td>' +
        '<td>' + esc(service ? service.name : '—') + '</td>' +
        '<td>' + formatDate(b.booking_date) + ' · ' + esc(b.booking_time || '') + '</td>' +
        '<td class="fw-semibold">' + money(b.total_price) + '</td>' +
        '<td>' + statusBadge(b.status) + '</td>' +
        '<td class="text-end text-nowrap"><a href="/bookings/?edit=' + b.id + '" class="btn btn-sm btn-outline-primary">' +
          '<i class="bi bi-pencil me-1"></i> Edit</a></td>' +
        '</tr>';
    }).join('');

    var tiles = document.getElementById('dashboardCustomerTiles');
    if (tiles) {
      if (!data.customers.length) {
        tiles.innerHTML = '<div class="col-12 text-muted small py-2">' +
          'No customers yet. Use "Add Customer" above or <a href="/customers/" class="customer-link">open the Customer Directory</a>.</div>';
      } else {
        tiles.innerHTML = data.customers.map(function (c) {
          var vehicleCount = data.vehicles.filter(function (v) {
            return v.customer_id === c.id;
          }).length;
          return '<div class="col-12 col-sm-6 col-xl-3">' +
            '<a href="' + customerUrl(c.id) + '" class="customer-tile-link">' +
              '<div class="d-flex align-items-center gap-3">' +
                '<div class="customer-avatar customer-avatar-sm" aria-hidden="true">' + esc(customerInitials(c.full_name)) + '</div>' +
                '<div class="flex-grow-1" style="min-width:0;">' +
                  '<div class="customer-tile-name text-truncate">' + esc(c.full_name) + '</div>' +
                  '<div class="small text-muted text-truncate">' + esc(c.phone) + '</div>' +
                  '<div class="small text-primary fw-semibold mt-1">' + vehicleCount +
                    ' vehicle' + (vehicleCount === 1 ? '' : 's') +
                    ' <i class="bi bi-chevron-right ms-1" aria-hidden="true"></i></div>' +
                '</div>' +
              '</div>' +
            '</a>' +
          '</div>';
        }).join('');
      }
    }
  }

  function renderCustomers() {
    var term = (document.getElementById('customerSearch').value || '').trim().toLowerCase();
    var rows = state.customers.filter(function (c) {
      return !term || (c.full_name + ' ' + c.phone + ' ' + (c.address || '')).toLowerCase().includes(term);
    });
    setText('customerCount', rows.length + (rows.length === 1 ? ' customer' : ' customers') +
      (term ? ' (filtered)' : ''));
    var tbody = document.getElementById('customerRows');
    if (!rows.length) {
      tbody.innerHTML = emptyRow(5, 'bi-people', term ? 'No matching customers' : 'No customers yet',
        term ? 'Try a different search term.' : 'Add your first customer to get started.',
        term ? '' : '<button type="button" class="btn btn-primary btn-sm" id="emptyAddCustomer">Add Customer</button>');
      var emptyBtn = document.getElementById('emptyAddCustomer');
      if (emptyBtn) emptyBtn.addEventListener('click', function () { openForm('customers'); });
      return;
    }
    tbody.innerHTML = rows.map(function (c) {
      var url = customerUrl(c.id);
      return '<tr class="clickable-row" data-href="' + url + '">' +
        '<td class="text-muted">#' + c.id + '</td>' +
        '<td><a href="' + url + '" class="customer-link">' + esc(c.full_name) + '</a></td>' +
        '<td class="text-nowrap">' + esc(c.phone) + '</td>' +
        '<td class="text-muted">' + esc(c.address || '—') + '</td>' +
        '<td class="text-end text-nowrap">' +
          '<div class="action-buttons">' +
            '<a href="' + url + '" class="btn btn-sm btn-outline-secondary"><i class="bi bi-eye me-1"></i> View</a>' +
            '<button type="button" class="btn btn-sm btn-outline-primary" data-edit="customers" data-id="' + c.id + '">' +
              '<i class="bi bi-pencil me-1"></i> Edit</button>' +
            '<button type="button" class="btn btn-sm btn-outline-danger" data-delete="customers" data-id="' + c.id + '">' +
              '<i class="bi bi-trash me-1"></i> Delete</button>' +
          '</div>' +
        '</td>' +
        '</tr>';
    }).join('');
  }

  function renderVehicles() {
    var term = (document.getElementById('vehicleSearch').value || '').trim().toLowerCase();
    var rows = state.vehicles.filter(function (v) {
      var owner = nameOf(state.customers, v.customer_id);
      return !term || (v.plate_number + ' ' + v.car_model + ' ' + v.car_color + ' ' + owner).toLowerCase().includes(term);
    });
    setText('vehicleCount', rows.length + (rows.length === 1 ? ' vehicle' : ' vehicles') +
      (term ? ' (filtered)' : ''));
    var tbody = document.getElementById('vehicleRows');
    if (!rows.length) {
      tbody.innerHTML = emptyRow(5, 'bi-car-front', term ? 'No matching vehicles' : 'No vehicles yet',
        term ? 'Try a different search term.' : 'Register a vehicle for an existing customer.',
        term ? '' : '<button type="button" class="btn btn-primary btn-sm" id="emptyAddVehicle">Register Vehicle</button>');
      var emptyBtn = document.getElementById('emptyAddVehicle');
      if (emptyBtn) emptyBtn.addEventListener('click', function () { openForm('vehicles'); });
      return;
    }
    tbody.innerHTML = rows.map(function (v) {
      return '<tr>' +
        '<td class="fw-semibold text-nowrap"><span class="plate-badge">' + esc(v.plate_number) + '</span></td>' +
        '<td>' + esc(v.car_model) + '</td>' +
        '<td>' + esc(v.car_color) + '</td>' +
        '<td>' + customerLink(byId(state.customers, v.customer_id)) + '</td>' +
        '<td class="text-end text-nowrap">' + actionButtons('vehicles', v.id) + '</td>' +
        '</tr>';
    }).join('');
  }

  function renderServices() {
    var term = (document.getElementById('serviceSearch').value || '').trim().toLowerCase();
    var rows = state.services.filter(function (s) {
      return !term || (s.name + ' ' + (s.description || '')).toLowerCase().includes(term);
    });
    setText('serviceCount', rows.length + (rows.length === 1 ? ' service' : ' services') +
      (term ? ' (filtered)' : ''));
    var tbody = document.getElementById('serviceRows');
    if (!rows.length) {
      tbody.innerHTML = emptyRow(4, 'bi-stars', term ? 'No matching services' : 'No services yet',
        term ? 'Try a different search term.' : 'Add a service package with a price.',
        term ? '' : '<button type="button" class="btn btn-primary btn-sm" id="emptyAddService">Add Service</button>');
      var emptyBtn = document.getElementById('emptyAddService');
      if (emptyBtn) emptyBtn.addEventListener('click', function () { openForm('services'); });
      return;
    }
    tbody.innerHTML = rows.map(function (s) {
      return '<tr>' +
        '<td class="fw-semibold">' + esc(s.name) + '</td>' +
        '<td class="description-cell">' + esc(s.description || '—') + '</td>' +
        '<td class="fw-semibold">' + money(s.price) + '</td>' +
        '<td class="text-end">' + actionButtons('services', s.id) + '</td>' +
        '</tr>';
    }).join('');
  }

  function renderBookings() {
    var term = (document.getElementById('bookingSearch').value || '').trim().toLowerCase();
    var status = document.getElementById('statusFilter').value;
    var dateEl = document.getElementById('dateFilter');
    var dateVal = dateEl ? dateEl.value : '';
    var filtered = !!(term || status || dateVal || bookingCustomerFilter);
    var rows = sortedBookings(state.bookings).filter(function (b) {
      if (bookingCustomerFilter && b.customer_id !== bookingCustomerFilter) return false;
      if (status && b.status !== status) return false;
      if (dateVal && b.booking_date !== dateVal) return false;
      if (!term) return true;
      var vehicle = byId(state.vehicles, b.vehicle_id);
      var service = byId(state.services, b.service_id);
      var haystack = [
        '#' + b.id,
        nameOf(state.customers, b.customer_id),
        vehicle ? vehicle.car_model + ' ' + vehicle.plate_number : '',
        service ? service.name : '',
        b.status
      ].join(' ').toLowerCase();
      return haystack.includes(term);
    });
    setText('bookingCount', rows.length + (rows.length === 1 ? ' booking' : ' bookings') +
      (filtered ? ' (filtered)' : ''));
    var tbody = document.getElementById('bookingRows');
    if (!rows.length) {
      tbody.innerHTML = emptyRow(8, 'bi-calendar-x', 'No bookings found',
        filtered ? 'Try clearing the search or filters.' : 'Create your first booking to get started.',
        filtered ? '' : '<button type="button" class="btn btn-primary btn-sm" id="emptyAddBooking">New Booking</button>');
      var emptyBtn = document.getElementById('emptyAddBooking');
      if (emptyBtn) emptyBtn.addEventListener('click', function () { openForm('bookings'); });
      return;
    }
    tbody.innerHTML = rows.map(function (b) {
      var vehicle = byId(state.vehicles, b.vehicle_id);
      var service = byId(state.services, b.service_id);
      var options = STATUSES.map(function (s) {
        return '<option value="' + s + '"' + (b.status === s ? ' selected' : '') + '>' + s + '</option>';
      }).join('');
      return '<tr>' +
        '<td class="fw-semibold">#' + b.id + '</td>' +
        '<td>' + customerLink(byId(state.customers, b.customer_id)) + '</td>' +
        '<td>' + esc(vehicle ? vehicle.car_model : '—') +
          (vehicle ? ' <span class="text-muted small">(' + esc(vehicle.plate_number) + ')</span>' : '') + '</td>' +
        '<td>' + esc(service ? service.name : '—') + '</td>' +
        '<td>' + formatDate(b.booking_date) + ' · ' + esc(b.booking_time || '') + '</td>' +
        '<td class="fw-semibold">' + money(b.total_price) + '</td>' +
        '<td><select class="form-select form-select-sm status-select ' + statusClass(b.status) +
          '" data-status-id="' + b.id + '" aria-label="Status for booking #' + b.id + '">' + options + '</select></td>' +
        '<td class="text-end text-nowrap">' + actionButtons('bookings', b.id) + '</td>' +
        '</tr>';
    }).join('');

    var notice = document.getElementById('customerFilterNotice');
    if (notice) {
      if (bookingCustomerFilter) {
        var filterCustomer = byId(state.customers, bookingCustomerFilter);
        var label = filterCustomer ? filterCustomer.full_name : ('Customer #' + bookingCustomerFilter);
        notice.innerHTML = '<div class="alert alert-primary py-1 px-2 mb-0 small d-inline-flex flex-wrap align-items-center gap-2" role="status">' +
          '<span><i class="bi bi-funnel-fill me-1"></i>Filtered by customer: <strong>' + esc(label) + '</strong></span>' +
          '<a href="/bookings/" class="btn btn-sm btn-outline-primary py-0 px-2" id="clearCustomerFilterLink">Clear filter</a></div>';
      } else {
        notice.innerHTML = '';
      }
    }
  }

  /* ---------- Customer detail page ---------- */

  function renderCustomerDetail() {
    var root = document.getElementById('customerDetailRoot');
    if (!root) return;

    var id = detailCustomerId();
    var customer = id != null ? byId(state.customers, id) : null;
    var crumb = document.getElementById('detailBreadcrumbName');
    var heading = document.querySelector('.page-heading');
    var subtitle = document.querySelector('.page-subtitle');

    if (!customer) {
      if (crumb) crumb.textContent = 'Not found';
      if (heading) heading.textContent = 'Customer Details';
      if (subtitle) subtitle.textContent = 'Customer profile, registered vehicles and bookings';
      document.title = 'Customer Not Found — Suds & Shine';
      var reason = id == null
        ? 'This link did not include a valid customer ID.'
        : 'There is no customer with ID #' + id + ' in the current browser data. They may have been deleted, or the link is incorrect.';
      root.innerHTML = '<div class="card">' +
        '<div class="empty-state">' +
          '<i class="bi bi-person-x"></i>' +
          '<h2 class="h5 fw-bold text-dark mb-2">Customer not found</h2>' +
          '<p class="small mb-4 mx-auto" style="max-width:480px;">' + esc(reason) + '</p>' +
          '<div class="d-flex flex-wrap justify-content-center gap-2">' +
            '<a href="/customers/" class="btn btn-primary btn-sm"><i class="bi bi-arrow-left me-1"></i> Back to Customers</a>' +
            '<button type="button" class="btn btn-outline-primary btn-sm" data-add-customer-modal="1">' +
              '<i class="bi bi-person-plus me-1"></i> Add New Customer</button>' +
            '<a href="/" class="btn btn-outline-secondary btn-sm">Dashboard</a>' +
          '</div>' +
        '</div></div>';
      return;
    }

    if (crumb) crumb.textContent = customer.full_name;
    if (heading) heading.textContent = customer.full_name;
    if (subtitle) subtitle.textContent = 'Customer #' + customer.id + ' — profile, vehicles and bookings';
    document.title = customer.full_name + ' — Suds & Shine';

    var vehicles = state.vehicles.filter(function (v) { return v.customer_id === customer.id; });
    var bookings = sortedBookings(state.bookings.filter(function (b) { return b.customer_id === customer.id; }));
    var counts = { Pending: 0, Completed: 0, Cancelled: 0 };
    var completedSpend = 0;
    var totalValue = 0;
    bookings.forEach(function (b) {
      if (counts[b.status] != null) counts[b.status] += 1;
      var amount = Number(b.total_price) || 0;
      totalValue += amount;
      if (b.status === 'Completed') completedSpend += amount;
    });

    var telHref = String(customer.phone || '').replace(/[^\d+]/g, '');
    var html = '<div class="card mb-4">' +
      '<div class="card-header d-flex flex-wrap justify-content-between align-items-center gap-3">' +
        '<div class="d-flex align-items-center gap-3">' +
          '<div class="customer-avatar" aria-hidden="true">' + esc(customerInitials(customer.full_name)) + '</div>' +
          '<div>' +
            '<h2 class="card-title fs-5">' + esc(customer.full_name) + '</h2>' +
            '<p class="card-subtitle">Customer #' + customer.id + '</p>' +
          '</div>' +
        '</div>' +
        '<div class="d-flex flex-wrap gap-2 detail-hero-actions">' +
          '<button type="button" class="btn btn-primary btn-sm" data-edit="customers" data-id="' + customer.id + '">' +
            '<i class="bi bi-pencil me-1"></i> Edit Customer</button>' +
          '<button type="button" class="btn btn-outline-danger btn-sm" data-delete="customers" data-id="' + customer.id + '">' +
            '<i class="bi bi-trash me-1"></i> Delete</button>' +
          '<a href="/customers/" class="btn btn-outline-secondary btn-sm">' +
            '<i class="bi bi-arrow-left me-1"></i> Back to Customers</a>' +
        '</div>' +
      '</div>' +
      '<div class="card-body">' +
        '<div class="row g-4">' +
          '<div class="col-12 col-md-6 col-xl-3">' +
            '<div class="detail-label">Phone Number</div>' +
            '<div class="detail-value"><a href="tel:' + esc(telHref) + '" class="customer-link" id="detailPhone">' + esc(customer.phone) + '</a></div>' +
          '</div>' +
          '<div class="col-12 col-md-6 col-xl-4">' +
            '<div class="detail-label">Address</div>' +
            '<div class="detail-value" id="detailAddress">' + esc(customer.address || '—') + '</div>' +
          '</div>' +
          '<div class="col-6 col-md-3 col-xl-2">' +
            '<div class="detail-label">Vehicles</div>' +
            '<div class="detail-value" id="detailVehicleTotal">' + vehicles.length + '</div>' +
          '</div>' +
          '<div class="col-6 col-md-3 col-xl-3">' +
            '<div class="detail-label">Completed Spend</div>' +
            '<div class="detail-value" id="detailCompletedSpend">' + money(completedSpend) + '</div>' +
          '</div>' +
        '</div>' +
        '<div class="mt-3 pt-3 border-top d-flex flex-wrap align-items-center gap-2 small text-muted">' +
          '<span class="fw-semibold me-1">' + bookings.length + ' booking' + (bookings.length === 1 ? '' : 's') +
            ' · total value ' + money(totalValue) + ':</span>' +
          '<span class="badge-status badge-pending">' + counts.Pending + ' Pending</span>' +
          '<span class="badge-status badge-completed">' + counts.Completed + ' Completed</span>' +
          '<span class="badge-status badge-cancelled">' + counts.Cancelled + ' Cancelled</span>' +
        '</div>' +
      '</div>' +
    '</div>';

    // Vehicles card
    html += '<div class="card mb-4">' +
      '<div class="card-header d-flex flex-wrap justify-content-between align-items-center gap-2">' +
        '<div>' +
          '<h2 class="card-title">Registered Vehicles</h2>' +
          '<p class="card-subtitle">' + vehicles.length + ' vehicle' + (vehicles.length === 1 ? '' : 's') +
            ' owned by ' + esc(customer.full_name) + '</p>' +
        '</div>' +
        '<button type="button" class="btn btn-primary btn-sm" data-new-vehicle-customer="' + customer.id + '">' +
          '<i class="bi bi-plus-lg me-1"></i> Register Vehicle</button>' +
      '</div>';
    if (vehicles.length) {
      html += '<div class="table-responsive"><table class="table align-middle">' +
        '<thead><tr><th>Plate Number</th><th>Car Model</th><th>Color</th><th class="text-end">Actions</th></tr></thead><tbody>';
      html += vehicles.map(function (v) {
        return '<tr>' +
          '<td class="text-nowrap"><span class="plate-badge">' + esc(v.plate_number) + '</span></td>' +
          '<td class="fw-semibold">' + esc(v.car_model) + '</td>' +
          '<td>' + esc(v.car_color) + '</td>' +
          '<td class="text-end text-nowrap"><div class="action-buttons">' +
            '<button type="button" class="btn btn-sm btn-outline-primary" data-edit="vehicles" data-id="' + v.id + '">' +
              '<i class="bi bi-pencil me-1"></i> Edit</button>' +
            '<button type="button" class="btn btn-sm btn-outline-danger" data-delete="vehicles" data-id="' + v.id + '">' +
              '<i class="bi bi-trash me-1"></i> Delete</button>' +
          '</div></td></tr>';
      }).join('');
      html += '</tbody></table></div>';
    } else {
      html += '<div class="empty-state"><i class="bi bi-car-front"></i>' +
        '<h6 class="mb-1">No vehicles registered</h6>' +
        '<p class="small mb-3">Register a vehicle for this customer so you can book washes for them.</p>' +
        '<button type="button" class="btn btn-primary btn-sm" data-new-vehicle-customer="' + customer.id + '">Register Vehicle</button>' +
        '</div>';
    }
    html += '</div>';

    // Bookings card
    html += '<div class="card">' +
      '<div class="card-header d-flex flex-wrap justify-content-between align-items-center gap-2">' +
        '<div>' +
          '<h2 class="card-title">Booking History</h2>' +
          '<p class="card-subtitle">Appointments for ' + esc(customer.full_name) + '</p>' +
        '</div>' +
        '<div class="d-flex flex-wrap gap-2">' +
          '<a href="/bookings/?customer=' + customer.id + '" class="btn btn-outline-primary btn-sm">View in Bookings</a>' +
          '<button type="button" class="btn btn-primary btn-sm" data-new-booking-customer="' + customer.id + '">' +
            '<i class="bi bi-plus-lg me-1"></i> New Booking</button>' +
        '</div>' +
      '</div>';
    if (bookings.length) {
      html += '<div class="table-responsive"><table class="table align-middle">' +
        '<thead><tr><th>#</th><th>Vehicle</th><th>Service</th><th>Date &amp; Time</th>' +
        '<th>Price</th><th>Status</th><th class="text-end">Actions</th></tr></thead><tbody>';
      html += bookings.map(function (b) {
        var vehicle = byId(state.vehicles, b.vehicle_id);
        var service = byId(state.services, b.service_id);
        var options = STATUSES.map(function (s) {
          return '<option value="' + s + '"' + (b.status === s ? ' selected' : '') + '>' + s + '</option>';
        }).join('');
        return '<tr>' +
          '<td class="fw-semibold">#' + b.id + '</td>' +
          '<td>' + esc(vehicle ? vehicle.car_model : '—') + '</td>' +
          '<td>' + esc(service ? service.name : '—') + '</td>' +
          '<td class="text-nowrap">' + formatDate(b.booking_date) + ' · ' + esc(b.booking_time || '') + '</td>' +
          '<td class="fw-semibold">' + money(b.total_price) + '</td>' +
          '<td><select class="form-select form-select-sm status-select ' + statusClass(b.status) +
            '" data-status-id="' + b.id + '" aria-label="Status for booking #' + b.id + '">' + options + '</select></td>' +
          '<td class="text-end text-nowrap"><div class="action-buttons">' +
            '<a href="/bookings/?edit=' + b.id + '" class="btn btn-sm btn-outline-primary">' +
              '<i class="bi bi-pencil me-1"></i> Edit</a>' +
            '<button type="button" class="btn btn-sm btn-outline-danger" data-delete="bookings" data-id="' + b.id + '">' +
              '<i class="bi bi-trash me-1"></i> Delete</button>' +
          '</div></td></tr>';
      }).join('');
      html += '</tbody></table></div>';
    } else {
      html += '<div class="empty-state"><i class="bi bi-calendar-x"></i>' +
        '<h6 class="mb-1">No bookings yet</h6>' +
        '<p class="small mb-3">This customer has no appointments yet.</p>' +
        '<button type="button" class="btn btn-primary btn-sm" data-new-booking-customer="' + customer.id + '">New Booking</button>' +
        '</div>';
    }
    html += '</div>';

    root.innerHTML = html;
  }

  function setText(id, value) {
    var el = document.getElementById(id);
    if (el) el.textContent = value;
  }

  function render() {
    if (page === 'dashboard') renderDashboard();
    else if (page === 'customers') renderCustomers();
    else if (page === 'customer_detail') renderCustomerDetail();
    else if (page === 'vehicles') renderVehicles();
    else if (page === 'services') renderServices();
    else if (page === 'bookings') renderBookings();
  }

  /* ---------- Form fields & modal ---------- */

  function textField(name, label, value, opts) {
    opts = opts || {};
    var type = opts.type || 'text';
    var required = opts.required !== false;
    var extra = opts.extra || '';
    var html = '<div class="mb-3"><label class="form-label" for="f_' + name + '">' + esc(label) + '</label>';
    if (type === 'textarea') {
      html += '<textarea class="form-control" id="f_' + name + '" name="' + name + '" rows="3"' +
        (required ? ' required' : '') + '>' + esc(value || '') + '</textarea>';
    } else {
      html += '<input class="form-control" type="' + type + '" id="f_' + name + '" name="' + name +
        '" value="' + esc(value == null ? '' : value) + '"' + (required ? ' required' : '') +
        (extra ? ' ' + extra : '') + '>';
    }
    return html + '</div>';
  }

  function selectField(name, label, options, selected, opts) {
    opts = opts || {};
    var html = '<div class="mb-3"><label class="form-label" for="f_' + name + '">' + esc(label) + '</label>' +
      '<select class="form-select" id="f_' + name + '" name="' + name + '"' +
      (opts.required !== false ? ' required' : '') + '>';
    if (opts.placeholder) {
      html += '<option value="">' + esc(opts.placeholder) + '</option>';
    }
    options.forEach(function (opt) {
      html += '<option value="' + esc(opt.value) + '"' +
        (String(selected) === String(opt.value) ? ' selected' : '') + '>' + esc(opt.label) + '</option>';
    });
    return html + '</select></div>';
  }

  function formError(message) {
    var box = document.getElementById('formError');
    if (!box) return;
    if (message) {
      box.innerHTML = '<div class="alert alert-danger py-2 mb-3" role="alert">' + esc(message) + '</div>';
      box.hidden = false;
    } else {
      box.innerHTML = '';
      box.hidden = true;
    }
  }

  function customerOptions() {
    return state.customers.map(function (c) {
      return { value: c.id, label: c.full_name };
    });
  }

  function vehicleOptions(customerId) {
    return state.vehicles.filter(function (v) {
      return !customerId || Number(v.customer_id) === Number(customerId);
    }).map(function (v) {
      return { value: v.id, label: v.car_model + ' (' + v.plate_number + ')' };
    });
  }

  function serviceOptions() {
    return state.services.map(function (s) {
      return { value: s.id, label: s.name + ' — ' + money(s.price) };
    });
  }

  function updateBookingFormPreview() {
    var serviceSelect = document.getElementById('f_service');
    var preview = document.getElementById('formPricePreview');
    if (!serviceSelect || !preview) return;
    var service = byId(state.services, serviceSelect.value);
    preview.textContent = 'Total price: ' + (service ? money(service.price) : '—');
  }

  function updateBookingVehicles(resetSelection) {
    var customerSelect = document.getElementById('f_customer');
    var vehicleSelect = document.getElementById('f_vehicle');
    if (!customerSelect || !vehicleSelect) return;
    var previous = vehicleSelect.value;
    var options = vehicleOptions(customerSelect.value);
    vehicleSelect.innerHTML = '<option value="">Select a vehicle</option>' + options.map(function (opt) {
      return '<option value="' + esc(opt.value) + '">' + esc(opt.label) + '</option>';
    }).join('');
    if (!resetSelection && options.some(function (o) { return String(o.value) === String(previous); })) {
      vehicleSelect.value = previous;
    } else if (options.length === 1) {
      vehicleSelect.value = options[0].value;
    }
  }

  var FORM_TITLES = {
    customers: { add: 'Add Customer', edit: 'Edit Customer', submit: 'Save Customer' },
    vehicles: { add: 'Register Vehicle', edit: 'Edit Vehicle', submit: 'Save Vehicle' },
    services: { add: 'Add Service', edit: 'Edit Service', submit: 'Save Service' },
    bookings: { add: 'New Booking', edit: 'Edit Booking', submit: 'Save Booking' }
  };

  function openForm(entity, id, prefill) {
    prefill = prefill || {};
    formEntity = entity;
    formId = id ? Number(id) : null;
    var record = formId ? byId(state[entity], formId) : null;
    var isEdit = !!record;
    var titles = FORM_TITLES[entity];
    var html = '<div id="formError" hidden></div>';

    if (entity === 'customers') {
      html += textField('full_name', 'Full Name', record && record.full_name) +
        textField('phone', 'Phone', record && record.phone) +
        textField('address', 'Address', record && record.address, { type: 'textarea', required: false });
    } else if (entity === 'vehicles') {
      var selectedOwner = record ? record.customer_id : (prefill.customer || '');
      html += textField('plate_number', 'Plate Number', record && record.plate_number,
          { extra: 'maxlength="20" placeholder="ABC-1234"' }) +
        textField('car_model', 'Car Model', record && record.car_model) +
        textField('car_color', 'Car Color', record && record.car_color) +
        selectField('customer', 'Customer', customerOptions(), selectedOwner,
          { placeholder: 'Select a customer' });
    } else if (entity === 'services') {
      html += textField('name', 'Service Name', record && record.name) +
        textField('description', 'Description', record && record.description,
          { type: 'textarea', required: false }) +
        textField('price', 'Price ($)', record ? record.price : '',
          { type: 'number', extra: 'step="0.01" min="0"' });
    } else if (entity === 'bookings') {
      if (!state.customers.length || !state.vehicles.length || !state.services.length) {
        showToast('Add at least one customer, vehicle and service before creating a booking.', 'warning');
        return;
      }
      var preCustomer = prefill.customer ? Number(prefill.customer) : null;
      if (preCustomer && !byId(state.customers, preCustomer)) preCustomer = null;
      var customerId = record ? record.customer_id : (preCustomer || state.customers[0].id);
      var initialVehicleId = record ? record.vehicle_id : (prefill.vehicle || '');
      html += selectField('customer', 'Customer', customerOptions(), customerId) +
        selectField('vehicle', 'Vehicle', vehicleOptions(customerId), initialVehicleId,
          { placeholder: 'Select a vehicle' }) +
        selectField('service', 'Service', serviceOptions(), record ? record.service_id : state.services[0].id) +
        '<div class="price-preview" id="formPricePreview">Total price: —</div>' +
        '<div class="row g-3 mt-1">' +
          '<div class="col-sm-6">' + textField('booking_date', 'Booking Date',
            record ? record.booking_date : todayISO(), { type: 'date' }) + '</div>' +
          '<div class="col-sm-6">' + textField('booking_time', 'Booking Time',
            record ? record.booking_time : '10:00', { type: 'time' }) + '</div>' +
        '</div>' +
        selectField('status', 'Status', STATUSES.map(function (s) { return { value: s, label: s }; }),
          record ? record.status : 'Pending');
    }

    document.getElementById('formModalLabel').textContent = isEdit ? titles.edit : titles.add;
    document.getElementById('formSubmitBtn').textContent = titles.submit;
    document.getElementById('formFields').innerHTML = html;
    formError('');

    if (entity === 'bookings') {
      var customerSelect = document.getElementById('f_customer');
      customerSelect.addEventListener('change', function () { updateBookingVehicles(true); });
      updateBookingVehicles(false);
      document.getElementById('f_service').addEventListener('change', updateBookingFormPreview);
      updateBookingFormPreview();
    }

    showModal('formModal');
  }

  function val(name) {
    var el = document.getElementById('f_' + name);
    return el ? el.value.trim() : '';
  }

  function submitForm(event) {
    event.preventDefault();
    var entity = formEntity;
    if (!entity) return;

    if (entity === 'customers') {
      var fullName = val('full_name');
      var phone = val('phone');
      if (!fullName || !phone) { formError('Full name and phone are required.'); return; }
      if (!isValidPhone(phone)) {
        formError('Enter a valid phone number (7 to 15 digits; digits, spaces and +, -, ( ) only).'); return;
      }
      var customer = {
        id: formId || nextId(state.customers),
        full_name: fullName,
        phone: phone,
        address: val('address')
      };
      if (formId) {
        var cIndex = state.customers.findIndex(function (x) { return x.id === formId; });
        if (cIndex >= 0) state.customers[cIndex] = customer;
      } else {
        state.customers.push(customer);
      }
    } else if (entity === 'vehicles') {
      var plate = val('plate_number').toUpperCase();
      var model = val('car_model');
      var color = val('car_color');
      var cId = Number(val('customer'));
      if (!plate || !model || !color || !cId) { formError('All vehicle fields are required.'); return; }
      var duplicate = state.vehicles.find(function (v) {
        return v.plate_number.toLowerCase() === plate.toLowerCase() && v.id !== formId;
      });
      if (duplicate) { formError('A vehicle with this plate number already exists.'); return; }
      var vehicle = { id: formId || nextId(state.vehicles), plate_number: plate,
        car_model: model, car_color: color, customer_id: cId };
      if (formId) {
        var vIndex = state.vehicles.findIndex(function (x) { return x.id === formId; });
        if (vIndex >= 0) state.vehicles[vIndex] = vehicle;
      } else {
        state.vehicles.push(vehicle);
      }
    } else if (entity === 'services') {
      var sName = val('name');
      var price = Number(val('price'));
      if (!sName || val('price') === '' || isNaN(price) || price < 0) {
        formError('Service name and a non-negative price are required.'); return;
      }
      var dupService = state.services.find(function (s) {
        return s.name.toLowerCase() === sName.toLowerCase() && s.id !== formId;
      });
      if (dupService) { formError('A service with this name already exists.'); return; }
      var service = { id: formId || nextId(state.services), name: sName,
        description: val('description'), price: price };
      if (formId) {
        var sIndex = state.services.findIndex(function (x) { return x.id === formId; });
        if (sIndex >= 0) state.services[sIndex] = service;
      } else {
        state.services.push(service);
      }
    } else if (entity === 'bookings') {
      var bCustomer = Number(val('customer'));
      var bVehicle = Number(val('vehicle'));
      var bService = Number(val('service'));
      var bDate = val('booking_date');
      var bTime = val('booking_time');
      var bStatus = val('status');
      var chosenVehicle = byId(state.vehicles, bVehicle);
      var chosenService = byId(state.services, bService);
      if (!bCustomer || !bVehicle || !bService || !bDate || !bTime) {
        formError('Customer, vehicle, service, date and time are required.'); return;
      }
      if (!chosenVehicle || chosenVehicle.customer_id !== bCustomer) {
        formError('The selected vehicle does not belong to the selected customer.'); return;
      }
      if (!chosenService || STATUSES.indexOf(bStatus) === -1) {
        formError('Please choose a valid service and status.'); return;
      }
      var booking = {
        id: formId || nextId(state.bookings),
        customer_id: bCustomer,
        vehicle_id: bVehicle,
        service_id: bService,
        booking_date: bDate,
        booking_time: bTime,
        // Price is set from the selected service, just like Booking.save() in Django.
        total_price: chosenService.price,
        status: bStatus
      };
      if (formId) {
        var bIndex = state.bookings.findIndex(function (x) { return x.id === formId; });
        if (bIndex >= 0) state.bookings[bIndex] = booking;
      } else {
        state.bookings.push(booking);
      }
    }

    var label = FORM_TITLES[entity].submit;
    hideModal('formModal');
    formEntity = null;
    formId = null;
    persistAndRender(label + ' saved to browser demo data.');
  }

  /* ---------- Delete with Django-like cascade ---------- */

  function deleteEntity(entity, id) {
    var item = byId(state[entity], id);
    if (!item) return;
    var title = '';
    var label = '';
    var cascade = '';

    if (entity === 'customers') {
      title = 'Delete Customer';
      label = esc(item.full_name);
      var vehicles = state.vehicles.filter(function (v) { return v.customer_id === id; });
      var customerBookings = state.bookings.filter(function (b) { return b.customer_id === id; });
      cascade = (vehicles.length || customerBookings.length)
        ? '<p class="small text-danger mb-0">This also deletes ' + vehicles.length + ' vehicle(s) and ' +
          customerBookings.length + ' booking(s) linked to this customer (matching Django CASCADE).</p>'
        : '';
    } else if (entity === 'vehicles') {
      title = 'Delete Vehicle';
      label = esc(item.car_model + ' (' + item.plate_number + ')');
      var vehicleBookings = state.bookings.filter(function (b) { return b.vehicle_id === id; });
      cascade = vehicleBookings.length
        ? '<p class="small text-danger mb-0">This also deletes ' + vehicleBookings.length + ' booking(s) linked to this vehicle.</p>'
        : '';
    } else if (entity === 'services') {
      title = 'Delete Service';
      label = esc(item.name);
      var serviceBookings = state.bookings.filter(function (b) { return b.service_id === id; });
      cascade = serviceBookings.length
        ? '<p class="small text-danger mb-0">This also deletes ' + serviceBookings.length + ' booking(s) using this service.</p>'
        : '';
    } else {
      title = 'Delete Booking';
      label = '#' + item.id + ' — ' + esc(nameOf(state.customers, item.customer_id));
    }

    askConfirm(title, '<p class="mb-2">Delete <strong>' + label + '</strong> from the browser demo data?</p>' + cascade,
      function () {
        state[entity] = state[entity].filter(function (x) { return x.id !== id; });
        if (entity === 'customers') {
          var removedVehicleIds = state.vehicles
            .filter(function (v) { return v.customer_id === id; })
            .map(function (v) { return v.id; });
          state.vehicles = state.vehicles.filter(function (v) { return v.customer_id !== id; });
          state.bookings = state.bookings.filter(function (b) {
            return b.customer_id !== id && removedVehicleIds.indexOf(b.vehicle_id) === -1;
          });
        } else if (entity === 'vehicles') {
          state.bookings = state.bookings.filter(function (b) { return b.vehicle_id !== id; });
        } else if (entity === 'services') {
          state.bookings = state.bookings.filter(function (b) { return b.service_id !== id; });
        }
        if (entity === 'customers' && page === 'customer_detail') {
          saveData(state);
          try {
            sessionStorage.setItem(FLASH_KEY, 'Deleted ' + item.full_name +
              ' and their linked records from browser demo data.');
          } catch (e) { /* sessionStorage unavailable */ }
          window.location.assign('/customers/');
          return;
        }
        persistAndRender('Deleted from browser demo data.');
      });
  }

  /* ---------- Event wiring ---------- */

  function bindEvents() {
    var label = document.getElementById('todayLabel');
    if (label) {
      label.textContent = new Date().toLocaleDateString(undefined, {
        weekday: 'short', day: '2-digit', month: 'short', year: 'numeric'
      });
    }

    var resetBtn = document.getElementById('resetDemoBtn');
    if (resetBtn) {
      resetBtn.addEventListener('click', function () {
        askConfirm('Reset demo data',
          '<p class="mb-0">Replace all browser demo records with the original sample data? ' +
          'This does not change the Django SQLite database.</p>',
          function () {
            state = seed();
            persistAndRender('Demo data reset to sample records.');
          });
      });
    }

    document.getElementById('confirmOkBtn').addEventListener('click', function () {
      var callback = confirmCallback;
      confirmCallback = null;
      hideModal('confirmModal');
      if (callback) callback();
    });

    document.getElementById('entityForm').addEventListener('submit', submitForm);

    // Close mobile sidebar after navigation.
    document.querySelectorAll('#sidebarMenu .nav-link').forEach(function (link) {
      link.addEventListener('click', function () {
        var menu = document.getElementById('sidebarMenu');
        if (menu && window.bootstrap && window.innerWidth < 992) {
          var offcanvas = bootstrap.Offcanvas.getInstance(menu);
          if (offcanvas) offcanvas.hide();
        }
      });
    });

    // Add buttons and search inputs per page.
    var addMap = {
      customers: 'addCustomerBtn',
      vehicles: 'addVehicleBtn',
      services: 'addServiceBtn',
      bookings: 'addBookingBtn'
    };
    if (addMap[page]) {
      document.getElementById(addMap[page]).addEventListener('click', function () { openForm(page); });
    }
    var dashboardAddCustomer = document.getElementById('dashboardAddCustomerBtn');
    if (dashboardAddCustomer) {
      dashboardAddCustomer.addEventListener('click', function () { openForm('customers'); });
    }
    ['customerSearch', 'vehicleSearch', 'serviceSearch', 'bookingSearch'].forEach(function (id) {
      var input = document.getElementById(id);
      if (input) input.addEventListener('input', render);
    });
    ['clearCustomerSearch', 'clearVehicleSearch', 'clearServiceSearch'].forEach(function (id) {
      var btn = document.getElementById(id);
      if (btn) btn.addEventListener('click', function () {
        btn.previousElementSibling.value = '';
        render();
      });
    });
    var dateFilter = document.getElementById('dateFilter');
    if (dateFilter) {
      dateFilter.addEventListener('change', render);
    }
    var todayBtn = document.getElementById('todayBookingsBtn');
    if (todayBtn) {
      todayBtn.addEventListener('click', function () {
        if (dateFilter) dateFilter.value = todayISO();
        render();
      });
    }
    var clearBookings = document.getElementById('clearBookingFilters');
    if (clearBookings) {
      clearBookings.addEventListener('click', function () {
        document.getElementById('bookingSearch').value = '';
        document.getElementById('statusFilter').value = '';
        if (dateFilter) dateFilter.value = '';
        bookingCustomerFilter = null;
        render();
      });
    }
    var urlParams = new URLSearchParams(window.location.search);
    var requestedCustomer = urlParams.get('customer');
    if (page === 'bookings' && requestedCustomer && /^\d+$/.test(requestedCustomer)) {
      bookingCustomerFilter = Number(requestedCustomer);
    }
    var statusFilter = document.getElementById('statusFilter');
    if (statusFilter) {
      statusFilter.addEventListener('change', render);
      var requestedStatus = urlParams.get('status');
      if (requestedStatus && STATUSES.indexOf(requestedStatus) !== -1) {
        statusFilter.value = requestedStatus;
      }
    }
    if (dateFilter) {
      var requestedDate = urlParams.get('date');
      if (requestedDate === 'today') {
        dateFilter.value = todayISO();
      } else if (requestedDate && /^\d{4}-\d{2}-\d{2}$/.test(requestedDate)) {
        dateFilter.value = requestedDate;
      }
    }

    // Delegated actions: Edit / Delete / quick-add / clickable rows.
    document.addEventListener('click', function (event) {
      var editBtn = event.target.closest('[data-edit]');
      if (editBtn) {
        event.preventDefault();
        openForm(editBtn.dataset.edit, editBtn.dataset.id);
        return;
      }
      var deleteBtn = event.target.closest('[data-delete]');
      if (deleteBtn) {
        event.preventDefault();
        deleteEntity(deleteBtn.dataset.delete, Number(deleteBtn.dataset.id));
        return;
      }
      var newVehicleBtn = event.target.closest('[data-new-vehicle-customer]');
      if (newVehicleBtn) {
        event.preventDefault();
        openForm('vehicles', null, { customer: Number(newVehicleBtn.dataset.newVehicleCustomer) });
        return;
      }
      var newBookingBtn = event.target.closest('[data-new-booking-customer]');
      if (newBookingBtn) {
        event.preventDefault();
        openForm('bookings', null, { customer: Number(newBookingBtn.dataset.newBookingCustomer) });
        return;
      }
      var addCustomerBtn = event.target.closest('[data-add-customer-modal]');
      if (addCustomerBtn) {
        event.preventDefault();
        openForm('customers');
        return;
      }
      var clearFilterLink = event.target.closest('#clearCustomerFilterLink');
      if (clearFilterLink) {
        event.preventDefault();
        bookingCustomerFilter = null;
        if (window.history && window.history.replaceState) {
          window.history.replaceState({}, '', '/bookings/');
        }
        render();
        return;
      }

      // Whole-row navigation for clickable customer rows. Never hijack clicks
      // on links, buttons or form controls, modified clicks, or text selections.
      if (event.button && event.button !== 0) return;
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      if (event.target.closest('a, button, input, select, textarea, label, form')) return;
      var row = event.target.closest('tr[data-href]');
      if (!row) return;
      var selection = window.getSelection ? window.getSelection() : null;
      if (selection && selection.toString()) return;
      window.location.assign(row.dataset.href);
    });

    document.addEventListener('change', function (event) {
      var statusSelect = event.target.closest('[data-status-id]');
      if (!statusSelect) return;
      var booking = byId(state.bookings, statusSelect.dataset.statusId);
      if (!booking) return;
      booking.status = statusSelect.value;
      persistAndRender('Booking #' + booking.id + ' marked ' + booking.status + '.');
    });

    // Deep links: /bookings/?new=1, /bookings/?edit=ID, /bookings/?new=1&customer=ID
    if (page === 'bookings') {
      var params = new URLSearchParams(window.location.search);
      if (params.get('new') === '1') {
        openForm('bookings', null, { customer: bookingCustomerFilter });
      } else if (params.get('edit')) {
        openForm('bookings', params.get('edit'));
      }
    }
  }

  document.addEventListener('DOMContentLoaded', function () {
    state = loadData();
    bindEvents();
    render();
    showFlashMessage();
  });
})();
