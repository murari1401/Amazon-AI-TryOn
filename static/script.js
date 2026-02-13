document.getElementById('upload-input').addEventListener('change', async function (event) {
  const file = event.target.files[0];
  if (!file) return;

  // Elements
  const statusMsg = document.getElementById('status-msg');
  const loader = document.getElementById('loader');
  const mainImg = document.getElementById('main-img');
  const loaderText = document.querySelector('.loader-text');

  // UI Updates
  loader.classList.remove('hidden');
  statusMsg.innerText = "";

  const formData = new FormData();
  formData.append('file', file);

  // Dynamic Loading Messages to keep user engaged
  const messages = [
    "Analyzing your photo...",
    "Identifying body shape...",
    "Draping the dress fabric...",
    "Adjusting lighting and shadows...",
    "Almost there..."
  ];
  let msgIndex = 0;
  const msgInterval = setInterval(() => {
    if (msgIndex < messages.length) {
      loaderText.innerText = messages[msgIndex++];
    }
  }, 4000);

  try {
    const response = await fetch('/try-on', {
      method: 'POST',
      body: formData
    });

    const data = await response.json();
    clearInterval(msgInterval);

    if (data.status === "success") {
      mainImg.src = data.image;
      statusMsg.innerText = "✅ Try-On Successful!";
      statusMsg.style.color = "green";
    } else {
      statusMsg.innerText = "❌ " + data.message;
      statusMsg.style.color = "#cc0c39"; // Amazon Error Red
    }
  } catch (error) {
    clearInterval(msgInterval);
    statusMsg.innerText = "❌ Server Offline. Check backend terminal.";
    statusMsg.style.color = "#cc0c39";
  } finally {
    loader.classList.add('hidden');
  }
});