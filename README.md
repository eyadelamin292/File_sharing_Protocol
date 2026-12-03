# Client-Server File Transfer System

This project is a multi-threaded Client-Server file transfer application built in Python. It uses the TCP (Transmission Control Protocol) to ensure reliable, ordered, and error-checked delivery of files between a central server and multiple clients.

## Features
- **Multi-threaded Server**: Handles multiple clients simultaneously without blocking.
- **Reliable File Transfer**: Uses custom control messages (`READY`, `START`, `<EOF>`) to prevent TCP stream mixing during binary file transfers.
- **Auto-Directory Creation**: Automatically creates `ServerFiles` and `ClientFiles` directories to keep the workspace organized.
- **Duplicate Prevention**: Prevents overwriting by rejecting uploads/downloads if a file with the same name already exists.
- **Performance Tracking**: Calculates and displays the exact time taken for Upload and Download operations.

---

## 🛠️ Setup & Configuration

### 1. Running the Server
The server is designed to listen to incoming connections from any device on the network.
1. Open your terminal or command prompt.
2. Navigate to the project directory.
3. Run the server script:
   ```bash
   python server.py
   ```
4. The server will automatically create a folder named `ServerFiles` (if it doesn't exist) and start listening on port `8080`.
   *(Note: The server uses `0.0.0.0` as its IP, meaning it accepts connections from any network interface on the host machine).*

### 2. Running the Client (On the SAME machine)
If you are testing the client on the exact same computer where the server is running:
1. Open a new terminal window.
2. Run the client script:
   ```bash
   python client.py
   ```
3. The client will automatically connect to `127.0.0.1` (Localhost) and create a `ClientFiles` folder.

### 3. Running the Client (On a DIFFERENT machine / Virtual Machine)
To test the project across different devices (e.g., Server on Windows, Client on a Bodhi Linux VM):
1. **Find the Server's IP Address:**
   - On the machine running the server, open the terminal/CMD.
   - Type `ipconfig` (Windows) or `ifconfig` / `ip a` (Linux/Mac).
   - Look for the IPv4 Address (e.g., `192.168.1.5` or `10.0.2.2` if using VirtualBox NAT).
2. **Update the Client Code:**
   - Open `client.py` on the client machine.
   - Go to the `CONSTANTS` section at the top.
   - Change `SERVER_IP = '127.0.0.1'` to the Server's actual IP Address.
     ```python
     # Example:
     SERVER_IP = '192.168.1.5' 
     ```
3. Run `python client.py`. The client will now reach across the network to connect to your server!

---

## 💻 Available Commands

Once the client is connected to the server, you can use the following commands:

- `HELP`: Displays the list of available commands.
- `LIST`: Displays all files currently stored in the server's `ServerFiles` directory.
- `UPLOAD <filename>`: Uploads a specified file from your local `ClientFiles` folder to the server. Displays the time taken upon completion.
- `DOWNLOAD <filename>`: Downloads a specified file from the server to your local `ClientFiles` folder. Displays the time taken upon completion.
- `DELETE <filename>`: Deletes a specified file from the server.
- `QUIT`: Safely closes the connection and terminates the client program.

## ⚠️ Important Notes for Testing
- Always place the files you want to **upload** inside the `ClientFiles` folder before typing the `UPLOAD` command.
- Downloaded files will automatically appear in the `ClientFiles` folder.
- If you attempt to upload or download a file that already exists in the destination folder, the operation will be safely rejected to prevent accidental data loss.
