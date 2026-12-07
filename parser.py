import os
import socket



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


"""
for each request, i imapgine we must take the 
A) method
B) Path

but first we needa be able to define these endpoints + the logic that goes thru them

"""


class evil_server:
    def __init__(self, address, port):
        # dynically updates set of routes
        self.routes = {}
        self.address = address
        self.port = port

    def start_server(self):
        ADDRESS = (self.address, self.port)
        server = socket.socket(socket.AddressFamily.AF_INET,  socket.SocketKind.SOCK_STREAM) 


        # At the socket level SOL_SOCKET, enable address reuse SO_REUSEADDR
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

        # Settings can also be changed at other level
        #   (socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)  send small pieces immediately
        #   (socket.IPPROTO_IP,  socket.IP_TTL, 64)      max network hops a packet may take

        server.bind(ADDRESS)

        # how many connections can be queued before the server starts refusing new connections
        server.listen(5)


        print(f"tobedisclosed server is listening on {self.address}:{self.port} \n")   

        request_count = 0

        while True:
            # server is listening socket, client_socket is a new socket object
            client_socket, client_address = server.accept()
            print(f"Connection from {client_address} has been established! \n")

            with client_socket:
                client_socket.settimeout(10)

                try: 
                    full_data = read_headers(client_socket, client_address)

                    if not full_data:
                        print("Client closed without sending anything")
                        continue

                    elif b"\r\n\r\n" not in full_data:
                        print("Client closed partway through the headers")
                        continue

                    header_bytes, body_bytes = full_data.split(b"\r\n\r\n", 1)

                    method, path = get_request_line(header_bytes)
                    content_length = get_content_length(header_bytes)

                    final_body = get_body(client_socket, body_bytes, content_length)

                    if len(final_body) < content_length:
                        print("Client closed partway through the body")
                        continue

                    request_count += 1
                    print(f"Request #{request_count} \n")
                    print(f"Header: {header_bytes} \n")
                    print(f"Method: {method} \n")
                    print(f"Path: {path} \n")
                    print(f"Body: {final_body} \n")
                    print(f"Content-Length: {content_length} \n")
                    print("#################################################\n")

                    client_socket.sendall(
                        b"HTTP/1.1 200 OK\r\n"
                        b"Content-Length: 2\r\n"
                        b"Connection: close\r\n"
                        b"\r\n"
                        b"hi"
                    )
                except TimeoutError:
                    print("Client stalled")
                except ValueError as e:
                    print(f"Bad request: {e}")
                except ConnectionError as e:
                    print(f"Connection lost: {e}")


                

