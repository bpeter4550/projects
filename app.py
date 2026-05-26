import os
import time

def get_detailed_cpu_load():
    # Читаем сырые данные о загрузке всех потоков из системы
    loads = []
    try:
        with open("/proc/stat", "r") as f:
            lines = f.readlines()
        for line in lines:
            if line.startswith("cpu") and line[3].isdigit():
                parts = line.split()
                # Считаем активное время процессора
                user, nice, system, idle = map(int, parts[1:5])
                total = user + nice + system + idle
                busy = total - idle
                # Рассчитываем процент (приблизительно для текущего момента)
                percentage = (busy / total) * 100 if total > 0 else 0
                loads.append(f"Поток {parts[0][3:]}: {percentage:.1f}%")
    except Exception:
        return ["Ошибка чтения загрузки"]
    return loads

def get_i7_temps_direct():
    cores_data = []
    base_path = "/sys/class/hwmon"
    if not os.path.exists(base_path): 
        return ["Папка hwmon не найдена"]
    
    for folder in os.listdir(base_path):
        path = os.path.join(base_path, folder)
        try:
            with open(os.path.join(path, "name"), "r") as f:
                if f.read().strip() == "coretemp":
                    for file in os.listdir(path):
                        if file.endswith("_input") and file.startswith("temp"):
                            label_path = os.path.join(path, file.replace("_input", "_label"))
                            if os.path.exists(label_path):
                                with open(label_path, "r") as lf:
                                    core_label = lf.read().strip()
                                # Игнорируем общий датчик Package, берем только физические ядра
                                if "Core" in core_label:
                                    with open(os.path.join(path, file), "r") as tf:
                                        temp_raw = int(tf.read().strip())
                                        cores_data.append((core_label, f"{temp_raw / 1000:.1f}°C"))
        except Exception: 
            continue
    # Сортируем по номеру ядра
    cores_data.sort(key=lambda x: int(x[0].split()[1]) if len(x[0].split()) > 1 else 0)
    return [f"{name}: {temp}" for name, temp in cores_data]

try:
    while True:
        os.system('clear' if os.name == 'posix' else 'cls')
        
        print("================= МОНИТОР INTEL CORE i7 =================")
        
        print(" ТЕМПЕРАТУРА (8 ФИЗИЧЕСКИХ ЯДЕР):")
        temps = get_i7_temps_direct()
        # Выводим в два столбца для компактности
        for i in range(0, len(temps), 2):
            left = temps[i]
            right = temps[i+1] if i+1 < len(temps) else ""
            print(f"  {left:<25} {right}")
            
        print("\n ЗАГРУЗКА (16 ЛОГИЧЕСКИХ ПОТОКОВ HT):")
        loads = get_detailed_cpu_load()
        # Выводим по 4 потока в строку
        for i in range(0, len(loads), 4):
            row = [loads[j] for j in range(i, min(i+4, len(loads)))]
            print("  " + "   ".join(f"{item:<15}" for item in row))
            
        print("=========================================================")
        print("Для выхода нажмите Ctrl + C")
        
        time.sleep(1)
except KeyboardInterrupt:
    print("\nМониторинг успешно остановлен.")
