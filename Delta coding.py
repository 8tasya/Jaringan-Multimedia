def str_to_ascii_list(s):
    return [ord(c) for c in s]

def ascii_list_to_str(lst):
    return ''.join(chr(x) for x in lst)

def delta_encode(data):
    if not data:
        return []
    encoded = [data[0]]
    for i in range(1, len(data)):
        encoded.append(data[i] - data[i - 1])
    return encoded

def delta_decode(encoded):
    if not encoded:
        return []
    decoded = [encoded[0]]
    for i in range(1, len(encoded)):
        decoded.append(decoded[-1] + encoded[i])
    return decoded

def encode_to_text(encoded_list):
    return ','.join(str(x) for x in encoded_list)

def main():
    teks = input("Masukkan teks: ")
    
    ascii_data = str_to_ascii_list(teks)
    print("\nASCII List             :", ascii_data)
    print("Ukuran Asli (karakter) :", len(ascii_data))

    delta_encoded = delta_encode(ascii_data)
    encoded_text = encode_to_text(delta_encoded)
    print("\nDelta Encoding         :", delta_encoded)
    print("Teks Encoding          :", encoded_text)
    print("Ukuran Encoding (karakter) :", len(encoded_text))

    decoded_ascii = delta_decode(delta_encoded)
    decoded_text = ascii_list_to_str(decoded_ascii)
    print("\nHasil Decode           :", decoded_text)
    print("Valid Decode?          :", decoded_text == teks)

if __name__ == "__main__":
    main()
