const video = document.getElementById('video');
const canvas = document.getElementById('canvas');
const result = document.getElementById('result');

const registerBtn = document.getElementById('registerBtn');
const attendanceBtn = document.getElementById('attendanceBtn');

const studentName = document.getElementById('studentName');
const studentClass = document.getElementById('studentClass');
const actionSelect = document.getElementById('actionSelect');

async function initCamera() {
  try {
    const stream = await navigator.mediaDevices.getUserMedia({ video: true, audio: false });
    video.srcObject = stream;
    setResult('Kamera ulandi.');
  } catch (err) {
    setResult(`Kamera ochilmadi: ${err.message}`);
  }
}

function setResult(text, payload = null) {
  result.textContent = payload ? `${text}\n\n${JSON.stringify(payload, null, 2)}` : text;
}

function captureFrame() {
  const width = video.videoWidth || 640;
  const height = video.videoHeight || 480;
  canvas.width = width;
  canvas.height = height;
  const ctx = canvas.getContext('2d');
  ctx.drawImage(video, 0, 0, width, height);
  return canvas.toDataURL('image/jpeg', 0.9);
}

async function postJSON(url, payload) {
  const res = await fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  if (!res.ok) {
    throw new Error(data.message || 'So‘rovda xatolik');
  }
  return data;
}

registerBtn.addEventListener('click', async () => {
  try {
    const image = captureFrame();
    const data = await postJSON('/register', {
      name: studentName.value,
      class: studentClass.value,
      image,
    });
    setResult('Ro‘yxatdan o‘tkazildi ✅', data);
  } catch (err) {
    setResult(`Xatolik: ${err.message}`);
  }
});

attendanceBtn.addEventListener('click', async () => {
  try {
    const image = captureFrame();
    const data = await postJSON('/attendance', {
      action: actionSelect.value,
      image,
    });
    setResult('Davomat yozildi ✅', data);
  } catch (err) {
    setResult(`Xatolik: ${err.message}`);
  }
});

initCamera();
