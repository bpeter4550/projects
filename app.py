import os

def get_cpu_load():
    load1, _, _ = os.getloadavg()
    return f"{load1 * 100:.1f}%"

def get_i7_temps_direct():
    cores_data = []
    base_path = "/sys/class/hwmon"
    
    if not os.path.exists(base_path):
        return ["Папка hwmon не найдена"]
        
    # Ищем среди всех системных датчиков те, что относятся к процессору (coretemp)
    for folder in os.listdir(base_path):
        path = os.path.join(base_path, folder)
        try:
            with open(os.path.join(path, "name"), "r") as f:
                name = f.read().strip()
            
            if name == "coretemp":
                # Читаем все файлы вида tempX_input (это температуры ядер)
                for file in os.listdir(path):
                    if file.endswith("_input") and file.startswith("temp"):
                        label_file = file.replace("_input", "_label")
                        label_path = os.path.join(path, label_file)
                        
                        # Узнаем имя ядра (например, Core 0)
                        core_label = f"Ядро {file[4]}"
                        if os.path.exists(label_path):
                            with open(label_path, "r") as lf:
                                core_label = lf.read().strip()
                        
                        # Читаем температуру
                        with open(os.path.join(path, file), "r") as tf:
                            temp_raw = int(tf.read().strip())
                            cores_data.append(f"{core_label}: {temp_raw / 1000:.1f}°C")
        except Exception:
            continue
            
    return sorted(cores_data) if cores_data else ["Датчики Intel coretemp не найдены"]

print("=== МОНИТОР INTEL CORE i7 (DIRECT) ===")
print(f"Общая загрузка CPU: {get_cpu_load()}")
print("\nТемпература по ядрам:")
for core_info in get_i7_temps_direct():
    print(f"  {core_info}")
print("=======================================")
