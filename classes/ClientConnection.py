import socket

## the socket connecting the client to the server
class ClientConnection: 
    def __init__(self, address, socket, input_buffer_size=1024, output_buffer_size=1024):
        self.address = address
        self.socket = socket
        self.input_buffer_size = input_buffer_size
        self.output_buffer_size = output_buffer_size

    # socket options + configuration
    def set_input_buffer_size(self) -> None:
        self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, self.input_buffer_size)

    def get_input_buffer_size(self) -> int:
        return self.socket.getsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF)
    
    def set_output_buffer_size(self) -> None:
        self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, self.output_buffer_size)
    
    def get_output_buffer_size(self) -> int:
        return self.socket.getsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF)

    def get_keepalive(self) -> int:
        return self.socket.getsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE)

    def get_reuse_address(self) -> int:
        return self.socket.getsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR)

    # socket actions

    def receive(self) -> bytes: #remove from input buffer
        return self.socket.recv(self.input_buffer_size)

    def input_buffer_peek(self) -> tuple[bytes, int]: # look into input buffer contents without removing it
        contents = self.socket.recv(self.input_buffer_size, socket.MSG_PEEK)
        size = len(contents)
        return contents, size

    def send(self, data: bytes) -> None:  # send data into output buffer
        self.socket.sendall(data)

    def close(self) -> None:
        self.socket.close()

    def info(self) -> None:
        family = self.socket.family #type of addresses (ex: ipv4, ipv6)
        type = self.socket.type #how the socket communicates (ex: TCP, UDP)
        
        connection_info = ["SO_REUSEADDR", "SO_KEEPALIVE", "SO_RCVBUF", "SO_SNDBUF"]

        for option in connection_info:
            value = self.socket.getsockopt(socket.SOL_SOCKET, getattr(socket, option))
            print(f"{option}: {value}\n")
        print(f"Socket family: {family}\n")
        print(f"Socket type: {type}\n")
        

    

        

        




    