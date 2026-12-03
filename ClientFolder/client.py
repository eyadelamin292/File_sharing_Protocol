from socket import *
import os
import time

# ======================================================
#                        CONSTANTS
# ======================================================
SERVER_IP = '127.0.0.1'
SERVER_PORT = 8080
CLIENT_FOLDER = "ClientFiles"


# ======================================================
#                    OPERATIONS FUNCTIONS
# ======================================================

def list_op(client_socket, message, parts):
    client_socket.send(message.encode())
    recv = client_socket.recv(1024).decode()
    print(recv)

def upload_op(client_socket, message, parts):
    # Check if there is a filename
    if len(parts) <= 1:
        print("Bad Request. Try again")
        return
        
    filename = parts[1]
    file_path = os.path.join(CLIENT_FOLDER, filename)
    
    # Check if the file exists in the client's folder
    if not os.path.exists(file_path):
        print(f"ERROR: The file '{filename}' does not exist in ClientFiles.")
        return
        
    # Send the upload request to the server
    client_socket.send(message.encode())
    
    # 4. Wait for READY reply
    reply = client_socket.recv(1024).decode()
    if reply != "READY":
        print(reply) # Print the error if the server is not ready
        return
        
    print("Uploading...")
    start_time = time.time() # Start timer
    
    # 5. Open the file and send it
    with open(file_path, "rb") as f:
        while True:
            chunk = f.read(1024)
            if not chunk:
                break
            client_socket.send(chunk)
            
    # 6. Send EOF marker to let the server know we are done
    client_socket.send(b"<EOF>")
    
    # Wait for the SUCCESS confirmation from the server
    final_reply = client_socket.recv(1024).decode()
    end_time = time.time() # End timer
    
    print(final_reply)
    print(f"Upload time: {end_time - start_time:.4f} seconds")

def download_op(client_socket, message, parts):
    # Check if there is a filename
    if len(parts) <= 1:
        print("Bad Request. Try again")
        return
        
    filename = parts[1]
    file_path = os.path.join(CLIENT_FOLDER, filename)

    if os.path.exists(file_path):
        print(f"ERROR: The file '{filename}' already exists in ClientFiles. Download rejected.")
        return
    # Send the download request to the server
    client_socket.send(message.encode())
    
    # Wait for READY reply or error message
    reply = client_socket.recv(1024).decode()
    if reply != "READY":
        # Server sent an error (e.g., file not found)
        print(reply)
        return
        
    # Server is ready. Send START to begin binary transmission
    client_socket.send("START".encode())
    
    print("Downloading...")
    start_time = time.time() # Start timer
    
    # 5. Open the file in binary write mode and receive data
    with open(file_path, "wb") as f:
        while True:
            chunk = client_socket.recv(1024)
            
            # Check for the End Of File (EOF) marker
            if b"<EOF>" in chunk:
                # Write the last chunk excluding the <EOF> marker
                f.write(chunk.replace(b"<EOF>", b""))
                break
                
            # Handle unexpected server disconnection
            if not chunk:
                break
                
            # Write received chunk to file
            f.write(chunk)
            
    end_time = time.time() # End timer
    
    print(f"SUCCESS: The file '{filename}' was downloaded and saved to {CLIENT_FOLDER}.")
    print(f"Download time: {end_time - start_time:.4f} seconds")

def delete_op(client_socket, message, parts):
    client_socket.send(message.encode())
    recv = client_socket.recv(1024).decode()
    print(recv)

def help_op(client_socket, message, parts):
    client_socket.send(message.encode())
    recv = client_socket.recv(1024).decode()
    print(recv)

def quit_op(client_socket, message, parts):
    client_socket.send(message.encode())
    print("Connection closed.")

# Note: It must be placed AFTER the function definitions so Python recognizes the function names.
CLIENT_OPERATIONS = {
    "LIST"     : list_op,
    "UPLOAD"   : upload_op,
    "DOWNLOAD" : download_op,
    "DELETE"   : delete_op,
    "HELP"     : help_op,
    "QUIT"     : quit_op
}
# ======================================================
#                     Main program
# ======================================================

# Create ClientFiles folder if it doesn't exist
if not os.path.exists(CLIENT_FOLDER):
    os.makedirs(CLIENT_FOLDER)

client_socket = socket(AF_INET,SOCK_STREAM)
server_address = (SERVER_IP, SERVER_PORT)
client_socket.connect(server_address)

print("Server connected successfully. You can send requests...")
while True:
    message = input().strip()

    parts = message.split()
    if not parts:
        print("Bad Request. Try again")
        continue
    op = parts[0].upper()

    if op in CLIENT_OPERATIONS:
        CLIENT_OPERATIONS[op](client_socket, message, parts)
        if op == "QUIT":
            break
    else:
        print("Bad Request. Try again")
        
client_socket.close()
    