async function sendMessage() {
    const text = document.getElementById('userText').value.trim();
    if (!text) return;

    const threadId = document.getElementById('threadId').value;
    const useWeb = document.getElementById('useWeb').checked;
    const fileIds = Array.from(document.querySelectorAll('.file-check:checked'))
        .map(c => parseInt(c.value));

    const chat = document.getElementById('chat');
    const bubble = document.createElement('div');
    bubble.className = 'mb-4';
    bubble.innerHTML = `
        <div class="text-xs text-slate-500">assistant</div>
        <div class="msg" id="response-msg"></div>
    `;
    chat.appendChild(bubble);
    chat.scrollTop = chat.scrollHeight;

    try {
        const resp = await fetch('/api/message/send', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                thread_id: parseInt(threadId),
                text,
                use_web: useWeb,
                file_ids: fileIds
            })
        });

        if (!resp.ok) {
            throw new Error(`Server error: ${resp.status}`);
        }

        const data = await resp.json();
        const output = data.output || data.response || "[Empty response]";

        document.getElementById('response-msg').textContent = output;
    } catch (err) {
        document.getElementById('response-msg').textContent = "Error: " + err.message;
    }

    document.getElementById('userText').value = '';
}

document.getElementById('sendBtn').onclick = sendMessage;
