import socket
from dotenv import load_dotenv
import os

import parser


load_dotenv() 
ADDRESS = (os.environ["ADDRESS"], int(os.environ["PORT"]))


# create listening socket with stream connection over IPV4 === TCP
server = socket.socket(socket.AddressFamily.AF_INET,  socket.SocketKind.SOCK_STREAM) 


# At the socket level SOL_SOCKET, enable address reuse SO_REUSEADDR
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

# Settings can also be changed at other level
#   (socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)  send small pieces immediately
#   (socket.IPPROTO_IP,  socket.IP_TTL, 64)      max network hops a packet may take

server.bind(ADDRESS)

# how many connections can be queued before the server starts refusing new connections
server.listen(5)


print(f"togetherness server is listening on {os.environ["ADDRESS"]}:{os.environ["PORT"]}")   


while True:
    client_socket, client_address = server.accept()
    print(f"Connection from {client_address} has been established!")

    with client_socket:
        client_socket.settimeout(10)

        try: 
            full_data = parser.read_headers(client_socket, client_address)

            if not full_data:
                print("Client closed without sending anything")
                continue

            elif b"\r\n\r\n" not in full_data:
                print("Client closed partway through the headers")
                continue

            header_bytes, body_bytes = full_data.split(b"\r\n\r\n", 1)

            method, path = parser.get_request_line(header_bytes)
            content_length = parser.get_content_length(header_bytes)
        
            final_body = parser.get_body(client_socket, body_bytes, content_length)

            if len(final_body) < content_length:
                print("Client closed partway through the body")
                continue

            print(f"Header: {header_bytes}")
            print(f"Method: {method} Path: {path}")
            print(f"Body: {final_body}")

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


        