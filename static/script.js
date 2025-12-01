async function fetchVideoInfo() {
    const url = document.getElementById('videoUrl').value;
    const loading = document.getElementById('loading');
    const resultArea = document.getElementById('resultArea');
    const progressArea = document.getElementById('progressArea');

    if (!url) {
        alert('Please enter a YouTube URL');
        return;
    }

    loading.classList.remove('hidden');
    resultArea.classList.add('hidden');
    progressArea.classList.add('hidden');

    try {
        const response = await fetch('/api/info', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ url: url })
        });

        const data = await response.json();

        if (response.ok) {
            displayVideoInfo(data);
        } else {
            alert('Error: ' + (data.error || 'Failed to fetch video info'));
        }
    } catch (error) {
        alert('Error: ' + error.message);
    } finally {
        loading.classList.add('hidden');
    }
}

function displayVideoInfo(data) {
    const resultArea = document.getElementById('resultArea');
    const thumbnail = document.getElementById('thumbnail');
    const title = document.getElementById('videoTitle');
    const duration = document.getElementById('duration');
    const qualitySelect = document.getElementById('qualitySelect');

    thumbnail.src = data.thumbnail;
    title.textContent = data.title;

    // Format duration
    if (data.duration) {
        const minutes = Math.floor(data.duration / 60);
        const seconds = data.duration % 60;
        duration.textContent = `${minutes}:${seconds.toString().padStart(2, '0')}`;
    } else {
        duration.textContent = '';
    }

    // Populate quality options
    qualitySelect.innerHTML = '';
    data.formats.forEach(format => {
        const option = document.createElement('option');
        option.value = format.format_id;
        let text = `${format.resolution} - ${format.ext}`;
        if (format.filesize) {
            const sizeMB = (format.filesize / (1024 * 1024)).toFixed(1);
            text += ` (~${sizeMB} MB)`;
        }
        option.textContent = text;
        qualitySelect.appendChild(option);
    });

    resultArea.classList.remove('hidden');
}

function startDownload() {
    const url = document.getElementById('videoUrl').value;
    const formatId = document.getElementById('qualitySelect').value;
    const progressArea = document.getElementById('progressArea');
    const progressBar = document.getElementById('progressBar');
    const progressPercent = document.getElementById('progressPercent');

    if (!url || !formatId) return;

    progressArea.classList.remove('hidden');
    progressBar.style.width = '0%';
    progressPercent.textContent = '0%';

    // Since we are triggering a browser download, we can't easily track the exact progress 
    // of the server-side download unless we use WebSockets or Server-Sent Events.
    // However, for a simple implementation, we can simulate progress or just show "Downloading..."
    // The browser will handle the actual file download progress in its downloads bar.

    // To make it look "active", we'll animate the bar to 90% and then complete it when done.

    let progress = 0;
    const interval = setInterval(() => {
        if (progress < 90) {
            progress += Math.random() * 5;
            if (progress > 90) progress = 90;
            progressBar.style.width = `${progress}%`;
            progressPercent.textContent = `${Math.floor(progress)}%`;
        }
    }, 500);

    // Trigger the download
    const downloadUrl = `/api/download?url=${encodeURIComponent(url)}&format_id=${formatId}`;

    // We use window.location.href to trigger download, but that replaces the page if not an attachment.
    // Better to use a hidden iframe or just window.open if it's an attachment.
    // Or simply:
    window.location.href = downloadUrl;

    // We don't know exactly when it finishes without more complex logic, 
    // but we can guess or just leave it at "Downloading..."
    // In a real app, we'd use a service worker or fetch blob to track progress.

    // For this demo, let's just clear the interval after a timeout
    setTimeout(() => {
        clearInterval(interval);
        progressBar.style.width = '100%';
        progressPercent.textContent = 'Download Started!';
    }, 3000);
}
