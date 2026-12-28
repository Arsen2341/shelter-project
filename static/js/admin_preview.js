// Попередній перегляд фотографії у формі тварини в адмінпанелі
document.addEventListener('DOMContentLoaded', function () {
  var input = document.querySelector('input[type="file"][name="photo"]');
  if (!input) { return; }
  var img = document.createElement('img');
  img.style.cssText = 'display:none;max-height:160px;margin-top:8px;border-radius:6px';
  input.parentNode.appendChild(img);
  input.addEventListener('change', function () {
    var f = input.files && input.files[0];
    if (f && f.type.indexOf('image/') === 0) {
      img.src = URL.createObjectURL(f);
      img.style.display = 'block';
    } else { img.style.display = 'none'; }
  });
});
