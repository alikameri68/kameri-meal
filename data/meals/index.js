/* Kamerî Meali Şerif — izinli ek mealler.
   Her meal için bir satır ekle; dosya data/meals/<ad>.js olarak durmalı.
   Örnek (izin alındıktan sonra):  kmMeal('mokuyan');
   Şu an liste boş: uygulamadaki 6 meal sure dosyalarının içindedir. */
(function () {
    window.KM_EXTRA_MEALS = window.KM_EXTRA_MEALS || [];
    window.__kameriMealPack = function (m) { window.KM_EXTRA_MEALS.push(m); };
    function kmMeal(name) { document.write('<script src="data/meals/' + name + '.js"><\/script>'); }
    /* ↓ izinli mealler buraya */
})();
