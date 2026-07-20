# modrblox_server.py
import socket
import json
import time
from network_protocol import SERVER_IP, SERVER_PORT, BUFFER_SIZE
from validation_logic import validate_packet

# Настройка UDP сервера
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind((SERVER_IP, SERVER_PORT))
sock.setblocking(False)

print(f"[MODRBLOX SERVER] Сервер запущен на {SERVER_IP}:{SERVER_PORT}")
print("[MODRBLOX SERVER] Ожидание игроков...")

players = {}  # Здесь храним: {адрес: {"data": пакет, "last_seen": время}}
TIMEOUT = 10.0  # 10 секунд ожидания при потере интернета (Grace period)

while True:
    # 1. Прием пакетов
    try:
        data, addr = sock.recvfrom(BUFFER_SIZE)
        packet = json.loads(data.decode('utf-8'))
        
        # Прогоняем через фильтр
        if validate_packet(packet):
            if addr not in players:
                print(f"[+] Подключился новый игрок: {packet['id']} ({addr})")
            players[addr] = {"data": packet, "last_seen": time.time()}
            
    except BlockingIOError:
        pass  # Если пакетов нет - просто идем дальше (не ждем)
    except json.JSONDecodeError:
        pass  # Игнорируем битые пакеты

    current_time = time.time()
    active_players = {}
    
    # 2. Очистка отключившихся (анти-кик логика)
    for addr, info in list(players.items()):
        if current_time - info["last_seen"] > TIMEOUT:
            print(f"[-] Игрок {info['data']['id']} ({addr}) отключился (таймаут)")
            del players[addr]
        else:
            active_players[info["data"]["id"]] = info["data"]

    # 3. Рассылка обновлений всем живым игрокам
    if active_players:
        sync_data = json.dumps(active_players).encode('utf-8')
        for addr in players.keys():
            try:
                sock.sendto(sync_data, addr)
            except Exception:
                pass # Если отправить не вышло, не падаем

    # Серверный тик (20 раз в секунду)
    time.sleep(0.05)
