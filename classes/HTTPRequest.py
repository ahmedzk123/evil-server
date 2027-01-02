
import ClientConnection as client_connection
import json
from urllib.parse import parse_qs

class HttpRequest: 
    def __init__(self, client_connection, header_size_cap=8192, content_length_cap=1_000_000):
        self.client_connection = client_connection
        self.header_size_cap = header_size_cap
        self.content_length_cap = content_length_cap
        self.method = None
        self.path = None
        self.headers = {}
        self.body = None
        self.content_length = 0
        self.http_version = None


    def bytes_to_string(self, byte_data, lowercase=False):
        text = byte_data.decode().strip()
        return text.lower() if lowercase else text

    def process_input_bytes(self):
        full_req_bytes = b""
        while b"\r\n\r\n" not in full_req_bytes:
            chunk = self.client_connection.receive() 
            if not chunk:  # client closed too early
                raise ConnectionError("Client closed connection before sending full request")
            full_req_bytes += chunk

            # this is added IN CASE the ending sequence doenst show up
            if len(full_req_bytes) > self.header_size_cap and b"\r\n\r\n" not in full_req_bytes:
                raise ValueError("Headers too large")
        
        header_bytes, body_bytes =  full_req_bytes.split(b"\r\n\r\n", 1)
        self.parse_headers(header_bytes)

        if self.method in ["GET", "DELETE"]: #methids that dont contain a body
            if body_bytes:
                raise ValueError(f"Unexpected body for {self.method} request")
            self.body = b""
            return

        if self.content_length < 0:
            raise ValueError("Invalid Content-Length")
        if self.content_length > self.content_length_cap:
            raise ValueError("Body too large")

        self.parse_body(body_bytes)



    def parse_headers(self, header_bytes) -> None:
        try: 
            request_line, *header_lines = header_bytes.split(b"\r\n")
     
            self.method, self.path, self.http_version = request_line.decode().split()

            for header in header_lines:
                name, _, value = header.partition(b":")
                normalized_name = self.bytes_to_string(name, lowercase=True) # normalize header names to lowercase for consistent access
                normalized_value = self.bytes_to_string(value, lowercase=False) # normalize header values to preserve case and formatting
                self.headers[normalized_name] = normalized_value
            
            self.content_length = int(self.headers.get("content-length", 0))
        
        except ValueError as ve:
            raise ValueError(f"Failed to parse HTTP request: {ve}")
            
    def parse_body(self, body_bytes):
        try:
            
            while len(body_bytes) < self.content_length:
                chunk = self.client_connection.receive()
                if not chunk:
                    raise ConnectionError("Client closed before sending full body")
                body_bytes += chunk
            
            if len(body_bytes) > self.content_length:
                raise ValueError("Body is longer than Content-Length")
            
            self.body = body_bytes

        except ValueError as ve:
            raise ValueError(f"Failed to parse HTTP request: {ve}")

    def convert_body(self):
        content_type = self.headers.get("content-type", "")
        media_type = content_type.partition(";")[0].strip().lower()

        match media_type:
            case "application/json":
                return json.loads(self.body)
            case "application/x-www-form-urlencoded":
                return parse_qs(self.body.decode())
            case t if t.startswith("text/"):
                return self.body.decode()
            case _:  # return byte form
                return self.body


