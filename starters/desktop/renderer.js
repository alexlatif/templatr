const count = document.querySelector('#count');
document.querySelector('#add').addEventListener('click', () => {
  count.textContent = String(Number(count.textContent) + 1);
});
document.querySelector('#name').addEventListener('input', event => {
  const name = event.target.value;
  document.querySelector('#greeting').textContent = name ? 'Hello, ' + name : '';
});
