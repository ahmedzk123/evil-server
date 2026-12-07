import os
from parser import evil_server
from dotenv import load_dotenv


load_dotenv() 

ADDRESS = os.environ["ADDRESS"]
PORT = int(os.environ["PORT"])


def adding(body):
    try:
        first_number = body.get("first_number")
        second_number = body.get("second_number")
        sum = first_number + second_number
        return str(sum).encode()
    
    except (KeyError, TypeError):
        raise ValueError("Invalid request body")

server = evil_server(ADDRESS, PORT)
server.add_route("/add-first-and-second-numbers", "POST", adding)

server.start_server()



"""
REQUEST EXAMPLE:
curl -i -X POST http://127.0.0.1:5000/add-first-and-second-numbers \
  -H "Content-Type: application/json" \
  -d '{"first_number": 3, "second_number": 4}'

RESPONSE EXAMPLE:
HTTP/1.1 200 OK
Content-Length: 1
Connection: close

7%                                              
"""