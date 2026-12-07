import socket
import threading
import queue
import tkinter as tk
from tkinter import scrolledtext, simpledialog, messagebox

# replace with the ip address needed to connect to a server on another machine
HOST = "127.0.0.1"
PORT = 56437  # has to match the server port


class SocketChatApp:
    # Constructor: builds the tkinter GUI, links the socket, and starts listening for messages
    def __init__(self, root, client_socket):
        self.root = root
        self.sock = client_socket
        self.incoming = queue.Queue()  # thread-safe hand-off from receiver thread to the UI
        self.closed = False

        root.title("SocketChat")
        root.geometry("500x400")
        root.minsize(300, 200)

        # --- Layout (like GridPane output in the center, input row at the bottom) ---
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)

        # The "box" showing received data (like a read-only TextArea)
        self.output = scrolledtext.ScrolledText(root, wrap=tk.WORD, state="disabled")
        self.output.grid(row=0, column=0, sticky="nsew", padx=8, pady=(8, 4))

        # Bottom row: TextField + Send button (like an HBox)
        bottom = tk.Frame(root)
        bottom.grid(row=1, column=0, sticky="ew", padx=8, pady=(4, 8))
        bottom.columnconfigure(0, weight=1)

        self.entry = tk.Entry(bottom)
        self.entry.grid(row=0, column=0, sticky="ew", padx=(0, 6))
        self.entry.bind("<Return>", lambda event: self.send_message())  # Enter = send
        self.entry.focus_set()

        self.send_button = tk.Button(bottom, text="Send", command=self.send_message)
        self.send_button.grid(row=0, column=1)

        # Closing the window disconnects cleanly
        root.protocol("WM_DELETE_WINDOW", self.quit)

        # Background thread that listens to the server
        threading.Thread(target=self.receive_messages, daemon=True).start()

        # Poll the queue from the UI thread (tkinter isn't thread-safe,
        # similar to needing Platform.runLater in JavaFX)
        self.poll_incoming()

        self.append_text("--- SocketChat Client Started ---\n"
                         "Type a message and press Enter or click Send.\n"
                         "Type /who to see who is connected, /quit to disconnect.\n\n")

    # ---------- networking ----------
    def receive_messages(self):
        """Runs on a background thread, pushes everything received into the queue."""
        while True:
            try:
                message = self.sock.recv(1024).decode("utf-8")
                if not message:
                    break
                self.incoming.put(message)
            except OSError:
                break
        if not self.closed:
            self.incoming.put("\n[Disconnected from the server]\n")

    # tkinter is not thread-safe that's why we need sel.poll so program don't creash
    def poll_incoming(self):
        while True:
            try:
                self.append_text(self.incoming.get_nowait())
            except queue.Empty:
                break
        self.root.after(100, self.poll_incoming)

    # low-level helper method, encodes a formatted string into bytes
    # and transmits it over the TCP socket to the server,
    # catching connection errors so the app doesn't crash if the server has dropped.
    def send_raw(self, text):
        try:
            self.sock.send(text.encode("utf-8"))
        except OSError:
            self.append_text("[Could not send: not connected]\n")

    # ---------- UI actions ----------
    def append_text(self, text):
        self.output.config(state="normal")
        self.output.insert(tk.END, text)
        self.output.see(tk.END)  # auto-scroll to the latest message
        self.output.config(state="disabled")

    def send_message(self):
        msg = self.entry.get().strip() # get the text from the box and remove the additional spaces
        self.entry.delete(0, tk.END) #clear the box from 0 to the end
        if not msg: # check
            return

        if msg.lower() == "/quit":
            self.quit() # close the socket via quit method/function
        elif msg.lower() == "/who":
            self.append_text(f"{msg}\n")
            self.send_raw("WHO\n") # send active user list
        else:
            self.append_text(f"You: {msg}\n")  # show what was just sent
            self.send_raw(f"SAY {msg}\n")

    # handles graceful disconnection and window teardown, 
    # ensuring the server is notified before the socket and GUI close—and 
    # preventing duplicate cleanup if triggered more than once.
    def quit(self):
        if not self.closed: #check to prevents quit() from running twice
            self.closed = True # mark as closed
            try:
                self.sock.send("QUIT\n".encode("utf-8")) # send the quit message
            except OSError:
                pass # مشيها لو ما ظبطط
            self.sock.close()
        self.root.destroy() # destroy the socket


def main():
    root = tk.Tk()
    root.withdraw()  # hide the main window while asking for the username

    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)  # ipv4, tcp
    try:
        client_socket.connect((HOST, PORT))
    except Exception as e:
        messagebox.showerror("SocketChat", f"Connection failed: {e}")
        return

    username = simpledialog.askstring("SocketChat", "Choose a username:", parent=root)
    if not username:
        client_socket.close()
        return

    client_socket.send(f"LOGIN {username}\n".encode("utf-8"))

    root.deiconify()  # show the main window
    SocketChatApp(root, client_socket)
    root.mainloop()


if __name__ == "__main__":
    main()