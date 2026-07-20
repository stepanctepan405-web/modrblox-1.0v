# validation_logic.py
def validate_packet(data):
    if not isinstance(data, dict):
        return False
    
    # Пакет обязательно должен содержать эти ключи
    required_keys = ["id", "pos", "rot"]
    for key in required_keys:
        if key not in data:
            return False
            
    # Позиция должна быть списком из трех координат [x, y, z]
    if not isinstance(data["pos"], list) or len(data["pos"]) != 3:
        return False
        
    return True
