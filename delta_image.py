import cv2
import numpy as np

def delta_encode(arr):
    delta = [arr[0]]
    for i in range(1, len(arr)):
        delta.append(arr[i] - arr[i-1])
    # Shift +128 biar semua nilai delta jadi 0-255 (uint8)
    delta_shifted = [(d + 128) % 256 for d in delta]
    return delta_shifted

def delta_decode(delta_shifted):
    # Balikin ke delta asli
    delta = [((d - 128) + 256) % 256 - 128 for d in delta_shifted]
    arr = [delta[0]]
    for i in range(1, len(delta)):
        arr.append((arr[-1] + delta[i]) % 256)
    return arr

# Ganti path ini sesuai lokasi gambar kamu
img_path = r"d:\Tempat data\Pictures\pelangi.jpg"

# Load gambar grayscale
img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)

if img is None:
    print("Gambar tidak ditemukan. Cek pathnya lagi ya!")
    exit()

pixels = img.flatten().tolist()

# Delta encoding
delta_encoded = delta_encode(pixels)

original_bits = len(pixels) * 8
compressed_bits = len(delta_encoded) * 8  

print(f"Ukuran asli: {original_bits} bit")
print(f"Ukuran setelah delta encoding (simulasi): {compressed_bits} bit")
print(f"Rasio kompresi: {(compressed_bits/original_bits)*100:.2f}% ")

# Delta decode
decoded_pixels = delta_decode(delta_encoded)

# Convert ke numpy array dan reshape ke bentuk gambar
decoded_img = np.array(decoded_pixels, dtype=np.uint8).reshape(img.shape)

# Convert delta encoded ke gambar untuk visualisasi (offset +128 supaya tampil normal)
delta_img = np.array(delta_encoded, dtype=np.uint8).reshape(img.shape)

# Fungsi untuk resize gambar sambil menjaga aspect ratio
def resize_keep_aspect(image, width=None, height=None):
    h, w = image.shape[:2]
    if width is None and height is None:
        return image
    if width is not None:
        scale = width / w
        new_w = int(w * scale)
        new_h = int(h * scale)
    else:  # height is not None
        scale = height / h
        new_w = int(w * scale)
        new_h = int(h * scale)
    return cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_AREA)

# Resize gambar untuk tampil di window kecil
width_display = 300
img_small = resize_keep_aspect(img, width=width_display)
delta_img_small = resize_keep_aspect(delta_img, width=width_display)
decoded_img_small = resize_keep_aspect(decoded_img, width=width_display)

# Tampilkan gambar asli, delta encoded, dan hasil decode
cv2.imshow("Gambar Asli", img_small)
cv2.imshow("Gambar Delta Encoded (offset +128, ", delta_img_small)
cv2.imshow("Gambar Hasil Delta Decode ", decoded_img_small)

cv2.waitKey(0)
cv2.destroyAllWindows()
