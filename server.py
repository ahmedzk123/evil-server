from dotenv import load_dotenv
import os



load_dotenv() 
ADDRESS = os.environ["ADDRESS"]
PORT = int(os.environ["PORT"])


from parser import evil_server

server = evil_server(ADDRESS, PORT)

server.start_server()