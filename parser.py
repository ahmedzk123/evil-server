def read_headers(client_socket, client_address) -> bytes | None:
    full_data = b""
    while b"\r\n\r\n" not in full_data:
        chunk = client_socket.recv(4096)
        if not chunk:                 # client closed too early
            break
        full_data += chunk
    return full_data


def get_content_length(header_bytes) -> int:
    content_length = 0
    request_header_minus_route = header_bytes.split(b"\r\n")[1:]
    for header in request_header_minus_route:
        name, _, value = header.partition(b":")
        if name.lower() == b"content-length":
            content_length = int(value)

    return content_length

def get_request_line(header_bytes):
    request_line = header_bytes.split(b"\r\n")[0].decode()
    method, path, version = request_line.split()
    return method, path


def get_body(client_socket, body_bytes, content_length):
    while len(body_bytes) < content_length:
        chunk = client_socket.recv(1024)
        if not chunk:
            break
        body_bytes += chunk
    return body_bytes