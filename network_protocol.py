# network_protocol.py
SERVER_IP = "127.0.0.1"  # IP для тестов на твоем ПК
SERVER_PORT = 5555
BUFFER_SIZE = 2048       # Легкий буфер для UDP пакетов

def create_packet(player_id, x, y, z, yaw, skin_data, action="walk"):
    return {
        "id": player_id,
        "pos": [round(x, 2), round(y, 2), round(z, 2)],
        "rot": round(yaw, 2),
        "skin": skin_data,
        "action": action
    }
