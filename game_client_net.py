import socket
import json

class NetworkClient:
    def __init__(self, host="127.0.0.1", port=5555):
        self.server_addr = (host, port)
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        
        # Делаем сокет неблокирующим (чтобы игра не зависала в ожидании ответа)
        self.sock.setblocking(False)
        
        # --- ФИКС ДЛЯ WINDOWS (WinError 10054) ---
        # Отключаем сброс сокета в Windows, если сервер недоступен
        if hasattr(socket, "SIO_UDP_CONNRESET"):
            try:
                self.sock.ioctl(socket.SIO_UDP_CONNRESET, False)
            except Exception:
                pass

    def send_position(self, player_id, x, y, z, yaw, skin_data):
        """Отправляем свои координаты на сервер"""
        data = {
            "id": player_id,
            "pos": [round(x, 2), round(y, 2), round(z, 2)],
            "rot": round(yaw, 2),
            "skin": skin_data
        }
        try:
            msg = json.dumps(data).encode('utf-8')
            self.sock.sendto(msg, self.server_addr)
        except Exception:
            # Если не удалось отправить — просто игнорируем, игра продолжит работать
            pass

    def get_players_data(self):
        """Получаем координаты других игроков"""
        players = {}
        try:
            # Читаем все скопившиеся пакеты от сервера
            while True:
                data, _ = self.sock.recvfrom(4096)
                if data:
                    players = json.loads(data.decode('utf-8'))
        except (BlockingIOError, ConnectionResetError, OSError):
            # Если данных нет или сервер недоступен — возвращаем то, что успели получить
            pass
        except Exception as e:
            print(f"[СЕТЬ] Ошибка чтения данных: {e}")
            
        return players
