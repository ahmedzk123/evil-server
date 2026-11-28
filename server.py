import socket
from dotenv import load_dotenv
import os



def get_content_length(current_bytes):

    content_length = 0
    request_header_minus_route = current_bytes.split(b"\r\n")[1:]
    for header in request_header_minus_route:
        name, _, value = header.partition(b":")
        if name.lower() == b"content-length":
            content_length = int(value)

    return content_length

def get_request_line(header_bytes):
    request_line = header_bytes.split(b"\r\n")[0].decode()
    method, path, version = request_line.split()
    return method, path


load_dotenv() 
ADDR = (os.environ["ADDRESS"], int(os.environ["PORT"]))


# create listening socket with stream connection over IPV4 === TCP
server = socket.socket(socket.AddressFamily.AF_INET,  socket.SocketKind.SOCK_STREAM) 


# At the socket level SOL_SOCKET, enable address reuse SO_REUSEADDR
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

# Settings can also be changed at other level
#   (socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)  send small pieces immediately
#   (socket.IPPROTO_IP,  socket.IP_TTL, 64)      max network hops a packet may take

server.bind(ADDR)

# how many connections can be queued before the server starts refusing new connections
server.listen(5)


print(f"togetherness server is listening on {os.environ["ADDRESS"]}:{os.environ["PORT"]}")   


while True:
    client_socket, client_address = server.accept()
    print(f"Connection from {client_address} has been established!")

    with client_socket:
        full_data = b""

        while b"\r\n\r\n" not in full_data:
            chunk = client_socket.recv(1024)
            if not chunk:
                break
            full_data += chunk

        if b"\r\n\r\n" not in full_data:
            print("No end-of-headers marker, skipping")
            continue

        header_bytes, body_bytes = full_data.split(b"\r\n\r\n", 1)

        #find content-length header to find body size
        method, path = get_request_line(header_bytes)
        content_length = get_content_length(header_bytes)
    
        while len(body_bytes) < content_length:
            chunk = client_socket.recv(1024)
            if not chunk:
                break

            body_bytes += chunk

        print(f"Header: {header_bytes}")
        print(f"Method: {method} Path: {path}")
        print(f"Body: {body_bytes}")

        client_socket.sendall(
            b"HTTP/1.1 200 OK\r\n"
            b"Content-Length: 2\r\n"
            b"Connection: close\r\n"
            b"\r\n"
            b"hi"
        )


        