from flask import Flask, request, render_template_string
from PIL import Image
import numpy as np
from io import BytesIO
import base64

app = Flask(__name__)

# === Utility Functions ===
def str_to_ascii_list(s):
    return [ord(c) for c in s]

def ascii_list_to_str(lst):
    return ''.join(chr(x) for x in lst)

def delta_encode_flexible(data):
    encoded = []
    first = data[0]
    encoded.append((1, first if 0 <= first <= 255 else 2))
    for i in range(1, len(data)):
        delta = data[i] - data[i - 1]
        size = 1 if -128 <= delta <= 127 else 2
        encoded.append((size, delta))
    return encoded

def delta_decode_flexible(encoded):
    decoded = [encoded[0][1]]
    for size, val in encoded[1:]:
        decoded.append(decoded[-1] + val)
    return decoded

def ukuran_bytes_delta_flexible(encoded):
    return sum(size for size, _ in encoded)

def rle_encode(data):
    if not data:
        return []
    encoded = []
    count = 1
    current = data[0]
    for i in range(1, len(data)):
        if data[i] == current and count < 255:
            count += 1
        else:
            encoded.append((current, count))
            current = data[i]
            count = 1
    encoded.append((current, count))
    return encoded

def rle_decode(encoded):
    decoded = []
    for value, count in encoded:
        decoded.extend([value] * count)
    return decoded

def ukuran_bytes_rle(encoded):
    return len(encoded) * 2

def delta_then_rle_encode(data):
    delta_encoded = delta_encode_flexible(data)
    delta_values = [val for _, val in delta_encoded]
    return rle_encode(delta_values)

def delta_then_rle_decode(encoded, first_val):
    delta_values = rle_decode(encoded)
    decoded = [first_val]
    for val in delta_values[1:]:
        decoded.append(decoded[-1] + val)
    return decoded

def ukuran_bytes_delta_rle(encoded):
    return len(encoded) * 2

# === Kompresi Gambar dan Teks ===
def compress_image(image_data, method):
    img = Image.open(BytesIO(image_data)).convert('L')
    img_array = np.array(img).flatten()
    data_list = img_array.tolist()

    if method == 'delta':
        encoded = delta_encode_flexible(data_list)
        compressed_size = ukuran_bytes_delta_flexible(encoded)
        reconstructed = delta_decode_flexible(encoded)
    elif method == 'rle':
        encoded = rle_encode(data_list)
        compressed_size = ukuran_bytes_rle(encoded)
        reconstructed = rle_decode(encoded)
    else:
        encoded = delta_then_rle_encode(data_list)
        compressed_size = ukuran_bytes_delta_rle(encoded)
        reconstructed = delta_then_rle_decode(encoded, data_list[0])

    compressed_img = Image.fromarray(np.reshape(np.array(reconstructed, dtype=np.uint8), (-1, img.width)))
    return {
        'original_size': img_array.size * 8,
        'compressed_size': compressed_size * 8,
        'encoded': encoded,
        'image': img,
        'compressed_img': compressed_img
    }

def compress_text(text, method):
    ascii_list = str_to_ascii_list(text)

    if method == 'delta':
        encoded = delta_encode_flexible(ascii_list)
        compressed_size = ukuran_bytes_delta_flexible(encoded)
        decoded = delta_decode_flexible(encoded)
    elif method == 'rle':
        encoded = rle_encode(ascii_list)
        compressed_size = ukuran_bytes_rle(encoded)
        decoded = rle_decode(encoded)
    else:
        encoded = delta_then_rle_encode(ascii_list)
        compressed_size = ukuran_bytes_delta_rle(encoded)
        decoded = delta_then_rle_decode(encoded, ascii_list[0])

    original_size = len(ascii_list) * 8
    return {
        'original_size': original_size,
        'compressed_size': compressed_size * 8,
        'original_text': text,
        'reconstructed_text': ascii_list_to_str(decoded),
        'encoded': encoded
    }

# === CSS ===
BASE_STYLE = """<style>
body {
    font-family: 'Segoe UI', sans-serif;
    background: linear-gradient(to right, #ffe6f0, #fff5f9);
    padding: 20px;
    color: #333;
}
.container {
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
}
h1 { color: #cc0066; }
form {
    margin-bottom: 20px;
    display: flex;
    flex-direction: column;
    align-items: center;
}
input[type="text"], input[type="file"], select {
    padding: 10px;
    width: 300px;
    border: 2px solid #ff99cc;
    border-radius: 5px;
    margin: 10px 0;
}
button {
    padding: 10px 20px;
    background-color: #ff66a3;
    color: white;
    border: none;
    border-radius: 8px;
    cursor: pointer;
    transition: transform 0.2s ease, background-color 0.3s ease;
}
button:hover {
    background-color: #ff3385;
    transform: scale(1.05);
}
pre {
    background: #fff0f5;
    padding: 15px;
    border: 1px solid #ffb6c1;
    border-radius: 5px;
    overflow-x: auto;
    max-width: 90%;
}
img.preview {
    border: 2px solid #ffb6c1;
    border-radius: 5px;
    margin: 10px;
    box-shadow: 2px 2px 8px rgba(0,0,0,0.1);
    transition: transform 0.2s ease;
}
img.preview:hover {
    transform: scale(1.05);
}
a.back-button {
    display: inline-block;
    margin-top: 20px;
    padding: 10px 20px;
    background-color: #ffd1e1;
    color: #cc0066;
    border-radius: 8px;
    border: 2px solid #ff99cc;
    text-decoration: none;
    transition: 0.3s ease, transform 0.2s ease;
}
a.back-button:hover {
    background-color: #ff99cc;
    color: white;
    transform: scale(1.05);
}
</style>"""

@app.route('/')
def index():
    return render_template_string(f"""
    <html><head><title>Beranda Kompresi</title>{BASE_STYLE}</head><body>
    <div class="container">
        <h1>Menu Kompresi</h1>
        <a href="/image" class="back-button">Kompresi Gambar</a>
        <a href="/text" class="back-button">Kompresi Teks</a>
    </div>
    </body></html>
    """)

@app.route('/image', methods=['GET', 'POST'])
def image():
    result = ""
    if request.method == 'POST':
        if 'image' not in request.files or 'method' not in request.form:
            result = "<p style='color:red;'>⚠️ Harap unggah file gambar dan pilih metode.</p>"
        else:
            method = request.form['method']
            image_file = request.files['image']
            data = image_file.read()
            output = compress_image(data, method)

            buffered_original = BytesIO()
            output['image'].save(buffered_original, format="PNG")
            img_str_original = base64.b64encode(buffered_original.getvalue()).decode()

            buffered_compressed = BytesIO()
            output['compressed_img'].save(buffered_compressed, format="PNG")
            img_str_compressed = base64.b64encode(buffered_compressed.getvalue()).decode()

            result = f"""
<pre>
Ukuran sebelum kompresi: {output['original_size']} bit
Ukuran setelah kompresi: {output['compressed_size']} bit
Rasio kompresi: {round(output['original_size'] / output['compressed_size'], 2)}

ASCII Hasil Kompresi:
{output['encoded'][:100]} {'... (truncated)' if len(output['encoded']) > 100 else ''}
</pre>
<div style='display: flex; gap: 20px; justify-content: center;'>
    <div><strong>Sebelum Kompresi</strong><br>
        <img src='data:image/png;base64,{img_str_original}' class='preview' width='200'></div>
    <div><strong>Setelah Kompresi</strong><br>
        <img src='data:image/png;base64,{img_str_compressed}' class='preview' width='200'></div>
</div>
            """

    return render_template_string(f"""
<html><head><title>Kompresi Gambar</title>{BASE_STYLE}</head>
<body><div class="container">
    <h1>Kompresi Gambar</h1>
    <form method='post' enctype='multipart/form-data'>
        <input type='file' name='image' required>
        <select name="method" required>
            <option value="delta">Delta</option>
            <option value="rle">RLE</option>
            <option value="delta_rle">Delta + RLE</option>
        </select>
        <button type='submit'>Unggah dan Kompres</button>
    </form>
    {result}
    <a href='/' class='back-button'>⬅ Kembali ke Menu</a>
</div></body></html>
    """)

@app.route('/text', methods=['GET', 'POST'])
def text():
    result = ""
    if request.method == 'POST':
        if 'text' in request.form and 'method' in request.form:
            text_input = request.form['text']
            method = request.form['method']
            output = compress_text(text_input, method)

            result = f"""
<pre>
Teks Asli:
{text_input}

Teks Setelah Rekonstruksi:
{output['reconstructed_text']}

Ukuran Sebelum Kompresi: {output['original_size']} bit
Ukuran Setelah Kompresi: {output['compressed_size']} bit
Rasio Kompresi: {round(output['original_size'] / output['compressed_size'], 2)}

ASCII Hasil Kompresi:
{output['encoded']}
</pre>
            """

    return render_template_string(f"""
<html><head><title>Kompresi Teks</title>{BASE_STYLE}</head>
<body><div class="container">
    <h1>Kompresi Teks</h1>
    <form method='post'>
        <input type='text' name='text' placeholder='Masukkan teks...' required>
        <select name="method" required>
            <option value="delta">Delta</option>
            <option value="rle">RLE</option>
            <option value="delta_rle">Delta + RLE</option>
        </select>
        <button type='submit'>Kompres Teks</button>
    </form>
    {result}
    <a href='/' class='back-button'>⬅ Kembali ke Menu</a>
</div></body></html>
    """)

if __name__ == '__main__':
    app.run(debug=True)
