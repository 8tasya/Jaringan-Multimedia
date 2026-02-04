def delta_encode_flexible(data):
    if not data:
        return []

    encoded = []
    first = data[0]
    if 0 <= first <= 255:
        encoded.append((1, first))  # (ukuran byte, nilai)
    else:
        encoded.append((2, first))

    for i in range(1, len(data)):
        delta = data[i] - data[i - 1]
        if -128 <= delta <= 127:
            encoded.append((1, delta))
        else:
            encoded.append((2, delta))
    return encoded

def delta_decode_flexible(encoded):
    if not encoded:
        return []

    decoded = []
    for i, (size, value) in enumerate(encoded):
        if i == 0:
            decoded.append(value)
        else:
            decoded.append(decoded[-1] + value)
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
    return len(encoded) * 2  # (value, count) masing-masing 1 byte = 2 byte total


def main():
    input_str = input("Masukkan teks: ")

    ascii_data = [ord(c) for c in input_str]
    ukuran_asli = len(ascii_data)  # 1 byte per karakter

    # Flexible Delta
    delta_encoded = delta_encode_flexible(ascii_data)
    delta_decoded = delta_decode_flexible(delta_encoded)
    delta_valid = (''.join(chr(c) for c in delta_decoded) == input_str)
    ukuran_delta = ukuran_bytes_delta_flexible(delta_encoded)

    # RLE
    rle_encoded = rle_encode(ascii_data)
    rle_decoded = rle_decode(rle_encoded)
    rle_valid = (''.join(chr(c) for c in rle_decoded) == input_str)
    ukuran_rle = ukuran_bytes_rle(rle_encoded)

    # Output
    print("\n--- Hasil Encoding ---")
    print("Data Asli:", input_str)
    print("Ukuran Asli:", ukuran_asli, "bytes")

    print("\nDelta Encoding (Flexible) :")
    print("Encoded (delta values):", delta_encoded)
    print("Ukuran Delta Encoding:", ukuran_delta, "bytes")
    print("Decode OK:", delta_valid)

    print("\nRLE Encoding :")
    print("Encoded (value, count):", rle_encoded)
    print("Ukuran RLE Encoding:", ukuran_rle, "bytes")
    print("Decode OK:", rle_valid)

    print("\n--- Perbandingan Ukuran ---")
    print(f"Ukuran asli    : {ukuran_asli} bytes")
    print(f"Delta Encoding : {ukuran_delta} bytes")
    print(f"RLE Encoding   : {ukuran_rle} bytes")


if __name__ == "__main__":
    main()
