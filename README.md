# SocketChat
``` text
    ||                  ||
====||--------||--------||====
    ||       CHAT       ||
====||________||________||====
    ||                  ||
```

A simple multi-user chat system built with Python sockets and threads. One process hosts a chat room (the server), and any number of people can join it with the **desktop GUI client**.

Made by SocketPuppets.

![SocketChat GUI client](demo_GUI.png)

## Features

- Desktop chat window built with Tkinter (no installs beyond Python)
- Multiple users chatting at the same time (one server thread per connection)
- Unique usernames (1–12 characters: letters, digits or `_`)
- Messages are broadcast to everyone else in the room
- Join / leave notifications
- `/who` to list connected users, `/quit` to leave
- Auto-scrolling message history and Enter-to-send
- Clean disconnect when you close the window

## Project structure

| File            | Purpose                                                    |
| --------------- | ---------------------------------------------------------- |
| `server.py`     | The chat server. Listens on port `56437`.                  |
| `client_gui.py` | **Main client.** Tkinter GUI chat window.                  |
| `main.py`       | Optional menu to host a room or join one.                  |

## Requirements

- Python 3.8 or newer
- Tkinter (for the GUI client). No other packages are needed.
  - Windows and macOS: included with the standard Python installer.
  - Debian/Ubuntu: `sudo apt install python3-tk`
  - Fedora: `sudo dnf install python3-tkinter`

Check that Tkinter works:

```bash
python -m tkinter
```

A small test window should open.

## Quick start (GUI)

### 1. Clone the repository

```bash
git clone https://github.com/Mkhwlani/SocketChat.git
cd SocketChat
```

### 2. Start the server

```bash
python server.py
```

You should see:

```
[chat_server] listening on port 56437 (Ctrl+C to stop)
```

Leave this terminal open. It logs every connection and message. Stop it with `Ctrl+C`. The server must be running before any client connects.

### 3. Launch the GUI client

In a new terminal:

```bash
python client_gui.py
```

1. A dialog asks **"Choose a username:"**. Enter a name (1–12 letters, digits or `_`) and press OK.
2. The **SocketChat** window opens.
3. Type a message in the box at the bottom and press **Enter** or click **Send**.

To see the chat working, open a second (and third) terminal and run `python client_gui.py` again with different usernames.

## Optional: start with `main.py`

If you would rather not remember which file to run, `main.py` is a small menu that can start either the server or a client:

```bash
python main.py
```

```
1. Host Socket Room (chat room)
2. Join a Socket Room (chat room)
Enter choice:
```

- Enter `1` to **host** a room. This starts the server, the same as `python server.py`.
- Enter `2` to **join** a room.

The menu does not open the GUI window. To chat in the GUI, host with option `1` (or `python server.py`) and run `python client_gui.py` in another terminal.

## Using the GUI client

![SocketChat GUI chat window](demo_GUI2.png)

| Area / action        | What it does                                                            |
| -------------------- | ----------------------------------------------------------------------- |
| Message area (top)   | Read-only history of the conversation. Scrolls automatically.           |
| Input box (bottom)   | Type your message here. The cursor is focused on it when the app opens. |
| **Enter** / **Send** | Sends the message to everyone else. Your own message appears as `You: ...`. |
| `/who`               | Lists the users currently connected.                                    |
| `/quit`              | Disconnects and closes the window.                                      |
| Close button (✕)     | Also disconnects cleanly and notifies the server.                       |

Other users' messages appear as `username: message`. When someone joins or leaves, the room is notified with a line like `alice: INFO alice joined` or `alice: INFO alice left`.

The window is resizable (minimum 300×200). If the server goes away, the window shows `[Disconnected from the server]`.

## Connecting from another computer

By default the clients connect to `127.0.0.1` (the same machine as the server). To chat across a network:

1. Run `server.py` on the host machine. It listens on all network interfaces.
2. Find the host's IP address on your network (for example `192.168.1.20`).
3. On each client machine, open `client_gui.py` and change:

   ```python
   HOST = "192.168.1.20"   # the server's IP address
   PORT = 56437            # must match the server
   ```

4. Make sure TCP port `56437` is allowed through the host's firewall.
5. Run `python client_gui.py` as usual.

To use a different port, change `PORT` in `server.py` and in the client files so they all match.

## Troubleshooting (GUI)

- **"Connection failed" pop-up**: the server is not running, or `HOST` / `PORT` in `client_gui.py` does not match the server. Start `server.py` first.
- **`ERROR name already taken`** or **`ERROR name must be 1 to 12 letters, digits or _`** appears in the chat window: you are not logged in yet. Close the window and start the client again with a valid, unused name.
- **`ERROR login first: LOGIN <name>`**: same cause as above. The username was rejected, so messages are ignored until you reconnect with a good name.
- **`No module named tkinter`** or `python -m tkinter` fails: install Tkinter (see Requirements).
- **`Address already in use`** when starting the server: an old server instance is still running or something else is using the port. Stop it or wait a moment and retry.

## Protocol

The GUI client and the server exchange simple newline-terminated text commands over TCP.

| Command (client → server) | Meaning              |
| ------------------------- | -------------------- |
| `LOGIN <name>`            | Register a username  |
| `SAY <message>`           | Broadcast a message  |
| `WHO`                     | List connected users |
| `QUIT`                    | Disconnect           |

The server replies directly with `OK ...`, `ERROR ...`, `USERS ...` or `BYE`. Chat messages and join/leave notices are relayed to everyone else as `<name>: <message>`, so a join arrives as `alice: INFO alice joined`.