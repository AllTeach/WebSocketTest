import os
from websocket_server import WebsocketServer

rooms = {}
room_counter = 1

def new_client(client, server):
    global room_counter
    print(f"Client({client['id']}) connected.")

    for room_id, clients in rooms.items():
        if len(clients) < 2:
            clients.append(client)
            server.send_message(client, f"You joined Room {room_id}")
            print(f"Client({client['id']}) joined Room {room_id}")

            if len(clients) == 2:
                server.send_message_to_all(f"Room {room_id} is full. Game starting!")
                for c in clients:
                    server.send_message(c, "Game has started!")
            return

    rooms[room_counter] = [client]
    server.send_message(client, f"You joined Room {room_counter}")
    print(f"Room {room_counter} created for Client({client['id']})")
    room_counter += 1

def client_left(client, server):
    # Add this check to ignore Render's health check pings
    if client is None:
        return

    print(f"Client({client['id']}) disconnected.")
    for room_id, clients in list(rooms.items()):
        if client in clients:
            clients.remove(client)
            server.send_message_to_all(f"User {client['id']} left Room {room_id}")
            if not clients:  # Remove empty rooms
                del rooms[room_id]
            break
def message_received(client, server, message):
    try:
        if not message.strip():
            print(f"Client({client['id']}) sent an empty message.")
            return
        if isinstance(message, bytes):
            message = message.decode('utf-8')
        print(f"Client({client['id']}) said: {message}")
        for room_id, clients in rooms.items():
            if client in clients:
                for c in clients:
                    if c != client:
                        server.send_message(c, f"User {client['id']} in Room {room_id}: {message}")
                break
    except UnicodeDecodeError:
        print(f"Client({client['id']}) sent invalid UTF-8 data.")
    except Exception as e:
        print(f"Unexpected error: {e}")

# Use the PORT environment variable provided by Render, or 8765 locally
PORT = int(os.environ.get("PORT", 8765))

server = WebsocketServer(host='0.0.0.0', port=PORT)
server.set_fn_new_client(new_client)
server.set_fn_client_left(client_left)
server.set_fn_message_received(message_received)

print(f"Server is running on port {PORT}")
server.run_forever()