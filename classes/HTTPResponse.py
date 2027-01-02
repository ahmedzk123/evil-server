import json

HTTP_STATUS = {
    200: "OK",
    201: "Created",
    202: "Accepted",
    204: "No Content",
    301: "Moved Permanently",
    302: "Found",
    400: "Bad Request",
    401: "Unauthorized",
    403: "Forbidden",
    404: "Not Found",
    405: "Method Not Allowed",
    500: "Internal Server Error",
    501: "Not Implemented",
    502: "Bad Gateway",
    503: "Service Unavailable"
}

class HTTPResponse:
    def __init__(self, http_type="HTTP/1.1", status_code=None, headers=None, body=None, header_size_cap=8192, content_length_cap=1_000_000):
        if not isinstance(status_code, int) or not 200 <= status_code <= 599:
            raise ValueError(f"Invalid status code: {status_code}")
        
        self.http_type = http_type
        self.status_code = status_code
        self.status_message = HTTP_STATUS.get(status_code, "Unknown Status")
        self.headers = dict(headers or {})
        self.body = b"" if body is None else body
        self.header_size_cap = header_size_cap
        self.content_length_cap = content_length_cap

        self.build_response_bytes()  # Validate the response upon initialization

    def to_bytes(self, input):
        if isinstance(input, bytes):
            return input
        elif isinstance(input, str):
            return input.encode()
        elif isinstance(input, dict):
            return json.dumps(input).encode()
        elif isinstance(input, (dict, list, tuple)):
            return json.dumps(input).encode()
        else:
            raise TypeError(f"Unsupported type for conversion to bytes: {type(input)}")

    def resolve_response(self):
        # appraently, even tho many status codes (ex: 204) and methods (GET, DELETE, etc) dont have a body, 
        #some clients will still send a empty body and some servers will still accept it
        if self.status_code == 204 and self.body:
            raise ValueError("A 204 response can't have a body")

        # kinda like a personal serverside cap
        if len(self.to_bytes(self.headers.copy())) > self.header_size_cap:
            raise ValueError(f"Headers exceed size limit: {len(self.to_bytes(self.headers.copy()))} > {self.header_size_cap}")
        if len(self.body) > self.content_length_cap:
            raise ValueError(f"Body exceeds size limit: {len(self.body)} > {self.content_length_cap}")

    def build_response_bytes(self):

        self.body = self.to_bytes(self.body)

        if self.status_code != 204:  # No Content responses should not have a body
            self.headers["Content-Length"] = str(len(self.body))
        # imo i think content type should be set by route handler

        self.resolve_response()

        self.status_message = HTTP_STATUS.get(self.status_code, "Unknown Status")


        response_line = self.to_bytes(f"{self.http_type} {self.status_code} {self.status_message}\r\n")

        headers_text = b""
        for key, value in self.headers.items():
            string_key = str(key)
            string_value = str(value)
            serialized_header=f"{string_key}{string_value}"
            if "\r" in serialized_header or "\n" in serialized_header:
                # additional headers can be set in the request which can propogate to response 
                # we check for these malicious headers by seraching for /r/n breaks in 
                # the header f"{key}{value}" string to prevent header injection attacks
                raise ValueError(f"Header injection detected in header: {key}: {value}")
            headers_text += self.to_bytes(f"{key}: {value}\r\n")
        blank_line = self.to_bytes("\r\n")
        return response_line + headers_text + blank_line + self.to_bytes(self.body)
    

    