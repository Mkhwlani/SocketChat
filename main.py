import server
import client_gui

def title():
    print("    ||                  ||")
    print("====||--------||--------||====")
    print("    ||       CHAT       ||")
    print("====||________||________||====")
    print("    ||                  ||")
    print("\nSocketChat -- Made by SocketPuppets\n")

def choice():
    print("1. Host Socket Room (chat room)")
    print("2. Join a Socket Room (chat room)")

title()
choice()

userResponse = int(input("Enter choice: "))
print()

if userResponse == 1:
    server.main()
elif userResponse == 2:
        client_gui.main()
else:
    print("Invalid choice")