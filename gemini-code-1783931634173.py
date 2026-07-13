html_content = """<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Aplikasi Chat Gemini Saya</title>
    <style>
        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            background-color: #f5f7fb;
            color: #333;
            margin: 0;
            padding: 20px;
            display: flex;
            flex-direction: column;
            align-items: center;
        }
        .container {
            width: 100%;
            max-width: 600px;
            background: white;
            padding: 25px;
            border-radius: 12px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.05);
            margin-bottom: 20px;
        }
        h2, h3 { color: #1a73e8; margin-top: 0; }
        input[type="password"], textarea {
            width: 100%;
            padding: 12px;
            border: 1px solid #dadce0;
            border-radius: 8px;
            box-sizing: border-box;
            font-size: 14px;
            margin-bottom: 10px;
        }
        textarea { height: 100px; resize: vertical; }
        button {
            background-color: #1a73e8;
            color: white;
            border: none;
            padding: 10px 20px;
            border-radius: 6px;
            cursor: pointer;
            font-weight: 500;
            font-size: 14px;
        }
        button:hover { background-color: #1557b0; }
        .btn-danger { background-color: #d93025; }
        .btn-danger:hover { background-color: #b31412; }
        .status { font-size: 13px; margin-top: 5px; color: #5f6368; }
        .guide {
            background-color: #e8f0fe;
            padding: 15px;
            border-radius: 8px;
            font-size: 13px;
            line-height: 1.5;
            margin-top: 15px;
            border-left: 4px solid #1a73e8;
        }
        .guide a { color: #1a73e8; font-weight: bold; text-decoration: none; }
        .response-box {
            background-color: #f8f9fa;
            border: 1px solid #e8eaed;
            padding: 15px;
            border-radius: 8px;
            min-height: 50px;
            white-space: pre-wrap;
            font-size: 14px;
            line-height: 1.6;
        }
    </style>
</head>
<body>

    <!-- BOX 1: PENGATURAN API KEY -->
    <div class="container">
        <h2>Konfigurasi AI</h2>
        <p style="font-size: 14px; color: #5f6368;">Aplikasi ini menggunakan metode <em>Bring Your Own API Key</em>. Kuota penggunaan memakai akun Anda sendiri.</p>
        <input type="password" id="apiKeyInput" placeholder="Masukkan API Key Gemini Anda (AIzaSy...)">
        <div style="display: flex; gap: 10px;">
            <button onclick="saveApiKey()">Simpan Key</button>
            <button onclick="clearApiKey()" class="btn-danger">Hapus Key</button>
        </div>
        <div id="statusMsg" class="status"></div>

        <!-- Panduan Pengguna -->
        <div class="guide">
            <strong>Cara Mendapatkan API Key Gratis:</strong>
            <ol style="margin: 5px 0 0 20px; padding: 0;">
                <li>Buka <a href="https://aistudio.google.com/" target="_blank">Google AI Studio</a> dan login dengan akun Google Anda.</li>
                <li>Klik tombol <strong>"Get API key"</strong> di pojok kiri atas.</li>
                <li>Klik <strong>"Create API key"</strong>, lalu pilih opsi project baru/ada.</li>
                <li>Salin kode kunci yang muncul, lalu tempel di kolom atas dan klik Simpan.</li>
            </ol>
            <p style="margin: 8px 0 0 0; font-size: 11px; color: #5f6368;">*Keamanan: API Key Anda hanya disimpan di memori browser perangkat ini (localStorage) dan dikirim langsung ke Google tanpa melalui server pihak ketiga manapun.</p>
        </div>
    </div>

    <!-- BOX 2: HALAMAN UTAMA APLIKASI CHAT -->
    <div class="container">
        <h3>Mulai Bertanya</h3>
        <textarea id="promptInput" placeholder="Ketik pertanyaan atau perintah Anda di sini..."></textarea>
        <button onclick="askGemini()" id="sendBtn">Kirim Pertanyaan</button>
        
        <h4 style="margin-top: 20px; margin-bottom: 8px;">Respon AI:</h4>
        <div id="outputResponse" class="response-box">Respon akan muncul di sini...</div>
    </div>

    <script>
        // Cek localStorage saat web dibuka
        document.addEventListener("DOMContentLoaded", () => {
            const savedKey = localStorage.getItem("gemini_api_key");
            if (savedKey) {
                document.getElementById("apiKeyInput").value = savedKey;
                document.getElementById("statusMsg").innerHTML = "🟢 API Key terpasang secara lokal di perangkat Anda.";
            } else {
                document.getElementById("statusMsg").innerHTML = "🔴 API Key belum diatur.";
            }
        });

        function saveApiKey() {
            const key = document.getElementById("apiKeyInput").value.trim();
            if (key.startsWith("AIzaSy") || key.length > 20) {
                localStorage.setItem("gemini_api_key", key);
                document.getElementById("statusMsg").innerHTML = "🟢 API Key berhasil disimpan!";
            } else {
                alert("Format API Key tampaknya tidak valid. Umumnya diawali dengan 'AIzaSy'.");
            }
        }

        function clearApiKey() {
            localStorage.removeItem("gemini_api_key");
            document.getElementById("apiKeyInput").value = "";
            document.getElementById("statusMsg").innerHTML = "🔴 API Key telah dihapus.";
        }

        async function askGemini() {
            const apiKey = localStorage.getItem("gemini_api_key");
            const prompt = document.getElementById("promptInput").value.trim();
            const outputDiv = document.getElementById("outputResponse");
            const btn = document.getElementById("sendBtn");

            if (!apiKey) {
                alert("Harap masukkan dan SIMPAN API Key Anda terlebih dahulu!");
                return;
            }
            if (!prompt) {
                alert("Pertanyaan tidak boleh kosong.");
                return;
            }

            outputDiv.innerText = "Sedang berpikir...";
            btn.disabled = true;
            btn.innerText = "Memproses...";

            try {
                // Menggunakan model Gemini 1.5 Flash (standar gratis tercepat saat ini)
                const response = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key=${apiKey}`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        contents: [{ parts: [{ text: prompt }] }]
                    })
                });

                const data = await response.json();
                
                if (response.ok) {
                    const reply = data.candidates[0].content.parts[0].text;
                    outputDiv.innerText = reply;
                } else {
                    outputDiv.innerText = `Error dari Google: ${data.error.message || 'Gagal memproses.'}`;
                }
            } catch (error) {
                outputDiv.innerText = `Kesalahan Koneksi: ${error.message}`;
            } finally {
                btn.disabled = false;
                btn.innerText = "Kirim Pertanyaan";
            }
        }
    </script>
</body>
</html>
"""

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html_content)
print("File index.html berhasil dibuat.")