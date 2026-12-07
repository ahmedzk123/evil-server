import json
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

def format_raw_header_bytes(bytwes) -> str:
    header_lines = bytwes.split(b"\r\n")
    formatted_header = "\n".join(line.decode() for line in header_lines)
    return formatted_header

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

http_methods = ["GET", "POST", "PUT", "DELETE", "PATCH"]

class evil_server:
    def __init__(self, address, port):
        # dynically updates set of routes
        self.routes = {}
        self.address = address
        self.port = port

    def add_route(self, path, method, logic):
        if method in http_methods:
            self.routes[path, method] = logic
        else:
            raise ValueError(f"Invalid method: {method}. Must be one of {http_methods}")

    #ive generalized request habdling to always return bpdy as a dict
    # this forces functions to always take a dict as input
    def handle_request(self, method, route, body):
        if method not in http_methods:
            raise ValueError(f"Invalid method: {method}. Must be one of {http_methods}")
        if (route, method) not in self.routes:
            raise ValueError(f"No route found for {method} {route}")
        logic = self.routes[route, method]
        normalized_body = json.loads(body.decode()) if body else {}

        return logic(normalized_body)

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

        try:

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

                        response = self.handle_request(method, path, final_body)

                        if len(final_body) < content_length:
                            print("Client closed partway through the body")
                            continue

                        request_count += 1
                        print(f"Request #{request_count} \n")
                        print(f"Header: {format_raw_header_bytes(header_bytes)} \n")
                        print(f"Method: {method} \n")
                        print(f"Path: {path} \n")
                        print(f"Body: {final_body} \n")
                        print(f"Content-Length: {content_length} \n")
                        print("#################################################\n")

                        client_socket.sendall(
                            b"HTTP/1.1 200 OK\r\n"
                            b"Content-Length: " + str(len(response)).encode() + b"\r\n"
                            b"Connection: close\r\n"
                            b"\r\n" + response
                        )
                    except TimeoutError:
                        print("Client stalled")
                    except ValueError as e:
                        print(f"Bad request: {e}")
                    except ConnectionError as e:
                        print(f"Connection lost: {e}")
        except KeyboardInterrupt:
            print("Server shutting down...")
            
        


                

