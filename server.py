import socket, threading
from _thread import start_new_thread
import re

PORT = 56437

NAME_RULE = re.compile(r"^[a-zA-Z0-9_]{1,12}$")
client_list = {}
clients_lock = threading.Lock()



def handle(client_socket: socket.socket, addr):
    tag = threading.current_thread().name
    print(f"[{tag}] connection from {addr}")

    try:
        with client_socket, client_socket.makefile("r", encoding="utf-8", errors="replace", newline="\n") as lines:
            for line in lines:
                text = line.strip()

                if not text:
                    continue

                print(f"[{tag}] received from {addr}: {text}")
                command, _, rest = text.partition(" ")
                command = command.upper()

                if command == "LOGIN":
                    if client_socket in client_list:
                        client_socket.sendall("ERROR you are already logged in\n".encode("utf-8"))

                    elif not NAME_RULE.fullmatch(rest):
                        client_socket.sendall("ERROR name must be 1 to 12 letters, digits or _\n".encode("utf-8"))

                    else:
                        with clients_lock:
                            taken = rest in client_list.values()

                            if not taken:
                                client_list[client_socket] = rest

                        if taken:
                            client_socket.sendall("ERROR name already taken\n".encode("utf-8"))
                        else:
                            client_socket.sendall(f"OK logged in as {rest}\n".encode("utf-8"))
                            broadcast(client_socket, f"INFO {rest} joined")

                elif command == "QUIT":
                    client_socket.sendall("BYE\n".encode("utf-8"))
                    break

                elif client_socket not in client_list:
                    client_socket.sendall("ERROR login first: LOGIN <name>\n".encode("utf-8"))

                elif command == "SAY":
                    if rest:
                        broadcast(client_socket, rest)
                    else:
                        client_socket.sendall("ERROR nothing to say\n".encode("utf-8"))

                elif command == "WHO":
                    with clients_lock:
                        names = ",".join(sorted(client_list.values()))
                    client_socket.sendall(f"USERS {names}\n".encode("utf-8"))

                else:
                    client_socket.sendall("ERROR unknown command (LOGIN, SAY, WHO, QUIT)\n".encode("utf-8"))

    except (ConnectionResetError, BrokenPipeError):
        print(f"[{tag}] {addr} dropped the connection")
    finally:
        with clients_lock:
            leftUser = client_list.get(client_socket)
            
        if leftUser:
            broadcast(client_socket, f"INFO {leftUser} left")
            with clients_lock:
                client_list.pop(client_socket, None)
                
        print(f"[{tag}] finished {addr}")

#this function takes a message from the one client and sends it to all other connected clients
def broadcast(sender, message):

    #lock is for thread sychronization meaning multiple clients can send and connect messages simultaneously 
    # without causing errors or data loss
    with clients_lock:

        #gets all the clients connected to the server and their usernames
        targets = list(client_list.items())

    # Check if the sender is registered in the client list
    # If not, exit the function
    if sender not in dict(targets):
        return
    
    # Format the message by adding the sender's username
    formatted_message = f"{dict(targets)[sender]}: {message}\n"
    
    # Print a server log showing how many clients will receive the message, -1 is to exclude the send from 
    #receiving their own message
    print(f"[server] broadcast to {len(targets) - 1} client(s): {formatted_message}")

     # Loop through all connected clients  
    for client, username in targets:

        # Do not send the message back to the original sender
        if client != sender:
            try:
                # Encode the message into UTF-8 bytes and send it to the client, from string to bytes
                client.sendall(formatted_message.encode('utf-8'))

             # Handle errors if a client disconnects or sending fails, so that the rest of the chat and messages 
             #do not get interrupted
            except OSError:
                
                #if an error occurs, remove the client from the list and broadcast that they have left
                #with clients_lock:
                pass


def main():
    with socket.create_server(("", PORT)) as srv:
        print(f"[chat_server] listening on port {PORT}  (Ctrl+C to stop)")
      
        while True:
            conn, addr = srv.accept()
            threading.Thread(target=handle, args=(conn, addr), daemon=True).start()

if __name__ == "__main__":
    main()
