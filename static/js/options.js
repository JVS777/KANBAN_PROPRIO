(function(){
  function zfill(num, len){
    var s = String(num);
    while (s.length < len) s = '0' + s;
    return s;
  }

  function makeOptionRow(mode, idx, existing){
    var row = document.createElement('div');
    row.className = 'option-row';
    row.setAttribute('draggable', 'true');

    var drag = document.createElement('span');
    drag.className = 'drag-handle';
    drag.textContent = '⇅';
    drag.title = 'Arraste para reordenar';
    row.appendChild(drag);

    if (mode === 'edit' && existing && existing.id){
      var hid = document.createElement('input');
      hid.type = 'hidden';
      hid.name = 'opcao_' + zfill(idx, 4) + '_id';
      hid.value = existing.id;
      row.appendChild(hid);

      var txt = document.createElement('input');
      txt.type = 'text';
      txt.name = 'opcao_' + zfill(idx, 4) + '_texto';
      txt.placeholder = 'Texto da opção';
      txt.required = true;
      txt.value = existing.texto || '';
      row.appendChild(txt);
    } else {
      var txtNew = document.createElement('input');
      txtNew.type = 'text';
      txtNew.name = 'opcao_' + zfill(idx, 4);
      txtNew.placeholder = 'Texto da opção';
      txtNew.required = true;
      row.appendChild(txtNew);
    }

    var btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'btn btn-danger btn-sm';
    btn.setAttribute('data-remove-option', '');
    btn.textContent = 'Remover';
    btn.addEventListener('click', function(){
      row.parentElement.removeChild(row);
      reindexAll();
    });
    row.appendChild(btn);

    attachDndHandlers(row);
    return row;
  }

  function reindexAll(){
    var lists = document.querySelectorAll('[data-option-list]');
    lists.forEach(function(list){
      var mode = list.getAttribute('data-mode');
      var rows = list.querySelectorAll('.option-row');
      rows.forEach(function(row, idx){
        if (mode === 'edit'){
          var hid = row.querySelector('input[type="hidden"]');
          var txt = row.querySelector('input[type="text"]');
          if (hid) hid.name = 'opcao_' + zfill(idx, 4) + '_id';
          if (txt) txt.name = 'opcao_' + zfill(idx, 4) + '_texto';
        } else {
          var txt2 = row.querySelector('input[type="text"]');
          if (txt2) txt2.name = 'opcao_' + zfill(idx, 4);
        }
      });
    });
  }

  function attachDndHandlers(row){
    row.addEventListener('dragstart', function(){ row.classList.add('dragging'); });
    row.addEventListener('dragend', function(){ row.classList.remove('dragging'); reindexAll(); });

    row.addEventListener('dragover', function(e){ e.preventDefault(); });
    row.addEventListener('drop', function(e){
      e.preventDefault();
      var container = row.parentElement;
      var dragging = container.querySelector('.option-row.dragging');
      if (!dragging || dragging === row) return;
      var rows = Array.from(container.querySelectorAll('.option-row'));
      var dropIndex = rows.indexOf(row);
      container.removeChild(dragging);
      if (dropIndex >= rows.length-1){
        container.appendChild(dragging);
      } else {
        container.insertBefore(dragging, rows[dropIndex]);
      }
    });
  }

  function setup(){
    var lists = document.querySelectorAll('[data-option-list]');
    lists.forEach(function(list){
      var mode = list.getAttribute('data-mode');
      var optionsContainer = list.querySelector('.options');
      var addBtn = list.querySelector('[data-add-option]');
      if (addBtn){
        addBtn.addEventListener('click', function(){
          var idx = optionsContainer.querySelectorAll('.option-row').length;
          optionsContainer.appendChild(makeOptionRow(mode, idx, null));
          reindexAll();
        });
      }
      optionsContainer.querySelectorAll('.option-row').forEach(attachDndHandlers);
    });
  }

  document.addEventListener('DOMContentLoaded', setup);

  window.OptionList = {
    reindexAll: reindexAll
  };
})();
