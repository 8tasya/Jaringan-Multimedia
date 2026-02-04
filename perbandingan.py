def delta_encode(data):
    if not data:
        return []
    encoded = [data[0]]
    for i in range(1, len(data)):
        delta = data[i] - data[i - 1]
        
        if delta < -128 or delta > 127:
            raise ValueError("Delta di luar jangkauan 1 byte signed")
        encoded.append(delta)
    return encoded

def delta_decode(encoded):
    if not encoded:
        return []
    decoded = [encoded[0]]
    for i in range(1, len(encoded)):
        decoded.append(decoded[-1] + encoded[i])
    return decoded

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

def ukuran_bytes_delta(encoded):
    
    return len(encoded) * 1

def ukuran_bytes_rle(encoded):
    
    return len(encoded) * 2

def ukuran_bytes_raw(data):
   
    return len(data)

def main():
    input_str = input("Masukkan teks: ")

    ascii_data = [ord(c) for c in input_str]
    ukuran_asli = ukuran_bytes_raw(ascii_data)

    try:
        delta_encoded = delta_encode(ascii_data)
        ukuran_delta = ukuran_bytes_delta(delta_encoded)
        delta_decoded = delta_decode(delta_encoded)
        delta_decoded_str = ''.join(chr(c) for c in delta_decoded)
        delta_valid = (delta_decoded_str == input_str)
    except ValueError as e:
        print("Delta encoding gagal:", e)
        delta_encoded = []
        ukuran_delta = None
        delta_valid = False

   
    rle_encoded = rle_encode(ascii_data)
    ukuran_rle = ukuran_bytes_rle(rle_encoded)
    rle_decoded = rle_decode(rle_encoded)
    rle_decoded_str = ''.join(chr(c) for c in rle_decoded)
    rle_valid = (rle_decoded_str == input_str)

    print("\n--- Hasil Encoding ---")
    print("Data Asli:", input_str)
    print("Ukuran Asli:", ukuran_asli, "bytes")

    if ukuran_delta is not None:
        print("\nDelta Encoding :")
        print("Encoded (delta values):", delta_encoded)
        print("Ukuran Delta Encoding:", ukuran_delta, "bytes")
        print("Decode OK:", delta_valid)
    else:
        print("\nDelta Encoding only: Gagal (delta di luar batas)")

    print("\nRLE Encoding :")
    print("Encoded (value, count):", rle_encoded)
    print("Ukuran RLE Encoding:", ukuran_rle, "bytes")
    print("Decode OK:", rle_valid)

    print("\n--- Perbandingan Ukuran ---")
    print(f"Ukuran asli    : {ukuran_asli} bytes")
    if ukuran_delta is not None:
        print(f"Delta Encoding : {ukuran_delta} bytes")
    else:
        print("Delta Encoding : Tidak tersedia")
    print(f"RLE Encoding   : {ukuran_rle} bytes")

if __name__ == "__main__":
    main()
