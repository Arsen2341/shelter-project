// Автоприховування серверних повідомлень
document.addEventListener('DOMContentLoaded', function () {
  document.querySelectorAll('.alert.auto-hide').forEach(function (el) {
    setTimeout(function () {
      if (window.bootstrap) { bootstrap.Alert.getOrCreateInstance(el).close(); }
    }, 6000);
  });
  // Підтвердження небезпечних дій: <form data-confirm="Текст?">
  document.querySelectorAll('form[data-confirm]').forEach(function (f) {
    f.addEventListener('submit', function (e) {
      if (!window.confirm(f.getAttribute('data-confirm'))) { e.preventDefault(); }
    });
  });
  // Клієнтська перевірка телефону
  document.querySelectorAll('input[name="phone"]').forEach(function (inp) {
    var re = /^\+?\d{10,13}$/;
    inp.addEventListener('input', function () {
      inp.setCustomValidity(re.test(inp.value) || inp.value === '' ? '' : 'Формат: +380501234567 (10–13 цифр)');
    });
  });
});
