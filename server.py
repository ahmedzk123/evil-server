import os
from parser import evil_server
from dotenv import load_dotenv


load_dotenv() 

ADDRESS = os.environ["ADDRESS"]
PORT = int(os.environ["PORT"])



server = evil_server(ADDRESS, PORT)

server.start_server()