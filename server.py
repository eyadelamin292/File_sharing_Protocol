import socket
import sys
import threading
import glob
import os


# ======================================================
#                        CONSTANTS
# ======================================================
SERVER_IP = '0.0.0.0'
SERVER_PORT = 8080
SERVER_FOLDER = "ServerFiles"

# ========= =============================================
#                    OPERATIONS FUNCTIONS
# ======================================================
def handle_client(client_socket):
    try:
        while True:
            # Waiting for user request
            raw_data = client_socket.recv(1024)
            if not raw_data: break

            message = raw_data.decode().strip()

            parts = message.split()

            if not parts:
                continue
            operation = parts[0].upper()

            # Check if the operation exists in the dictionary and execute it
            if operation in SERVER_OPERATIONS:
                # calls the mapped function, like download_op(client_socket, parts)
                SERVER_OPERATIONS[operation](client_socket, parts)

                if operation == "QUIT":
                    break
            else:
                error_msg = "ERROR: Invalid command or request. Type HELP to see available commands."
                client_socket.send(error_msg.encode())

    except Exception as e:
        print(f"Error with client: {e}")
    
    client_socket.close()


def list_op(client_socket, parts):
    files = glob.glob("ServerFiles/*")
    msg = ""
    for f in files:
        msg = msg + os.path.basename(f) + "\n"
    if len(msg) == 0:
        client_socket.send("The folder is empty".encode())
    else:
        client_socket.send(msg.encode())

def upload_op(client_socket, parts):
    # Check if the filename is provided
    if len(parts) <= 1:
        client_socket.send("ERROR: Missing filename. Usage: UPLOAD <filename>".encode())
        return
        
    filename = parts[1]
    target_path = os.path.join(SERVER_FOLDER, filename)

    if os.path.exists(target_path):
        client_socket.send("ERROR: File already exists on the server. Upload rejected.".encode())
        return
    # Send signal to client
    client_socket.send("READY".encode())
    
    # Open the file in binary write mode
    with open(target_path, "wb") as f:
        # Loop to receive data chunks
        while True:
            chunk = client_socket.recv(1024)
            
            # Check for the End Of File (EOF) marker to stop reading
            if b"<EOF>" in chunk:
                # Write the last chunk excluding the <EOF> marker
                f.write(chunk.replace(b"<EOF>", b""))
                break
            
            # Handle unexpected client disconnection
            if not chunk:
                break
                
            # Write the received chunk to the file
            f.write(chunk)
            
    # Send success confirmation
    client_socket.send(f"SUCCESS: {filename} File uploaded and saved on server.".encode())

def download_op(client_socket, parts):
    # Check if the filename is provided
    if len(parts) <= 1:
        client_socket.send("ERROR: Missing filename. Usage: DOWNLOAD <filename>".encode())
        return
        
    filename = parts[1]
    target_path = os.path.join("ServerFiles", filename)
    
    #  Check if the file exists on the server
    if not os.path.exists(target_path):
        client_socket.send("ERROR: File does not exist on the server.".encode())
        return
        
    # Tell the client the file exists and we are ready
    client_socket.send("READY".encode())
    
    # Wait for client acknowledgment to prevent TCP stream mixing
    ack = client_socket.recv(1024).decode().strip()
    if ack != "START":
        return
        
    # Open the file in binary read mode
    with open(target_path, "rb") as f:
        while True:
            chunk = f.read(1024)
            
            # If chunk is empty, we reached the end of the file
            if not chunk:
                break
                
            # Send the chunk to the client
            client_socket.send(chunk)
            
    # Send EOF marker to let the client know transmission is complete
    client_socket.send(b"<EOF>")

def delete_op(client_socket, parts):
    # Check if the user provided a filename
    if len(parts) <= 1:
        client_socket.send("ERROR: Missing filename. Usage: DELETE <filename>".encode())
        return
        
    filename = parts[1]
    
    # Merge file name with the path
    target_file = os.path.join("ServerFiles", filename)

    # Bring all files in the server folder
    files = glob.glob("ServerFiles/*")
    
    if target_file in files:
        os.remove(target_file)
        client_socket.send("SUCCESS: File deleted successfully.".encode())
    else:
        client_socket.send("ERROR: File does not exist on the server.".encode())

def help_op(client_socket, parts):
    msg = """Commands:
    1. HELP: Show all commands
    2. LIST: Show server files
    3. UPLOAD <filename>: Upload a file
    4. DOWNLOAD <filename>: Download a file
    5. DELETE <filename>: Delete a server file
    6. QUIT: Disconnect"""
    client_socket.send(msg.encode())

def quit_op(client_socket, parts):
    print("[!] A client requested to quit and disconnected.")



# Note: It must be placed AFTER the function definitions so Python recognizes the function names.
SERVER_OPERATIONS = {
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

# Create ServerFiles folder if it doesn't exist
if not os.path.exists(SERVER_FOLDER):
    os.makedirs(SERVER_FOLDER)

# Configure Server
serverSocket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)


serverSocket.bind((SERVER_IP,SERVER_PORT))
serverSocket.listen()
print('THE SERVER IS READY AND LISTENING TO REQUESTS...')

# Handle New Client
while True:
    client_socket, addr = serverSocket.accept()
    print(f"[+] New client connected from: {addr}")
    t = threading.Thread(target=handle_client, args=(client_socket,))
    t.start()

