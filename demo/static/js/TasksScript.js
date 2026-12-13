const addBtn = document.getElementById('addTaskBtn');
const titleInput = document.getElementById('taskTitle');
const descInput = document.getElementById('taskDesc');
const Scroll = document.getElementById('Scroll');

addBtn.addEventListener('click', () => {
  const title = titleInput.value.trim();
  const desc = descInput.value.trim();

  if (!title || !desc) {
    alert('Заполните название и описание');
    return;
  }

  const taskHTML = `<div class="task"><h2>${escapeHTML(title)}</h2><p>${escapeHTML(desc)}</p><button class="del-btn">Удалить</button></div>`;

  Scroll.insertAdjacentHTML('beforeend', taskHTML);
  titleInput.value = '';
  descInput.value = '';
});

Scroll.addEventListener('click', (event) => {
  if (event.target.classList.contains('del-btn')) {
    const taskElement = event.target.closest('.task');
    if (taskElement) {
      taskElement.remove();
    }
  }
});

function escapeHTML(str) {
  return str
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#039;');
}